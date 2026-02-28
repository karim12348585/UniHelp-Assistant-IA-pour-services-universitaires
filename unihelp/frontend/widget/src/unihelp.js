/**
 * UniHelp - Embeddable Chat Widget
 * 
 * A lightweight, customizable chat widget for university services.
 * Can be embedded in any website with custom theming.
 * 
 * Usage:
 * <script src="unihelp.js"></script>
 * <script>
 *   UniHelp.init({
 *     apiEndpoint: 'http://localhost:8000',
 *     primaryColor: '#003366',
 *     title: 'UniHelp',
 *     language: 'fr'
 *   });
 * </script>
 */

(function() {
  'use strict';

  // Default configuration
  const defaultConfig = {
    apiEndpoint: 'http://localhost:8000',
    primaryColor: '#2563eb',
    secondaryColor: '#1e40af',
    title: 'UniHelp',
    subtitle: 'Assistant Universitaire',
    language: 'fr',
    position: 'right', // 'left' or 'right'
    welcomeMessage: null,
    placeholder: null,
    widgetSize: 'normal' // 'small', 'normal', 'large'
  };

  // State
  let config = { ...defaultConfig };
  let conversationHistory = [];
  let isOpen = false;
  let isLoading = false;
  let studentInfo = null;

  // Translations
  const translations = {
    fr: {
      welcomeMessage: "Bonjour ! 👋 Je suis UniHelp, votre assistant universitaire. Comment puis-je vous aider ?",
      placeholder: "Posez votre question...",
      sending: "Envoi...",
      error: "Désolé, une erreur s'est produite. Veuillez réessayer.",
      generateEmail: "Générer un email",
      copyEmail: "Copier",
      copied: "Copié !",
      suggestedActions: "Actions suggérées",
      sources: "Sources",
      confidence: {
        high: "Fiabilité haute",
        medium: "Fiabilité moyenne",
        low: "Fiabilité basse"
      },
      emailForm: {
        title: "Générer un email professionnel",
        firstName: "Prénom",
        lastName: "Nom",
        email: "Email",
        studentId: "Matricule",
        field: "Filière",
        level: "Niveau",
        details: "Détails supplémentaires",
        generate: "Générer",
        cancel: "Annuler"
      }
    },
    en: {
      welcomeMessage: "Hello! 👋 I'm UniHelp, your university assistant. How can I help you?",
      placeholder: "Ask your question...",
      sending: "Sending...",
      error: "Sorry, an error occurred. Please try again.",
      generateEmail: "Generate email",
      copyEmail: "Copy",
      copied: "Copied!",
      suggestedActions: "Suggested actions",
      sources: "Sources",
      confidence: {
        high: "High confidence",
        medium: "Medium confidence",
        low: "Low confidence"
      },
      emailForm: {
        title: "Generate professional email",
        firstName: "First name",
        lastName: "Last name",
        email: "Email",
        studentId: "Student ID",
        field: "Field of study",
        level: "Level",
        details: "Additional details",
        generate: "Generate",
        cancel: "Cancel"
      }
    }
  };

  // Get translation
  function t(key) {
    const lang = config.language || 'fr';
    const keys = key.split('.');
    let value = translations[lang];
    
    for (const k of keys) {
      value = value?.[k];
    }
    
    return value || key;
  }

  // Create widget HTML
  function createWidget() {
    const widget = document.createElement('div');
    widget.id = 'unihelp-widget';
    widget.innerHTML = `
      <style>
        ${getStyles()}
      </style>
      
      <!-- Chat Toggle Button -->
      <button id="unihelp-toggle" class="unihelp-toggle" aria-label="Open chat">
        <svg class="unihelp-icon-chat" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path>
        </svg>
        <svg class="unihelp-icon-close" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <line x1="18" y1="6" x2="6" y2="18"></line>
          <line x1="6" y1="6" x2="18" y2="18"></line>
        </svg>
      </button>
      
      <!-- Chat Window -->
      <div id="unihelp-chat" class="unihelp-chat">
        <!-- Header -->
        <div class="unihelp-header">
          <div class="unihelp-header-info">
            <div class="unihelp-avatar">🎓</div>
            <div>
              <div class="unihelp-title">${config.title}</div>
              <div class="unihelp-subtitle">${config.subtitle}</div>
            </div>
          </div>
          <button class="unihelp-minimize" aria-label="Minimize">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="5" y1="12" x2="19" y2="12"></line>
            </svg>
          </button>
        </div>
        
        <!-- Messages -->
        <div id="unihelp-messages" class="unihelp-messages"></div>
        
        <!-- Input -->
        <div class="unihelp-input-container">
          <textarea 
            id="unihelp-input" 
            class="unihelp-input" 
            placeholder="${config.placeholder || t('placeholder')}"
            rows="1"
          ></textarea>
          <button id="unihelp-send" class="unihelp-send" aria-label="Send">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="22" y1="2" x2="11" y2="13"></line>
              <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
            </svg>
          </button>
        </div>
      </div>
      
      <!-- Email Form Modal -->
      <div id="unihelp-email-modal" class="unihelp-modal">
        <div class="unihelp-modal-content">
          <h3>${t('emailForm.title')}</h3>
          <form id="unihelp-email-form">
            <div class="unihelp-form-row">
              <input type="text" name="prenom" placeholder="${t('emailForm.firstName')}" required>
              <input type="text" name="nom" placeholder="${t('emailForm.lastName')}" required>
            </div>
            <input type="email" name="email" placeholder="${t('emailForm.email')}" required>
            <div class="unihelp-form-row">
              <input type="text" name="matricule" placeholder="${t('emailForm.studentId')}">
              <input type="text" name="filiere" placeholder="${t('emailForm.field')}">
            </div>
            <input type="text" name="niveau" placeholder="${t('emailForm.level')}">
            <textarea name="additional_details" placeholder="${t('emailForm.details')}" rows="3"></textarea>
            <input type="hidden" name="email_type" id="unihelp-email-type">
            <div class="unihelp-form-actions">
              <button type="button" class="unihelp-btn-cancel">${t('emailForm.cancel')}</button>
              <button type="submit" class="unihelp-btn-primary">${t('emailForm.generate')}</button>
            </div>
          </form>
        </div>
      </div>
    `;
    
    document.body.appendChild(widget);
    
    // Add welcome message
    setTimeout(() => {
      addMessage('assistant', config.welcomeMessage || t('welcomeMessage'));
    }, 500);
    
    // Bind events
    bindEvents();
  }

  // Get CSS styles
  function getStyles() {
    const sizes = {
      small: { width: '320px', height: '450px' },
      normal: { width: '380px', height: '550px' },
      large: { width: '420px', height: '650px' }
    };
    
    const size = sizes[config.widgetSize] || sizes.normal;
    const position = config.position === 'left' ? 'left: 20px' : 'right: 20px';
    
    return `
      #unihelp-widget {
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
        font-size: 14px;
        line-height: 1.5;
        --primary: ${config.primaryColor};
        --secondary: ${config.secondaryColor};
      }
      
      .unihelp-toggle {
        position: fixed;
        bottom: 20px;
        ${position};
        width: 60px;
        height: 60px;
        border-radius: 50%;
        background: var(--primary);
        color: white;
        border: none;
        cursor: pointer;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        z-index: 10000;
        transition: transform 0.3s, background 0.3s;
        display: flex;
        align-items: center;
        justify-content: center;
      }
      
      .unihelp-toggle:hover {
        transform: scale(1.1);
        background: var(--secondary);
      }
      
      .unihelp-toggle svg {
        width: 28px;
        height: 28px;
      }
      
      .unihelp-toggle .unihelp-icon-close {
        display: none;
      }
      
      .unihelp-toggle.open .unihelp-icon-chat {
        display: none;
      }
      
      .unihelp-toggle.open .unihelp-icon-close {
        display: block;
      }
      
      .unihelp-chat {
        position: fixed;
        bottom: 90px;
        ${position};
        width: ${size.width};
        height: ${size.height};
        background: white;
        border-radius: 16px;
        box-shadow: 0 10px 40px rgba(0,0,0,0.15);
        z-index: 10000;
        display: none;
        flex-direction: column;
        overflow: hidden;
      }
      
      .unihelp-chat.open {
        display: flex;
        animation: unihelp-slideUp 0.3s ease;
      }
      
      @keyframes unihelp-slideUp {
        from {
          opacity: 0;
          transform: translateY(20px);
        }
        to {
          opacity: 1;
          transform: translateY(0);
        }
      }
      
      .unihelp-header {
        background: linear-gradient(135deg, var(--primary), var(--secondary));
        color: white;
        padding: 16px;
        display: flex;
        align-items: center;
        justify-content: space-between;
      }
      
      .unihelp-header-info {
        display: flex;
        align-items: center;
        gap: 12px;
      }
      
      .unihelp-avatar {
        width: 40px;
        height: 40px;
        background: rgba(255,255,255,0.2);
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 20px;
      }
      
      .unihelp-title {
        font-weight: 600;
        font-size: 16px;
      }
      
      .unihelp-subtitle {
        font-size: 12px;
        opacity: 0.9;
      }
      
      .unihelp-minimize {
        background: none;
        border: none;
        color: white;
        cursor: pointer;
        padding: 4px;
        opacity: 0.8;
        transition: opacity 0.2s;
      }
      
      .unihelp-minimize:hover {
        opacity: 1;
      }
      
      .unihelp-minimize svg {
        width: 20px;
        height: 20px;
      }
      
      .unihelp-messages {
        flex: 1;
        overflow-y: auto;
        padding: 16px;
        display: flex;
        flex-direction: column;
        gap: 12px;
      }
      
      .unihelp-message {
        max-width: 85%;
        padding: 12px 16px;
        border-radius: 16px;
        animation: unihelp-fadeIn 0.3s ease;
      }
      
      @keyframes unihelp-fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
      }
      
      .unihelp-message.user {
        background: var(--primary);
        color: white;
        align-self: flex-end;
        border-bottom-right-radius: 4px;
      }
      
      .unihelp-message.assistant {
        background: #f1f3f4;
        color: #333;
        align-self: flex-start;
        border-bottom-left-radius: 4px;
      }
      
      .unihelp-message-content {
        word-wrap: break-word;
      }
      
      .unihelp-message-content p {
        margin: 0 0 8px 0;
      }
      
      .unihelp-message-content p:last-child {
        margin-bottom: 0;
      }
      
      .unihelp-sources {
        margin-top: 8px;
        padding-top: 8px;
        border-top: 1px solid rgba(0,0,0,0.1);
        font-size: 12px;
        color: #666;
      }
      
      .unihelp-sources-title {
        font-weight: 600;
        margin-bottom: 4px;
      }
      
      .unihelp-source-item {
        padding: 4px 8px;
        background: rgba(0,0,0,0.05);
        border-radius: 4px;
        margin: 4px 0;
      }
      
      .unihelp-confidence {
        display: inline-flex;
        align-items: center;
        gap: 4px;
        font-size: 11px;
        padding: 2px 8px;
        border-radius: 12px;
        margin-top: 8px;
      }
      
      .unihelp-confidence.high {
        background: #d4edda;
        color: #155724;
      }
      
      .unihelp-confidence.medium {
        background: #fff3cd;
        color: #856404;
      }
      
      .unihelp-confidence.low {
        background: #f8d7da;
        color: #721c24;
      }
      
      .unihelp-actions {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        margin-top: 12px;
      }
      
      .unihelp-action-btn {
        padding: 6px 12px;
        background: white;
        border: 1px solid var(--primary);
        color: var(--primary);
        border-radius: 20px;
        cursor: pointer;
        font-size: 12px;
        transition: all 0.2s;
      }
      
      .unihelp-action-btn:hover {
        background: var(--primary);
        color: white;
      }
      
      .unihelp-email-preview {
        background: white;
        border: 1px solid #ddd;
        border-radius: 8px;
        padding: 12px;
        margin-top: 8px;
        font-size: 13px;
      }
      
      .unihelp-email-subject {
        font-weight: 600;
        margin-bottom: 8px;
        padding-bottom: 8px;
        border-bottom: 1px solid #eee;
      }
      
      .unihelp-email-body {
        white-space: pre-wrap;
        color: #333;
      }
      
      .unihelp-email-actions {
        display: flex;
        gap: 8px;
        margin-top: 8px;
      }
      
      .unihelp-typing {
        display: flex;
        gap: 4px;
        padding: 4px;
      }
      
      .unihelp-typing-dot {
        width: 8px;
        height: 8px;
        background: #999;
        border-radius: 50%;
        animation: unihelp-bounce 1.4s infinite ease-in-out;
      }
      
      .unihelp-typing-dot:nth-child(1) { animation-delay: -0.32s; }
      .unihelp-typing-dot:nth-child(2) { animation-delay: -0.16s; }
      
      @keyframes unihelp-bounce {
        0%, 80%, 100% { transform: scale(0); }
        40% { transform: scale(1); }
      }
      
      .unihelp-input-container {
        padding: 12px;
        border-top: 1px solid #eee;
        display: flex;
        gap: 8px;
        align-items: flex-end;
      }
      
      .unihelp-input {
        flex: 1;
        padding: 12px 16px;
        border: 1px solid #ddd;
        border-radius: 24px;
        resize: none;
        outline: none;
        font-family: inherit;
        font-size: 14px;
        max-height: 120px;
        transition: border-color 0.2s;
      }
      
      .unihelp-input:focus {
        border-color: var(--primary);
      }
      
      .unihelp-send {
        width: 44px;
        height: 44px;
        background: var(--primary);
        border: none;
        border-radius: 50%;
        color: white;
        cursor: pointer;
        display: flex;
        align-items: center;
        justify-content: center;
        transition: background 0.2s, transform 0.2s;
      }
      
      .unihelp-send:hover {
        background: var(--secondary);
        transform: scale(1.05);
      }
      
      .unihelp-send:disabled {
        background: #ccc;
        cursor: not-allowed;
        transform: none;
      }
      
      .unihelp-send svg {
        width: 20px;
        height: 20px;
      }
      
      /* Modal */
      .unihelp-modal {
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: rgba(0,0,0,0.5);
        display: none;
        align-items: center;
        justify-content: center;
        z-index: 10001;
      }
      
      .unihelp-modal.open {
        display: flex;
      }
      
      .unihelp-modal-content {
        background: white;
        padding: 24px;
        border-radius: 12px;
        width: 90%;
        max-width: 400px;
        max-height: 90vh;
        overflow-y: auto;
      }
      
      .unihelp-modal-content h3 {
        margin: 0 0 16px 0;
        color: var(--primary);
      }
      
      .unihelp-modal-content input,
      .unihelp-modal-content textarea {
        width: 100%;
        padding: 10px 12px;
        border: 1px solid #ddd;
        border-radius: 8px;
        margin-bottom: 12px;
        font-family: inherit;
        font-size: 14px;
        box-sizing: border-box;
      }
      
      .unihelp-modal-content input:focus,
      .unihelp-modal-content textarea:focus {
        outline: none;
        border-color: var(--primary);
      }
      
      .unihelp-form-row {
        display: flex;
        gap: 12px;
      }
      
      .unihelp-form-row input {
        flex: 1;
      }
      
      .unihelp-form-actions {
        display: flex;
        gap: 12px;
        justify-content: flex-end;
        margin-top: 8px;
      }
      
      .unihelp-btn-cancel {
        padding: 10px 20px;
        background: #f1f1f1;
        border: none;
        border-radius: 8px;
        cursor: pointer;
        font-size: 14px;
      }
      
      .unihelp-btn-primary {
        padding: 10px 20px;
        background: var(--primary);
        color: white;
        border: none;
        border-radius: 8px;
        cursor: pointer;
        font-size: 14px;
      }
      
      .unihelp-btn-primary:hover {
        background: var(--secondary);
      }
      
      /* Responsive */
      @media (max-width: 480px) {
        .unihelp-chat {
          width: calc(100% - 20px);
          height: calc(100% - 100px);
          bottom: 80px;
          left: 10px;
          right: 10px;
        }
        
        .unihelp-toggle {
          width: 50px;
          height: 50px;
        }
      }
    `;
  }

  // Bind event handlers
  function bindEvents() {
    const toggle = document.getElementById('unihelp-toggle');
    const chat = document.getElementById('unihelp-chat');
    const minimize = document.querySelector('.unihelp-minimize');
    const input = document.getElementById('unihelp-input');
    const sendBtn = document.getElementById('unihelp-send');
    const emailModal = document.getElementById('unihelp-email-modal');
    const emailForm = document.getElementById('unihelp-email-form');
    const cancelBtn = document.querySelector('.unihelp-btn-cancel');
    
    // Toggle chat
    toggle.addEventListener('click', () => {
      isOpen = !isOpen;
      toggle.classList.toggle('open', isOpen);
      chat.classList.toggle('open', isOpen);
      
      if (isOpen) {
        input.focus();
      }
    });
    
    // Minimize
    minimize.addEventListener('click', () => {
      isOpen = false;
      toggle.classList.remove('open');
      chat.classList.remove('open');
    });
    
    // Send message
    sendBtn.addEventListener('click', sendMessage);
    
    input.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
      }
    });
    
    // Auto-resize textarea
    input.addEventListener('input', () => {
      input.style.height = 'auto';
      input.style.height = Math.min(input.scrollHeight, 120) + 'px';
    });
    
    // Email form
    cancelBtn.addEventListener('click', () => {
      emailModal.classList.remove('open');
    });
    
    emailForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      await generateEmail(new FormData(emailForm));
      emailModal.classList.remove('open');
    });
    
    // Close modal on backdrop click
    emailModal.addEventListener('click', (e) => {
      if (e.target === emailModal) {
        emailModal.classList.remove('open');
      }
    });
  }

  // Add message to chat
  function addMessage(role, content, extra = {}) {
    const messages = document.getElementById('unihelp-messages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `unihelp-message ${role}`;
    
    let html = `<div class="unihelp-message-content">${formatContent(content)}</div>`;
    
    // Add confidence indicator
    if (extra.confidence && role === 'assistant') {
      html += `
        <div class="unihelp-confidence ${extra.confidence}">
          ${getConfidenceIcon(extra.confidence)} ${t(`confidence.${extra.confidence}`)}
        </div>
      `;
    }
    
    // Add sources
    if (extra.sources && extra.sources.length > 0) {
      html += `
        <div class="unihelp-sources">
          <div class="unihelp-sources-title">📚 ${t('sources')}</div>
          ${extra.sources.map(s => `
            <div class="unihelp-source-item">${s.title}</div>
          `).join('')}
        </div>
      `;
    }
    
    // Add suggested actions
    if (extra.suggestedActions && extra.suggestedActions.length > 0) {
      html += `
        <div class="unihelp-actions">
          ${extra.suggestedActions.map(action => `
            <button class="unihelp-action-btn" onclick="UniHelp.handleAction('${escapeHtml(action)}')">${action}</button>
          `).join('')}
        </div>
      `;
    }
    
    // Add email generation button
    if (extra.emailAvailable && extra.emailType) {
      html += `
        <div class="unihelp-actions">
          <button class="unihelp-action-btn" onclick="UniHelp.showEmailForm('${extra.emailType}')">
            ✉️ ${t('generateEmail')}
          </button>
        </div>
      `;
    }
    
    messageDiv.innerHTML = html;
    messages.appendChild(messageDiv);
    messages.scrollTop = messages.scrollHeight;
    
    // Store in history
    conversationHistory.push({ role, content });
  }

  // Add typing indicator
  function showTyping() {
    const messages = document.getElementById('unihelp-messages');
    const typingDiv = document.createElement('div');
    typingDiv.id = 'unihelp-typing';
    typingDiv.className = 'unihelp-message assistant';
    typingDiv.innerHTML = `
      <div class="unihelp-typing">
        <div class="unihelp-typing-dot"></div>
        <div class="unihelp-typing-dot"></div>
        <div class="unihelp-typing-dot"></div>
      </div>
    `;
    messages.appendChild(typingDiv);
    messages.scrollTop = messages.scrollHeight;
  }

  function hideTyping() {
    const typing = document.getElementById('unihelp-typing');
    if (typing) typing.remove();
  }

  // Send message to API
  async function sendMessage() {
    const input = document.getElementById('unihelp-input');
    const message = input.value.trim();
    
    if (!message || isLoading) return;
    
    // Add user message
    addMessage('user', message);
    input.value = '';
    input.style.height = 'auto';
    
    // Show typing indicator
    isLoading = true;
    showTyping();
    
    try {
      const response = await fetch(`${config.apiEndpoint}/api/v1/chat/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: message,
          conversation_history: conversationHistory.slice(-6).map(m => ({
            role: m.role,
            content: m.content
          })),
          language: config.language
        })
      });
      
      if (!response.ok) throw new Error('API error');
      
      const data = await response.json();
      
      hideTyping();
      
      addMessage('assistant', data.answer, {
        confidence: data.confidence,
        sources: data.sources,
        suggestedActions: data.suggested_actions,
        emailAvailable: data.email_available,
        emailType: data.email_type
      });
      
    } catch (error) {
      console.error('UniHelp error:', error);
      hideTyping();
      addMessage('assistant', t('error'));
    }
    
    isLoading = false;
  }

  // Handle action button click
  function handleAction(action) {
    const input = document.getElementById('unihelp-input');
    input.value = action;
    input.focus();
  }

  // Show email form
  function showEmailForm(emailType) {
    document.getElementById('unihelp-email-type').value = emailType;
    document.getElementById('unihelp-email-modal').classList.add('open');
  }

  // Generate email
  async function generateEmail(formData) {
    const data = Object.fromEntries(formData);
    
    showTyping();
    
    try {
      const response = await fetch(`${config.apiEndpoint}/api/v1/chat/generate-email`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          email_type: data.email_type,
          student_info: {
            nom: data.nom,
            prenom: data.prenom,
            email: data.email,
            matricule: data.matricule,
            filiere: data.filiere,
            niveau: data.niveau
          },
          additional_details: data.additional_details,
          language: config.language
        })
      });
      
      if (!response.ok) throw new Error('API error');
      
      const emailData = await response.json();
      
      hideTyping();
      
      // Show email preview
      addEmailPreview(emailData);
      
    } catch (error) {
      console.error('Email generation error:', error);
      hideTyping();
      addMessage('assistant', t('error'));
    }
  }

  // Add email preview
  function addEmailPreview(emailData) {
    const messages = document.getElementById('unihelp-messages');
    const messageDiv = document.createElement('div');
    messageDiv.className = 'unihelp-message assistant';
    
    messageDiv.innerHTML = `
      <div class="unihelp-message-content">✉️ Email généré avec succès :</div>
      <div class="unihelp-email-preview">
        <div class="unihelp-email-subject"><strong>Objet:</strong> ${escapeHtml(emailData.subject)}</div>
        <div class="unihelp-email-body">${escapeHtml(emailData.body)}</div>
        <div class="unihelp-email-actions">
          <button class="unihelp-action-btn" onclick="UniHelp.copyEmail(\`${escapeForAttr(emailData.body)}\`)">
            📋 ${t('copyEmail')}
          </button>
        </div>
      </div>
      ${emailData.attachments_needed.length > 0 ? `
        <div class="unihelp-sources">
          <div class="unihelp-sources-title">📎 Pièces jointes suggérées:</div>
          ${emailData.attachments_needed.map(a => `<div class="unihelp-source-item">${escapeHtml(a)}</div>`).join('')}
        </div>
      ` : ''}
    `;
    
    messages.appendChild(messageDiv);
    messages.scrollTop = messages.scrollHeight;
  }

  // Copy email to clipboard
  async function copyEmail(text) {
    try {
      await navigator.clipboard.writeText(text);
      alert(t('copied'));
    } catch (err) {
      console.error('Copy failed:', err);
    }
  }

  // Helper functions
  function formatContent(content) {
    let html = content;
    // Code blocks
    html = html.replace(/```(\w*)\n([\s\S]*?)```/g, '<pre><code>$2</code></pre>');
    // Inline code
    html = html.replace(/`([^`]+)`/g, '<code style="background:rgba(0,0,0,.06);padding:1px 5px;border-radius:4px;font-size:0.85em;">$1</code>');
    // Headers
    html = html.replace(/^### (.+)$/gm, '<strong style="display:block;margin:8px 0 4px;">$1</strong>');
    html = html.replace(/^## (.+)$/gm, '<strong style="display:block;margin:8px 0 4px;font-size:1.02em;">$1</strong>');
    // Bold & italic
    html = html.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
    html = html.replace(/\*(.+?)\*/g, '<em>$1</em>');
    // Unordered lists
    html = html.replace(/^[\-\*] (.+)$/gm, '<li style="margin-left:16px;margin-bottom:2px;">$1</li>');
    // Ordered lists
    html = html.replace(/^\d+\.\s(.+)$/gm, '<li style="margin-left:16px;margin-bottom:2px;list-style:decimal;">$1</li>');
    // Source tags [Document Name]
    html = html.replace(/\[([A-ZÀ-Ÿa-zà-ÿ][^\[\]]{2,60})\](?!\()/g, '<span style="display:inline-block;background:rgba(0,51,102,.08);color:#003366;padding:1px 8px;border-radius:12px;font-size:0.78em;font-weight:600;margin:1px 0;">📄 $1</span>');
    // Paragraphs
    html = html.replace(/\n{2,}/g, '</p><p>');
    html = html.replace(/\n/g, '<br>');
    return html;
  }

  function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
  }

  function escapeForAttr(text) {
    return text.replace(/`/g, '\\`').replace(/\$/g, '\\$');
  }

  function getConfidenceIcon(level) {
    const icons = {
      high: '✓',
      medium: '~',
      low: '?'
    };
    return icons[level] || '';
  }

  // Public API
  window.UniHelp = {
    init: function(userConfig = {}) {
      config = { ...defaultConfig, ...userConfig };
      
      if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', createWidget);
      } else {
        createWidget();
      }
    },
    
    handleAction: handleAction,
    showEmailForm: showEmailForm,
    copyEmail: copyEmail,
    
    open: function() {
      isOpen = true;
      document.getElementById('unihelp-toggle').classList.add('open');
      document.getElementById('unihelp-chat').classList.add('open');
    },
    
    close: function() {
      isOpen = false;
      document.getElementById('unihelp-toggle').classList.remove('open');
      document.getElementById('unihelp-chat').classList.remove('open');
    },
    
    sendMessage: function(message) {
      document.getElementById('unihelp-input').value = message;
      sendMessage();
    }
  };
})();
