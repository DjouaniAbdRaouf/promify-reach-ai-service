import requests
import time

API_URL = "http://127.0.0.1:8000"

sample_companies = [
    {
        "name": "TechFlow Solutions",
        "website": "https://techflow.io",
        "email": "contact@techflow.io",
        "contact_person": "Sarah Johnson",
        "phone": "+1-555-0101",
        "industry": "Technology",
        "company_size": "51-200",
        "revenue_range": "$10M-$50M",
        "location": "San Francisco, CA",
        "country": "USA",
        "linkedin_url": "https://linkedin.com/company/techflow-solutions",
        "twitter_url": "https://twitter.com/techflowsolutions",
        "lead_source": "manual",
        "notes": "Promising SaaS company in the workflow automation space. Found through industry research."
    },
    {
        "name": "GreenLeaf Marketing",
        "website": "https://greenleafmarketing.com",
        "email": "info@greenleafmarketing.com",
        "contact_person": "Michael Chen",
        "phone": "+1-555-0102",
        "industry": "Marketing",
        "company_size": "11-50",
        "revenue_range": "$1M-$10M",
        "location": "Austin, TX",
        "country": "USA",
        "linkedin_url": "https://linkedin.com/company/greenleaf-marketing",
        "twitter_url": "https://twitter.com/greenleafmktg",
        "lead_source": "linkedin",
        "notes": "Growing digital marketing agency specializing in sustainable brands."
    },
    {
        "name": "DataForge Analytics",
        "website": "https://dataforgeanalytics.com",
        "email": "hello@dataforgeanalytics.com",
        "contact_person": "Emily Rodriguez",
        "phone": "+1-555-0103",
        "industry": "Data Analytics",
        "company_size": "201-500",
        "revenue_range": "$50M-$100M",
        "location": "New York, NY",
        "country": "USA",
        "linkedin_url": "https://linkedin.com/company/dataforge-analytics",
        "twitter_url": "https://twitter.com/dataforgeai",
        "lead_source": "referral",
        "notes": "Enterprise-level data analytics company with strong customer base in finance sector."
    }
]

def create_company(company_data):
    try:
        response = requests.post(f"{API_URL}/leads", json=company_data)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Created: {company_data['name']}")
            print(f"   ID: {result['lead']['id']}")
            print(f"   Status: {result['lead']['status']}")
            print(f"   Completeness: {result['completeness_analysis']['completeness_score']:.0f}%")
            return result['lead']['id']
        else:
            print(f"❌ Failed to create {company_data['name']}: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Error creating {company_data['name']}: {str(e)}")
        return None

def analyze_company(lead_id):
    try:
        print(f"🔍 Analyzing company ID: {lead_id}...")
        response = requests.post(f"{API_URL}/leads/{lead_id}/analyze")
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Analysis complete for company ID: {lead_id}")
            analysis = result.get('analysis', {})
            if analysis.get('key_opportunity'):
                print(f"   Key Opportunity: {analysis['key_opportunity'][:100]}...")
            return True
        else:
            print(f"❌ Analysis failed for company ID: {lead_id}")
            return False
    except Exception as e:
        print(f"❌ Error analyzing company ID {lead_id}: {str(e)}")
        return False

def generate_email_for_company(lead_id):
    try:
        print(f"📧 Generating email for company ID: {lead_id}...")
        response = requests.post(f"{API_URL}/leads/{lead_id}/generate-email")
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Email generated for company ID: {lead_id}")
            email_content = result.get('generated_content', {})
            print(f"   Subject: {email_content.get('subject', 'N/A')}")
            return True
        else:
            print(f"❌ Email generation failed for company ID: {lead_id}")
            return False
    except Exception as e:
        print(f"❌ Error generating email for company ID {lead_id}: {str(e)}")
        return False

def main():
    print("🚀 Starting database seeding with sample companies...")
    print("="*60)
    
    lead_ids = []
    
    for i, company in enumerate(sample_companies, 1):
        print(f"\n📝 Creating company {i}/{len(sample_companies)}: {company['name']}")
        print("-"*60)
        
        lead_id = create_company(company)
        if lead_id:
            lead_ids.append(lead_id)
            time.sleep(1)  # Small delay between creations
    
    print("\n" + "="*60)
    print("🔍 Starting AI analysis for all companies...")
    print("="*60)
    
    for lead_id in lead_ids:
        print()
        if analyze_company(lead_id):
            time.sleep(2)  # Delay between analyses
    
    print("\n" + "="*60)
    print("📧 Generating contextual emails for all companies...")
    print("="*60)
    
    for lead_id in lead_ids:
        print()
        if generate_email_for_company(lead_id):
            time.sleep(1)  # Delay between email generations
    
    print("\n" + "="*60)
    print("✅ Database seeding complete!")
    print(f"📊 Created {len(lead_ids)} companies")
    print(f"🔍 Analyzed {len(lead_ids)} companies")
    print(f"📧 Generated {len(lead_ids)} emails")
    print("="*60)
    print("\n🎉 You can now test the system with:")
    print("   - Dashboard overview with real data")
    print("   - Company list with AI insights")
    print("   - Email campaign functionality")
    print("   - Development mode email sending")

if __name__ == "__main__":
    main()