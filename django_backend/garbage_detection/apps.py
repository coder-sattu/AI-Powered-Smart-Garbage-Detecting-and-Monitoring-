"""
Django App Configuration
Starts AI email agent when Django backend starts
"""

from django.apps import AppConfig
import threading
import logging
import sys
import os

logger = logging.getLogger(__name__)

class GarbageDetectionConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'garbage_detection'
    
    def ready(self):
        """
        Called when Django app is ready
        Starts the AI email agent in background
        """
        # DISABLED FOR DEMO - Skip during migrations and other management commands
        if 'migrate' in sys.argv or 'collectstatic' in sys.argv:
            return
            
        # COMMENTED OUT FOR DEMO - Email monitoring disabled
        """
        try:
            # Add project root to path for imports
            project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            if project_root not in sys.path:
                sys.path.append(project_root)
            
            # Import and start the agent with delay to avoid startup conflicts
            def start_agent():
                try:
                    import time
                    time.sleep(3)  # Wait for Django to fully start
                    
                    from agent_controller import AgentController
                    controller = AgentController()
                    logger.info("🤖 AI Email Agent started automatically with Django")
                    controller.run_continuous_monitoring(60)  # Check every minute
                except Exception as e:
                    logger.error(f"❌ Failed to start AI Email Agent: {e}")
            
            # Start agent in background thread
            agent_thread = threading.Thread(target=start_agent, daemon=True)
            agent_thread.start()
            
            logger.info("✅ AI Email Agent initialization started")
            
        except Exception as e:
            logger.error(f"❌ Error initializing AI Email Agent: {e}")
            # Don't crash Django if agent fails to start
        """
