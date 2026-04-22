from sqlalchemy import Column, Integer, String, Text, DateTime, Float, JSON, ForeignKey
from sqlalchemy.orm import relationship
from backend.core.database import Base

class Lead(Base):
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    website = Column(String)
    email = Column(String)
    contact_person = Column(String)
    phone = Column(String)
    industry = Column(String)
    company_size = Column(String)
    revenue_range = Column(String)
    location = Column(String)
    country = Column(String)
    linkedin_url = Column(String)
    twitter_url = Column(String)
    lead_source = Column(String, default="manual")
    lead_score = Column(Float, default=0.0)
    status = Column(String, default="new")
    notes = Column(Text)
    ai_analysis = Column(Text)
    ai_insights = Column(JSON)
    custom_tags = Column(JSON)
    last_contacted = Column(DateTime)
    follow_up_date = Column(DateTime)
    created_at = Column(DateTime)
    updated_at = Column(DateTime)
    
    emails = relationship("Email", back_populates="lead", cascade="all, delete-orphan")