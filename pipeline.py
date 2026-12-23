from app.models import Event, Implication, Catalyst, Company
from app.llm import ask_json
from app.config import ai_configured

def process_source(db, source):
    if not ai_configured():
        source.processing_status = "manual_mode"
        source.processing_error = "AI unavailable. Configure an OpenAI-compatible API key to automate analysis."
        db.commit()
        return {"mode": "manual"}

    try:
        # STAGE 1: source-only. No company/watchlist data is passed.
        extracted = ask_json(
            "STAGE 1 OBJECTIVE ANALYSIS. Extract zero or more factual events from this source, without stock analysis. "
            "Return {events:[{event_type,description,actors,event_date,scope,confirmed_facts,uncertainties}]}. "
            "If no material event, return an empty events array.",
            {"title": source.title, "publisher": source.publisher, "publication_date": source.publication_date,
             "url": source.url, "source_text": source.content})
        made = 0
        for event_json in extracted.get("events", []):
            event = Event(source_id=source.id, event_type=event_json.get("event_type",""),
                          description=event_json.get("description",""), actors=str(event_json.get("actors",[])),
                          event_date=event_json.get("event_date",""), scope=event_json.get("scope",""),
                          confirmed_facts=str(event_json.get("confirmed_facts",[])),
                          uncertainties=str(event_json.get("uncertainties",[])))
            db.add(event); db.flush()

            # STAGE 2: entity-neutral implications. No tickers supplied.
            contextual = ask_json(
                "STAGE 2 CONTEXTUAL EXTRACTION. Derive positive and negative macro/sector/business implications "
                "without naming individual stocks. Return {implications:[{description,causal_chain,direction,"
                "industries,financial_metrics,evidence,counterarguments,unknowns}]}. Do not overstate evidence.",
                {"event": event_json, "source": {"title": source.title, "url": source.url}})
            for imp_json in contextual.get("implications", []):
                imp = Implication(event_id=event.id, description=imp_json.get("description",""),
                    causal_chain=imp_json.get("causal_chain",""), direction=imp_json.get("direction","unclear"),
                    industries=str(imp_json.get("industries",[])), financial_metrics=str(imp_json.get("financial_metrics",[])),
                    evidence=str(imp_json.get("evidence",[])), counterarguments=str(imp_json.get("counterarguments",[])),
                    unknowns=str(imp_json.get("unknowns",[])))
                db.add(imp); db.flush()

                # STAGE 3: simple prior-implication duplicate check. Distinct related events are not auto-merged.
                previous = db.query(Implication).filter(Implication.id != imp.id).limit(25).all()
                _ = ask_json("STAGE 3 DEDUPLICATION. Is this the same underlying event as any prior implication? "
                    "Return {duplicate_of_id: integer|null, reason: string}. Do not merge merely related events.",
                    {"new_implication": imp_json, "prior_implications":[{"id":x.id,"description":x.description} for x in previous]})

                # STAGE 4: map only after neutral implication has been created.
                companies = db.query(Company).all()
                mapped = ask_json("STAGE 4 COMPANY MAPPING. Map this implication only to watchlist companies "
                    "with evidenced actual business exposure. Do not force a match. Return {mappings:[{ticker,"
                    "exposure,relationship,evidence,financial_transmission,materiality_notes}]}.",
                    {"implication": imp_json, "companies":[{"ticker":c.ticker,"name":c.name,"sector":c.sector} for c in companies]})
                for mapping in mapped.get("mappings", []):
                    company = next((c for c in companies if c.ticker.upper()==str(mapping.get("ticker","")).upper()), None)
                    if not company: continue
                    gate = ask_json("STAGE 5 THRESHOLD GATE. Does the evidence support a plausible >=10% "
                        "share-price movement within 3–6 months? Return {gate:'qualifies'|'does_not_qualify'|"
                        "'indeterminate',direction:'upside'|'downside'|'unclear',title,materiality_rationale,"
                        "transmission,magnitude_rationale,expectations,counterarguments,confirmation_indicators,"
                        "invalidation_conditions,horizon}. No target prices or numerical probabilities. Consider "
                        "already-priced-in effects. If uncertain, choose indeterminate.",
                        {"event":event_json,"implication":imp_json,"company":{"ticker":company.ticker,"name":company.name},
                         "mapping":mapping,"source":{"title":source.title,"url":source.url}})
                    db.add(Catalyst(company_id=company.id, implication_id=imp.id,
                        title=gate.get("title") or imp.description, direction=gate.get("direction","unclear"),
                        gate=gate.get("gate","indeterminate"), horizon=gate.get("horizon","3-6 months"),
                        materiality_rationale=gate.get("materiality_rationale",""),
                        transmission=gate.get("transmission",""), magnitude_rationale=gate.get("magnitude_rationale",""),
                        expectations=gate.get("expectations",""), counterarguments=str(gate.get("counterarguments",[])),
                        confirmation_indicators=str(gate.get("confirmation_indicators",[])),
                        invalidation_conditions=str(gate.get("invalidation_conditions",[]))))
                    made += 1
        source.processing_status = "processed"
        source.processing_error = ""
        db.commit()
        return {"mode":"ai","events":len(extracted.get("events",[])),"catalysts":made}
    except Exception as exc:
        db.rollback()
        source.processing_status = "error"
        source.processing_error = str(exc)[:1500]
        db.add(source); db.commit()
        raise
