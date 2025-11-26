// Global variables
let isLoading = false;

// DOM Ready
document.addEventListener('DOMContentLoaded', function() {
    // Load stats for chat page
    if (window.location.pathname === '/chat') {
        loadChatStats();
    }
});

// API Functions
async function categorizeEmail(emailId) {
    if (isLoading) return;
    
    showLoading('Analyzing email content...');
    isLoading = true;
    
    try {
        const response = await fetch(`/api/categorize/${emailId}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        });
        
        const result = await response.json();
        
        if (response.ok) {
            showAlert(`✅ Email categorized: ${result.category_result}`, 'success');
            // Reload after a short delay to show the update
            setTimeout(() => {
                if (window.location.pathname.includes('/email/')) {
                    window.location.reload();
                } else {
                    // If we're in inbox, just reload the page
                    window.location.reload();
                }
            }, 1500);
        } else {
            throw new Error(result.error || 'Failed to categorize email');
        }
    } catch (error) {
        console.error('Categorization error:', error);
        showAlert(`❌ ${error.message}`, 'danger');
    } finally {
        hideLoading();
        isLoading = false;
    }
}

async function extractActions(emailId) {
    if (isLoading) return;
    
    showLoading('Extracting action items...');
    isLoading = true;
    
    try {
        const response = await fetch(`/api/extract-actions/${emailId}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        });
        
        const result = await response.json();
        
        if (response.ok) {
            if (result.action_items && result.action_items[0] !== "No clear action items identified") {
                showActionItems(result.action_items);
            } else {
                showAlert('ℹ️ No specific action items found in this email', 'info');
            }
            // Reload to show updates
            setTimeout(() => {
                if (window.location.pathname.includes('/email/')) {
                    window.location.reload();
                }
            }, 1000);
        } else {
            throw new Error(result.error || 'Failed to extract action items');
        }
    } catch (error) {
        console.error('Action extraction error:', error);
        showAlert(`❌ ${error.message}`, 'danger');
    } finally {
        hideLoading();
        isLoading = false;
    }
}

async function draftReply(emailId) {
    if (isLoading) return;
    
    const userContext = prompt('Enter any additional context for the reply (optional):', '');
    if (userContext === null) return; // User cancelled
    
    const tone = prompt('Choose tone (professional/friendly/casual):', 'professional');
    if (tone === null) return; // User cancelled
    
    if (!['professional', 'friendly', 'casual'].includes(tone.toLowerCase())) {
        showAlert('Please choose: professional, friendly, or casual', 'warning');
        return;
    }
    
    showLoading('Drafting professional reply...');
    isLoading = true;
    
    try {
        const response = await fetch(`/api/draft-reply/${emailId}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                user_context: userContext,
                tone: tone.toLowerCase()
            })
        });
        
        const result = await response.json();
        
        if (response.ok) {
            showReplyDraft(result.reply_draft);
            // Reload to show the drafted reply
            setTimeout(() => {
                if (window.location.pathname.includes('/email/')) {
                    window.location.reload();
                }
            }, 1000);
        } else {
            throw new Error(result.error || 'Failed to draft reply');
        }
    } catch (error) {
        console.error('Reply drafting error:', error);
        showAlert(`❌ ${error.message}`, 'danger');
    } finally {
        hideLoading();
        isLoading = false;
    }
}

async function loadSampleEmails() {
    if (isLoading) return;
    
    showLoading('Loading sample emails...');
    isLoading = true;
    
    try {
        const response = await fetch('/api/load-sample-emails', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        });
        
        const result = await response.json();
        
        if (response.ok) {
            showAlert(`✅ ${result.message}`, 'success');
            setTimeout(() => {
                window.location.reload();
            }, 1000);
        } else {
            throw new Error(result.error || 'Failed to load sample emails');
        }
    } catch (error) {
        console.error('Load samples error:', error);
        showAlert(`❌ ${error.message}`, 'danger');
    } finally {
        hideLoading();
        isLoading = false;
    }
}

async function clearAllEmails() {
    if (!confirm('Are you sure you want to clear all emails? This cannot be undone.')) {
        return;
    }
    
    showLoading('Clearing all emails...');
    
    try {
        const response = await fetch('/api/clear-emails', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        });
        
        const result = await response.json();
        
        if (response.ok) {
            showAlert('✅ All emails cleared', 'success');
            setTimeout(() => {
                window.location.reload();
            }, 1000);
        } else {
            throw new Error(result.error || 'Failed to clear emails');
        }
    } catch (error) {
        console.error('Clear emails error:', error);
        showAlert(`❌ ${error.message}`, 'danger');
    } finally {
        hideLoading();
    }
}

async function processAllEmails() {
    if (!confirm('This will categorize all uncategorized emails. Continue?')) {
        return;
    }
    
    showLoading('Processing all emails... This may take a moment.');
    
    try {
        const emailsResponse = await fetch('/api/emails');
        const emails = await emailsResponse.json();
        
        let processed = 0;
        let errors = 0;
        
        for (const email of emails) {
            if (!email.category || email.category === 'None') {
                try {
                    await fetch(`/api/categorize/${email.id}`, { method: 'POST' });
                    processed++;
                } catch (e) {
                    errors++;
                }
                // Small delay to avoid rate limiting
                await new Promise(resolve => setTimeout(resolve, 500));
            }
        }
        
        hideLoading();
        showAlert(`✅ Processed ${processed} emails${errors > 0 ? `, ${errors} errors` : ''}`, 'success');
        setTimeout(() => {
            window.location.reload();
        }, 1500);
    } catch (error) {
        hideLoading();
        showAlert(`❌ Failed to process emails: ${error.message}`, 'danger');
    }
}

// Chat Functions
async function sendMessage() {
    if (isLoading) return;
    
    const input = document.getElementById('chat-input');
    const message = input.value.trim();
    
    if (!message) {
        showAlert('Please enter a message', 'warning');
        return;
    }
    
    addChatMessage('user', message);
    input.value = '';
    
    showLoading('AI is thinking...');
    isLoading = true;
    
    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ query: message })
        });
        
        const result = await response.json();
        
        if (response.ok) {
            addChatMessage('assistant', result.response);
        } else {
            throw new Error(result.error || 'Failed to get response');
        }
    } catch (error) {
        console.error('Chat error:', error);
        addChatMessage('assistant', `Sorry, I encountered an error: ${error.message}. Please try again.`);
    } finally {
        hideLoading();
        isLoading = false;
    }
}

function addChatMessage(role, content) {
    const chatMessages = document.getElementById('chat-messages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `chat-message ${role}-message`;
    
    const icon = role === 'user' ? 'fas fa-user' : 'fas fa-robot';
    const name = role === 'user' ? 'You' : 'Assistant';
    
    messageDiv.innerHTML = `
        <div class="d-flex align-items-start">
            <i class="${icon} me-2 mt-1 text-muted"></i>
            <div class="flex-grow-1">
                <strong>${name}:</strong>
                <div class="mt-1">${content.replace(/\n/g, '<br>')}</div>
            </div>
        </div>
    `;
    
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function quickQuestion(question) {
    document.getElementById('chat-input').value = question;
    sendMessage();
}

async function loadChatStats() {
    try {
        const response = await fetch('/api/stats');
        const stats = await response.json();
        
        const statsElement = document.getElementById('chat-stats');
        if (statsElement) {
            statsElement.innerHTML = `
                <div class="row text-center">
                    <div class="col-4">
                        <h5 class="text-primary mb-1">${stats.total_emails}</h5>
                        <small class="text-muted">Total</small>
                    </div>
                    <div class="col-4">
                        <h5 class="text-warning mb-1">${stats.unread_emails}</h5>
                        <small class="text-muted">Unread</small>
                    </div>
                    <div class="col-4">
                        <h5 class="text-danger mb-1">${stats.urgent_emails}</h5>
                        <small class="text-muted">Urgent</small>
                    </div>
                </div>
            `;
        }
    } catch (error) {
        console.error('Failed to load stats:', error);
    }
}

// Compose Email Functions
document.getElementById('composeForm')?.addEventListener('submit', async function(e) {
    e.preventDefault();
    await sendEmail();
});

async function sendEmail() {
    const sender = document.getElementById('sender').value;
    const subject = document.getElementById('subject').value;
    const body = document.getElementById('body').value;
    
    if (!sender || !subject || !body) {
        showAlert('Please fill in all required fields', 'warning');
        return;
    }
    
    showLoading('Sending email to inbox...');
    isLoading = true;
    
    try {
        const response = await fetch('/api/add-email', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                sender: sender,
                subject: subject,
                body: body
            })
        });
        
        const result = await response.json();
        
        if (response.ok) {
            showAlert('✅ Email sent to inbox successfully!', 'success');
            document.getElementById('composeForm').reset();
            document.getElementById('sender').value = 'you@example.com';
            
            // Optionally redirect to inbox
            setTimeout(() => {
                window.location.href = '/inbox';
            }, 2000);
        } else {
            throw new Error(result.error || 'Failed to send email');
        }
    } catch (error) {
        console.error('Send email error:', error);
        showAlert(`❌ ${error.message}`, 'danger');
    } finally {
        hideLoading();
        isLoading = false;
    }
}

// Email Templates
const templates = {
    meeting: {
        subject: 'Meeting Request: Project Discussion',
        body: `Dear Team,

I would like to schedule a meeting to discuss the upcoming project timeline and deliverables. 

Please let me know your availability for next week.

Best regards,
[Your Name]`
    },
    followup: {
        subject: 'Follow-up: Status Update Required',
        body: `Hello,

I'm following up on our previous discussion regarding the project milestones. 

Could you please provide a status update on your progress?

Looking forward to your response.

Best regards,
[Your Name]`
    },
    urgent: {
        subject: 'URGENT: Immediate Action Required',
        body: `URGENT ATTENTION REQUIRED

This matter requires immediate action. Please address the following as soon as possible:

1. [Specific action item 1]
2. [Specific action item 2]

Time is of the essence. Please confirm receipt and provide an update.

Thank you,
[Your Name]`
    },
    thankyou: {
        subject: 'Thank You for Your Assistance',
        body: `Dear [Name],

I wanted to express my sincere gratitude for your help with [specific matter]. 

Your support was invaluable and greatly appreciated.

Thank you again for your assistance.

Warm regards,
[Your Name]`
    }
};

function loadTemplate(templateName) {
    const template = templates[templateName];
    if (template) {
        document.getElementById('subject').value = template.subject;
        document.getElementById('body').value = template.body;
        showAlert(`Loaded ${templateName} template`, 'info');
    }
}

function loadRandomTemplate() {
    const templateNames = Object.keys(templates);
    const randomTemplate = templateNames[Math.floor(Math.random() * templateNames.length)];
    loadTemplate(randomTemplate);
}

// Utility Functions
function showActionItems(actionItems) {
    const itemsHTML = actionItems.map(item => 
        `<div class="mb-2 p-2 bg-light rounded">${item}</div>`
    ).join('');
    
    const modalHTML = `
        <div class="modal fade" id="actionItemsModal" tabindex="-1">
            <div class="modal-dialog modal-lg">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title"><i class="fas fa-tasks text-success"></i> Action Items Found</h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body">
                        ${itemsHTML}
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
                        <button type="button" class="btn btn-primary" onclick="copyActionItems()">Copy All</button>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    // Remove existing modal if any
    const existingModal = document.getElementById('actionItemsModal');
    if (existingModal) {
        existingModal.remove();
    }
    
    document.body.insertAdjacentHTML('beforeend', modalHTML);
    
    // Store action items for copying
    window.currentActionItems = actionItems.join('\n');
    
    const modal = new bootstrap.Modal(document.getElementById('actionItemsModal'));
    modal.show();
}

function copyActionItems() {
    if (window.currentActionItems) {
        navigator.clipboard.writeText(window.currentActionItems).then(() => {
            showAlert('Action items copied to clipboard!', 'success');
        }).catch(() => {
            showAlert('Failed to copy to clipboard', 'warning');
        });
    }
}

function showReplyDraft(replyDraft) {
    const modalHTML = `
        <div class="modal fade" id="replyDraftModal" tabindex="-1">
            <div class="modal-dialog modal-lg">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title"><i class="fas fa-reply text-success"></i> Drafted Reply</h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body">
                        <div class="p-3 bg-light rounded">
                            <pre style="white-space: pre-wrap; font-family: inherit;">${replyDraft}</pre>
                        </div>
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
                        <button type="button" class="btn btn-primary" onclick="copyToClipboard(\`${replyDraft.replace(/`/g, '\\`').replace(/\n/g, '\\n')}\`)">Copy to Clipboard</button>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    // Remove existing modal if any
    const existingModal = document.getElementById('replyDraftModal');
    if (existingModal) {
        existingModal.remove();
    }
    
    document.body.insertAdjacentHTML('beforeend', modalHTML);
    
    const modal = new bootstrap.Modal(document.getElementById('replyDraftModal'));
    modal.show();
}

function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        showAlert('Copied to clipboard!', 'success');
    }).catch(() => {
        showAlert('Failed to copy to clipboard', 'warning');
    });
}

function showAlert(message, type) {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
    alertDiv.style.cssText = `
        top: 20px;
        right: 20px;
        z-index: 9999;
        min-width: 300px;
    `;
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(alertDiv);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        if (alertDiv.parentNode) {
            alertDiv.remove();
        }
    }, 5000);
}

function showLoading(message = 'Processing...') {
    // Remove existing loading overlay
    hideLoading();
    
    const loadingDiv = document.createElement('div');
    loadingDiv.className = 'loading-overlay';
    loadingDiv.id = 'globalLoading';
    loadingDiv.innerHTML = `
        <div class="text-center">
            <div class="spinner-border text-primary mb-3" style="width: 3rem; height: 3rem;"></div>
            <h5>${message}</h5>
            <p class="text-muted">Please wait...</p>
        </div>
    `;
    
    document.body.appendChild(loadingDiv);
}

function hideLoading() {
    const loadingDiv = document.getElementById('globalLoading');
    if (loadingDiv) {
        loadingDiv.remove();
    }
}

// Keyboard shortcuts
document.addEventListener('keydown', function(e) {
    // Ctrl/Cmd + Enter to send message in chat
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
        if (window.location.pathname === '/chat') {
            sendMessage();
        }
    }
    
    // Escape to close modals
    if (e.key === 'Escape') {
        hideLoading();
    }
});