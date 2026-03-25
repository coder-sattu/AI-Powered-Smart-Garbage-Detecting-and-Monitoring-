"""
Update Groq Models to Current Supported Models
Fixes the decommissioned model issue
"""

import os
from groq import Groq
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def get_current_groq_models():
    """Get list of currently supported Groq models"""
    
    print("🔍 Fetching current Groq models...")
    
    try:
        api_key = os.getenv('GROQ_API_KEY')
        if not api_key:
            print("❌ No API key found")
            return []
        
        client = Groq(api_key=api_key)
        models = client.models.list()
        
        print("✅ Current supported models:")
        for model in models.data:
            print(f"  - {model.id}")
        
        return [model.id for model in models.data]
        
    except Exception as e:
        print(f"❌ Error fetching models: {e}")
        return []

def test_working_models():
    """Test which models are working for chat completions"""
    
    print("\n🧪 Testing working models for chat completions...")
    
    # Current working models (as of 2025)
    models_to_test = [
        "llama-3.1-70b-versatile",
        "llama-3.1-8b-instant", 
        "mixtral-8x7b-32768",
        "gemma2-9b-it"
    ]
    
    api_key = os.getenv('GROQ_API_KEY')
    if not api_key:
        print("❌ No API key found")
        return []
    
    working_models = []
    
    for model in models_to_test:
        try:
            client = Groq(api_key=api_key)
            
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "user", "content": "test"}
                ],
                max_tokens=5,
                temperature=0.1
            )
            
            print(f"✅ {model}: Working")
            working_models.append(model)
            
        except Exception as e:
            error_str = str(e).lower()
            if "model" in error_str and ("not found" in error_str or "decommissioned" in error_str):
                print(f"❌ {model}: Not available")
            else:
                print(f"⚠️ {model}: {e}")
    
    return working_models

def update_groq_agent():
    """Update groq_agent.py with working models"""
    
    print("\n🔧 Updating groq_agent.py with working models...")
    
    # Read current file
    try:
        with open('groq_agent.py', 'r') as f:
            content = f.read()
        
        # Replace old models with new ones
        old_model = 'self.model = "llama3-70b-8192"'
        new_model = 'self.model = "llama-3.1-70b-versatile"'
        
        if old_model in content:
            content = content.replace(old_model, new_model)
            
            # Write back
            with open('groq_agent.py', 'w') as f:
                f.write(content)
            
            print("✅ Updated groq_agent.py with new model")
            return True
        else:
            print("⚠️ Model line not found in groq_agent.py")
            return False
            
    except Exception as e:
        print(f"❌ Error updating file: {e}")
        return False

def main():
    """Main function to fix Groq models"""
    print("🔧 GROQ MODELS FIX")
    print("="*50)
    
    # Step 1: Get current models
    available_models = get_current_groq_models()
    
    # Step 2: Test working models
    working_models = test_working_models()
    
    if working_models:
        print(f"\n✅ Found {len(working_models)} working models")
        print("🎯 Recommended model: llama-3.1-70b-versatile")
        
        # Step 3: Update agent
        success = update_groq_agent()
        
        if success:
            print("\n🎉 SUCCESS: Groq agent updated!")
            print("✅ Your AI agent should now work correctly")
        else:
            print("\n❌ Failed to update agent file")
    else:
        print("\n❌ No working models found")
        print("🔧 Please check your Groq account status")

if __name__ == "__main__":
    main()
