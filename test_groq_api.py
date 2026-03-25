"""
Groq API Key Test Script
Tests if your Groq API key is valid and working
"""

import os
import sys
from groq import Groq
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_groq_api_key():
    """Test if Groq API key is working"""
    
    # Get API key from environment
    api_key = os.getenv('GROQ_API_KEY')
    
    if not api_key:
        logger.error("❌ GROQ_API_KEY not found in environment variables!")
        logger.error("Please set GROQ_API_KEY in your .env file")
        return False
    
    if api_key == 'your_groq_api_key_here':
        logger.error("❌ Please replace 'your_groq_api_key_here' with your actual Groq API key!")
        return False
    
    try:
        # Initialize Groq client
        logger.info("🔑 Testing Groq API key...")
        client = Groq(api_key=api_key)
        
        # Test with a simple completion
        logger.info("🤖 Making test API call...")
        
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "user", "content": "Say 'API key is working' if you can read this"}
            ],
            max_tokens=10,
            temperature=0.1
        )
        
        # Check response
        if response and response.choices:
            result = response.choices[0].message.content
            logger.info(f"✅ API Response: {result}")
            logger.info("🎉 Groq API key is working correctly!")
            return True
        else:
            logger.error("❌ No response from Groq API")
            return False
            
    except Exception as e:
        error_msg = str(e).lower()
        
        if "unauthorized" in error_msg or "invalid" in error_msg or "authentication" in error_msg:
            logger.error("❌ Invalid API key - please check your Groq API key")
            logger.error("Get your API key from: https://console.groq.com/keys")
        elif "rate" in error_msg and "limit" in error_msg:
            logger.error("❌ Rate limit exceeded - please try again later")
        elif "network" in error_msg or "connection" in error_msg:
            logger.error("❌ Network error - please check your internet connection")
        else:
            logger.error(f"❌ API Error: {e}")
        
        return False

def show_api_key_status():
    """Show current API key status"""
    api_key = os.getenv('GROQ_API_KEY')
    
    print("\n" + "="*50)
    print("🔑 GROQ API KEY STATUS CHECK")
    print("="*50)
    
    if not api_key:
        print("❌ Status: NOT SET")
        print("📝 Action: Add GROQ_API_KEY to your .env file")
        return False
    
    if api_key == 'your_groq_api_key_here':
        print("❌ Status: PLACEHOLDER VALUE")
        print("📝 Action: Replace with actual Groq API key")
        return False
    
    # Show masked key
    if len(api_key) > 8:
        masked_key = api_key[:8] + "*" * (len(api_key) - 8)
        print(f"🔑 Status: SET ({masked_key})")
    else:
        print("🔑 Status: SET (too short to mask)")
    
    return True

def main():
    """Main test function"""
    # Show current status
    key_exists = show_api_key_status()
    
    if not key_exists:
        print("\n📖 Instructions:")
        print("1. Go to https://console.groq.com/keys")
        print("2. Create a new API key")
        print("3. Copy the key to your .env file:")
        print("   GROQ_API_KEY=your_actual_api_key_here")
        print("4. Run this test again")
        return
    
    # Test the API key
    print("\n🧪 Testing API functionality...")
    success = test_groq_api_key()
    
    if success:
        print("\n🎉 SUCCESS: Your Groq API key is working!")
        print("✅ AI Agent can now process email replies")
    else:
        print("\n❌ FAILED: API key test failed")
        print("🔧 Please check your API key and try again")

if __name__ == "__main__":
    main()
