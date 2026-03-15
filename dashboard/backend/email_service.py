"""
Email Service Module for Q-IDS
Handles OTP emails and security alert notifications
"""

import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging
import os
import json
from pathlib import Path

try:
    import requests as http_requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False

logger = logging.getLogger(__name__)

# Email configuration file path
CONFIG_PATH = Path(__file__).parent / "data" / "email_config.json"


class EmailService:
    """
    Email service for sending OTP verification and security alerts.
    
    Configure SMTP settings via:
    1. Environment variables (SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD)
    2. Configuration file (data/email_config.json)
    """
    
    def __init__(self):
        self.config = self._load_config()
        self._test_mode = self.config.get("test_mode", True)
        
    def _load_config(self) -> Dict[str, Any]:
        """Load email configuration from environment or file"""
        config = {
            "smtp_host": os.getenv("SMTP_HOST", "smtp.gmail.com"),
            "smtp_port": int(os.getenv("SMTP_PORT", "587")),
            "smtp_user": os.getenv("SMTP_USER", ""),
            "smtp_password": os.getenv("SMTP_PASSWORD", ""),
            "sender_name": os.getenv("SMTP_SENDER_NAME", "Q-IDS Security System"),
            "sender_email": os.getenv("SMTP_SENDER_EMAIL", ""),
            "test_mode": os.getenv("EMAIL_TEST_MODE", "true").lower() == "true"
        }
        
        # Try to load from config file
        if CONFIG_PATH.exists():
            try:
                with open(CONFIG_PATH, 'r') as f:
                    file_config = json.load(f)
                    config.update(file_config)
            except Exception as e:
                logger.warning(f"Could not load email config file: {e}")
        
        return config
    
    def save_config(self, new_config: Dict[str, Any]) -> bool:
        """Save email configuration to file"""
        try:
            CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
            with open(CONFIG_PATH, 'w') as f:
                json.dump(new_config, f, indent=2)
            self.config.update(new_config)
            # Update test_mode flag
            self._test_mode = new_config.get("test_mode", True)
            logger.info(f"Email config saved. Test mode: {self._test_mode}")
            return True
        except Exception as e:
            logger.error(f"Failed to save email config: {e}")
            return False
    
    def is_configured(self) -> bool:
        """Check if email service is properly configured"""
        required = ["smtp_user", "smtp_password", "sender_email"]
        return all(self.config.get(k) for k in required)
    
    def _send_email(
        self,
        to_email: str,
        subject: str,
        html_content: str,
        text_content: str = None
    ) -> Dict[str, Any]:
        """
        Send an email using SMTP, falling back to Resend HTTP API if SMTP fails.
        """
        # Test mode - just log the email
        if self._test_mode or not self.is_configured():
            logger.info(f"[TEST MODE] Email to: {to_email}")
            logger.info(f"[TEST MODE] Subject: {subject}")
            logger.info(f"[TEST MODE] Content preview: {text_content[:100] if text_content else html_content[:100]}...")
            return {
                "success": True,
                "message": "Email logged (test mode)",
                "test_mode": True
            }
        
        # Determine provider preference
        provider = self.config.get("email_provider", "auto")
        
        if provider == "resend":
            # Use Resend only
            return self._send_email_resend(to_email, subject, html_content, text_content)
        elif provider == "smtp":
            # Use SMTP only
            return self._send_email_smtp(to_email, subject, html_content, text_content)
        else:
            # Auto mode: try SMTP first, fall back to Resend
            smtp_result = self._send_email_smtp(to_email, subject, html_content, text_content)
            if smtp_result.get("success"):
                return smtp_result
            
            logger.warning(f"SMTP failed, trying Resend HTTP API...")
            resend_result = self._send_email_resend(to_email, subject, html_content, text_content)
            if resend_result.get("success"):
                return resend_result
            
            # Both failed, return the SMTP error (more informative)
            return smtp_result
    
    def _send_email_smtp(
        self,
        to_email: str,
        subject: str,
        html_content: str,
        text_content: str = None
    ) -> Dict[str, Any]:
        """Send email via SMTP"""
        try:
            # Create message
            message = MIMEMultipart("alternative")
            message["Subject"] = subject
            message["From"] = f"{self.config['sender_name']} <{self.config['sender_email']}>"
            message["To"] = to_email
            
            # Add text and HTML parts
            if text_content:
                message.attach(MIMEText(text_content, "plain"))
            message.attach(MIMEText(html_content, "html"))
            
            # Connect and send (with timeout to avoid hanging on blocked ports)
            context = ssl.create_default_context()
            smtp_timeout = self.config.get("smtp_timeout", 10)
            
            with smtplib.SMTP(self.config["smtp_host"], self.config["smtp_port"], timeout=smtp_timeout) as server:
                server.starttls(context=context)
                server.login(self.config["smtp_user"], self.config["smtp_password"])
                server.sendmail(
                    self.config["sender_email"],
                    to_email,
                    message.as_string()
                )
            
            logger.info(f"Email sent via SMTP to: {to_email}")
            return {"success": True, "message": "Email sent successfully"}
            
        except smtplib.SMTPAuthenticationError:
            logger.error("SMTP authentication failed")
            return {"success": False, "error": "Email authentication failed"}
        except smtplib.SMTPException as e:
            logger.error(f"SMTP error: {e}")
            return {"success": False, "error": f"SMTP failed: {str(e)}"}
        except Exception as e:
            logger.error(f"SMTP error: {e}")
            return {"success": False, "error": f"SMTP failed: {str(e)}"}
    
    def _send_email_resend(
        self,
        to_email: str,
        subject: str,
        html_content: str,
        text_content: str = None
    ) -> Dict[str, Any]:
        """Send email via Resend HTTP API (works when SMTP ports are blocked)"""
        if not HAS_REQUESTS:
            return {"success": False, "error": "requests library not installed (pip install requests)"}
        
        api_key = self.config.get("resend_api_key", "")
        if not api_key:
            return {"success": False, "error": "Resend API key not configured in email_config.json"}
        
        from_addr = self.config.get("resend_from", "onboarding@resend.dev")
        sender_name = self.config.get("sender_name", "Q-IDS Security System")
        
        try:
            payload = {
                "from": f"{sender_name} <{from_addr}>",
                "to": [to_email],
                "subject": subject,
                "html": html_content,
            }
            if text_content:
                payload["text"] = text_content
            
            response = http_requests.post(
                "https://api.resend.com/emails",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                },
                json=payload,
                timeout=15
            )
            
            if response.status_code in (200, 201):
                logger.info(f"Email sent via Resend to: {to_email}")
                return {"success": True, "message": "Email sent via Resend"}
            else:
                try:
                    error_msg = response.json().get("message", response.text)
                except Exception:
                    error_msg = response.text
                logger.error(f"Resend API error ({response.status_code}): {error_msg}")
                return {"success": False, "error": f"Resend API error: {error_msg}"}
                
        except Exception as e:
            logger.error(f"Resend HTTP request failed: {e}")
            return {"success": False, "error": f"Resend failed: {str(e)}"}
    
    def send_otp_email(self, to_email: str, otp_code: str, user_name: str = "User") -> Dict[str, Any]:
        """
        Send OTP verification email
        
        Args:
            to_email: Recipient email
            otp_code: 6-digit OTP code
            user_name: User's name for personalization
            
        Returns:
            Dict with success status
        """
        subject = f"🔐 Q-IDS Login Verification Code: {otp_code}"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: 'Segoe UI', Arial, sans-serif; background-color: #0f172a; color: #e2e8f0; margin: 0; padding: 20px; }}
                .container {{ max-width: 600px; margin: 0 auto; background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%); border-radius: 16px; padding: 40px; border: 1px solid #334155; }}
                .header {{ text-align: center; margin-bottom: 30px; }}
                .logo {{ font-size: 32px; font-weight: bold; background: linear-gradient(135deg, #06b6d4, #8b5cf6); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }}
                .subtitle {{ color: #94a3b8; font-size: 14px; margin-top: 8px; }}
                .otp-box {{ background: linear-gradient(135deg, #06b6d4 0%, #8b5cf6 100%); border-radius: 12px; padding: 30px; text-align: center; margin: 30px 0; }}
                .otp-code {{ font-size: 42px; font-weight: bold; color: white; letter-spacing: 12px; font-family: 'Courier New', monospace; }}
                .message {{ color: #cbd5e1; line-height: 1.6; }}
                .warning {{ background: #fef3c7; color: #92400e; padding: 16px; border-radius: 8px; margin-top: 20px; font-size: 13px; }}
                .footer {{ text-align: center; margin-top: 30px; color: #64748b; font-size: 12px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <div class="logo">⚡ Q-IDS</div>
                    <div class="subtitle">Quantum-Enhanced Intrusion Detection System</div>
                </div>
                
                <p class="message">Hello <strong>{user_name}</strong>,</p>
                <p class="message">Your one-time verification code for Q-IDS login is:</p>
                
                <div class="otp-box">
                    <div class="otp-code">{otp_code}</div>
                </div>
                
                <p class="message">This code will expire in <strong>10 minutes</strong>.</p>
                
                <div class="warning">
                    ⚠️ <strong>Security Notice:</strong> Never share this code with anyone. Q-IDS staff will never ask for your verification code.
                </div>
                
                <div class="footer">
                    <p>This is an automated message from Q-IDS Security System.</p>
                    <p>If you didn't request this code, please ignore this email.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        text_content = f"""
        Q-IDS Login Verification
        
        Hello {user_name},
        
        Your one-time verification code is: {otp_code}
        
        This code will expire in 10 minutes.
        
        Security Notice: Never share this code with anyone. Q-IDS staff will never ask for your verification code.
        
        If you didn't request this code, please ignore this email.
        
        - Q-IDS Security System
        """
        
        return self._send_email(to_email, subject, html_content, text_content)
    
    def send_security_alert(
        self,
        to_email: str,
        user_name: str,
        alert_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Send security alert notification email
        
        Args:
            to_email: Recipient email
            user_name: User's name
            alert_data: Alert information dict
            
        Returns:
            Dict with success status
        """
        severity = alert_data.get("severity", "UNKNOWN")
        attack_type = alert_data.get("attack_type", "Unknown Attack")
        source_ip = alert_data.get("source_ip", "N/A")
        dest_ip = alert_data.get("dest_ip", "N/A")
        timestamp = alert_data.get("timestamp", datetime.now().isoformat())
        confidence = alert_data.get("confidence", 0) * 100
        description = alert_data.get("threat_description", "No additional details available.")
        
        severity_colors = {
            "CRITICAL": "#ef4444",
            "HIGH": "#f97316",
            "MEDIUM": "#eab308",
            "LOW": "#22c55e"
        }
        severity_color = severity_colors.get(severity, "#64748b")
        
        subject = f"🚨 [{severity}] Security Alert: {attack_type} Detected - Q-IDS"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: 'Segoe UI', Arial, sans-serif; background-color: #0f172a; color: #e2e8f0; margin: 0; padding: 20px; }}
                .container {{ max-width: 600px; margin: 0 auto; background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%); border-radius: 16px; padding: 40px; border: 1px solid #334155; }}
                .header {{ text-align: center; margin-bottom: 20px; }}
                .logo {{ font-size: 28px; font-weight: bold; background: linear-gradient(135deg, #06b6d4, #8b5cf6); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }}
                .alert-badge {{ display: inline-block; background: {severity_color}; color: white; padding: 8px 20px; border-radius: 20px; font-weight: bold; font-size: 14px; margin: 20px 0; }}
                .alert-title {{ font-size: 24px; font-weight: bold; color: white; margin: 20px 0 10px; }}
                .details-box {{ background: #1e293b; border-radius: 12px; padding: 24px; margin: 20px 0; border-left: 4px solid {severity_color}; }}
                .detail-row {{ display: flex; justify-content: space-between; padding: 10px 0; border-bottom: 1px solid #334155; }}
                .detail-row:last-child {{ border-bottom: none; }}
                .detail-label {{ color: #94a3b8; }}
                .detail-value {{ color: #f1f5f9; font-family: 'Courier New', monospace; }}
                .description {{ background: #0f172a; padding: 16px; border-radius: 8px; margin-top: 20px; color: #cbd5e1; line-height: 1.6; }}
                .cta-button {{ display: inline-block; background: linear-gradient(135deg, #06b6d4, #8b5cf6); color: white; padding: 14px 28px; border-radius: 8px; text-decoration: none; font-weight: bold; margin-top: 20px; }}
                .footer {{ text-align: center; margin-top: 30px; color: #64748b; font-size: 12px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <div class="logo">⚡ Q-IDS Security Alert</div>
                </div>
                
                <div style="text-align: center;">
                    <span class="alert-badge">🚨 {severity} SEVERITY</span>
                </div>
                
                <h1 class="alert-title">{attack_type} Detected</h1>
                
                <p style="color: #94a3b8;">Hello {user_name}, a security threat has been detected on your monitored network:</p>
                
                <div class="details-box">
                    <div class="detail-row">
                        <span class="detail-label">Timestamp</span>
                        <span class="detail-value">{timestamp}</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Attack Type</span>
                        <span class="detail-value">{attack_type}</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Source IP</span>
                        <span class="detail-value">{source_ip}</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Destination IP</span>
                        <span class="detail-value">{dest_ip}</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Confidence</span>
                        <span class="detail-value">{confidence:.1f}%</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Severity</span>
                        <span class="detail-value" style="color: {severity_color};">{severity}</span>
                    </div>
                </div>
                
                <div class="description">
                    <strong>Details:</strong><br>
                    {description}
                </div>
                
                <div style="text-align: center;">
                    <a href="#" class="cta-button">View in Dashboard</a>
                </div>
                
                <div class="footer">
                    <p>This alert was generated by Q-IDS Quantum-Enhanced Intrusion Detection System.</p>
                    <p>To manage your notification preferences, visit your dashboard settings.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        text_content = f"""
        Q-IDS SECURITY ALERT - {severity}
        
        Attack Detected: {attack_type}
        
        Hello {user_name},
        
        A security threat has been detected on your monitored network.
        
        Details:
        - Timestamp: {timestamp}
        - Attack Type: {attack_type}
        - Source IP: {source_ip}
        - Destination IP: {dest_ip}
        - Confidence: {confidence:.1f}%
        - Severity: {severity}
        
        Description: {description}
        
        Please review this alert in your Q-IDS dashboard.
        
        - Q-IDS Security System
        """
        
        return self._send_email(to_email, subject, html_content, text_content)
    
    def send_welcome_email(self, to_email: str, user_name: str) -> Dict[str, Any]:
        """
        Send welcome email after registration
        
        Args:
            to_email: Recipient email
            user_name: User's name
            
        Returns:
            Dict with success status
        """
        subject = "🎉 Welcome to Q-IDS - Quantum-Enhanced Security"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: 'Segoe UI', Arial, sans-serif; background-color: #0f172a; color: #e2e8f0; margin: 0; padding: 20px; }}
                .container {{ max-width: 600px; margin: 0 auto; background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%); border-radius: 16px; padding: 40px; border: 1px solid #334155; }}
                .header {{ text-align: center; margin-bottom: 30px; }}
                .logo {{ font-size: 36px; font-weight: bold; background: linear-gradient(135deg, #06b6d4, #8b5cf6); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }}
                .welcome-text {{ font-size: 24px; color: white; margin: 20px 0; }}
                .feature-box {{ background: #1e293b; border-radius: 12px; padding: 20px; margin: 15px 0; display: flex; align-items: center; gap: 15px; }}
                .feature-icon {{ font-size: 24px; }}
                .feature-text {{ color: #cbd5e1; }}
                .feature-title {{ color: white; font-weight: bold; margin-bottom: 4px; }}
                .cta-button {{ display: inline-block; background: linear-gradient(135deg, #06b6d4, #8b5cf6); color: white; padding: 14px 28px; border-radius: 8px; text-decoration: none; font-weight: bold; margin-top: 20px; }}
                .footer {{ text-align: center; margin-top: 30px; color: #64748b; font-size: 12px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <div class="logo">⚡ Q-IDS</div>
                    <p class="welcome-text">Welcome, {user_name}! 🎉</p>
                </div>
                
                <p style="color: #cbd5e1; line-height: 1.6;">
                    Your account has been successfully created. You now have access to our quantum-enhanced intrusion detection system.
                </p>
                
                <div class="feature-box">
                    <span class="feature-icon">🔬</span>
                    <div class="feature-text">
                        <div class="feature-title">Quantum-Enhanced Detection</div>
                        <div>Advanced threat detection using quantum computing algorithms</div>
                    </div>
                </div>
                
                <div class="feature-box">
                    <span class="feature-icon">📊</span>
                    <div class="feature-text">
                        <div class="feature-title">Real-Time Monitoring</div>
                        <div>Live network traffic analysis and threat visualization</div>
                    </div>
                </div>
                
                <div class="feature-box">
                    <span class="feature-icon">🔔</span>
                    <div class="feature-text">
                        <div class="feature-title">Instant Alerts</div>
                        <div>Email notifications for critical security events</div>
                    </div>
                </div>
                
                <div style="text-align: center;">
                    <a href="#" class="cta-button">Access Dashboard</a>
                </div>
                
                <div class="footer">
                    <p>Thank you for choosing Q-IDS for your network security needs.</p>
                    <p>© 2026 Q-IDS - Quantum-Enhanced Intrusion Detection System</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        text_content = f"""
        Welcome to Q-IDS, {user_name}!
        
        Your account has been successfully created. You now have access to our quantum-enhanced intrusion detection system.
        
        Features available to you:
        - Quantum-Enhanced Detection: Advanced threat detection using quantum computing
        - Real-Time Monitoring: Live network traffic analysis
        - Instant Alerts: Email notifications for critical security events
        
        Log in to your dashboard to get started.
        
        Thank you for choosing Q-IDS!
        
        - Q-IDS Security Team
        """
        
        return self._send_email(to_email, subject, html_content, text_content)


# Global email service instance
email_service = EmailService()
