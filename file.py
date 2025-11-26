import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

def test_gemini():
    api_key = os.getenv("GEMINI_API_KEY")
    
    if not api_key or api_key == "your_gemini_api_key_here":
        print("❌ ERROR: No API key found in .env file")
        print("Please add: GEMINI_API_KEY=your_actual_key_here")
        return False
    
    print(f"🔑 API Key found: {api_key[:10]}...{api_key[-5:]}")
    
    try:
        genai.configure(api_key=api_key)
        
        # Use the correct model name
        model = genai.GenerativeModel('gemini-2.0-flash')
        
        # Simple test
        response = model.generate_content("Say 'Hello World' in one word.")
        
        if response and response.text:
            print(f"✅ SUCCESS: Gemini responded: {response.text}")
            return True
        else:
            print("❌ ERROR: Empty response from Gemini")
            return False
            
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False

if __name__ == "__main__":
    test_gemini()