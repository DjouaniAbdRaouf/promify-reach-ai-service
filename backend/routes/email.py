from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel
from backend.core.database import get_db
from backend.models.email import Email, EmailStatus
from backend.models.lead import Lead
from backend.services.email_service import email_service
from backend.services.ai_service import generate_follow_up_email

class EmailRequest(BaseModel):
    body: str
    subject: Optional[str] = None

router = APIRouter()

@router.post("/send/{email_id}")
def send_email(email_id: int, db: Session = Depends(get_db)):
    email = db.query(Email).filter(Email.id == email_id).first()
    if not email:
        raise HTTPException(status_code=404, detail="Email not found")
    
    if email.status == EmailStatus.SENT:
        raise HTTPException(status_code=400, detail="Email already sent")
    
    result = email_service.send_email(
        to_email=email.to_email,
        subject=email.subject,
        body=email.body
    )
    
    if result["success"]:
        email.status = EmailStatus.SENT
        email.sent_at = datetime.utcnow()
        
        lead = db.query(Lead).filter(Lead.id == email.lead_id).first()
        if lead:
            lead.last_contacted = datetime.utcnow()
            if lead.status == "analyzed":
                lead.status = "contacted"
        
        db.commit()
        db.refresh(email)
        
        return {
            "email": email,
            "send_result": result
        }
    else:
        email.status = EmailStatus.FAILED
        email.error_message = result.get("error", "Unknown error")
        db.commit()
        
        raise HTTPException(status_code=500, detail=result.get("message", "Failed to send email"))

@router.post("/send-contextual/{lead_id}")
def send_contextual_email(
    lead_id: int,
    email_request: EmailRequest,
    db: Session = Depends(get_db)
):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    email_data = email_service.send_contextual_email(
        lead_data={
            "name": lead.name,
            "contact_person": lead.contact_person,
            "email": lead.email,
            "industry": lead.industry,
            "company_size": lead.company_size,
            "location": lead.location,
            "ai_insights": lead.ai_insights
        },
        email_template=email_request.body
    )
    
    if email_data["success"]:
        email = Email(
            lead_id=lead.id,
            to_email=lead.email,
            from_email=email_service.from_email,
            subject=email_request.subject or email_data["subject"],
            body=email_request.body,
            status=EmailStatus.SENT,
            sent_at=datetime.utcnow()
        )
        
        db.add(email)
        
        lead.last_contacted = datetime.utcnow()
        if lead.status == "analyzed":
            lead.status = "contacted"
        
        db.commit()
        db.refresh(email)
        
        return {
            "email": email,
            "send_result": email_data
        }
    else:
        raise HTTPException(status_code=500, detail=email_data.get("message", "Failed to send email"))

@router.post("/send-bulk")
def send_bulk_emails(
    lead_ids: List[int],
    email_template: str,
    subject_template: Optional[str] = None,
    db: Session = Depends(get_db)
):
    leads = db.query(Lead).filter(Lead.id.in_(lead_ids)).all()
    
    if len(leads) != len(lead_ids):
        raise HTTPException(status_code=404, detail="One or more leads not found")
    
    results = []
    for lead in leads:
        try:
            email_data = email_service.send_contextual_email(
                lead_data={
                    "name": lead.name,
                    "contact_person": lead.contact_person,
                    "email": lead.email,
                    "industry": lead.industry,
                    "company_size": lead.company_size,
                    "location": lead.location,
                    "ai_insights": lead.ai_insights
                },
                email_template=email_template
            )
            
            email = Email(
                lead_id=lead.id,
                to_email=lead.email,
                from_email=email_service.from_email,
                subject=subject_template or email_data["subject"],
                body=email_template,
                status=EmailStatus.SENT if email_data["success"] else EmailStatus.FAILED,
                sent_at=datetime.utcnow() if email_data["success"] else None,
                error_message=email_data.get("error") if not email_data["success"] else None
            )
            
            db.add(email)
            
            if email_data["success"]:
                lead.last_contacted = datetime.utcnow()
                if lead.status == "analyzed":
                    lead.status = "contacted"
            
            results.append({
                "lead_id": lead.id,
                "email": lead.email,
                "success": email_data["success"],
                "error": email_data.get("error")
            })
            
        except Exception as e:
            results.append({
                "lead_id": lead.id,
                "email": lead.email,
                "success": False,
                "error": str(e)
            })
    
    db.commit()
    
    return {
        "total_sent": len([r for r in results if r["success"]]),
        "total_failed": len([r for r in results if not r["success"]]),
        "results": results
    }

@router.post("/follow-up/{email_id}")
def send_follow_up(email_id: int, db: Session = Depends(get_db)):
    original_email = db.query(Email).filter(Email.id == email_id).first()
    if not original_email:
        raise HTTPException(status_code=404, detail="Email not found")
    
    lead = db.query(Lead).filter(Lead.id == original_email.lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    if not original_email.sent_at:
        raise HTTPException(status_code=400, detail="Original email not sent yet")
    
    days_since = (datetime.utcnow() - original_email.sent_at).days
    
    follow_up_data = generate_follow_up_email(
        previous_email=original_email.body,
        lead_data={
            "name": lead.name,
            "contact_person": lead.contact_person
        },
        days_since_contact=days_since
    )
    
    email = Email(
        lead_id=lead.id,
        to_email=lead.email,
        from_email=email_service.from_email,
        subject=follow_up_data.get("subject", "Following up"),
        body=follow_up_data.get("body", ""),
        status=EmailStatus.DRAFT,
        email_type="follow_up",
        context_data=str(follow_up_data)
    )
    
    db.add(email)
    db.commit()
    db.refresh(email)
    
    return {
        "email": email,
        "generated_content": follow_up_data
    }

@router.get("/{email_id}")
def get_email(email_id: int, db: Session = Depends(get_db)):
    email = db.query(Email).filter(Email.id == email_id).first()
    if not email:
        raise HTTPException(status_code=404, detail="Email not found")
    return email

@router.get("/")
def get_emails(
    status: Optional[str] = None,
    lead_id: Optional[int] = None,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    query = db.query(Email)
    
    if status:
        query = query.filter(Email.status == status)
    if lead_id:
        query = query.filter(Email.lead_id == lead_id)
    
    emails = query.order_by(Email.created_at.desc()).limit(limit).all()
    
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

@router.delete("/{email_id}")
def delete_email(email_id: int, db: Session = Depends(get_db)):
    email = db.query(Email).filter(Email.id == email_id).first()
    if not email:
        raise HTTPException(status_code=404, detail="Email not found")
    
    db.delete(email)
    db.commit()
    return {"message": "Email deleted successfully"}

@router.get("/config/validate")
def validate_email_config():
    return email_service.validate_email_config()

@router.get("/stats/overview")
def get_email_stats(db: Session = Depends(get_db)):
    total = db.query(Email).count()
    sent = db.query(Email).filter(Email.status == EmailStatus.SENT).count()
    failed = db.query(Email).filter(Email.status == EmailStatus.FAILED).count()
    draft = db.query(Email).filter(Email.status == EmailStatus.DRAFT).count()
    opened = db.query(Email).filter(Email.status == EmailStatus.OPENED).count()
    replied = db.query(Email).filter(Email.status == EmailStatus.REPLIED).count()
    
    return {
        "total_emails": total,
        "status_breakdown": {
            "sent": sent,
            "failed": failed,
            "draft": draft,
            "opened": opened,
            "replied": replied
        },
        "success_rate": (sent / total * 100) if total > 0 else 0
    }