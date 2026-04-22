from fastapi import APIRouter
from backend.services.ai_service import analyze_website, generate_contextual_email

router = APIRouter()

@router.post("/process-lead")
def process_lead(data: dict):
    try:
        name = data["name"]
        website = data["website"]

        lead_data = {
            "name": name,
            "website": website
        }

        analysis = analyze_website(website, lead_data)
        
        lead_data_full = {
            "name": name,
            "contact_person": name,
            "industry": "General",
            "company_size": "Unknown",
            "location": "Unknown"
        }
        
        email = generate_contextual_email(lead_data_full, analysis, "cold_outreach")

        return {
            "analysis": analysis,
            "email": email
        }

    except Exception as e:
        return {
            "error": str(e)
        }