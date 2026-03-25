"""
Test RAG Chatbot Integration
Tests if the RAG chatbot is properly integrated into the main Django backend
"""

import requests
import json

def test_rag_chatbot():
    """Test the RAG chatbot API endpoint"""
    
    print("🧪 Testing RAG Chatbot Integration...")
    print("="*50)
    
    # Test API endpoint
    url = "http://localhost:8000/api/chatbot/"
    
    # Test questions about Swachh Bharat (based on PDF data)
    test_questions = [
        "What is Swachh Bharat Abhiyan?",
        "What are the objectives of Swachh Bharat Mission?",
        "How does garbage management work?",
        "What is waste segregation?"
    ]
    
    for i, question in enumerate(test_questions, 1):
        print(f"\n📝 Test {i}: {question}")
        
        try:
            # Send request
            response = requests.post(
                url,
                json={"query": question},
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                answer = data.get('answer', data.get('response', 'No answer'))
                print(f"✅ Response: {answer[:100]}...")
            else:
                print(f"❌ Error {response.status_code}: {response.text}")
                
        except requests.exceptions.ConnectionError:
            print("❌ Connection Error: Django server not running")
            print("🔧 Start Django server: python manage.py runserver 8000")
            break
        except Exception as e:
            print(f"❌ Error: {e}")
    
    print("\n" + "="*50)
    print("🎯 Integration Test Complete")

if __name__ == "__main__":
    test_rag_chatbot()
