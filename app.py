from flask import Flask, render_template, request, jsonify
import json
from datetime import datetime
from database import EmailDatabase
from email_agent import EmailAgent

app = Flask(__name__)

# Initialize components
db = EmailDatabase()
agent = EmailAgent()

# Sample emails for demo
SAMPLE_EMAILS = [
    {
        "sender": "ceo@company.com",
        "subject": "URGENT: Quarterly Review Meeting",
        "body": "Team, we need to schedule the Q3 quarterly review meeting ASAP. Please block your calendars for next Thursday. Bring your department reports and performance metrics. This is a mandatory meeting for all department heads.",
        "read_status": False
    },
    {
        "sender": "marketing@newsletter.com", 
        "subject": "Weekly Marketing Insights & Trends",
        "body": "In this week's edition: Consumer behavior shifts in Q3, social media algorithm updates, and case studies on successful campaign strategies. Read our analysis of emerging market trends.",
        "read_status": False
    },
    {
        "sender": "hr@company.com",
        "subject": "Important: Benefits Open Enrollment", 
        "body": "Open enrollment for health insurance and benefits begins next Monday. All employees must complete their selections by November 30th. Schedule a consultation with HR if you have questions about plan options.",
        "read_status": False
    },
    {
        "sender": "tech-team@company.com",
        "subject": "Project Phoenix: Action Items & Deadlines",
        "body": "Following our kickoff meeting, here are the immediate action items: 1) Complete architecture design by Friday 2) Set up development environments 3) Review API specifications 4) Schedule code review sessions. Please confirm your assignments.",
        "read_status": False
    },
    {
        "sender": "store@ecommerce.com",
        "subject": "Black Friday Sale - 60% OFF Everything!",
        "body": "Our biggest sale of the year starts tomorrow! Get 60% off all items with code BF2024. Limited time offer. Free shipping on orders over $50. Don't miss out on these incredible deals!",
        "read_status": False
    },
    {
        "sender": "client@external.com",
        "subject": "Follow-up: Proposal Review Meeting",
        "body": "Thank you for submitting the proposal. We'd like to schedule a follow-up meeting to discuss the implementation timeline and budget. Are you available next Tuesday at 2 PM? Please bring the technical specifications document.",
        "read_status": False
    },
    {
        "sender": "notifications@social.com",
        "subject": "You have new connection requests", 
        "body": "5 people want to connect with you on ProfessionalNetwork. Review your pending invitations and grow your professional network. Stay updated with industry news and job opportunities.",
        "read_status": False
    },
    {
        "sender": "security@company.com",
        "subject": "CRITICAL: System Security Update Required",
        "body": "A mandatory security update must be installed on all company devices by end of day tomorrow. This addresses critical vulnerabilities. Contact IT support if you need assistance with the update process.",
        "read_status": False
    }
]

def load_sample_emails():
    """Load sample emails into database"""
    db.delete_all_emails()
    for email in SAMPLE_EMAILS:
        db.add_email(email)
    return len(SAMPLE_EMAILS)

@app.route('/')
def index():
    stats = db.get_stats()
    return render_template('index.html', 
                         gemini_available=agent.available,
                         stats=stats)

@app.route('/inbox')
def inbox():
    emails = db.get_all_emails()
    stats = db.get_stats()
    return render_template('inbox.html', 
                         emails=emails, 
                         gemini_available=agent.available,
                         stats=stats)

@app.route('/email/<int:email_id>')
def view_email(email_id):
    email = db.get_email_by_id(email_id)
    if email:
        db.mark_as_read(email_id)
        return render_template('email_detail.html', 
                             email=email,
                             gemini_available=agent.available)
    return "Email not found", 404

@app.route('/compose')
def compose():
    return render_template('compose.html')

@app.route('/chat')
def chat():
    return render_template('chat.html')

# API Routes
@app.route('/api/emails', methods=['GET'])
def api_get_emails():
    emails = db.get_all_emails()
    return jsonify(emails)

@app.route('/api/stats', methods=['GET'])
def api_get_stats():
    stats = db.get_stats()
    return jsonify(stats)

@app.route('/api/categorize/<int:email_id>', methods=['POST'])
def api_categorize_email(email_id):
    if not agent.available:
        return jsonify({"error": "Gemini API not available. Please check your API key configuration."}), 503
    
    email = db.get_email_by_id(email_id)
    if not email:
        return jsonify({"error": "Email not found"}), 404
    
    try:
        category_result = agent.categorize_email(email)
        db.update_email_category(email_id, category_result)
        return jsonify({
            "email_id": email_id, 
            "category_result": category_result
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/extract-actions/<int:email_id>', methods=['POST'])
def api_extract_actions(email_id):
    if not agent.available:
        return jsonify({"error": "Gemini API not available"}), 503
    
    email = db.get_email_by_id(email_id)
    if not email:
        return jsonify({"error": "Email not found"}), 404
    
    try:
        action_items = agent.extract_action_items(email)
        db.update_action_items(email_id, action_items)
        return jsonify({
            "email_id": email_id,
            "action_items": action_items
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/draft-reply/<int:email_id>', methods=['POST'])
def api_draft_reply(email_id):
    if not agent.available:
        return jsonify({"error": "Gemini API not available"}), 503
    
    email = db.get_email_by_id(email_id)
    if not email:
        return jsonify({"error": "Email not found"}), 404
    
    try:
        data = request.get_json()
        user_context = data.get('user_context', '')
        tone = data.get('tone', 'professional')
        
        reply_draft = agent.draft_auto_reply(email, user_context, tone)
        db.update_auto_reply(email_id, reply_draft)
        
        return jsonify({
            "email_id": email_id,
            "reply_draft": reply_draft
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/chat', methods=['POST'])
def api_chat():
    if not agent.available:
        return jsonify({"error": "Gemini API not available"}), 503
    
    try:
        data = request.get_json()
        user_query = data.get('query', '')
        
        inbox_context = db.get_all_emails()
        response = agent.chat_about_inbox(user_query, inbox_context)
        
        return jsonify({
            "response": response,
            "query": user_query
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/load-sample-emails', methods=['POST'])
def api_load_sample_emails():
    count = load_sample_emails()
    return jsonify({
        "message": f"Loaded {count} sample emails",
        "count": count
    })

@app.route('/api/add-email', methods=['POST'])
def api_add_email():
    try:
        data = request.get_json()
        email_data = {
            'sender': data.get('sender', 'user@example.com'),
            'subject': data.get('subject', 'No Subject'),
            'body': data.get('body', ''),
            'read_status': False
        }
        email_id = db.add_email(email_data)
        return jsonify({
            "message": "Email added successfully",
            "email_id": email_id
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/clear-emails', methods=['POST'])
def api_clear_emails():
    try:
        db.delete_all_emails()
        return jsonify({"message": "All emails cleared"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    print("🚀 Starting Email Productivity Agent...")
    print("📧 Loading sample emails...")
    load_sample_emails()
    print("✅ Sample emails loaded!")
    print("🌐 Starting web server at http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)