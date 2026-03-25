"""
Start Django Backend with AI Email Agent
Run this script to start both Django server and AI agent together
"""

import os
import sys
import subprocess
import threading
import time
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def start_django_server():
    """Start Django development server"""
    try:
        os.chdir('django_backend')
        logger.info("🚀 Starting Django development server...")
        
        # Start Django server
        subprocess.run([
            sys.executable, 'manage.py', 'runserver', '8000'
        ], check=True)
        
    except subprocess.CalledProcessError as e:
        logger.error(f"❌ Django server failed: {e}")
    except KeyboardInterrupt:
        logger.info("🛑 Django server stopped")

def start_ai_agent():
    """Start AI email agent"""
    try:
        # Wait a bit for Django to start
        time.sleep(3)
        
        logger.info("🤖 Starting AI Email Agent...")
        
        # Start AI agent
        subprocess.run([
            sys.executable, 'agent_controller.py'
        ], check=True)
        
    except subprocess.CalledProcessError as e:
        logger.error(f"❌ AI Agent failed: {e}")
    except KeyboardInterrupt:
        logger.info("🛑 AI Agent stopped")

def main():
    """Main function to start both services"""
    logger.info("🎯 Starting Swachh Vision System...")
    logger.info("📧 This will start both Django server and AI Email Agent")
    
    try:
        # Start Django server in main thread
        django_thread = threading.Thread(target=start_django_server)
        django_thread.daemon = True
        django_thread.start()
        
        # Start AI agent in background thread
        agent_thread = threading.Thread(target=start_ai_agent)
        agent_thread.daemon = True
        agent_thread.start()
        
        logger.info("✅ Both services started successfully!")
        logger.info("🌐 Django server: http://localhost:8000")
        logger.info("🤖 AI Agent: Monitoring email replies")
        logger.info("🛑 Press Ctrl+C to stop both services")
        
        # Keep main thread alive
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        logger.info("🛑 Shutting down all services...")
        sys.exit(0)

if __name__ == "__main__":
    main()
