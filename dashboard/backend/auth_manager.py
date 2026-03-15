"""
Authentication Manager for Q-IDS
Handles OTP-based authentication flow
"""

import secrets
import hashlib
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
import logging
import jwt
from pathlib import Path

from user_database import user_db
from email_service import email_service

logger = logging.getLogger(__name__)

# JWT Configuration
JWT_SECRET = secrets.token_hex(32)  # Generate on startup, or load from env
JWT_ALGORITHM = "HS256"
JWT_EXPIRY_HOURS = 24


class AuthManager:
    """
    Handles authentication flow with OTP verification
    
    Flow:
    1. User enters email -> request_otp()
    2. OTP sent to email
    3. User enters OTP -> verify_otp_and_login()
    4. JWT token returned for authenticated sessions
    """
    
    def __init__(self):
        self.jwt_secret = JWT_SECRET
        self.jwt_algorithm = JWT_ALGORITHM
        self.jwt_expiry_hours = JWT_EXPIRY_HOURS
    
    def request_otp(self, email: str) -> Dict[str, Any]:
        """
        Request OTP for login
        
        Args:
            email: User's registered email
            
        Returns:
            Dict with success status and message
        """
        # Check if user exists
        user = user_db.get_user_by_email(email)
        
        if not user:
            # For security, don't reveal if email exists or not
            # But in this case, we need the user to register first
            return {
                "success": False,
                "error": "No account found with this email. Please register first.",
                "needs_registration": True
            }
        
        if not user.get("is_active", True):
            return {
                "success": False,
                "error": "This account has been deactivated. Please contact support."
            }
        
        # Generate OTP
        otp_code = user_db.generate_otp(email)
        
        # Send OTP email
        email_result = email_service.send_otp_email(
            to_email=email,
            otp_code=otp_code,
            user_name=user.get("name", "User")
        )
        
        if email_result.get("success"):
            logger.info(f"OTP sent to: {email}")
            return {
                "success": True,
                "message": "Verification code sent to your email",
                "email_masked": self._mask_email(email),
                "test_mode": email_result.get("test_mode", False),
                # Include OTP in response ONLY in test mode for development
                "otp_code": otp_code if email_result.get("test_mode") else None
            }
        else:
            logger.error(f"All email delivery methods failed for {email}: {email_result.get('error')}")
            return {
                "success": False,
                "error": "Failed to send verification email. Please check email configuration or try again later."
            }
    
    def verify_otp_and_login(
        self,
        email: str,
        otp_code: str,
        ip_address: str = None,
        user_agent: str = None
    ) -> Dict[str, Any]:
        """
        Verify OTP and complete login
        
        Args:
            email: User's email
            otp_code: OTP code entered by user
            ip_address: Client IP for logging
            user_agent: Client user agent for logging
            
        Returns:
            Dict with success status, token, and user info
        """
        # Verify OTP
        otp_result = user_db.verify_otp(email, otp_code)
        
        if not otp_result.get("success"):
            return {
                "success": False,
                "error": otp_result.get("error", "Invalid verification code")
            }
        
        # Get user details
        user = user_db.get_user_by_email(email)
        
        if not user:
            return {
                "success": False,
                "error": "User not found"
            }
        
        # Update last login
        user_db.update_last_login(
            user_id=user["id"],
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        # Generate JWT token
        token = self._generate_token(user)
        
        logger.info(f"User logged in: {email}")
        
        return {
            "success": True,
            "message": "Login successful",
            "token": token,
            "user": {
                "id": user["id"],
                "email": user["email"],
                "name": user["name"],
                "role": user["role"],
                "organization": user.get("organization"),
                "alert_notifications": bool(user.get("alert_notifications", True))
            }
        }
    
    def register_user(
        self,
        email: str,
        name: str,
        role: str = "analyst",
        organization: str = None
    ) -> Dict[str, Any]:
        """
        Register a new user
        
        Args:
            email: User's email
            name: User's full name
            role: User role (admin/analyst)
            organization: Organization name
            
        Returns:
            Dict with success status
        """
        # Validate email format
        if not self._is_valid_email(email):
            return {
                "success": False,
                "error": "Invalid email format"
            }
        
        # Register user
        result = user_db.register_user(
            email=email,
            name=name,
            role=role,
            organization=organization
        )
        
        if result.get("success"):
            # Send welcome email
            email_service.send_welcome_email(email, name)
            
            logger.info(f"New user registered: {email}")
            return {
                "success": True,
                "message": "Registration successful. You can now log in.",
                "user": result.get("user")
            }
        
        return result
    
    def validate_token(self, token: str) -> Dict[str, Any]:
        """
        Validate JWT token
        
        Args:
            token: JWT token string
            
        Returns:
            Dict with success status and user info if valid
        """
        try:
            # PyJWT automatically validates exp claim when it's an integer timestamp
            payload = jwt.decode(
                token,
                self.jwt_secret,
                algorithms=[self.jwt_algorithm]
            )
            
            # Get fresh user data
            user = user_db.get_user_by_id(payload.get("user_id"))
            
            if not user or not user.get("is_active", True):
                return {"success": False, "error": "User not found or inactive"}
            
            return {
                "success": True,
                "user": {
                    "id": user["id"],
                    "email": user["email"],
                    "name": user["name"],
                    "role": user["role"],
                    "organization": user.get("organization"),
                    "alert_notifications": bool(user.get("alert_notifications", True))
                }
            }
            
        except jwt.ExpiredSignatureError:
            logger.warning("Token expired")
            return {"success": False, "error": "Token expired"}
        except jwt.InvalidTokenError as e:
            logger.warning(f"Invalid token: {e}")
            return {"success": False, "error": "Invalid token"}
        except Exception as e:
            logger.error(f"Token validation error: {e}")
            return {"success": False, "error": "Token validation failed"}
    
    def _generate_token(self, user: Dict[str, Any]) -> str:
        """Generate JWT token for authenticated user"""
        expiry = datetime.utcnow() + timedelta(hours=self.jwt_expiry_hours)
        
        payload = {
            "user_id": user["id"],
            "email": user["email"],
            "role": user["role"],
            "exp": int(expiry.timestamp())  # Unix timestamp as integer
        }
        
        return jwt.encode(payload, self.jwt_secret, algorithm=self.jwt_algorithm)
    
    def _mask_email(self, email: str) -> str:
        """Mask email for display (e.g., j***@gmail.com)"""
        if "@" not in email:
            return email
        
        local, domain = email.split("@", 1)
        if len(local) <= 2:
            masked_local = local[0] + "***"
        else:
            masked_local = local[0] + "***" + local[-1]
        
        return f"{masked_local}@{domain}"
    
    def _is_valid_email(self, email: str) -> bool:
        """Basic email validation"""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    def get_all_users(self) -> list:
        """Get all registered users (admin function)"""
        return user_db.get_all_users()
    
    def update_user_notifications(self, user_id: int, enabled: bool) -> Dict[str, Any]:
        """Update user's alert notification preference"""
        return user_db.update_user(user_id, alert_notifications=enabled)


# Global auth manager instance
auth_manager = AuthManager()
