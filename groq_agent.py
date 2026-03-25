"""
Groq AI Agent Module
Uses Groq LLM to extract cleaning time from email replies
"""

import os
import json
import re
from typing import Dict, Any, Optional
import logging
from groq import Groq

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GroqAgent:
    """AI Agent for extracting cleaning time from email replies"""
    
    def __init__(self):
        """Initialize Groq client with API key"""
        self.api_key = os.getenv('GROQ_API_KEY')
        if not self.api_key:
            raise ValueError("GROQ_API_KEY environment variable not set")
        
        self.client = Groq(api_key=self.api_key)
        self.model = "llama-3.1-8b-instant"
        
    def extract_cleaning_time(self, email_body: str) -> Optional[Dict[str, Any]]:
        """
        Extract cleaning time from email body using Groq LLM
        
        Args:
            email_body: The email text content
            
        Returns:
            Dictionary with 'cleaning_days' and 'status', or None if extraction fails
        """
        try:
            # Construct the prompt for Groq
            prompt = f"""
You are an AI assistant that extracts cleaning schedule information from email replies.

Analyze this email and extract the cleaning time commitment:

Email: "{email_body}"

Instructions:
1. Look for time expressions like: "3 mins", "5 minutes", "10 min", "within 15 minutes", "2 hours", "1 day"
2. Convert ALL time values to MINUTES
3. If no specific time is mentioned, use 30 minutes as default
4. Return ONLY JSON format
5. Status should be "confirmed" if time is mentioned, "rejected" if declined, "pending" if unclear

Time conversions:
- 1 hour = 60 minutes
- 1 day = 1440 minutes
- 1 week = 10080 minutes

Return JSON:
{{
    "cleaning_days": <number_in_minutes>,
    "status": "confirmed|rejected|pending"
}}

Examples:
Input: "We will clean within 3 mins"
Output: {{"cleaning_days": 3, "status": "confirmed"}}

Input: "It will take 2 hours"
Output: {{"cleaning_days": 120, "status": "confirmed"}}

Input: "We cannot clean now"
Output: {{"cleaning_days": 0, "status": "rejected"}}
"""

            # Call Groq API
            logger.info("🤖 Calling Groq API to extract cleaning time...")
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a precise data extraction assistant. Return only valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=100
            )
            
            # Extract and parse JSON response
            content = response.choices[0].message.content.strip()
            
            # Clean up the response to extract JSON
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                result = json.loads(json_str)
                
                # Validate the result
                if 'cleaning_days' in result and 'status' in result:
                    logger.info(f"✅ Successfully extracted: {result}")
                    return result
                else:
                    logger.error(f"❌ Invalid JSON structure: {result}")
                    return None
            else:
                logger.error(f"❌ No JSON found in response: {content}")
                return None
                
        except Exception as e:
            logger.error(f"❌ Error calling Groq API: {e}")
            return None
    
    def convert_time_to_minutes(self, time_text: str) -> int:
        """
        Convert various time expressions to minutes
        
        Args:
            time_text: Text containing time expression
            
        Returns:
            Time in minutes as integer
        """
        try:
            # Pattern to extract number and unit
            pattern = r'(\d+)\s*(mins?|minutes?|hours?|days?|weeks?)'
            match = re.search(pattern, time_text.lower())
            
            if match:
                number = int(match.group(1))
                unit = match.group(2)
                
                if 'min' in unit:
                    return number
                elif 'hour' in unit:
                    return number * 60
                elif 'day' in unit:
                    return number * 1440
                elif 'week' in unit:
                    return number * 10080
            
            # Default fallback
            return 30
            
        except:
            return 30

# Test function
def test_groq_agent():
    """Test the Groq agent functionality"""
    agent = GroqAgent()
    
    test_emails = [
        "We will clean the garbage within 3 mins",
        "It will take about 2 hours to clean",
        "The garbage will be cleaned in 1 day",
        "We cannot clean this right now"
    ]
    
    for email in test_emails:
        print(f"\nTesting: {email}")
        result = agent.extract_cleaning_time(email)
        print(f"Result: {result}")

if __name__ == "__main__":
    test_groq_agent()
