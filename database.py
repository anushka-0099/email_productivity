import sqlite3
import json
from datetime import datetime

class EmailDatabase:
    def __init__(self, db_path="emails.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS emails (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sender TEXT NOT NULL,
                subject TEXT NOT NULL,
                body TEXT NOT NULL,
                category TEXT,
                priority TEXT,
                read_status BOOLEAN DEFAULT FALSE,
                received_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                action_items TEXT,
                auto_reply_draft TEXT
            )
        ''')
        conn.commit()
        conn.close()
    
    def add_email(self, email_data):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO emails (sender, subject, body, category, priority, read_status, received_date)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            email_data['sender'],
            email_data['subject'], 
            email_data['body'],
            email_data.get('category'),
            email_data.get('priority'),
            email_data.get('read_status', False),
            email_data.get('received_date', datetime.now())
        ))
        
        conn.commit()
        email_id = cursor.lastrowid
        conn.close()
        return email_id
    
    def get_all_emails(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM emails ORDER BY received_date DESC')
        emails = []
        columns = [desc[0] for desc in cursor.description]
        for row in cursor.fetchall():
            email = dict(zip(columns, row))
            emails.append(email)
        conn.close()
        return emails
    
    def get_email_by_id(self, email_id):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM emails WHERE id = ?', (email_id,))
        columns = [desc[0] for desc in cursor.description]
        row = cursor.fetchone()
        conn.close()
        if row:
            return dict(zip(columns, row))
        return None
    
    def update_email_category(self, email_id, category):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('UPDATE emails SET category = ? WHERE id = ?', (category, email_id))
        conn.commit()
        conn.close()
    
    def update_action_items(self, email_id, action_items):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('UPDATE emails SET action_items = ? WHERE id = ?', (json.dumps(action_items), email_id))
        conn.commit()
        conn.close()
    
    def update_auto_reply(self, email_id, reply_draft):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('UPDATE emails SET auto_reply_draft = ? WHERE id = ?', (reply_draft, email_id))
        conn.commit()
        conn.close()
    
    def mark_as_read(self, email_id):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('UPDATE emails SET read_status = TRUE WHERE id = ?', (email_id,))
        conn.commit()
        conn.close()
    
    def delete_all_emails(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM emails')
        conn.commit()
        conn.close()
    
    def get_stats(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM emails')
        total = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM emails WHERE read_status = FALSE')
        unread = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM emails WHERE category LIKE "%Urgent%"')
        urgent = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            'total_emails': total,
            'unread_emails': unread,
            'urgent_emails': urgent
        }