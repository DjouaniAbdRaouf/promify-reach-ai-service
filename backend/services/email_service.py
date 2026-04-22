import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, Optional, List
from datetime import datetime
import os
from dotenv import load_dotenv
import json
import logging

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EmailService:
    def __init__(self):
        self.environment = os.getenv("ENVIRONMENT", "development")
        self.email_mode = os.getenv("EMAIL_MODE", "log")
        self.smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.smtp_username = os.getenv("SMTP_USERNAME", "")
        self.smtp_password = os.getenv("SMTP_PASSWORD", "")
        self.from_email = os.getenv("FROM_EMAIL", "noreply@promify.com")
        self.is_development = self.environment == "development" or self.email_mode == "log"

    def send_email(
        self,
        to_email: str,
        subject: str,
        body: str,
        context_data: Optional[Dict] = None,
        html_body: Optional[str] = None
    ) -> Dict[str, any]:
        try:
            msg = MIMEMultipart("alternative")
            msg["From"] = self.from_email
            msg["To"] = to_email
            msg["Subject"] = subject

            if context_data:
                body = self._personalize_email(body, context_data)

            text_part = MIMEText(body, "plain")
            msg.attach(text_part)

            if html_body:
                html_part = MIMEText(html_body, "html")
                msg.attach(html_part)

            if self.is_development:
                logger.info("="*50)
                logger.info("📧 DEVELOPMENT MODE - EMAIL LOGGED (NOT SENT)")
                logger.info("="*50)
                logger.info(f"To: {to_email}")
                logger.info(f"From: {self.from_email}")
                logger.info(f"Subject: {subject}")
                logger.info("-"*50)
                logger.info("Body:")
                logger.info(body)
                logger.info("="*50)
                
                return {
                    "success": True,
                    "message": "Email logged in development mode (not sent)",
                    "to_email": to_email,
                    "subject": subject,
                    "sent_at": datetime.utcnow().isoformat(),
                    "development_mode": True
                }

            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_username, self.smtp_password)
                server.send_message(msg)

            logger.info(f"Email sent successfully to {to_email}")
            return {
                "success": True,
                "message": "Email sent successfully",
                "to_email": to_email,
                "subject": subject,
                "sent_at": datetime.utcnow().isoformat()
            }

        except Exception as e:
            logger.error(f"Failed to send email: {str(e)}")
            return {
                "success": False,
                "message": f"Failed to send email: {str(e)}",
                "error": str(e)
            }

    def send_contextual_email(
        self,
        lead_data: Dict[str, any],
        email_template: str,
        ai_insights: Optional[Dict] = None,
        custom_context: Optional[Dict] = None
    ) -> Dict[str, any]:
        context = {
            "company_name": lead_data.get("name", ""),
            "contact_person": lead_data.get("contact_person", ""),
            "website": lead_data.get("website", ""),
            "industry": lead_data.get("industry", ""),
            "company_size": lead_data.get("company_size", ""),
            "location": lead_data.get("location", ""),
            "ai_insights": ai_insights or {}
        }

        if custom_context:
            context.update(custom_context)

        subject = f"Business Opportunity for {context['company_name']}"

        if ai_insights and "key_opportunity" in ai_insights:
            subject = f"{ai_insights['key_opportunity'][:50]}..."

        return self.send_email(
            to_email=lead_data.get("email"),
            subject=subject,
            body=email_template,
            context_data=context
        )

    def _personalize_email(self, template: str, context: Dict[str, any]) -> str:
        personalized = template
        for key, value in context.items():
            placeholder = f"{{{key}}}"
            if isinstance(value, dict):
                value = json.dumps(value, indent=2)
            personalized = personalized.replace(placeholder, str(value))
        return personalized

    def validate_email_config(self) -> Dict[str, any]:
        if self.is_development:
            return {
                "valid": True,
                "message": "Development mode - emails will be logged, not sent",
                "development_mode": True,
                "email_mode": self.email_mode
            }

        if not self.smtp_username or not self.smtp_password:
            return {
                "valid": False,
                "message": "SMTP credentials not configured"
            }

        try:
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_username, self.smtp_password)
            return {
                "valid": True,
                "message": "SMTP configuration is valid"
            }
        except Exception as e:
            return {
                "valid": False,
                "message": f"SMTP configuration failed: {str(e)}"
            }

    def send_bulk_emails(
        self,
        recipients: List[Dict[str, any]],
        email_template: str,
        delay_between_emails: float = 1.0
    ) -> List[Dict[str, any]]:
        results = []
        for i, recipient in enumerate(recipients):
            if i > 0:
                import time
                time.sleep(delay_between_emails)

            result = self.send_contextual_email(
                lead_data=recipient,
                email_template=email_template,
                ai_insights=recipient.get("ai_insights")
            )
            results.append({
                "recipient": recipient.get("email"),
                "result": result
            })

        return results

email_service = EmailService()