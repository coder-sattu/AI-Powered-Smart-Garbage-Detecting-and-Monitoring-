"""
Database Agent Module
Handles PostgreSQL operations for garbage_reports table
"""

import os
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime
from typing import Dict, Any, Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseAgent:
    """Database operations for garbage reports"""
    
    def __init__(self):
        """Initialize database connection with actual credentials"""
        self.db_name = 'Hackathon'
        self.db_user = 'postgres'
        self.db_password = 'Pass1234'  # Your actual PostgreSQL password (correct case)
        self.db_host = 'localhost'
        self.db_port = '5432'
        
    def get_connection(self):
        """Create database connection"""
        try:
            conn = psycopg2.connect(
                dbname=self.db_name,
                user=self.db_user,
                password=self.db_password,
                host=self.db_host,
                port=self.db_port
            )
            logger.info("✅ Successfully connected to PostgreSQL database")
            return conn
        except Exception as e:
            logger.error(f"❌ Failed to connect to database: {e}")
            return None
    
    def save_email_data(self, email_data: Dict[str, Any]) -> bool:
        """
        Save email data to garbage_reports table
        
        Args:
            email_data: Dictionary containing email information
                       Keys: location, subject, body, cleaning_days, status
            
        Returns:
            True if successful, False otherwise
        """
        try:
            conn = self.get_connection()
            if not conn:
                return False
            
            cursor = conn.cursor()
            
            # Insert query
            insert_query = """
            INSERT INTO garbage_reports 
            (location, email_subject, email_body, cleaning_days, status, reply_date)
            VALUES (%s, %s, %s, %s, %s, %s)
            """
            
            values = (
                email_data.get('location', 'Rajaramnagar, Ishwarpur'),
                email_data.get('subject', ''),
                email_data.get('body', ''),
                email_data.get('cleaning_days', 0),
                email_data.get('status', 'pending'),
                datetime.now()
            )
            
            cursor.execute(insert_query, values)
            conn.commit()
            
            cursor.close()
            conn.close()
            
            logger.info(f"✅ Successfully saved email data: {email_data.get('cleaning_days')} minutes")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to save email data: {e}")
            return False
    
    def get_latest_cleaning_delay(self) -> int:
        """
        Get the latest confirmed cleaning delay from database
        
        Returns:
            Cleaning delay in minutes (default: 2)
        """
        try:
            conn = self.get_connection()
            if not conn:
                return 2  # Default fallback
            
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            # Query to get latest confirmed cleaning delay
            query = """
            SELECT cleaning_days 
            FROM garbage_reports 
            WHERE status = 'confirmed' 
            ORDER BY reply_date DESC 
            LIMIT 1
            """
            
            cursor.execute(query)
            result = cursor.fetchone()
            
            cursor.close()
            conn.close()
            
            if result and result['cleaning_days']:
                delay = int(result['cleaning_days'])
                logger.info(f"📊 Retrieved latest cleaning delay: {delay} minutes")
                return delay
            else:
                logger.info("📊 No confirmed delay found, using default: 2 minutes")
                return 2  # Default fallback
                
        except Exception as e:
            logger.error(f"❌ Failed to get latest cleaning delay: {e}")
            return 2  # Default fallback
    
    def get_all_reports(self, limit: int = 10) -> list:
        """
        Get all garbage reports with optional limit
        
        Args:
            limit: Maximum number of records to return
            
        Returns:
            List of garbage report records
        """
        try:
            conn = self.get_connection()
            if not conn:
                return []
            
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            query = """
            SELECT id, location, email_subject, cleaning_days, status, reply_date
            FROM garbage_reports 
            ORDER BY reply_date DESC 
            LIMIT %s
            """
            
            cursor.execute(query, (limit,))
            results = cursor.fetchall()
            
            cursor.close()
            conn.close()
            
            logger.info(f"📊 Retrieved {len(results)} garbage reports")
            return results
            
        except Exception as e:
            logger.error(f"❌ Failed to get garbage reports: {e}")
            return []

# Test function
def test_database_agent():
    """Test the database agent functionality"""
    agent = DatabaseAgent()
    
    # Test saving data
    test_data = {
        'location': 'Rajaramnagar, Ishwarpur',
        'subject': 'Test Email',
        'body': 'We will clean within 5 minutes',
        'cleaning_days': 5,
        'status': 'confirmed'
    }
    
    print("Testing save_email_data...")
    success = agent.save_email_data(test_data)
    print(f"Save result: {success}")
    
    # Test getting latest delay
    print("\nTesting get_latest_cleaning_delay...")
    delay = agent.get_latest_cleaning_delay()
    print(f"Latest delay: {delay} minutes")
    
    # Test getting all reports
    print("\nTesting get_all_reports...")
    reports = agent.get_all_reports(5)
    print(f"Reports: {reports}")

if __name__ == "__main__":
    test_database_agent()
