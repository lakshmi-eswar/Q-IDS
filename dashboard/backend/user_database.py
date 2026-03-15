"""
User Database Module for Q-IDS
Handles user registration and storage using SQLite
"""

import sqlite3
import hashlib
import secrets
from datetime import datetime
from typing import Optional, Dict, List, Any
from pathlib import Path
import json
import logging

logger = logging.getLogger(__name__)

# Database file path
DB_PATH = Path(__file__).parent / "data" / "users.db"


class UserDatabase:
    """SQLite-based user database for Q-IDS authentication"""
    
    def __init__(self, db_path: str = None):
        self.db_path = db_path or str(DB_PATH)
        self._ensure_db_directory()
        self._init_database()
    
    def _ensure_db_directory(self):
        """Ensure the data directory exists"""
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
    
    def _get_connection(self) -> sqlite3.Connection:
        """Get database connection with row factory"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def _init_database(self):
        """Initialize database tables"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'analyst',
                organization TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP,
                is_active BOOLEAN DEFAULT 1,
                alert_notifications BOOLEAN DEFAULT 1
            )
        ''')
        
        # OTP table for temporary codes
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS otp_codes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL,
                code TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                expires_at TIMESTAMP NOT NULL,
                is_used BOOLEAN DEFAULT 0
            )
        ''')
        
        # Login history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS login_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                login_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                ip_address TEXT,
                user_agent TEXT,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        
        # Alert notifications table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS alert_notifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                alert_id TEXT NOT NULL,
                alert_type TEXT NOT NULL,
                severity TEXT NOT NULL,
                sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                email_status TEXT DEFAULT 'pending',
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        
        conn.commit()
        conn.close()
        logger.info("User database initialized successfully")
    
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
            email: User's email address
            name: User's full name
            role: User role (admin/analyst)
            organization: Organization name
            
        Returns:
            Dict with success status and user info or error
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            # Check if user already exists
            cursor.execute("SELECT id FROM users WHERE email = ?", (email.lower(),))
            if cursor.fetchone():
                return {"success": False, "error": "Email already registered"}
            
            # Insert new user
            cursor.execute('''
                INSERT INTO users (email, name, role, organization)
                VALUES (?, ?, ?, ?)
            ''', (email.lower(), name, role, organization))
            
            user_id = cursor.lastrowid
            conn.commit()
            
            logger.info(f"New user registered: {email}")
            return {
                "success": True,
                "user": {
                    "id": user_id,
                    "email": email.lower(),
                    "name": name,
                    "role": role,
                    "organization": organization
                }
            }
        except Exception as e:
            logger.error(f"Error registering user: {e}")
            return {"success": False, "error": str(e)}
        finally:
            conn.close()
    
    def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Get user by email address"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM users WHERE email = ?", (email.lower(),))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return dict(row)
        return None
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Get user by ID"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return dict(row)
        return None
    
    def get_all_users(self, active_only: bool = True) -> List[Dict[str, Any]]:
        """Get all users"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        if active_only:
            cursor.execute("SELECT * FROM users WHERE is_active = 1 ORDER BY created_at DESC")
        else:
            cursor.execute("SELECT * FROM users ORDER BY created_at DESC")
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_users_for_alerts(self) -> List[Dict[str, Any]]:
        """Get all users who have alert notifications enabled"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM users 
            WHERE is_active = 1 AND alert_notifications = 1
        ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def update_last_login(self, user_id: int, ip_address: str = None, user_agent: str = None):
        """Update user's last login timestamp and log login history"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Update last login
        cursor.execute('''
            UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?
        ''', (user_id,))
        
        # Log login history
        cursor.execute('''
            INSERT INTO login_history (user_id, ip_address, user_agent)
            VALUES (?, ?, ?)
        ''', (user_id, ip_address, user_agent))
        
        conn.commit()
        conn.close()
    
    def update_user(self, user_id: int, **kwargs) -> Dict[str, Any]:
        """Update user details"""
        allowed_fields = ['name', 'role', 'organization', 'is_active', 'alert_notifications']
        updates = {k: v for k, v in kwargs.items() if k in allowed_fields}
        
        if not updates:
            return {"success": False, "error": "No valid fields to update"}
        
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            set_clause = ", ".join([f"{k} = ?" for k in updates.keys()])
            values = list(updates.values()) + [user_id]
            
            cursor.execute(f'''
                UPDATE users SET {set_clause} WHERE id = ?
            ''', values)
            
            conn.commit()
            return {"success": True, "message": "User updated successfully"}
        except Exception as e:
            logger.error(f"Error updating user: {e}")
            return {"success": False, "error": str(e)}
        finally:
            conn.close()
    
    def delete_user(self, user_id: int) -> Dict[str, Any]:
        """Soft delete a user by setting is_active to False"""
        return self.update_user(user_id, is_active=False)
    
    # OTP Management
    def generate_otp(self, email: str, expires_minutes: int = 10) -> str:
        """
        Generate and store OTP for email verification
        
        Args:
            email: User's email
            expires_minutes: OTP validity in minutes
            
        Returns:
            Generated OTP code
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Generate 6-digit OTP
        otp_code = ''.join([str(secrets.randbelow(10)) for _ in range(6)])
        
        # Invalidate any existing OTPs for this email
        cursor.execute('''
            UPDATE otp_codes SET is_used = 1 
            WHERE email = ? AND is_used = 0
        ''', (email.lower(),))
        
        # Store new OTP
        cursor.execute('''
            INSERT INTO otp_codes (email, code, expires_at)
            VALUES (?, ?, datetime('now', '+' || ? || ' minutes'))
        ''', (email.lower(), otp_code, expires_minutes))
        
        conn.commit()
        conn.close()
        
        logger.info(f"OTP generated for: {email}")
        return otp_code
    
    def verify_otp(self, email: str, otp_code: str) -> Dict[str, Any]:
        """
        Verify OTP code
        
        Args:
            email: User's email
            otp_code: OTP code to verify
            
        Returns:
            Dict with success status
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Check for valid OTP
        cursor.execute('''
            SELECT id FROM otp_codes 
            WHERE email = ? 
            AND code = ? 
            AND is_used = 0 
            AND expires_at > datetime('now')
            ORDER BY created_at DESC
            LIMIT 1
        ''', (email.lower(), otp_code))
        
        row = cursor.fetchone()
        
        if row:
            # Mark OTP as used
            cursor.execute('''
                UPDATE otp_codes SET is_used = 1 WHERE id = ?
            ''', (row['id'],))
            conn.commit()
            conn.close()
            
            logger.info(f"OTP verified successfully for: {email}")
            return {"success": True}
        
        conn.close()
        logger.warning(f"Invalid or expired OTP for: {email}")
        return {"success": False, "error": "Invalid or expired OTP"}
    
    def cleanup_expired_otps(self):
        """Clean up expired OTP codes"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            DELETE FROM otp_codes 
            WHERE expires_at < datetime('now') OR is_used = 1
        ''')
        
        deleted = cursor.rowcount
        conn.commit()
        conn.close()
        
        if deleted > 0:
            logger.info(f"Cleaned up {deleted} expired OTP codes")
    
    # Alert notification logging
    def log_alert_notification(
        self,
        user_id: int,
        alert_id: str,
        alert_type: str,
        severity: str,
        email_status: str = "sent"
    ):
        """Log an alert notification sent to a user"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO alert_notifications (user_id, alert_id, alert_type, severity, email_status)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, alert_id, alert_type, severity, email_status))
        
        conn.commit()
        conn.close()


# Global database instance
user_db = UserDatabase()
