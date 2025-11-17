"""
SMTP Email Service
Email sending for invitations, OTPs, and follow-ups using SMTP
"""

import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, Any, Optional
import logging
from uuid import uuid4

from app.core.config import settings
from app.core.exceptions import VendorOnboardingException

logger = logging.getLogger(__name__)


class EmailService:
    """
    SMTP Email Service for sending emails via SMTP2GO
    """
    
    def __init__(self):
        self.smtp_server = settings.SMTP_SERVER
        self.smtp_port = settings.SMTP_PORT
        self.smtp_username = settings.SMTP_USERNAME
        self.smtp_password = settings.SMTP_PASSWORD
        self.sender_email = settings.SMTP_FROM_EMAIL
        self.use_tls = settings.SMTP_USE_TLS
    
    async def initialize(self):
        """Initialize SMTP connection (no persistent connection needed)"""
        logger.info("SMTP Email service initialized")
    
    async def close(self):
        """Close SMTP connection (no persistent connection)"""
        pass
    
    async def send_invitation_email(
        self,
        vendor_email: str,
        vendor_name: str,
        onboarding_link: str
    ) -> Dict[str, Any]:
        """
        Send vendor onboarding invitation email
        
        Args:
            vendor_email: Vendor's email address
            vendor_name: Vendor company name
            onboarding_link: Secure onboarding URL
        
        Returns:
            Email send result with message ID
        """
        subject = f"Vendor Onboarding Invitation - {vendor_name}"
        
        html_body = f"""
        <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                    <h2 style="color: #0066cc;">Vendor Onboarding Invitation</h2>
                    
                    <p>Dear <strong>{vendor_name}</strong>,</p>
                    
                    <p>You have been invited to complete the vendor onboarding process for our procurement system.</p>
                    
                    <p>Please click the button below to begin your onboarding:</p>
                    
                    <div style="text-align: center; margin: 30px 0;">
                        <a href="{onboarding_link}" 
                           style="background-color: #0066cc; color: white; padding: 12px 30px; 
                                  text-decoration: none; border-radius: 5px; display: inline-block;">
                            Start Onboarding
                        </a>
                    </div>
                    
                    <p><strong>Important:</strong></p>
                    <ul>
                        <li>This link is valid for 48 hours</li>
                        <li>You will need to verify your email with an OTP</li>
                        <li>Please have your business documents ready for upload</li>
                    </ul>
                    
                    <p>If you have any questions, please contact our procurement team.</p>
                    
                    <p style="margin-top: 30px; font-size: 12px; color: #666;">
                        This is an automated email. Please do not reply.
                    </p>
                </div>
            </body>
        </html>
        """
        
        return await self._send_email(vendor_email, subject, html_body)
    
    async def send_otp_email(
        self,
        email: str,
        otp: str
    ) -> Dict[str, Any]:
        """
        Send OTP verification email
        
        Args:
            email: Recipient email
            otp: 6-digit OTP code
        
        Returns:
            Email send result
        """
        subject = "Your Verification Code"
        
        html_body = f"""
        <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                    <h2 style="color: #0066cc;">Email Verification</h2>
                    
                    <p>Your one-time verification code is:</p>
                    
                    <div style="text-align: center; margin: 30px 0;">
                        <div style="background-color: #f5f5f5; padding: 20px; border-radius: 5px;
                                    font-size: 32px; font-weight: bold; letter-spacing: 8px; color: #0066cc;">
                            {otp}
                        </div>
                    </div>
                    
                    <p><strong>Important:</strong></p>
                    <ul>
                        <li>This code expires in 10 minutes</li>
                        <li>Do not share this code with anyone</li>
                        <li>If you didn't request this code, please ignore this email</li>
                    </ul>
                    
                    <p style="margin-top: 30px; font-size: 12px; color: #666;">
                        This is an automated email. Please do not reply.
                    </p>
                </div>
            </body>
        </html>
        """
        
        return await self._send_email(email, subject, html_body)
    
    async def send_vendor_thank_you_email(
        self,
        vendor_email: str,
        vendor_name: str,
        onboarding_link: str
    ) -> Dict[str, Any]:
        """
        Send thank you email to vendor after OTP verification with invitation link
        
        Args:
            vendor_email: Vendor's email address
            vendor_name: Vendor company name
            onboarding_link: Secure onboarding URL with token
            
        Returns:
            Email send result with message ID
        """
        subject = f"Thank You - Vendor Onboarding Invitation - {vendor_name}"
        
        html_body = f"""
        <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                    <h2 style="color: #28a745;">Thank You for Verifying Your Email!</h2>
                    
                    <p>Dear <strong>{vendor_name}</strong>,</p>
                    
                    <p>Thank you for verifying your email address. You can now proceed with the vendor onboarding process.</p>
                    
                    <p>Please click the button below to begin filling out your business details:</p>
                    
                    <div style="text-align: center; margin: 30px 0;">
                        <a href="{onboarding_link}" 
                           style="background-color: #28a745; color: white; padding: 12px 30px; 
                                  text-decoration: none; border-radius: 5px; display: inline-block;">
                            Start Onboarding
                        </a>
                    </div>
                    
                    <p><strong>Important:</strong></p>
                    <ul>
                        <li>This link is valid for 48 hours</li>
                        <li>Please have your business documents ready for upload</li>
                        <li>You will need to complete all required forms</li>
                    </ul>
                    
                    <p>If you have any questions, please contact our procurement team.</p>
                    
                    <p style="margin-top: 30px; font-size: 12px; color: #666;">
                        This is an automated email. Please do not reply.
                    </p>
                </div>
            </body>
        </html>
        """
        
        return await self._send_email(vendor_email, subject, html_body)
    
    async def send_followup_email(
        self,
        vendor_email: str,
        vendor_name: str,
        subject: str,
        body: str
    ) -> Dict[str, Any]:
        """
        Send follow-up email (can be LLM-generated)
        
        Args:
            vendor_email: Vendor's email
            vendor_name: Vendor company name
            subject: Email subject
            body: Email body (can be HTML or plain text)
        
        Returns:
            Email send result
        """
        # Wrap body in HTML template
        html_body = f"""
        <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                    <h2 style="color: #0066cc;">Vendor Onboarding Update</h2>
                    
                    <p>Dear <strong>{vendor_name}</strong>,</p>
                    
                    <div style="margin: 20px 0;">
                        {body}
                    </div>
                    
                    <p>Please log in to your onboarding portal to take action.</p>
                    
                    <p style="margin-top: 30px;">Best regards,<br/>Procurement Team</p>
                    
                    <p style="margin-top: 30px; font-size: 12px; color: #666;">
                        This is an automated email. Please do not reply.
                    </p>
                </div>
            </body>
        </html>
        """
        
        return await self._send_email(vendor_email, subject, html_body)
    
    async def send_verification_email(
        self,
        vendor_email: str,
        vendor_name: str,
        submission_data: Dict[str, Any],
        validation_results: Dict[str, Any],
        pdf_download_url: Optional[str] = None,
        json_download_url: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Send verification email with all form submissions
        
        Args:
            vendor_email: Vendor's email address
            vendor_name: Vendor company name
            submission_data: Complete submission data with all forms
            validation_results: Comprehensive validation results
            pdf_download_url: Optional URL to download PDF summary
            json_download_url: Optional URL to download JSON export
        
        Returns:
            Email send result
        """
        subject = f"Please Verify Your Vendor Onboarding Submission - {vendor_name}"
        
        # Format form sections for display
        def format_form_section(section_name: str, form_data: Optional[Dict]) -> str:
            """Format a form section as HTML"""
            if not form_data:
                return f"<p><em>{section_name.replace('_', ' ').title()} not completed</em></p>"
            
            html = f"<h3 style='color: #0066cc; margin-top: 20px;'>{section_name.replace('_', ' ').title()}</h3><ul style='list-style: none; padding: 0;'>"
            
            for field_name, field_value in form_data.items():
                # Skip metadata fields
                if field_name in ["document_url", "completed_at", "validation_results"]:
                    continue
                
                if field_value is not None:
                    field_display = field_name.replace('_', ' ').title()
                    html += f"<li style='margin: 8px 0;'><strong>{field_display}:</strong> {field_value}</li>"
            
            html += "</ul>"
            return html
        
        # Build validation summary
        validation_summary = ""
        if validation_results:
            passed = validation_results.get("validation_passed", False)
            confidence = validation_results.get("overall_confidence", 0.0)
            total_issues = validation_results.get("total_issues", 0)
            critical_issues = validation_results.get("critical_issues", 0)
            
            status_color = "#28a745" if passed else "#dc3545"
            status_text = "PASSED" if passed else "REQUIRES REVIEW"
            
            validation_summary = f"""
            <div style='background-color: #f8f9fa; border-left: 4px solid {status_color}; padding: 15px; margin: 20px 0;'>
                <h3 style='margin-top: 0; color: {status_color};'>Validation Summary</h3>
                <p><strong>Status:</strong> {status_text}</p>
                <p><strong>Confidence Score:</strong> {confidence:.1%}</p>
                <p><strong>Total Issues:</strong> {total_issues} ({critical_issues} critical)</p>
            </div>
            """
        
        # Build download links section
        download_section = ""
        if pdf_download_url or json_download_url:
            download_section = "<div style='margin: 20px 0;'><h3 style='color: #0066cc;'>Download Your Submission</h3><p>"
            if pdf_download_url:
                download_section += f"<a href='{pdf_download_url}' style='background-color: #0066cc; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; display: inline-block; margin-right: 10px;'>Download PDF Summary</a>"
            if json_download_url:
                download_section += f"<a href='{json_download_url}' style='background-color: #28a745; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; display: inline-block;'>Download JSON Data</a>"
            download_section += "</p></div>"
        
        html_body = f"""
        <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 700px; margin: 0 auto; padding: 20px;">
                    <h2 style="color: #0066cc;">Vendor Onboarding Submission Verification</h2>
                    
                    <p>Dear <strong>{vendor_name}</strong>,</p>
                    
                    <p>Thank you for completing your vendor onboarding submission! Please review the information below to ensure everything is correct.</p>
                    
                    {validation_summary}
                    
                    <h3 style="color: #0066cc; margin-top: 30px;">Your Submission Details</h3>
                    
                    {format_form_section("Business Details", submission_data.get("business_details"))}
                    {format_form_section("Contact Information", submission_data.get("contact_details"))}
                    {format_form_section("Banking & Payment", submission_data.get("banking_details"))}
                    {format_form_section("Compliance & Certifications", submission_data.get("compliance_details"))}
                    
                    {download_section}
                    
                    <div style="background-color: #fff3cd; border: 1px solid #ffc107; padding: 15px; margin: 20px 0; border-radius: 5px;">
                        <p style="margin: 0;"><strong>Action Required:</strong> Please review all information above. If everything looks correct, no action is needed. If you notice any errors, please contact our procurement team immediately.</p>
                    </div>
                    
                    <p style="margin-top: 30px;">Best regards,<br/>Procurement Team</p>
                    
                    <div style="border-top: 1px solid #ddd; margin-top: 30px; padding-top: 20px; font-size: 12px; color: #666;">
                        <p><strong>Questions or need assistance?</strong></p>
                        <p>Contact our procurement team at <a href="mailto:procurement@company.com">procurement@company.com</a></p>
                        <p style="margin-top: 10px;">This is an automated email. Please do not reply.</p>
                    </div>
                </div>
            </body>
        </html>
        """
        
        return await self._send_email(vendor_email, subject, html_body)
    
    async def _send_email(
        self,
        recipient_email: str,
        subject: str,
        html_body: str
    ) -> Dict[str, Any]:
        """
        Internal method to send email using SMTP
        
        Args:
            recipient_email: Recipient email address
            subject: Email subject
            html_body: HTML email body
        
        Returns:
            Dict with message_id and status
        """
        try:
            # Create message
            message = MIMEMultipart("alternative")
            message["From"] = self.sender_email
            message["To"] = recipient_email
            message["Subject"] = subject
            
            # Add HTML body
            html_part = MIMEText(html_body, "html")
            message.attach(html_part)
            
            # Send email via SMTP using aiosmtplib
            # For port 2525, use STARTTLS (TLS upgrade after connection)
            # For ports 465, 8465, 443 use direct TLS/SSL
            if self.smtp_port in [465, 8465, 443]:
                # SSL ports - use direct TLS/SSL
                async with aiosmtplib.SMTP(
                    hostname=self.smtp_server,
                    port=self.smtp_port,
                    use_tls=True,
                    start_tls=False,
                ) as smtp:
                    await smtp.login(self.smtp_username, self.smtp_password)
                    await smtp.send_message(message)
            else:
                # Ports 2525, 587, 8025, 80, 25 - use STARTTLS
                async with aiosmtplib.SMTP(
                    hostname=self.smtp_server,
                    port=self.smtp_port,
                    use_tls=False,
                    start_tls=True,  # Use STARTTLS for TLS upgrade
                ) as smtp:
                    await smtp.login(self.smtp_username, self.smtp_password)
                    await smtp.send_message(message)
            
            # Generate a message ID for tracking
            message_id = str(uuid4())
            
            logger.info(f"Email sent to {recipient_email}: {message_id}")
            
            return {
                "message_id": message_id,
                "status": "sent",
                "recipient": recipient_email
            }
            
        except Exception as e:
            logger.error(f"Failed to send email to {recipient_email}: {str(e)}")
            raise VendorOnboardingException(
                status_code=500,
                detail=f"Failed to send email: {str(e)}"
            )


# Singleton instance
_email_service: Optional[EmailService] = None


async def get_email_service() -> EmailService:
    """Dependency injection for Email service"""
    global _email_service
    if _email_service is None:
        _email_service = EmailService()
        await _email_service.initialize()
    return _email_service



