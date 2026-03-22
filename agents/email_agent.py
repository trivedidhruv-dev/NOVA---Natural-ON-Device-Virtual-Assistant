import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from llm_service import LLMService
import config

class EmailAgent:
    def __init__(self, mode="groq"):
        self.llm = LLMService.get_llm(mode)

    def draft_email(self, to_email: str, subject: str, notes: str):
        """
        Uses the LLM to draft a professional email from rough notes.
        """
        prompt = f"""
        Draft a professional email to: {to_email}
        Subject: {subject}
        Rough Notes: {notes}

        Please write a clear, concise, and professional email body based on these notes.
        Structure the email with:
        1. Professional greeting
        2. Main content based on the notes
        3. Clear conclusion or call-to-action if appropriate
        4. Professional closing

        Return ONLY the email body text (without subject line).
        """
        try:
            # invoke returns a BaseMessage, we want the content
            response = self.llm.invoke(prompt)
            return response.content
        except Exception as e:
            return f"⚠️ Error drafting email: {str(e)}"

    def send_email(self, to_email: str, subject: str, body: str):
        """
        Sends an email using Gmail SMTP.
        """
        if not config.EMAIL_ADDRESS or not config.EMAIL_APP_PASSWORD:
            return "❌ Error: Email credentials not configured in .env file"

        msg = MIMEMultipart()
        msg['From'] = config.EMAIL_ADDRESS
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))

        try:
            with smtplib.SMTP('smtp.gmail.com', 587) as server:
                server.starttls()
                server.login(config.EMAIL_ADDRESS, config.EMAIL_APP_PASSWORD)
                server.send_message(msg)
            return f"✅ Email successfully sent to {to_email}"
        except smtplib.SMTPAuthenticationError:
            return "❌ Authentication failed. Please check your email credentials and app password."
        except smtplib.SMTPRecipientsRefused:
            return f"❌ Recipient {to_email} was refused. Please check the email address."
        except Exception as e:
            return f"❌ Failed to send email: {str(e)}"

from langchain_core.tools import tool

@tool
def send_email_tool(to_email: str, subject: str, body: str):
    """Sends an email using the configured SMTP server. Required when the user asks to email someone."""
    agent = EmailAgent(mode="groq")
    return agent.send_email(to_email, subject, body)
