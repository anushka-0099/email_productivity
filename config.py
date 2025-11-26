import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Gemini API Configuration - USE CORRECT MODEL NAME
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "your_gemini_api_key_here")
    GEMINI_MODEL = "gemini-2.0-flash"  # CHANGED FROM "gemini-pro"
    
    # Email Categories
    CATEGORIES = [
        "Urgent",
        "Important", 
        "Newsletter",
        "Social",
        "Promotions", 
        "Spam",
        "Personal",
        "Work"
    ]