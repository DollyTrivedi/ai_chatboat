const API_BASE = '/api/v1';

let currentConversationId = null;
let isLoading = false;

// DOM Elements
const chatForm = document.getElementById('chatForm');
const messageInput = document.getElementById('messageInput');
const sendButton = document.getElementById('sendButton');
const chatMessages = document.getElementById('chatMessages');
const conversationsList = document.getElementById('conversationsList');
const newChatBtn = document.getElementById('newChatBtn');
const clearHistoryBtn = document.getElementById('clearHistoryBtn');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    loadConversations();
    setupEventListeners();
    autoResizeTextarea();
});

// Event Listeners
function setupEventListeners() {
    chatForm.addEventListener('submit', handleSubmit);
    newChatBtn.addEventListener('click', startNewChat);
    clearHistoryBtn.addEventListener('click', clearHistory);
    
    // Auto-resize textarea
    messageInput.addEventListener('input', autoResizeTextarea);
    
    // Allow Enter to submit, Shift+Enter for new line
    messageInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            if (!isLoading) {
                handleSubmit(e);
            }
        }
    });
}

// Auto-resize textarea
function autoResizeTextarea() {
    messageInput.style.height = 'auto';
    messageInput.style.height = Math.min(messageInput.scrollHeight, 200) + 'px';
}

// Handle form submission
async function handleSubmit(e) {
    e.preventDefault();
    
    const message = messageInput.value.trim();
    if (!message || isLoading) return;
    
    // Clear input
    messageInput.value = '';
    autoResizeTextarea();
    
    // Remove welcome message
    const welcomeMsg = chatMessages.querySelector('.welcome-message');
    if (welcomeMsg) {
        welcomeMsg.remove();
    }
    
    // Add user message
    addMessage('user', message);
    
    // Show loading indicator
    showLoadingIndicator();
    
    // Disable input
    setLoading(true);
    
    try {
        const response = await fetch(`${API_BASE}/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                message: message,
                conversation_id: currentConversationId
            })
        });
        
        if (!response.ok) {
            throw new Error('Failed to get response');
        }
        
        const data = await response.json();
        
        // Update conversation ID
        if (!currentConversationId) {
            currentConversationId = data.conversation_id;
            loadConversations();
        }
        
        // Remove loading indicator
        removeLoadingIndicator();
        
        // Add assistant message
        addMessage('assistant', data.response);
        
        // Reload conversations to update the list
        loadConversations();
        
    } catch (error) {
        console.error('Error:', error);
        removeLoadingIndicator();
        addMessage('assistant', 'Sorry, I encountered an error. Please try again.');
    } finally {
        setLoading(false);
    }
}

// Add message to chat
function addMessage(role, content) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}`;
    
    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.textContent = role === 'user' ? 'U' : 'AI';
    
    const messageContent = document.createElement('div');
    messageContent.className = 'message-content';
    messageContent.textContent = content;
    
    messageDiv.appendChild(avatar);
    messageDiv.appendChild(messageContent);
    
    chatMessages.appendChild(messageDiv);
    scrollToBottom();
}

// Show loading indicator
function showLoadingIndicator() {
    const loadingDiv = document.createElement('div');
    loadingDiv.className = 'message assistant';
    loadingDiv.id = 'loadingIndicator';
    
    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.textContent = 'AI';
    
    const content = document.createElement('div');
    content.className = 'message-content';
    content.innerHTML = '<div class="typing-indicator"><div class="typing-dot"></div><div class="typing-dot"></div><div class="typing-dot"></div></div>';
    
    loadingDiv.appendChild(avatar);
    loadingDiv.appendChild(content);
    
    chatMessages.appendChild(loadingDiv);
    scrollToBottom();
}

// Remove loading indicator
function removeLoadingIndicator() {
    const loadingIndicator = document.getElementById('loadingIndicator');
    if (loadingIndicator) {
        loadingIndicator.remove();
    }
}

// Set loading state
function setLoading(loading) {
    isLoading = loading;
    sendButton.disabled = loading;
    messageInput.disabled = loading;
}

// Scroll to bottom
function scrollToBottom() {
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Load conversations
async function loadConversations() {
    try {
        const response = await fetch(`${API_BASE}/conversations`);
        if (!response.ok) throw new Error('Failed to load conversations');
        
        const conversations = await response.json();
        renderConversations(conversations);
    } catch (error) {
        console.error('Error loading conversations:', error);
    }
}

// Render conversations list
function renderConversations(conversations) {
    conversationsList.innerHTML = '';
    
    if (conversations.length === 0) {
        const emptyDiv = document.createElement('div');
        emptyDiv.className = 'empty-conversations';
        emptyDiv.textContent = 'No conversations yet';
        emptyDiv.style.padding = '12px';
        emptyDiv.style.color = 'var(--text-secondary)';
        emptyDiv.style.fontSize = '14px';
        emptyDiv.style.textAlign = 'center';
        conversationsList.appendChild(emptyDiv);
        return;
    }
    
    conversations.forEach(conv => {
        const convItem = document.createElement('div');
        convItem.className = 'conversation-item';
        if (conv.id === currentConversationId) {
            convItem.classList.add('active');
        }
        
        const title = document.createElement('div');
        title.className = 'conversation-title';
        title.textContent = conv.title || 'New Conversation';
        title.title = conv.title || 'New Conversation';
        
        const actions = document.createElement('div');
        actions.className = 'conversation-actions';
        
        const deleteBtn = document.createElement('button');
        deleteBtn.className = 'conversation-action-btn';
        deleteBtn.innerHTML = '<svg width="16" height="16" viewBox="0 0 16 16" fill="none"><path d="M12 4L4 12M4 4L12 12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>';
        deleteBtn.onclick = (e) => {
            e.stopPropagation();
            deleteConversation(conv.id);
        };
        
        actions.appendChild(deleteBtn);
        
        convItem.appendChild(title);
        convItem.appendChild(actions);
        
        convItem.onclick = () => loadConversation(conv.id);
        
        conversationsList.appendChild(convItem);
    });
}

// Load a specific conversation
async function loadConversation(conversationId) {
    try {
        const response = await fetch(`${API_BASE}/conversations/${conversationId}`);
        if (!response.ok) throw new Error('Failed to load conversation');
        
        const conversation = await response.json();
        currentConversationId = conversation.id;
        
        // Clear chat messages
        chatMessages.innerHTML = '';
        
        // Add all messages
        conversation.messages.forEach(msg => {
            addMessage(msg.role, msg.content);
        });
        
        // Reload conversations to update active state
        loadConversations();
        
    } catch (error) {
        console.error('Error loading conversation:', error);
    }
}

// Start new chat
function startNewChat() {
    currentConversationId = null;
    chatMessages.innerHTML = '<div class="welcome-message"><h1>How can I help you today?</h1></div>';
    loadConversations();
}

// Delete conversation
async function deleteConversation(conversationId) {
    if (!confirm('Are you sure you want to delete this conversation?')) {
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/conversations/${conversationId}`, {
            method: 'DELETE'
        });
        
        if (!response.ok) throw new Error('Failed to delete conversation');
        
        // If deleted conversation was current, start new chat
        if (conversationId === currentConversationId) {
            startNewChat();
        } else {
            loadConversations();
        }
    } catch (error) {
        console.error('Error deleting conversation:', error);
        alert('Failed to delete conversation');
    }
}

// Clear all history
async function clearHistory() {
    if (!confirm('Are you sure you want to clear all conversation history? This cannot be undone.')) {
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/conversations`);
        if (!response.ok) throw new Error('Failed to load conversations');
        
        const conversations = await response.json();
        
        // Delete all conversations
        for (const conv of conversations) {
            await fetch(`${API_BASE}/conversations/${conv.id}`, {
                method: 'DELETE'
            });
        }
        
        startNewChat();
    } catch (error) {
        console.error('Error clearing history:', error);
        alert('Failed to clear history');
    }
}

