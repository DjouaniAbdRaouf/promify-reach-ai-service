from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from backend.core.database import get_db
from backend.models.lead import Lead
from backend.models.email import Email, EmailStatus
from backend.services.ai_service import analyze_website, generate_contextual_email, analyze_lead_completeness
from backend.services.email_service import email_service

router = APIRouter()

@router.post("/")
def create_lead(data: dict, db: Session = Depends(get_db)):
    try:
        lead = Lead(**data)
        if not lead.created_at:
            lead.created_at = datetime.utcnow()
        lead.updated_at = datetime.utcnow()
        
        db.add(lead)
        db.commit()
        db.refresh(lead)
        
        completeness = analyze_lead_completeness(data)
        return {
            "lead": lead,
            "completeness_analysis": completeness
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/")
def get_leads(
    status: Optional[str] = None,
    industry: Optional[str] = None,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    query = db.query(Lead)
    
    if status:
        query = query.filter(Lead.status == status)
    if industry:
        query = query.filter(Lead.industry == industry)
    
    leads = query.order_by(Lead.created_at.desc()).limit(limit).all()
    
    return [{
        "id": lead.id,
        "name": lead.name,
        "website": lead.website,
        "email": lead.email,
        "contact_person": lead.contact_person,
        "phone": lead.phone,
        "industry": lead.industry,
        "company_size": lead.company_size,
        "revenue_range": lead.revenue_range,
        "location": lead.location,
        "country": lead.country,
        "linkedin_url": lead.linkedin_url,
        "twitter_url": lead.twitter_url,
        "lead_source": lead.lead_source,
        "lead_score": lead.lead_score,
        "status": lead.status,
        "notes": lead.notes,
        "ai_analysis": lead.ai_analysis,
        "ai_insights": lead.ai_insights,
        "custom_tags": lead.custom_tags,
        "last_contacted": lead.last_contacted.isoformat() if lead.last_contacted else None,
        "follow_up_date": lead.follow_up_date.isoformat() if lead.follow_up_date else None,
        "created_at": lead.created_at.isoformat() if lead.created_at else None,
        "updated_at": lead.updated_at.isoformat() if lead.updated_at else None
    } for lead in leads]

@router.get("/{lead_id}")
def get_lead(lead_id: int, db: Session = Depends(get_db)):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead

@router.put("/{lead_id}")
def update_lead(lead_id: int, data: dict, db: Session = Depends(get_db)):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    for key, value in data.items():
        if hasattr(lead, key):
            setattr(lead, key, value)
    
    lead.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(lead)
    
    completeness = analyze_lead_completeness(data)
    return {
        "lead": lead,
        "completeness_analysis": completeness
    }

@router.delete("/{lead_id}")
def delete_lead(lead_id: int, db: Session = Depends(get_db)):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    db.delete(lead)
    db.commit()
    return {"message": "Lead deleted successfully"}

@router.post("/{lead_id}/analyze")
def analyze_lead(lead_id: int, db: Session = Depends(get_db)):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    lead_data = {
        "name": lead.name,
        "industry": lead.industry,
        "company_size": lead.company_size,
        "website": lead.website
    }
    
    analysis = analyze_website(lead.website or "", lead_data)
    
    lead.ai_analysis = analysis.get("analysis_summary", "")
    lead.ai_insights = analysis
    lead.status = "analyzed"
    lead.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(lead)
    
    return {
        "lead": lead,
        "analysis": analysis
    }

@router.get("/{lead_id}/emails")
def get_lead_emails(lead_id: int, db: Session = Depends(get_db)):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    emails = db.query(Email).filter(Email.lead_id == lead_id).order_by(Email.created_at.desc()).all()
    
    return [{
        "id": email.id,
        "lead_id": email.lead_id,
        "to_email": email.to_email,
        "from_email": email.from_email,
        "subject": email.subject,
        "body": email.body,
        "status": email.status,
        "email_type": email.email_type,
        "context_data": email.context_data,
        "error_message": email.error_message,
        "sent_at": email.sent_at.isoformat() if email.sent_at else None,
        "opened_at": email.opened_at.isoformat() if email.opened_at else None,
        "replied_at": email.replied_at.isoformat() if email.replied_at else None,
        "created_at": email.created_at.isoformat() if email.created_at else None,
        "updated_at": email.updated_at.isoformat() if email.updated_at else None
    } for email in emails]

@router.post("/{lead_id}/generate-email")
def generate_email_for_lead(
    lead_id: int,
    email_type: str = "cold_outreach",
    db: Session = Depends(get_db)
):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    if not lead.ai_insights:
        raise HTTPException(status_code=400, detail="Lead must be analyzed first")
    
    lead_data = {
        "name": lead.name,
        "contact_person": lead.contact_person or lead.name,
        "industry": lead.industry,
        "company_size": lead.company_size,
        "location": lead.location
    }
    
    email_data = generate_contextual_email(lead_data, lead.ai_insights, email_type)
    
    email = Email(
        lead_id=lead.id,
        to_email=lead.email,
        from_email=email_service.from_email,
        subject=email_data.get("subject", ""),
        body=email_data.get("body", ""),
        status=EmailStatus.DRAFT,
        email_type=email_type,
        context_data=str(email_data)
    )
    
    db.add(email)
    db.commit()
    db.refresh(email)
    
    return {
        "email": email,
        "generated_content": email_data
    }

@router.get("/stats/overview")
def get_leads_stats(db: Session = Depends(get_db)):
    total = db.query(Lead).count()
    new = db.query(Lead).filter(Lead.status == "new").count()
    analyzed = db.query(Lead).filter(Lead.status == "analyzed").count()
    contacted = db.query(Lead).filter(Lead.status == "contacted").count()
    
    industries = db.query(Lead.industry).filter(Lead.industry.isnot(None)).all()
    industry_counts = {}
    for (industry,) in industries:
        industry_counts[industry] = industry_counts.get(industry, 0) + 1
    
    return {
        "total_leads": total,
        "status_breakdown": {
            "new": new,
            "analyzed": analyzed,
            "contacted": contacted
        },
        "industry_distribution": industry_counts
    }