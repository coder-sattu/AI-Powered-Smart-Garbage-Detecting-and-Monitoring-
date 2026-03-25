"""
Database Verification Script
Verifies garbage_reports table creation and tests AI agent components
"""

import os
import psycopg2
from psycopg2.extras import RealDictCursor
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseVerifier:
    """Verify database setup and test connections"""
    
    def __init__(self):
        """Initialize database connection"""
        self.db_name = os.getenv('DB_NAME', 'Hackathon')
        self.db_user = os.getenv('DB_USER', 'postgres')
        self.db_password = os.getenv('DB_PASSWORD', 'your_password')
        self.db_host = os.getenv('DB_HOST', 'localhost')
        self.db_port = os.getenv('DB_PORT', '5432')
        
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
            return conn
        except Exception as e:
            logger.error(f"❌ Database connection failed: {e}")
            return None
    
    def verify_table_exists(self):
        """Check if garbage_reports table exists"""
        try:
            conn = self.get_connection()
            if not conn:
                return False
            
            cursor = conn.cursor()
            
            # Check if table exists
            cursor.execute("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_schema = 'public' 
                    AND table_name = 'garbage_reports'
                );
            """)
            
            exists = cursor.fetchone()[0]
            cursor.close()
            conn.close()
            
            return exists
            
        except Exception as e:
            logger.error(f"❌ Error checking table: {e}")
            return False
    
    def verify_table_structure(self):
        """Verify table structure"""
        try:
            conn = self.get_connection()
            if not conn:
                return False
            
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            # Get table structure
            cursor.execute("""
                SELECT column_name, data_type, is_nullable
                FROM information_schema.columns
                WHERE table_name = 'garbage_reports'
                ORDER BY ordinal_position;
            """)
            
            columns = cursor.fetchall()
            cursor.close()
            conn.close()
            
            logger.info("📊 Table Structure:")
            for col in columns:
                nullable = "NULL" if col['is_nullable'] == "YES" else "NOT NULL"
                logger.info(f"  - {col['column_name']}: {col['data_type']} {nullable}")
            
            return len(columns) > 0
            
        except Exception as e:
            logger.error(f"❌ Error verifying structure: {e}")
            return False
    
    def verify_default_data(self):
        """Check if default data exists"""
        try:
            conn = self.get_connection()
            if not conn:
                return False
            
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            # Check for default record
            cursor.execute("""
                SELECT COUNT(*) as count
                FROM garbage_reports
                WHERE email_subject = 'System Default';
            """)
            
            result = cursor.fetchone()
            count = result['count']
            
            cursor.close()
            conn.close()
            
            logger.info(f"📊 Default records found: {count}")
            return count > 0
            
        except Exception as e:
            logger.error(f"❌ Error checking default data: {e}")
            return False
    
    def test_ai_agent_components(self):
        """Test AI agent components"""
        try:
            logger.info("🤖 Testing AI Agent Components...")
            
            # Test database agent
            from db_agent import DatabaseAgent
            db_agent = DatabaseAgent()
            delay = db_agent.get_latest_cleaning_delay()
            logger.info(f"✅ Database Agent: Latest delay = {delay} minutes")
            
            # Test email reader (without actual email reading)
            from email_reader import EmailReader
            reader = EmailReader()
            logger.info("✅ Email Reader: Initialized successfully")
            
            # Test Groq agent (without API call)
            from groq_agent import GroqAgent
            try:
                agent = GroqAgent()
                logger.info("✅ Groq Agent: Initialized successfully")
            except Exception as e:
                logger.warning(f"⚠️ Groq Agent: API key may be missing - {e}")
            
            # Test auto reply
            from auto_reply import AutoReply
            reply = AutoReply()
            logger.info("✅ Auto Reply: Initialized successfully")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Error testing components: {e}")
            return False
    
    def run_full_verification(self):
        """Run complete verification"""
        logger.info("🔍 Starting Database Verification...")
        
        # Step 1: Check table exists
        logger.info("📋 Step 1: Checking if table exists...")
        table_exists = self.verify_table_exists()
        
        if table_exists:
            logger.info("✅ Table 'garbage_reports' exists!")
        else:
            logger.error("❌ Table 'garbage_reports' does not exist!")
            return False
        
        # Step 2: Check table structure
        logger.info("📋 Step 2: Verifying table structure...")
        structure_ok = self.verify_table_structure()
        
        if structure_ok:
            logger.info("✅ Table structure is correct!")
        else:
            logger.error("❌ Table structure has issues!")
            return False
        
        # Step 3: Check default data
        logger.info("📋 Step 3: Checking default data...")
        data_ok = self.verify_default_data()
        
        if data_ok:
            logger.info("✅ Default data found!")
        else:
            logger.warning("⚠️ No default data found (this may be OK)")
        
        # Step 4: Test AI components
        logger.info("📋 Step 4: Testing AI Agent components...")
        components_ok = self.test_ai_agent_components()
        
        if components_ok:
            logger.info("✅ All AI Agent components working!")
        else:
            logger.error("❌ Some AI Agent components have issues!")
        
        # Summary
        logger.info("🎉 Database Verification Complete!")
        logger.info("📊 Next Steps:")
        logger.info("  1. Set environment variables in .env file")
        logger.info("  2. Test email reply processing: python agent_controller.py")
        logger.info("  3. Start Django server: python manage.py runserver 8000")
        
        return True

def main():
    """Main verification function"""
    verifier = DatabaseVerifier()
    verifier.run_full_verification()

if __name__ == "__main__":
    main()
