"""
Test Database Connection with Correct Credentials
"""

import psycopg2
from psycopg2.extras import RealDictCursor
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_database_connection():
    """Test database connection with correct credentials"""
    
    try:
        logger.info("🔍 Testing database connection...")
        
        conn = psycopg2.connect(
            dbname='Hackathon',
            user='postgres',
            password='Pass1234',  # Correct case
            host='localhost',
            port='5432'
        )
        
        logger.info("✅ Database connection successful!")
        
        # Test query
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        # Check if garbage_reports table exists
        cursor.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name = 'garbage_reports'
            );
        """)
        
        table_exists = cursor.fetchone()[0]
        
        if table_exists:
            logger.info("✅ garbage_reports table exists!")
            
            # Get latest record
            cursor.execute("""
                SELECT * FROM garbage_reports 
                ORDER BY reply_date DESC 
                LIMIT 1
            """)
            
            result = cursor.fetchone()
            if result:
                logger.info(f"📊 Latest record: {result}")
            else:
                logger.info("📊 No records in table yet")
        else:
            logger.warning("⚠️ garbage_reports table does not exist")
        
        cursor.close()
        conn.close()
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Database connection failed: {e}")
        return False

if __name__ == "__main__":
    test_database_connection()
