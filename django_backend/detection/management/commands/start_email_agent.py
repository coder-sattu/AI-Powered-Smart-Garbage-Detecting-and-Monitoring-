"""
Django Management Command: Start Email Agent
Starts the AI email processing agent when Django backend starts
"""

from django.core.management.base import BaseCommand
from django.conf import settings
import threading
import time
import logging
import sys
import os

# Add project root to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))))

from agent_controller import AgentController

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Start the AI email processing agent in background'

    def add_arguments(self, parser):
        parser.add_argument(
            '--check-interval',
            type=int,
            default=60,
            help='Check interval in seconds (default: 60)'
        )
        parser.add_argument(
            '--daemon',
            action='store_true',
            help='Run as background daemon'
        )

    def handle(self, *args, **options):
        check_interval = options['check_interval']
        is_daemon = options['daemon']
        
        self.stdout.write(
            self.style.SUCCESS('🤖 Starting AI Email Agent...')
        )
        self.stdout.write(
            self.style.SUCCESS(f'⏰ Check interval: {check_interval} seconds')
        )
        
        if is_daemon:
            self.stdout.write(
                self.style.SUCCESS('🔄 Running in daemon mode')
            )
        
        # Create agent instance
        controller = AgentController()
        
        # Start agent in background thread
        if is_daemon:
            agent_thread = threading.Thread(
                target=controller.run_continuous_monitoring,
                args=(check_interval,),
                daemon=True
            )
            agent_thread.start()
            
            self.stdout.write(
                self.style.SUCCESS('✅ Email agent started in background thread')
            )
            
            # Keep main thread alive
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                self.stdout.write(
                    self.style.WARNING('🛑 Email agent stopped')
                )
        else:
            # Run in foreground
            controller.run_continuous_monitoring(check_interval)
