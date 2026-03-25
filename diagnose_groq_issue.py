"""
Groq API Issue Diagnostic
Identifies and fixes Groq API connection issues
"""

import os
import requests
import json
import logging
from groq import Groq

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_direct_api_call(api_key):
    """Test direct HTTP call to Groq API"""
    
    print("🔍 Testing direct HTTP call to Groq API...")
    
    url = "https://api.groq.com/openai/v1/chat/completions"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "llama3-70b-8192",
        "messages": [
            {"role": "user", "content": "test"}
        ],
        "max_tokens": 5,
        "temperature": 0.1
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=10)
        
        print(f"📊 Status Code: {response.status_code}")
        print(f"📊 Response Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            print("✅ Direct API call successful!")
            return True
        else:
            print(f"❌ Direct API call failed: {response.status_code}")
            print(f"📊 Response Body: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Direct API call error: {e}")
        return False

def test_groq_library(api_key):
    """Test using Groq Python library"""
    
    print("\n🔍 Testing Groq Python library...")
    
    try:
        client = Groq(api_key=api_key)
        
        # Test with minimal request
        response = client.chat.completions.create(
            model="llama3-8b-8192",  # Try smaller model first
            messages=[
                {"role": "user", "content": "hi"}
            ],
            max_tokens=3,
            temperature=0.1
        )
        
        print("✅ Groq library call successful!")
        print(f"📊 Response: {response.choices[0].message.content}")
        return True
        
    except Exception as e:
        print(f"❌ Groq library call failed: {e}")
        return False

def check_api_key_format(api_key):
    """Detailed API key format check"""
    
    print(f"\n🔍 Detailed API key analysis...")
    print(f"📊 Length: {len(api_key)} characters")
    print(f"📊 Starts with 'gsk_': {api_key.startswith('gsk_')}")
    print(f"📊 Contains spaces: {' ' in api_key}")
    print(f"📊 Contains newlines: {'\\n' in api_key or '\\r' in api_key}")
    
    # Show first and last few characters
    if len(api_key) >= 12:
        print(f"📊 Format: {api_key[:8]}...{api_key[-4:]}")
    
    # Check for common issues
    issues = []
    
    if not api_key.startswith('gsk_'):
        issues.append("Doesn't start with 'gsk_'")
    
    if len(api_key) < 40:
        issues.append("Too short (< 40 chars)")
    
    if len(api_key) > 100:
        issues.append("Too long (> 100 chars)")
    
    if ' ' in api_key:
        issues.append("Contains spaces")
    
    if '\\n' in api_key or '\\r' in api_key:
        issues.append("Contains newlines")
    
    if issues:
        print(f"❌ Issues found: {', '.join(issues)}")
        return False
    else:
        print("✅ API key format looks good")
        return True

def main():
    """Main diagnostic function"""
    print("🔧 GROQ API ISSUE DIAGNOSTIC")
    print("="*50)
    
    # Get API key
    api_key = os.getenv('GROQ_API_KEY')
    
    if not api_key:
        print("❌ No API key found")
        return
    
    # Step 1: Check format
    format_ok = check_api_key_format(api_key)
    
    # Step 2: Test direct HTTP call
    http_ok = test_direct_api_call(api_key)
    
    # Step 3: Test Groq library
    lib_ok = test_groq_library(api_key)
    
    # Summary and recommendations
    print("\n" + "="*50)
    print("📊 DIAGNOSTIC SUMMARY")
    print("="*50)
    
    if format_ok and http_ok and lib_ok:
        print("🎉 Everything is working correctly!")
        return
    elif not format_ok:
        print("❌ API key format issues detected")
        print("🔧 Solution: Get a new API key from https://console.groq.com/keys")
    elif http_ok and not lib_ok:
        print("⚠️ Direct API works but library fails")
        print("🔧 Solution: Update groq library: pip install --upgrade groq")
    elif not http_ok:
        print("❌ API key is invalid or expired")
        print("🔧 Solution: Generate new API key from Groq console")
    
    # Try alternative solution
    print("\n🔧 QUICK FIX ATTEMPT...")
    try_fix_api_key(api_key)

def try_fix_api_key(api_key):
    """Try to fix common API key issues"""
    
    # Remove common formatting issues
    cleaned_key = api_key.strip()
    
    if cleaned_key != api_key:
        print("🔧 Found and removed whitespace")
        print(f"📊 Original: {len(api_key)} chars")
        print(f"📊 Cleaned: {len(cleaned_key)} chars")
        
        # Test cleaned key
        if test_groq_library(cleaned_key):
            print("✅ Cleaned API key works!")
            print("📝 Update your .env file with the cleaned key")
        else:
            print("❌ Cleaned key still doesn't work")
    else:
        print("🔧 No whitespace issues found")

if __name__ == "__main__":
    main()
