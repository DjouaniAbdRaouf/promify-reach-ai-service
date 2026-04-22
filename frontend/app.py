import streamlit as st
import requests
import pandas as pd
import plotly.express as px
from datetime import datetime
import time

API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Promify CRM", layout="wide")

@st.cache_data(ttl=5)
def get_leads_summary():
    try:
        res = requests.get(f"{API_URL}/leads/stats/overview", timeout=30)
        if res.status_code == 200:
            return res.json()
        return {}
    except:
        return {}

@st.cache_data(ttl=10)
def get_leads():
    try:
        res = requests.get(f"{API_URL}/leads", timeout=30)
        if res.status_code == 200:
            return res.json()
        return []
    except:
        return []

@st.cache_data(ttl=5)
def get_lead_emails(lead_id):
    try:
        res = requests.get(f"{API_URL}/leads/{lead_id}/emails", timeout=30)
        if res.status_code == 200:
            return res.json()
        return []
    except:
        return []

@st.cache_data(ttl=5)
def get_email_stats():
    try:
        res = requests.get(f"{API_URL}/emails/stats/overview", timeout=30)
        if res.status_code == 200:
            return res.json()
        return {}
    except:
        return {}

def analyze_lead(lead_id):
    try:
        res = requests.post(f"{API_URL}/leads/{lead_id}/analyze", timeout=60)
        if res.status_code == 200:
            st.cache_data.clear()
            return res.json()
        return None
    except:
        return None

def generate_email_for_lead(lead_id, email_type="cold_outreach"):
    try:
        res = requests.post(f"{API_URL}/leads/{lead_id}/generate-email", 
                          params={"email_type": email_type}, timeout=45)
        if res.status_code == 200:
            return res.json()
        return None
    except:
        return None

def send_email(email_id):
    try:
        res = requests.post(f"{API_URL}/emails/send/{email_id}", timeout=30)
        if res.status_code == 200:
            st.cache_data.clear()
            return res.json()
        return None
    except:
        return None

def send_contextual_email(lead_id, email_body, subject=None):
    try:
        email_request = {
            "body": email_body,
            "subject": subject
        }
        res = requests.post(f"{API_URL}/emails/send-contextual/{lead_id}", 
                          json=email_request, timeout=30)
        if res.status_code == 200:
            st.cache_data.clear()
            return res.json()
        return None
    except:
        return None

@st.cache_data(ttl=60)
def validate_email_config():
    try:
        res = requests.get(f"{API_URL}/emails/config/validate", timeout=30)
        if res.status_code == 200:
            return res.json()
        return {"valid": False}
    except:
        return {"valid": False}

col1, col2 = st.columns([1, 4])

with col1:
    st.title("Promify CRM")

    page = st.radio(
        "Navigation",
       ["Home", "Companies", "Add Company", "Email Campaign", "AI Analyzer"]
    )

with col2:

    if page == "Home":
        st.title("Dashboard Overview")

        with st.spinner("Loading dashboard..."):
            leads_stats = get_leads_summary()
            email_stats = get_email_stats()
            
            if leads_stats:
                total_leads = leads_stats.get("total_leads", 0)
                status_breakdown = leads_stats.get("status_breakdown", {})
                analyzed = status_breakdown.get("analyzed", 0)
                contacted = status_breakdown.get("contacted", 0)
                new = status_breakdown.get("new", 0)
            else:
                leads = get_leads()
                total_leads = len(leads)
                analyzed = len([l for l in leads if l.get("status") == "analyzed"])
                contacted = len([l for l in leads if l.get("status") == "contacted"])
                new = len([l for l in leads if l.get("status") == "new"])

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Total Leads", total_leads)
            c2.metric("Analyzed", analyzed)
            c3.metric("Contacted", contacted)
            c4.metric("New", new)

            if email_stats:
                st.subheader("Email Performance")
                c5, c6, c7 = st.columns(3)
                c5.metric("Emails Sent", email_stats.get("status_breakdown", {}).get("sent", 0))
                c6.metric("Success Rate", f"{email_stats.get('success_rate', 0):.1f}%")
                c7.metric("Pending", email_stats.get("status_breakdown", {}).get("draft", 0))

            if total_leads > 0:
                df = pd.DataFrame({
                    "Status": ["Analyzed", "Contacted", "New"],
                    "Count": [analyzed, contacted, new]
                })

                fig = px.pie(df, names="Status", values="Count", hole=0.6)
                st.plotly_chart(fig, use_container_width=True)

                st.subheader("Latest Leads")
                leads = get_leads()
                for l in leads[-5:]:
                    status_emoji = {
                        "new": "🆕",
                        "analyzed": "🔍", 
                        "contacted": "📧"
                    }.get(l.get("status"), "📌")
                    st.write(f"{status_emoji} {l['name']} ({l.get('status','new')})")

    elif page == "Companies":
        st.title("Companies Database")   

        with st.spinner("Loading companies..."):
            leads = get_leads()
        
        if not leads:
            st.info("No companies found yet.")
        else:
            col_view, col_filter = st.columns([3, 1])
            
            with col_filter:
                status_filter = st.selectbox("Filter by Status", ["All", "new", "analyzed", "contacted"])
                if status_filter != "All":
                    leads = [l for l in leads if l.get("status") == status_filter]

            with col_view:
                for i, lead in enumerate(leads):
                    with st.expander(f"{lead['name']} - {lead.get('status', 'new').upper()}", expanded=False):
                        col_info, col_actions = st.columns([2, 1])
                        
                        with col_info:
                            st.write(f"**Email:** {lead.get('email', 'N/A')}")
                            st.write(f"**Website:** {lead.get('website', 'N/A')}")
                            st.write(f"**Industry:** {lead.get('industry', 'N/A')}")
                            st.write(f"**Contact Person:** {lead.get('contact_person', 'N/A')}")
                            st.write(f"**Company Size:** {lead.get('company_size', 'N/A')}")
                            st.write(f"**Location:** {lead.get('location', 'N/A')}")
                            if lead.get('notes'):
                                st.write(f"**Notes:** {lead['notes']}")
                        
                        with col_actions:
                            st.subheader("Actions")
                            
                            if lead.get('status') == 'new':
                                if st.button(f"Analyze {lead['name']}", key=f"analyze_{lead['id']}"):
                                    with st.spinner("Analyzing..."):
                                        result = analyze_lead(lead['id'])
                                        if result:
                                            st.success("Analysis completed!")
                                            st.rerun()
                                        else:
                                            st.error("Analysis failed")
                            
                            if lead.get('status') in ['analyzed', 'contacted']:
                                if st.button(f"Generate Email", key=f"gen_email_{lead['id']}"):
                                    with st.spinner("Generating email..."):
                                        result = generate_email_for_lead(lead['id'])
                                        if result:
                                            st.success("Email generated!")
                                            st.json(result.get('generated_content', {}))
                                        else:
                                            st.error("Email generation failed")
                                
                                emails = get_lead_emails(lead['id'])
                                if emails:
                                    st.write(f"📧 {len(emails)} email(s)")
                                    for email in emails[-3:]:
                                        status_color = {
                                            "draft": "📝",
                                            "sent": "✅", 
                                            "failed": "❌"
                                        }.get(email.get('status'), "📌")
                                        st.write(f"{status_color} {email.get('subject', 'No subject')[:30]}...")
                                        if email.get('status') == 'draft':
                                            if st.button(f"Send", key=f"send_{email['id']}"):
                                                with st.spinner("Sending..."):
                                                    result = send_email(email['id'])
                                                    if result:
                                                        st.success("Email sent!")
                                                        st.rerun()
                                                    else:
                                                        st.error("Send failed")

    elif page == "Add Company":
        st.title("Create Company")

        col_basic, col_advanced = st.columns([1, 1])
        
        with col_basic:
            st.subheader("Basic Information")
            name = st.text_input("Company Name *")
            website = st.text_input("Website *")
            email = st.text_input("Email *")
            contact_person = st.text_input("Contact Person")
            phone = st.text_input("Phone")
        
        with col_advanced:
            st.subheader("Additional Details")
            industry = st.text_input("Industry")
            company_size = st.selectbox("Company Size", ["", "1-10", "11-50", "51-200", "201-500", "500+"])
            revenue_range = st.selectbox("Revenue Range", ["", "<$1M", "$1M-$10M", "$10M-$50M", "$50M-$100M", ">$100M"])
            location = st.text_input("Location")
            country = st.text_input("Country")
            linkedin_url = st.text_input("LinkedIn URL")
            twitter_url = st.text_input("Twitter URL")
        
        lead_source = st.selectbox("Lead Source", ["manual", "website", "referral", "linkedin", "cold_call"])
        notes = st.text_area("Notes")

        if st.button("Create Company", type="primary"):
            if not name or not email:
                st.error("Name and Email are required!")
            else:
                company_data = {
                    "name": name,
                    "website": website,
                    "email": email,
                    "contact_person": contact_person,
                    "phone": phone,
                    "industry": industry,
                    "company_size": company_size,
                    "revenue_range": revenue_range,
                    "location": location,
                    "country": country,
                    "linkedin_url": linkedin_url,
                    "twitter_url": twitter_url,
                    "lead_source": lead_source,
                    "notes": notes
                }
                
                res = requests.post(f"{API_URL}/leads", json=company_data)
                if res.status_code == 200:
                    result = res.json()
                    st.success("Company created successfully!")
                    if 'completeness_analysis' in result:
                        completeness = result['completeness_analysis']
                        st.info(f"Profile completeness: {completeness.get('completeness_score', 0):.0f}%")
                        if completeness.get('suggestions'):
                            st.write("Suggestions:")
                            for suggestion in completeness['suggestions']:
                                st.write(f"  • {suggestion}")
                else:
                    st.error(f"Failed to create company: {res.text}")

    elif page == "Email Campaign":
        st.title("Email Campaign Manager")
        
        col_config, col_campaign = st.columns([1, 2])
        
        with col_config:
            st.subheader("Email Configuration")
            config_status = validate_email_config()
            
            if config_status.get('valid'):
                if config_status.get('development_mode'):
                    st.success("✅ Development Mode Active")
                    st.info(f"📧 Emails will be logged to console, not sent")
                    st.code(f"Mode: {config_status.get('email_mode', 'log')}")
                else:
                    st.success("✅ Email configuration is valid")
                    st.info(f"📧 Ready to send emails via SMTP")
            else:
                st.error("❌ Email configuration not set up")
                st.info("Configure SMTP settings in .env file or use development mode:")
                st.code("""
# Development Mode (emails logged to console)
ENVIRONMENT=development
EMAIL_MODE=log

# Or configure real SMTP:
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
FROM_EMAIL=your-email@gmail.com
""")
        
        with col_campaign:
            st.subheader("Create Campaign")
            
            leads = get_leads()
            analyzed_leads = [l for l in leads if l.get('status') in ['analyzed', 'contacted']]
            
            if not analyzed_leads:
                st.warning("No analyzed leads available. Analyze leads first.")
            else:
                selected_leads = st.multiselect(
                    "Select Companies to Email",
                    options=analyzed_leads,
                    format_func=lambda x: f"{x['name']} ({x.get('industry', 'N/A')})"
                )
                
                if selected_leads:
                    st.write(f"Selected {len(selected_leads)} companies")
                    
                    email_subject = st.text_input("Email Subject", value="Business Opportunity")
                    email_body = st.text_area(
                        "Email Body (use {company_name}, {contact_person}, etc. for personalization)",
                        value="""Dear {contact_person},

I noticed that {company_name} is doing great work in the {industry} space.

Based on my analysis, I see some exciting opportunities to help you {ai_insights}.

Would you be open to a brief call to discuss how we can work together?

Best regards""",
                        height=200
                    )
                    
                    col_preview, col_send = st.columns([1, 1])
                    
                    with col_preview:
                        if st.button("Preview Email"):
                            if selected_leads:
                                preview_lead = selected_leads[0]
                                st.subheader("Preview")
                                st.write(f"**To:** {preview_lead['email']}")
                                st.write(f"**Subject:** {email_subject}")
                                st.text(email_body)
                    
                    with col_send:
                        if 'show_send_confirmation' not in st.session_state:
                            st.session_state.show_send_confirmation = False
                        
                        if st.button("Send Campaign", type="primary"):
                            st.session_state.show_send_confirmation = True
                            st.rerun()
                        
                        if st.session_state.show_send_confirmation:
                            st.warning(f"⚠️ You are about to send emails to {len(selected_leads)} companies")
                            col_confirm, col_cancel = st.columns(2)
                            
                            with col_confirm:
                                if st.button("✅ Yes, Send Emails", type="primary"):
                                    results = []
                                    for lead in selected_leads:
                                        result = send_contextual_email(lead['id'], email_body, email_subject)
                                        results.append({
                                            'company': lead['name'],
                                            'email': lead['email'],
                                            'success': result is not None,
                                            'result': result
                                        })
                                    
                                    successful = sum(1 for r in results if r['success'])
                                    
                                    if config_status.get('development_mode'):
                                        st.success(f"📧 Campaign simulated in development mode! {successful}/{len(results)} emails logged to console")
                                        st.info("Check your backend terminal to see the email contents")
                                    else:
                                        st.success(f"Campaign sent! {successful}/{len(results)} emails sent successfully")
                                    
                                    if successful < len(results):
                                        st.error("Some emails failed to send:")
                                        for r in results:
                                            if not r['success']:
                                                st.write(f"  ❌ {r['company']} ({r['email']})")
                                    
                                    st.session_state.show_send_confirmation = False
                                    st.rerun()
                            
                            with col_cancel:
                                if st.button("❌ Cancel"):
                                    st.session_state.show_send_confirmation = False
                                    st.rerun()

    elif page == "AI Analyzer":
        st.title("AI Analyzer")

        col_manual, col_existing = st.columns([1, 1])
        
        with col_manual:
            st.subheader("Manual Analysis")
            name = st.text_input("Company Name")
            website = st.text_input("Website URL")
            
            if st.button("Run AI Analysis"):
                if name and website:
                    temp_data = {"name": name, "website": website}
                    res = requests.post(f"{API_URL}/leads", json=temp_data)
                    if res.status_code == 200:
                        lead_data = res.json().get('lead', {})
                        lead_id = lead_data.get('id')
                        
                        if lead_id:
                            analysis_result = analyze_lead(lead_id)
                            if analysis_result:
                                st.success("Analysis completed!")
                                analysis = analysis_result.get('analysis', {})
                                
                                st.subheader("Key Findings")
                                if analysis.get('key_opportunity'):
                                    st.info(f"🎯 **Key Opportunity:** {analysis['key_opportunity']}")
                                
                                col_issues, col_opps = st.columns(2)
                                with col_issues:
                                    if analysis.get('pain_points'):
                                        st.write("**Pain Points:**")
                                        for point in analysis['pain_points']:
                                            st.write(f"  • {point}")
                                
                                with col_opps:
                                    if analysis.get('business_opportunities'):
                                        st.write("**Opportunities:**")
                                        for opp in analysis['business_opportunities']:
                                            st.write(f"  • {opp}")
                                
                                if analysis.get('personalization_angles'):
                                    st.write("**Personalization Angles:**")
                                    for angle in analysis['personalization_angles']:
                                        st.write(f"  • {angle}")
                                
                                if st.button("Generate Email for this Company"):
                                    email_result = generate_email_for_lead(lead_id)
                                    if email_result:
                                        st.subheader("Generated Email")
                                        email_data = email_result.get('generated_content', {})
                                        st.write(f"**Subject:** {email_data.get('subject', '')}")
                                        st.text_area("Email Body", email_data.get('body', ''), height=200)
                                        
                                        if st.button("Send this Email", key=f"send_manual_{lead_id}"):
                                            send_result = send_contextual_email(lead_id, email_data.get('body', ''), email_data.get('subject', ''))
                                            if send_result:
                                                st.success("Email sent successfully!")
                                            else:
                                                st.error("Failed to send email")
                            else:
                                st.error("Analysis failed")
                    else:
                        st.error("Failed to create lead")
                else:
                    st.warning("Please enter both company name and website")
        
        with col_existing:
            st.subheader("Analyze Existing Leads")
            leads = get_leads()
            new_leads = [l for l in leads if l.get('status') == 'new']
            
            if not new_leads:
                st.info("No new leads to analyze")
            else:
                for lead in new_leads:
                    with st.expander(f"📊 {lead['name']}", expanded=False):
                        st.write(f"**Website:** {lead.get('website', 'N/A')}")
                        st.write(f"**Industry:** {lead.get('industry', 'N/A')}")
                        
                        if st.button(f"Analyze {lead['name']}", key=f"analyze_existing_{lead['id']}"):
                            with st.spinner("Analyzing..."):
                                result = analyze_lead(lead['id'])
                                if result:
                                    st.success("Analysis completed!")
                                    st.rerun()
                                else:
                                    st.error("Analysis failed")