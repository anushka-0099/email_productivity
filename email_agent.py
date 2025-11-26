import google.generativeai as genai
import os
import time
import random
from dotenv import load_dotenv
from config import Config

load_dotenv()

class EmailAgent:
    def __init__(self):
        self.available = False
        self.setup_gemini()
    
    def setup_gemini(self):
        """Setup Gemini with comprehensive error handling"""
        api_key = os.getenv("GEMINI_API_KEY")
        
        # Check if API key is set
        if not api_key or api_key == "your_gemini_api_key_here":
            print("❌ Gemini API key not configured")
            print("💡 Please set GEMINI_API_KEY in your .env file")
            self.available = False
            return
        
        print(f"🔑 Found API key: {api_key[:8]}...{api_key[-4:]}")
        
        try:
            # Configure Gemini
            genai.configure(api_key=api_key)
            
            # Use the correct model name
            self.model = genai.GenerativeModel('gemini-2.0-flash')
            
            # Quick test to verify API works
            test_response = self.model.generate_content("Say OK if working.")
            if test_response and test_response.text:
                print("✅ Gemini AI initialized successfully!")
                print(f"🤖 Test response: {test_response.text}")
                self.available = True
            else:
                print("❌ Gemini test failed - no response")
                self.available = False
                
        except Exception as e:
            print(f"❌ Gemini setup failed: {e}")
            self.available = False
    
    def safe_generate_content(self, prompt, max_retries=2):
        """Safely generate content with comprehensive error handling"""
        if not self.available:
            return None
        
        for attempt in range(max_retries):
            try:
                print(f"🤖 Attempt {attempt + 1} to call Gemini API...")
                response = self.model.generate_content(prompt)
                
                if response and response.text:
                    print("✅ Gemini response received")
                    return response.text.strip()
                else:
                    print("⚠️ Empty response from Gemini")
                    continue
                    
            except Exception as e:
                error_msg = str(e)
                print(f"⚠️ API call failed (attempt {attempt + 1}): {error_msg}")
                
                # Wait before retry
                time.sleep(1)
        
        print("❌ All retry attempts failed")
        return None
    
    def categorize_email(self, email):
        """Categorize email with fallback to rule-based system"""
        if not self.available:
            return self.rule_based_categorization(email)
        
        from prompts import PromptTemplates
        
        prompt = PromptTemplates.CATEGORIZATION_PROMPT.format(
            categories=", ".join(Config.CATEGORIES),
            sender=email.get('sender', 'Unknown'),
            subject=email.get('subject', 'No Subject'),
            body=email.get('body', '')[:500]  # Limit length
        )
        
        print("📨 Sending categorization request to Gemini...")
        result = self.safe_generate_content(prompt)
        
        # Validate AI response
        if result and '|' in result:
            print(f"✅ AI Categorization: {result}")
            return result
        else:
            # Fallback to rule-based categorization
            print("🔄 Using rule-based categorization fallback")
            return self.rule_based_categorization(email)
    
    def rule_based_categorization(self, email):
        """Rule-based fallback when AI is unavailable"""
        subject = email.get('subject', '').lower()
        body = email.get('body', '').lower()
        full_text = subject + ' ' + body
        
        # Simple rule-based categorization
        rules = [
            (['urgent', 'asap', 'emergency', 'immediately', 'critical'], "Urgent|85%"),
            (['meeting', 'deadline', 'project', 'review', 'team', 'company'], "Work|80%"),
            (['sale', 'discount', 'offer', 'promo', 'buy', 'limited time'], "Promotions|75%"),
            (['newsletter', 'digest', 'update', 'weekly', 'monthly'], "Newsletter|70%"),
            (['thank you', 'thanks', 'appreciate', 'family', 'dinner'], "Personal|65%"),
            (['security', 'password', 'login', 'update required'], "Important|80%"),
            (['social', 'connect', 'linkedin', 'facebook', 'twitter'], "Social|60%")
        ]
        
        for keywords, category in rules:
            if any(keyword in full_text for keyword in keywords):
                return category
        
        return "Unknown|50%"
    
    def extract_action_items(self, email):
        """Extract action items with fallback"""
        if not self.available:
            return ["AI service currently unavailable for action extraction"]
        
        from prompts import PromptTemplates
        
        prompt = PromptTemplates.ACTION_ITEM_PROMPT.format(
            subject=email.get('subject', 'No Subject'),
            body=email.get('body', '')[:1000]
        )
        
        print("📨 Extracting action items...")
        result = self.safe_generate_content(prompt)
        
        if result and "No specific action items" not in result:
            # Parse response
            items = [item.strip() for item in result.split('\n') if item.strip()]
            if items:
                print(f"✅ Found {len(items)} action items")
                return items
        
        return ["No clear action items identified"]
    
    def draft_auto_reply(self, email, user_context="", tone="professional"):
        """Draft reply with fallback template"""
        if not self.available:
            return self.get_fallback_reply(email)
        
        from prompts import PromptTemplates
        
        prompt = PromptTemplates.AUTO_REPLY_PROMPT.format(
            sender=email.get('sender', 'Unknown'),
            subject=email.get('subject', 'No Subject'),
            body=email.get('body', '')[:800],
            user_context=user_context,
            tone=tone
        )
        
        print("📨 Drafting auto-reply...")
        result = self.safe_generate_content(prompt)
        
        if result and len(result) > 20:
            print("✅ Reply drafted successfully")
            return result
        
        return self.get_fallback_reply(email)
    
    def get_fallback_reply(self, email):
        """Generic fallback reply template"""
        return f"""Thank you for your email regarding "{email.get('subject', 'this matter')}".

I have received your message and will respond as soon as possible.

Best regards,
[Your Name]"""
    
    def chat_about_inbox(self, user_query, inbox_context):
        """Chat with helpful responses"""
        if not self.available:
            return "I'm currently setting up the AI service. Please check your Gemini API key in the .env file and ensure you're using the correct model name (gemini-1.0-pro)."
        
        from prompts import PromptTemplates
        
        # Create simple inbox summary
        summary_lines = []
        for email in inbox_context[:5]:
            status = "✓" if email.get('read_status') else "✗"
            subject = email.get('subject', 'No Subject')[:50]
            summary_lines.append(f"{status} {subject}")
        
        prompt = PromptTemplates.CHAT_PROMPT.format(
            inbox_context="\n".join(summary_lines) if summary_lines else "No emails in inbox",
            user_query=user_query
        )
        
        print("📨 Processing chat request...")
        result = self.safe_generate_content(prompt)
        
        if result:
            return result
        
        return "I'm having trouble processing your request right now. Please try again in a moment."