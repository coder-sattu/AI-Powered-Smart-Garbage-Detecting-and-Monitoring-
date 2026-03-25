"""
Agent Controller Module
Main orchestration logic for AI email processing system
"""

import os
import time
from typing import Optional, Dict, Any
import logging

# Import custom modules
from email_reader import EmailReader
from groq_agent import GroqAgent
from db_agent import DatabaseAgent
from auto_reply import AutoReply

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AgentController:
    """Main controller for AI email processing system"""
    
    def __init__(self):
        """Initialize all agent components"""
        self.email_reader = EmailReader()
        self.groq_agent = GroqAgent()
        self.db_agent = DatabaseAgent()
        self.auto_reply = AutoReply()
        
        logger.info("🤖 AI Agent Controller initialized successfully")
    
    def process_email_reply(self) -> bool:
        """
        Main orchestration function to process email reply
        
        Returns:
            True if processing successful, False otherwise
        """
        try:
            logger.info("🚀 Starting email reply processing...")
            
            # Step 1: Read latest email reply
            logger.info("📧 Step 1: Reading latest email reply...")
            email_data = self.email_reader.read_latest_reply()
            
            if not email_data:
                logger.info("📭 No new email reply found")
                return False
            
            logger.info(f"📧 Email received: {email_data['subject'][:50]}...")
            
            # Step 2: Extract cleaning time using Groq AI
            logger.info("🤖 Step 2: Extracting cleaning time with Groq AI...")
            extracted_data = self.groq_agent.extract_cleaning_time(email_data['body'])
            
            if not extracted_data:
                logger.error("❌ Failed to extract cleaning time from email")
                self._send_error_notification(email_data.get('from', ''), 
                                         "Could not extract cleaning time from your reply")
                return False
            
            logger.info(f"⏰ Extracted data: {extracted_data}")
            
            # Step 3: Save to database
            logger.info("💾 Step 3: Saving extracted data to database...")
            
            # Prepare data for database
            db_data = {
                'location': 'Rajaramnagar, Ishwarpur',
                'subject': email_data.get('subject', ''),
                'body': email_data.get('body', ''),
                'cleaning_days': extracted_data.get('cleaning_days', 0),
                'status': extracted_data.get('status', 'pending')
            }
            
            save_success = self.db_agent.save_email_data(db_data)
            
            if not save_success:
                logger.error("❌ Failed to save data to database")
                self._send_error_notification(email_data.get('from', ''), 
                                         "Failed to save your cleaning schedule")
                return False
            
            logger.info("✅ Data saved to database successfully")
            
            # Step 4: Update system delay dynamically
            logger.info("🔄 Step 4: Updating system delay...")
            new_delay = self.db_agent.get_latest_cleaning_delay()
            logger.info(f"⏱️ New system delay: {new_delay} minutes")
            
            # Step 5: Send confirmation email
            logger.info("📧 Step 5: Sending confirmation email...")
            
            if extracted_data.get('status') == 'confirmed' and extracted_data.get('cleaning_days', 0) > 0:
                reply_success = self.auto_reply.send_confirmation_email(
                    email_data.get('from', ''), 
                    extracted_data.get('cleaning_days', 0)
                )
                
                if reply_success:
                    logger.info("✅ Confirmation email sent successfully")
                else:
                    logger.error("❌ Failed to send confirmation email")
            
            logger.info("🎉 Email reply processing completed successfully!")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error in email processing: {e}")
            return False
    
    def _send_error_notification(self, recipient_email: str, error_message: str):
        """Send error notification (private method)"""
        try:
            self.auto_reply.send_error_notification(recipient_email, error_message)
        except Exception as e:
            logger.error(f"❌ Failed to send error notification: {e}")
    
    def get_current_system_delay(self) -> int:
        """
        Get current system delay from database
        
        Returns:
            Current delay in minutes
        """
        try:
            return self.db_agent.get_latest_cleaning_delay()
        except Exception as e:
            logger.error(f"❌ Error getting current delay: {e}")
            return 2  # Default fallback
    
    def run_continuous_monitoring(self, check_interval: int = 60):
        """
        Run continuous email monitoring
        
        Args:
            check_interval: Time in seconds between checks
        """
        logger.info(f"🔄 Starting continuous email monitoring (check every {check_interval} seconds)...")
        
        while True:
            try:
                self.process_email_reply()
                logger.info(f"😴 Sleeping for {check_interval} seconds...")
                time.sleep(check_interval)
                
            except KeyboardInterrupt:
                logger.info("🛑 Email monitoring stopped by user")
                break
            except Exception as e:
                logger.error(f"❌ Error in monitoring loop: {e}")
                time.sleep(check_interval)

# Integration function for existing system
def get_dynamic_email_delay() -> int:
    """
    Integration function for existing system
    Replace hardcoded delay with this function call
    
    Returns:
        Dynamic delay in minutes from database
    """
    try:
        db_agent = DatabaseAgent()
        return db_agent.get_latest_cleaning_delay()
    except Exception as e:
        logging.error(f"❌ Error getting dynamic delay: {e}")
        return 2  # Default fallback

# Test function
def test_agent_controller():
    """Test the agent controller functionality"""
    controller = AgentController()
    
    print("Testing single email processing...")
    success = controller.process_email_reply()
    print(f"Processing result: {success}")
    
    print("\nTesting current delay retrieval...")
    current_delay = controller.get_current_system_delay()
    print(f"Current system delay: {current_delay} minutes")

if __name__ == "__main__":
    # For testing
    test_agent_controller()
    
    # For production use:
    # controller = AgentController()
    # controller.run_continuous_monitoring(60)  # Check every minute
