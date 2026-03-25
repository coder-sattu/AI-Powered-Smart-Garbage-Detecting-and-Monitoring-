"""
Groq API Key Fix Helper
Helps fix invalid Groq API key issues
"""

import os
import re
from groq import Groq
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def validate_groq_api_key_format(api_key):
    """Validate Groq API key format"""
    
    print(f"🔍 Analyzing API key: {api_key[:12]}...")
    
    # Check if it starts with correct prefix
    if not api_key.startswith('gsk_'):
        print("❌ Invalid format: Groq API keys should start with 'gsk_'")
        return False
    
    # Check length (Groq keys are typically 52 characters)
    if len(api_key) < 40:
        print("❌ Invalid length: API key seems too short")
        return False
    
    if len(api_key) > 100:
        print("❌ Invalid length: API key seems too long")
        return False
    
    # Check for common patterns
    if 'your_groq_api_key_here' in api_key:
        print("❌ Placeholder detected: Please replace with actual API key")
        return False
    
    print("✅ API key format looks correct")
    return True

def test_with_different_models(api_key):
    """Test API key with different models"""
    
    models_to_test = [
        "llama3-70b-8192",
        "llama3-8b-8192", 
        "mixtral-8x7b-32768"
    ]
    
    for model in models_to_test:
        try:
            print(f"🧪 Testing model: {model}")
            client = Groq(api_key=api_key)
            
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "user", "content": "test"}
                ],
                max_tokens=5,
                temperature=0.1
            )
            
            print(f"✅ Model {model}: Working")
            return True
            
        except Exception as e:
            error_str = str(e).lower()
            if "model" in error_str and "not found" in error_str:
                print(f"⚠️ Model {model}: Not available")
            elif "invalid" in error_str and "key" in error_str:
                print(f"❌ Model {model}: Invalid API key")
                return False
            else:
                print(f"⚠️ Model {model}: {e}")
    
    return False

def main():
    """Main fix function"""
    print("🔧 GROQ API KEY FIX HELPER")
    print("="*50)
    
    # Get current API key
    api_key = os.getenv('GROQ_API_KEY')
    
    if not api_key:
        print("❌ No API key found in environment")
        print("📝 Please add GROQ_API_KEY to your .env file")
        return
    
    # Validate format
    if not validate_groq_api_key_format(api_key):
        print("\n🔧 SOLUTION:")
        print("1. Get a new API key from: https://console.groq.com/keys")
        print("2. Copy the full key (starts with 'gsk_')")
        print("3. Update your .env file:")
        print(f"   GROQ_API_KEY=your_new_key_here")
        return
    
    # Test with different models
    print("\n🧪 Testing API key with different models...")
    success = test_with_different_models(api_key)
    
    if success:
        print("\n🎉 SUCCESS: API key is working!")
    else:
        print("\n❌ FAILED: API key is invalid")
        print("\n🔧 POSSIBLE SOLUTIONS:")
        print("1. Generate a new API key from Groq console")
        print("2. Ensure you're copying the full key")
        print("3. Check for extra spaces or characters")
        print("4. Verify your Groq account is active")

if __name__ == "__main__":
    main()
