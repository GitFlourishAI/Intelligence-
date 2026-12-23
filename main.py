from pathlib import Path
from fastapi import FastAPI, Request, Depends, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session, joinedload
from app.db import Base, engine, get_db, SessionLocal
from app.models import Company, Source, Event, Implication, Catalyst, CatalystUpdate
from app.config import settings, ai_configured
from app.ingestion import fetch_public_url
from app.pipeline import process_source

Base.metadata.create_all(bind=engine)
app = FastAPI(title=settings.app_name)
templates = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))

@app.on_event("startup")
def seed():
    db=SessionLocal()
    try:
        if db.query(Company).count()==0:
            for t,n,s in [("0700.HK","Tencent","Technology"),("2899.HK","Zijin Mining","Mining"),
                          ("1211.HK","BYD","Automotive"),("0883.HK","CNOOC","Energy"),("1299.HK","AIA","Insurance")]:
                db.add(Company(ticker=t,name=n,sector=s,is_demo=True))
            db.commit()
    finally: db.close()

@app.get("/health")
def health():
    return {"status":"ok","ai_configured":ai_configured(),"mode":"AI" if ai_configured() else "manual/demo"}

@app.get("/",response_class=HTMLResponse)
def dashboard(request:Request,db:Session=Depends(get_db)):
    companies=db.query(Company).all()
    qualified=db.query(Catalyst).options(joinedload(Catalyst.company)).filter_by(gate="qualifies").order_by(Catalyst.updated_at.desc()).all()
    research=db.query(Catalyst).options(joinedload(Catalyst.company)).filter(Catalyst.gate!="qualifies").all()
    sources=db.query(Source).order_by(Source.retrieved_at.desc()).limit(10).all()
    return templates.TemplateResponse("dashboard.html",{"request":request,"companies":companies,"qualified":qualified,"research":research,"sources":sources,"ai_ready":ai_configured()})

@app.get("/watchlists",response_class=HTMLResponse)
def watchlists(request:Request,db:Session=Depends(get_db)):
    return templates.TemplateResponse("watchlists.html",{"request":request,"companies":db.query(Company).order_by(Company.ticker).all()})

@app.post("/companies")
def add_company(ticker:str=Form(...),name:str=Form(...),sector:str=Form(""),db:Session=Depends(get_db)):
    ticker=ticker.strip().upper()
    if db.query(Company).filter_by(ticker=ticker).first(): raise HTTPException(400,"Ticker already exists")
    db.add(Company(ticker=ticker,name=name.strip(),sector=sector.strip())); db.commit()
    return RedirectResponse("/watchlists",303)

@app.post("/companies/{cid}/delete")
def delete_company(cid:int,db:Session=Depends(get_db)):
    c=db.get(Company,cid)
    if c: db.delete(c); db.commit()
    return RedirectResponse("/watchlists",303)

@app.get("/sources",response_class=HTMLResponse)
def sources_page(request:Request,db:Session=Depends(get_db)):
    return templates.TemplateResponse("sources.html",{"request":request,"sources":db.query(Source).order_by(Source.retrieved_at.desc()).all(),"ai_ready":ai_configured()})

@app.post("/sources")
def add_source(title:str=Form(""),publisher:str=Form(""),url:str=Form(""),publication_date:str=Form(""),content:str=Form(""),db:Session=Depends(get_db)):
    if url.strip():
        fetched_title,fetched=fetch_public_url(url.strip())
        title=title.strip() or fetched_title
        content=content.strip() or fetched
    if not content.strip(): raise HTTPException(400,"Provide source text or a public URL.")
    db.add(Source(title=title.strip() or "Untitled source",publisher=publisher.strip(),url=url.strip(),
                  publication_date=publication_date.strip(),content=content[:50000]))
    db.commit()
    return RedirectResponse("/sources",303)

@app.post("/sources/{sid}/process")
def process(sid:int,db:Session=Depends(get_db)):
    source=db.get(Source,sid)
    if not source: raise HTTPException(404,"Source not found")
    try: process_source(db,source)
    except Exception: pass
    return RedirectResponse("/sources",303)

@app.get("/catalysts",response_class=HTMLResponse)
def opportunities(request:Request,db:Session=Depends(get_db)):
    rows=db.query(Catalyst).options(joinedload(Catalyst.company)).filter_by(gate="qualifies").order_by(Catalyst.updated_at.desc()).all()
    return templates.TemplateResponse("catalysts.html",{"request":request,"rows":rows})

@app.get("/research-log",response_class=HTMLResponse)
def research_log(request:Request,db:Session=Depends(get_db)):
    rows=db.query(Catalyst).options(joinedload(Catalyst.company)).filter(Catalyst.gate!="qualifies").order_by(Catalyst.updated_at.desc()).all()
    return templates.TemplateResponse("research_log.html",{"request":request,"rows":rows})

@app.get("/catalysts/{cid}",response_class=HTMLResponse)
def detail(cid:int,request:Request,db:Session=Depends(get_db)):
    cat=db.query(Catalyst).options(joinedload(Catalyst.company),joinedload(Catalyst.implication).joinedload(Implication.event).joinedload(Event.source)).filter_by(id=cid).first()
    if not cat: raise HTTPException(404,"Catalyst not found")
    updates=db.query(CatalystUpdate).filter_by(catalyst_id=cid).order_by(CatalystUpdate.created_at.desc()).all()
    return templates.TemplateResponse("detail.html",{"request":request,"cat":cat,"updates":updates})

@app.post("/catalysts/{cid}/review")
def review(cid:int,db:Session=Depends(get_db)):
    cat=db.get(Catalyst,cid)
    if cat: cat.reviewed=True; db.commit()
    return RedirectResponse(f"/catalysts/{cid}",303)

@app.post("/catalysts/{cid}/updates")
def update(cid:int,status:str=Form(...),note:str=Form(""),db:Session=Depends(get_db)):
    cat=db.get(Catalyst,cid)
    if not cat: raise HTTPException(404,"Catalyst not found")
    if status not in ["Strengthening","Unchanged","Weakening","Invalidated"]: raise HTTPException(400,"Invalid status")
    cat.status=status; db.add(CatalystUpdate(catalyst_id=cid,status=status,note=note)); db.commit()
    return RedirectResponse(f"/catalysts/{cid}",303)

@app.get("/monitoring",response_class=HTMLResponse)
def monitoring(request:Request,db:Session=Depends(get_db)):
    rows=db.query(Catalyst).options(joinedload(Catalyst.company)).filter_by(gate="qualifies").order_by(Catalyst.updated_at.desc()).all()
    return templates.TemplateResponse("monitoring.html",{"request":request,"rows":rows})
