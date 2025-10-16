from fastapi import APIRouter, Depends
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from src.app.database.db import get_db
from src.app.database.load_bd_profiles import get_all_profiles

web_router = APIRouter(prefix="/web", tags=["web"])

def generate_profile_data(profiles):
    """Gera dados dos perfis com cores padronizadas"""
    default_colors = ['00fff2', '7700ff', 'ff00d4', 'ff0066', 'a6ff00', '00ff88', '9d00ff', 'ff3864']
    
    profile_data = []
    profile_colors = {}
    
    for i, profile in enumerate(profiles):
        color = default_colors[i % len(default_colors)]
        profile_colors[profile.nome.lower()] = color
        profile_data.append({
            "nome": profile.nome,
            "color": color
        })
    
    return profile_data, profile_colors

@web_router.get("/", response_class=HTMLResponse)
def get_chat_page(db: Session = Depends(get_db)):
    profiles = get_all_profiles(db)
    profile_data, profile_colors = generate_profile_data(profiles)
    
    profile_options_html = ""
    for profile_info in profile_data:
        profile_options_html += f'''
            <div class="sidebar-item profile-option" onclick="selectProfile('{profile_info['nome'].lower()}')">
                <img src="https://ui-avatars.com/api/?name={profile_info['nome']}&background=404040&color=ffffff&size=32" alt="{profile_info['nome']}">
                <span>{profile_info['nome']}</span>
            </div>'''
    
    profile_colors_js = str(profile_colors).replace("'", '"')
    
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Digital Twin Chat</title>
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
        <style>
            :root {
                --text-primary: #ECECF1;
                --text-secondary: #7F7F7F;
                --background-primary: #343541;
                --background-secondary: #202123;
                --background-hover: #2A2B32;
                --border-color: #4E4F60;
                --button-primary: #40414F;
                --chat-background: #343541;
                --message-user-bg: #343541;
                --message-bot-bg: #444654;
            }

            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
                font-family: 'Inter', sans-serif;
            }

            body {
                background: var(--background-primary);
                color: var(--text-primary);
            }

            .app-container {
                display: flex;
                height: 100vh;
            }

            .sidebar {
                width: 260px;
                background: var(--background-secondary);
                display: flex;
                flex-direction: column;
                height: 100vh;
            }

            .sidebar-header {
                padding: 12px;
                border-bottom: 1px solid var(--border-color);
            }

            .new-chat-btn {
                width: 100%;
                padding: 12px;
                background: transparent;
                border: 1px solid var(--border-color);
                color: var(--text-primary);
                border-radius: 6px;
                font-size: 14px;
                cursor: pointer;
                display: flex;
                align-items: center;
                gap: 12px;
                transition: background 0.2s;
            }

            .new-chat-btn:hover {
                background: var(--background-hover);
            }

            .sidebar-nav {
                padding: 12px;
                flex-grow: 1;
                overflow-y: auto;
            }

            .nav-section {
                margin-bottom: 20px;
            }

            .nav-title {
                font-size: 12px;
                color: var(--text-secondary);
                padding: 0 12px;
                margin-bottom: 8px;
            }

            .sidebar-item {
                display: flex;
                align-items: center;
                gap: 12px;
                padding: 12px;
                border-radius: 6px;
                cursor: pointer;
                color: var(--text-primary);
                font-size: 14px;
                transition: background 0.2s;
            }

            .sidebar-item:hover {
                background: var(--background-hover);
            }

            .sidebar-item.active {
                background: var(--button-primary);
            }

            .main-content {
                flex-grow: 1;
                display: flex;
                flex-direction: column;
                position: relative;
            }

            .chat-container {
                max-width: 800px;
                margin: 0 auto;
                width: 100%;
                height: 100vh;
                display: flex;
                flex-direction: column;
            }

            .chat-messages {
                flex-grow: 1;
                overflow-y: auto;
                padding: 0;
            }

            .message {
                display: flex;
                padding: 24px;
                gap: 24px;
                border-bottom: 1px solid var(--border-color);
            }

            .message-avatar {
                width: 28px;
                height: 28px;
                border-radius: 2px;
                flex-shrink: 0;
            }

            .message-content {
                flex-grow: 1;
                max-width: 700px;
                margin: 0;
                padding: 0;
                line-height: 1.6;
                font-size: 16px;
            }

            .chat-input-container {
                position: fixed;
                bottom: 0;
                left: 260px;
                right: 0;
                padding: 24px;
                background: linear-gradient(180deg, transparent, var(--background-primary) 40%);
            }

            .chat-input-wrapper {
                max-width: 800px;
                margin: 0 auto;
                position: relative;
                background: var(--button-primary);
                border: 1px solid var(--border-color);
                border-radius: 12px;
                box-shadow: 0 0 10px rgba(0,0,0,0.1);
            }

            .chat-input {
                width: 100%;
                min-height: 52px;
                max-height: 200px;
                padding: 16px 40px 16px 16px;
                background: transparent;
                border: none;
                color: var(--text-primary);
                font-size: 16px;
                line-height: 1.5;
                resize: none;
            }

            .chat-input:focus {
                outline: none;
            }

            .send-button {
                position: absolute;
                right: 8px;
                bottom: 8px;
                background: transparent;
                border: none;
                color: var(--text-primary);
                padding: 4px;
                cursor: pointer;
                opacity: 0.7;
                transition: opacity 0.2s;
            }

            .send-button:hover {
                opacity: 1;
            }

            .welcome-screen {
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: center;
                height: 100vh;
                text-align: center;
                padding: 0 24px;
                max-width: 800px;
                margin: 0 auto;
            }

            .welcome-title {
                font-size: 32px;
                font-weight: 600;
                margin-bottom: 12px;
                color: var(--text-primary);
            }

            .welcome-subtitle {
                font-size: 16px;
                color: var(--text-secondary);
                margin-bottom: 48px;
            }

            .profiles-grid {
                display: flex;
                justify-content: center;
                gap: 24px;
                width: 100%;
                max-width: 900px;
            }

            .profile-option {
                flex: 0 0 200px;
                padding: 24px;
                border-radius: 8px;
                cursor: pointer;
                transition: background 0.2s;
                text-align: center;
            }

            .profile-option:hover {
                background: var(--background-hover);
            }

            .profile-option img {
                width: 64px;
                height: 64px;
                border-radius: 50%;
                margin-bottom: 16px;
            }

            .profile-option span {
                font-size: 16px;
                font-weight: 500;
            }

            .typing-indicator {
                padding: 24px;
                display: none;
            }
        </style>
    </head>
    <body>
        <div class="app-container">
            <div class="sidebar">
                <div class="sidebar-header">
                    <button class="new-chat-btn" onclick="startNewChat()">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
                            <path d="M19 13h-6v6h-2v-6H5v-2h6V5h2v6h6v2z"/>
                        </svg>
                        Novo Chat
                    </button>
                </div>

                <div class="sidebar-nav">
                    <div class="nav-section">
                        <div class="nav-title">Histórico de Chats</div>
                        <div id="chatHistory">
                            <!-- Chat history items will be added here -->
                        </div>
                    </div>

                    <div class="nav-section">
                        <div class="nav-title">Digital Twins</div>
                        """ + profile_options_html + """
                    </div>
                </div>
            </div>

            <div class="main-content">
                <div id="welcomeScreen" class="welcome-screen">
                    <h1 class="welcome-title">Bem-vindo ao Digital Twin Chat</h1>
                    <p class="welcome-subtitle">Selecione um Digital Twin para começar uma conversa</p>
                    <div class="profiles-grid">
                        """ + profile_options_html + """
                    </div>
                </div>

                <div id="chatInterface" class="chat-container" style="display: none;">
                    <div id="chatMessages" class="chat-messages">
                        <!-- Messages will be added here -->
                    </div>

                    <div class="chat-input-container">
                        <div class="chat-input-wrapper">
                            <textarea 
                                id="messageInput" 
                                class="chat-input"
                                placeholder="Envie uma mensagem..."
                                rows="1"
                                onkeydown="handleKeyPress(event)"></textarea>
                            <button class="send-button" onclick="sendMessage()">
                                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                                    <path d="M7 11L12 6L17 11M12 18V7" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                                </svg>
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <script>
            let currentProfile = null;
            let chatHistory = [];

            function startNewChat() {
                document.getElementById('welcomeScreen').style.display = 'flex';
                document.getElementById('chatInterface').style.display = 'none';
                currentProfile = null;
            }

            function handleKeyPress(event) {
                if (event.key === 'Enter' && !event.shiftKey) {
                    event.preventDefault();
                    sendMessage();
                }
            }

            function selectProfile(profile) {
                currentProfile = profile;
                document.getElementById('welcomeScreen').style.display = 'none';
                document.getElementById('chatInterface').style.display = 'flex';
                
                // Update active profile in sidebar
                document.querySelectorAll('.profile-option').forEach(el => {
                    el.classList.toggle('active', el.querySelector('span').textContent.toLowerCase() === profile);
                });

                resetChat();
                addMessage('bot', `Olá! Eu sou o Digital Twin do ${profile}. Como posso ajudar?`);
                addChatToHistory(profile);
            }

            function addChatToHistory(profile) {
                const chatId = Date.now();
                const chat = {
                    id: chatId,
                    profile: profile,
                    timestamp: new Date()
                };
                
                chatHistory.unshift(chat);
                updateChatHistory();
                
                // Save to localStorage
                localStorage.setItem('chatHistory', JSON.stringify(chatHistory));
            }

            function updateChatHistory() {
                const historyContainer = document.getElementById('chatHistory');
                historyContainer.innerHTML = chatHistory.map(chat => `
                    <div class="chat-history-item" onclick="loadChat(${chat.id})">
                        <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
                            <path d="M20 2H4c-1.1 0-2 .9-2 2v18l4-4h14c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2z"/>
                        </svg>
                        Chat com ${chat.profile}
                    </div>
                `).join('');
            }

            function loadChat(chatId) {
                const chat = chatHistory.find(c => c.id === chatId);
                if (chat) {
                    selectProfile(chat.profile);
                }
            }

            function addMessage(type, content) {
                const messagesDiv = document.getElementById('chatMessages');
                const typingIndicator = messagesDiv.querySelector('.typing-indicator');
                
                const messageDiv = document.createElement('div');
                messageDiv.className = `message ${type}`;
                
                const avatar = document.createElement('img');
                avatar.className = 'message-avatar';
                if (type === 'bot') {
                    avatar.src = `https://ui-avatars.com/api/?name=${currentProfile}&background=404040&color=fff`;
                } else {
                    avatar.src = 'https://ui-avatars.com/api/?name=U&background=404040&color=fff';
                }
                
                const messageContent = document.createElement('div');
                messageContent.className = 'message-content';
                messageContent.textContent = content;
                
                messageDiv.appendChild(avatar);
                messageDiv.appendChild(messageContent);
                
                if (typingIndicator) {
                    messagesDiv.insertBefore(messageDiv, typingIndicator);
                } else {
                    messagesDiv.appendChild(messageDiv);
                }
                
                messagesDiv.scrollTop = messagesDiv.scrollHeight;
            }

            function showTypingIndicator() {
                const indicator = document.querySelector('.typing-indicator');
                indicator.style.display = 'block';
            }

            function hideTypingIndicator() {
                const indicator = document.querySelector('.typing-indicator');
                indicator.style.display = 'none';
            }

            async function sendMessage() {
                const messageInput = document.getElementById('messageInput');
                const message = messageInput.value.trim();
                
                if (!message) return;
                
                if (!currentProfile) {
                    addMessage('bot', 'Erro: Nenhum perfil selecionado. Por favor, seleciona um perfil primeiro.');
                    return;
                }
                
                addMessage('user', message);
                messageInput.value = '';
                showTypingIndicator();
                
                try {
                    const response = await fetch('/chat/', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ 
                            pessoa: currentProfile,
                            pergunta: message 
                        })
                    });

                    if (!response.ok) {
                        throw new Error(`HTTP error! status: ${response.status}`);
                    }

                    const data = await response.json();
                    hideTypingIndicator();
                    
                    if (data.resposta) {
                        addMessage('bot', data.resposta);
                    } else {
                        addMessage('bot', 'Desculpa, ocorreu um erro ao processar a mensagem.');
                    }
                } catch (error) {
                    hideTypingIndicator();
                    addMessage('bot', 'Erro ao enviar a pergunta. Tenta novamente.');
                    console.error('Erro:', error);
                }
            }

            function resetChat() {
                const messagesDiv = document.getElementById('chatMessages');
                messagesDiv.innerHTML = `
                    <div class="typing-indicator">
                        <span></span>
                        <span></span>
                        <span></span>
                    </div>
                `;
            }

            function showProfileSelection() {
                currentProfile = null;
                document.getElementById('profileSelection').style.display = 'grid';
                document.getElementById('chatInterface').style.display = 'none';
                document.getElementById('backButton').style.display = 'none';
            }

            function setTheme(theme) {
                document.body.className = `theme-${theme}`;
                
                // Atualiza botões ativos
                document.querySelectorAll('.theme-button').forEach(btn => {
                    btn.classList.remove('active');
                });
                document.querySelector(`.theme-${theme}-btn`).classList.add('active');
                
                // Salva tema no localStorage
                localStorage.setItem('selectedTheme', theme);
            }

            // Carrega tema salvo
            document.addEventListener('DOMContentLoaded', function() {
                const savedTheme = localStorage.getItem('selectedTheme') || 'cyberpunk';
                setTheme(savedTheme);
                
                // Adiciona evento de Enter no textarea
                const messageInput = document.getElementById('messageInput');
                messageInput.addEventListener('keydown', function(e) {
                    if (e.key === 'Enter' && !e.shiftKey) {
                        e.preventDefault();
                        sendMessage();
                    }
                });
                
                // Define profileColors globalmente
                window.profileColors = """ + profile_colors_js + """;
                
                // Load chat history from localStorage
                const savedHistory = localStorage.getItem('chatHistory');
                if (savedHistory) {
                    chatHistory = JSON.parse(savedHistory);
                    updateChatHistory();
                }
            });
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@web_router.get("/profiles-data")
def get_profiles_data(db: Session = Depends(get_db)):
    profiles = get_all_profiles(db)
    profile_data, _ = generate_profile_data(profiles)
    return {"profiles": profile_data}
