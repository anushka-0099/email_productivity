#!/usr/bin/env python3
"""
Setup script for Email Productivity Agent
"""

import os
import sys
import subprocess
import webbrowser

def run_command(command, check=True):
    """Run a shell command and return the result"""
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, check=check)
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        print(f"❌ Command failed: {command}")
        print(f"Error: {e.stderr}")
        return None

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8 or higher is required")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} - Compatible")
    return True

def install_dependencies():
    """Install required Python packages"""
    print("\n📦 Installing dependencies...")
    
    if not os.path.exists('requirements.txt'):
        print("❌ requirements.txt not found")
        return False
    
    result = run_command(f'"{sys.executable}" -m pip install -r requirements.txt')
    if result is None:
        return False
    
    print("✅ Dependencies installed successfully")
    return True

def setup_environment():
    """Help user set up environment variables"""
    print("\n🔑 Setting up environment...")
    
    if not os.path.exists('.env'):
        print("Creating .env file...")
        
        api_key = input("Enter your Gemini API key (get from https://makersuite.google.com/app/apikey): ").strip()
        
        with open('.env', 'w') as f:
            f.write(f"GEMINI_API_KEY={api_key}\n")
        
        print("✅ .env file created")
    else:
        print("✅ .env file already exists")
    
    # Test if we can read the API key
    try:
        from dotenv import load_dotenv
        load_dotenv()
        api_key = os.getenv('GEMINI_API_KEY')
        
        if api_key and api_key != 'your_gemini_api_key_here':
            print("✅ Gemini API key is set")
            return True
        else:
            print("❌ Gemini API key not properly set in .env file")
            return False
    except ImportError:
        print("❌ python-dotenv not installed")
        return False

def test_gemini_connection():
    """Test if Gemini API is working"""
    print("\n🔗 Testing Gemini API connection...")
    
    try:
        from email_agent import EmailAgent
        agent = EmailAgent()
        
        if agent.available:
            print("✅ Gemini API connected successfully!")
            return True
        else:
            print("❌ Gemini API not available. Please check your API key.")
            return False
    except Exception as e:
        print(f"❌ Gemini test failed: {e}")
        return False

def initialize_database():
    """Initialize the SQLite database"""
    print("\n🗃️ Initializing database...")
    
    try:
        from database import EmailDatabase
        db = EmailDatabase()
        print("✅ Database initialized successfully")
        return True
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        return False

def main():
    """Main setup function"""
    print("🚀 Email Productivity Agent - Setup")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        return False
    
    # Install dependencies
    if not install_dependencies():
        return False
    
    # Setup environment
    if not setup_environment():
        return False
    
    # Test Gemini
    if not test_gemini_connection():
        print("\n⚠️  AI features will be disabled, but the app will still work with sample data")
    
    # Initialize database
    if not initialize_database():
        return False
    
    print("\n🎉 Setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Run the application: python app.py")
    print("2. Open your browser to: http://localhost:5000")
    print("3. Load sample emails to test AI features")
    print("4. Start managing your emails with AI!")
    
    # Ask if user wants to start the application
    start_app = input("\nStart the application now? (y/n): ").lower().strip()
    if start_app in ['y', 'yes']:
        print("\nStarting application...")
        os.system(f'"{sys.executable}" app.py')
    
    return True

if __name__ == '__main__':
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nSetup cancelled by user")
        sys.exit(1)