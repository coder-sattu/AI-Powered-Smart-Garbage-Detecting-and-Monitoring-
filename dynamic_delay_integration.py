"""
Dynamic Delay Integration Module
Integration point for existing system to use dynamic delay from database
"""

import os
import re
import psycopg2
from psycopg2.extras import RealDictCursor
import logging
from db_agent import DatabaseAgent

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def get_dynamic_email_delay() -> int:
    """
    Get dynamic email delay from database
    
    This function replaces the hardcoded delay value in existing system.
    
    Usage:
    Replace: EMAIL_COOLDOWN = 120  # hardcoded
    
    With: EMAIL_COOLDOWN = get_dynamic_email_delay()
    
    Returns:
        int: Delay in minutes (default: 2 if database fails)
    """
    try:
        # Use direct database connection with actual credentials
        conn = psycopg2.connect(
            dbname='Hackathon',
            user='postgres',
            password='Pass1234',  # Correct case
            host='localhost',
            port='5432'
        )
        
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
            logger.info(f"📊 Using dynamic delay: {delay} minutes")
            return delay
        else:
            logger.info("📊 No confirmed delay found, using default: 2 minutes")
            return 2  # Default fallback
            
    except Exception as e:
        logger.error(f"❌ Error getting dynamic delay, using default: {e}")
        return 2  # Default fallback

def update_system_delay(existing_file_path: str) -> bool:
    """
    Update existing system files to use dynamic delay
    
    Args:
        existing_file_path: Path to the file containing EMAIL_COOLDOWN
        
    Returns:
        bool: True if update successful, False otherwise
    """
    try:
        import re
        
        # Read the existing file
        with open(existing_file_path, 'r') as f:
            content = f.read()
        
        # Replace hardcoded EMAIL_COOLDOWN with dynamic function call
        pattern = r'EMAIL_COOLDOWN\s*=\s*\d+'
        replacement = 'EMAIL_COOLDOWN = get_dynamic_email_delay()'
        
        new_content = re.sub(pattern, replacement, content)
        
        # Add import statement if not present
        if 'from dynamic_delay_integration import get_dynamic_email_delay' not in new_content:
            # Find the last import statement
            import_pattern = r'(from .* import .*\n)'
            match = re.search(import_pattern, new_content)
            
            if match:
                new_content = new_content.replace(
                    match.group(1),
                    match.group(1) + 'from dynamic_delay_integration import get_dynamic_email_delay\n'
                )
            else:
                # Add at the beginning
                lines = new_content.split('\n')
                lines.insert(0, 'from dynamic_delay_integration import get_dynamic_email_delay')
                new_content = '\n'.join(lines)
        
        # Write back to file
        with open(existing_file_path, 'w') as f:
            f.write(new_content)
        
        logger.info(f"✅ Successfully updated {existing_file_path} to use dynamic delay")
        return True
        
    except Exception as e:
        logger.error(f"❌ Failed to update {existing_file_path}: {e}")
        return False

# Integration instructions
INTEGRATION_INSTRUCTIONS = """
=== DYNAMIC DELAY INTEGRATION INSTRUCTIONS ===

STEP 1: Install Required Packages
pip install groq psycopg2-binary

STEP 2: Set Environment Variables
Copy .env.example to .env and fill in your credentials:
- EMAIL_ADDRESS: Your Gmail address
- EMAIL_PASSWORD: Your Gmail App Password
- GROQ_API_KEY: Your Groq API key
- DB_PASSWORD: Your PostgreSQL password

STEP 3: Create Database Table
Run the SQL query in create_garbage_reports_table.sql:
psql -U postgres -d Hackathon -f create_garbage_reports_table.sql

STEP 4: Update Existing System Files
Replace hardcoded EMAIL_COOLDOWN in these files:

File: django_backend/detection/views.py
Replace: EMAIL_COOLDOWN = 120
With: EMAIL_COOLDOWN = get_dynamic_email_delay()

File: app.py
Replace: EMAIL_COOLDOWN = 120
With: EMAIL_COOLDOWN = get_dynamic_email_delay()

Add import at the top:
from dynamic_delay_integration import get_dynamic_email_delay

STEP 5: Run AI Agent
Start the email monitoring agent:
python agent_controller.py

STEP 6: Test the System
1. Send a test garbage alert email
2. Reply with cleaning time: "Will clean in 5 minutes"
3. Check database for new record
4. Verify system delay updates to 5 minutes

=== FOLDER STRUCTURE ===
Project Root/
├── create_garbage_reports_table.sql
├── email_reader.py
├── groq_agent.py
├── db_agent.py
├── auto_reply.py
├── agent_controller.py
├── dynamic_delay_integration.py
├── .env.example
├── .env (your credentials)
├── django_backend/
│   └── detection/
│       └── views.py (updated)
└── app.py (updated)

=== WORKFLOW ===
1. Garbage detected → Email alert sent
2. User replies → AI agent reads reply
3. Groq extracts cleaning time → Database updated
4. System delay updated dynamically
5. Confirmation email sent
"""

if __name__ == "__main__":
    print("Testing dynamic delay integration...")
    delay = get_dynamic_email_delay()
    print(f"Current dynamic delay: {delay} minutes")
    
    print("\n" + INTEGRATION_INSTRUCTIONS)
