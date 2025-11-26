class PromptTemplates:
    CATEGORIZATION_PROMPT = """
    Analyze this email and categorize into exactly ONE category: {categories}
    
    FROM: {sender}
    SUBJECT: {subject}
    BODY: {body}
    
    Return ONLY: Category|Confidence%
    Example: Urgent|95%
    """
    
    ACTION_ITEM_PROMPT = """
    Extract specific actionable items from this email:
    
    SUBJECT: {subject}
    BODY: {body}
    
    Format each as: [Priority: High/Medium/Low] Description | Deadline
    Return one item per line.
    If no clear actions, return: "No specific action items found"
    """
    
    AUTO_REPLY_PROMPT = """
    Draft a {tone} email reply to this message:
    
    ORIGINAL EMAIL:
    From: {sender}
    Subject: {subject}
    Body: {body}
    
    ADDITIONAL CONTEXT: {user_context}
    
    Guidelines:
    - Keep it professional and concise
    - Address the main points
    - Use {tone} tone
    - Include proper greeting and closing
    - Return ONLY the email body text
    """
    
    CHAT_PROMPT = """
    You are an email productivity assistant. Help with email management.
    
    INBOX OVERVIEW:
    {inbox_context}
    
    USER QUESTION: {user_query}
    
    Provide practical, actionable advice about:
    - Email prioritization
    - Response strategies  
    - Time management
    - Productivity tips
    
    Be concise and helpful.
    """