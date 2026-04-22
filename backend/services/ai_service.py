from openai import OpenAI
import os
import json
from datetime import datetime
from typing import Dict, Optional
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def analyze_website(content: str, lead_data: Optional[Dict] = None) -> Dict[str, any]:
    prompt = f"""
    Analyze this website and company as an expert B2B sales consultant:
    
    Company Information:
    - Name: {lead_data.get('name', 'Unknown') if lead_data else 'Unknown'}
    - Industry: {lead_data.get('industry', 'Unknown') if lead_data else 'Unknown'}
    - Company Size: {lead_data.get('company_size', 'Unknown') if lead_data else 'Unknown'}
    - Website: {content}
    
    Provide a detailed analysis including:
    1. UX issues and improvement opportunities
    2. Missing features that could drive revenue
    3. Business opportunities and growth potential
    4. Key pain points they might be facing
    5. Specific ROI improvements we could offer
    6. Personalization angles for outreach
    
    Return a JSON response with these exact keys:
    {{
        "ux_issues": ["issue1", "issue2"],
        "missing_features": ["feature1", "feature2"], 
        "business_opportunities": ["opportunity1", "opportunity2"],
        "pain_points": ["pain1", "pain2"],
        "roi_improvements": ["roi1", "roi2"],
        "personalization_angles": ["angle1", "angle2"],
        "key_opportunity": "main opportunity summary",
        "analysis_summary": "detailed analysis text"
    }}
    """

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )
        
        content = response.choices[0].message.content
        analysis_data = json.loads(content) if content else {}
        analysis_data["analysis_text"] = content
        analysis_data["analyzed_at"] = datetime.utcnow().isoformat()
        
        return analysis_data
        
    except Exception as e:
        return {
            "error": str(e),
            "analysis_summary": f"Analysis failed: {str(e)}",
            "analyzed_at": datetime.utcnow().isoformat()
        }

def generate_contextual_email(lead_data: Dict, ai_insights: Dict, email_type: str = "cold_outreach") -> Dict[str, any]:
    contact_person = lead_data.get("contact_person") or lead_data.get("name")
    company_name = lead_data.get("name")
    industry = lead_data.get("industry", "")
    
    key_opportunity = ai_insights.get("key_opportunity", "")
    personalization_angles = ai_insights.get("personalization_angles", [])
    pain_points = ai_insights.get("pain_points", [])
    
    prompt = f"""
    Write a {email_type} email to {contact_person} at {company_name} in the {industry} industry.
    
    Context:
    - Key Opportunity: {key_opportunity}
    - Pain Points: {', '.join(pain_points[:3])}
    - Personalization Angles: {', '.join(personalization_angles[:2])}
    - Additional Details: {json.dumps(ai_insights, indent=2)}
    
    Write a compelling, personalized email that:
    1. References their specific situation (personalization angles)
    2. Addresses their pain points
    3. Presents a clear value proposition
    4. Includes a specific call-to-action
    5. Sounds human and conversational
    6. Is concise (under 200 words)
    7. Avoids generic sales language
    
    Return a JSON response with:
    {{
        "subject": "compelling subject line",
        "body": "email body text",
        "preview": "brief preview snippet",
        "personalization_score": 1-10 rating
    }}
    """

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )
        
        content = response.choices[0].message.content
        email_data = json.loads(content) if content else {}
        email_data["generated_at"] = datetime.utcnow().isoformat()
        email_data["email_type"] = email_type
        
        return email_data
        
    except Exception as e:
        return {
            "error": str(e),
            "subject": f"Business Opportunity for {company_name}",
            "body": f"Dear {contact_person}, I'd like to discuss business opportunities with {company_name}. Let me know if you're interested.",
            "generated_at": datetime.utcnow().isoformat(),
            "email_type": email_type
        }

def generate_follow_up_email(previous_email: str, lead_data: Dict, days_since_contact: int = 3) -> Dict[str, any]:
    contact_person = lead_data.get("contact_person") or lead_data.get("name")
    company_name = lead_data.get("name")
    
    prompt = f"""
    Write a follow-up email to {contact_person} at {company_name}.
    
    Previous email sent {days_since_contact} days ago:
    {previous_email}
    
    Write a follow-up that:
    1. References the previous message
    2. Adds new value or insight
    3. Is polite but persistent
    4. Includes a clear next step
    5. Is concise and conversational
    
    Return a JSON response with:
    {{
        "subject": "follow-up subject line",
        "body": "follow-up email body text",
        "preview": "brief preview snippet"
    }}
    """

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )
        
        content = response.choices[0].message.content
        follow_up_data = json.loads(content) if content else {}
        follow_up_data["generated_at"] = datetime.utcnow().isoformat()
        follow_up_data["email_type"] = "follow_up"
        follow_up_data["days_since_contact"] = days_since_contact
        
        return follow_up_data
        
    except Exception as e:
        return {
            "error": str(e),
            "subject": f"Following up - {company_name}",
            "body": f"Hi {contact_person}, I wanted to follow up on my previous email about business opportunities for {company_name}. Would you be available for a quick call?",
            "generated_at": datetime.utcnow().isoformat(),
            "email_type": "follow_up"
        }

def analyze_lead_completeness(lead_data: Dict) -> Dict[str, any]:
    required_fields = ["name", "email", "website"]
    optional_fields = ["contact_person", "phone", "industry", "company_size", "location", "linkedin_url"]
    
    missing_required = [field for field in required_fields if not lead_data.get(field)]
    missing_optional = [field for field in optional_fields if not lead_data.get(field)]
    
    completeness_score = (len(required_fields) - len(missing_required)) / len(required_fields) * 100
    
    return {
        "completeness_score": completeness_score,
        "missing_required": missing_required,
        "missing_optional": missing_optional,
        "is_ready_for_outreach": len(missing_required) == 0 and completeness_score >= 50,
        "suggestions": [
            f"Add {field} for better targeting" for field in missing_optional[:3]
        ]
    }