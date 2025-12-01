# email_productivity Agent
## An intelligent, prompt-driven Email Productivity Agent capable of processing an inbox (real or mock) and performing automated tasks such as:

Email categorization

Action-item extraction

Auto-drafting replies

Chat-based inbox interaction

## Steps to reproduce
git clone https://github.com/anushka-0099/email_productivity.git 

cd email_productivity 

python -m venv venv 

venv\Scripts\activate 

pip install -r requirements.txt 

copy .env.example .env 

python app.py

## Challenges faced and overcomed-
AI Response Consistency: Solved with constrained prompts and validation, added various checks to check whether api is connected or not. 

Error Handling: Built robust fallback systems

User Experience: Added loading states and clear feedback

API Integration: Implemented retry logic and rate limiting

<img width="941" height="389" alt="image" src="https://github.com/user-attachments/assets/1e3b2e59-5916-42b1-8088-6a3ea1bdb3e5" />


<img width="929" height="386" alt="image" src="https://github.com/user-attachments/assets/f2f6174c-fab4-4b16-a5eb-ea80188c69fa" />


