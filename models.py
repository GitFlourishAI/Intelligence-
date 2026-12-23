from datetime import datetime, timezone
from sqlalchemy import String, Text, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db import Base

def now_utc():
    return datetime.now(timezone.utc)

class Company(Base):
    __tablename__ = "companies"
    id: Mapped[int] = mapped_column(primary_key=True)
    ticker: Mapped[str] = mapped_column(String(30), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(200))
    sector: Mapped[str] = mapped_column(String(120), default="")
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False)

class Source(Base):
    __tablename__ = "sources"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(500))
    publisher: Mapped[str] = mapped_column(String(200), default="")
    url: Mapped[str] = mapped_column(Text, default="")
    publication_date: Mapped[str] = mapped_column(String(80), default="")
    retrieved_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc)
    content: Mapped[str] = mapped_column(Text)
    processing_status: Mapped[str] = mapped_column(String(40), default="pending")
    processing_error: Mapped[str] = mapped_column(Text, default="")

class Event(Base):
    __tablename__ = "events"
    id: Mapped[int] = mapped_column(primary_key=True)
    source_id: Mapped[int] = mapped_column(ForeignKey("sources.id"))
    event_type: Mapped[str] = mapped_column(String(120), default="")
    description: Mapped[str] = mapped_column(Text)
    actors: Mapped[str] = mapped_column(Text, default="")
    event_date: Mapped[str] = mapped_column(String(80), default="")
    scope: Mapped[str] = mapped_column(Text, default="")
    confirmed_facts: Mapped[str] = mapped_column(Text, default="")
    uncertainties: Mapped[str] = mapped_column(Text, default="")
    source = relationship("Source")

class Implication(Base):
    __tablename__ = "implications"
    id: Mapped[int] = mapped_column(primary_key=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id"))
    description: Mapped[str] = mapped_column(Text)
    causal_chain: Mapped[str] = mapped_column(Text, default="")
    direction: Mapped[str] = mapped_column(String(30), default="unclear")
    industries: Mapped[str] = mapped_column(Text, default="")
    financial_metrics: Mapped[str] = mapped_column(Text, default="")
    evidence: Mapped[str] = mapped_column(Text, default="")
    counterarguments: Mapped[str] = mapped_column(Text, default="")
    unknowns: Mapped[str] = mapped_column(Text, default="")
    event = relationship("Event")

class Catalyst(Base):
    __tablename__ = "catalysts"
    id: Mapped[int] = mapped_column(primary_key=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id"))
    implication_id: Mapped[int] = mapped_column(ForeignKey("implications.id"))
    title: Mapped[str] = mapped_column(String(500))
    direction: Mapped[str] = mapped_column(String(30), default="unclear")
    gate: Mapped[str] = mapped_column(String(40), default="indeterminate")
    horizon: Mapped[str] = mapped_column(String(40), default="3-6 months")
    materiality_rationale: Mapped[str] = mapped_column(Text, default="")
    transmission: Mapped[str] = mapped_column(Text, default="")
    magnitude_rationale: Mapped[str] = mapped_column(Text, default="")
    expectations: Mapped[str] = mapped_column(Text, default="")
    counterarguments: Mapped[str] = mapped_column(Text, default="")
    confirmation_indicators: Mapped[str] = mapped_column(Text, default="")
    invalidation_conditions: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(40), default="Unchanged")
    reviewed: Mapped[bool] = mapped_column(Boolean, default=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc, onupdate=now_utc)
    company = relationship("Company")
    implication = relationship("Implication")

class CatalystUpdate(Base):
    __tablename__ = "catalyst_updates"
    id: Mapped[int] = mapped_column(primary_key=True)
    catalyst_id: Mapped[int] = mapped_column(ForeignKey("catalysts.id"))
    status: Mapped[str] = mapped_column(String(40))
    note: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc)
