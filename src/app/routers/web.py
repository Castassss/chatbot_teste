from fastapi import APIRouter, Depends
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from src.app.database.db import get_db
from src.app.database.load_bd_profiles import get_all_profiles

web_router = APIRouter(prefix="/web", tags=["web"])

@web_router.get("/", response_class=HTMLResponse)
def get_chat_page(db: Session = Depends(get_db)):
    profiles = get_all_profiles(db)
    
    profile_cards_html = ""
    profile_colors = {}
    default_colors = ['00fff2', '7700ff', 'ff00d4', 'ff0066', 'a6ff00', '00ff88', '9d00ff', 'ff3864']
    
    for i, profile in enumerate(profiles):
        color = default_colors[i % len(default_colors)]
        profile_colors[profile.nome.lower()] = color
        
        profile_cards_html += f'''
            <div class="profile-card" onclick="selectProfile('{profile.nome.lower()}')">
                <img src="https://ui-avatars.com/api/?name={profile.nome}&background={color}&color=ffffff&size=200" alt="{profile.nome}">
                <h3>{profile.nome}</h3>
                <p class="profile-description">Digital Twin do {profile.nome}</p>
            </div>'''
    
    profile_colors_js = str(profile_colors).replace("'", '"')
    
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Digital Twin Chat</title>
        <link href="https://fonts.googleapis.com/css2?family=Roboto:wght@300;400;500;700&display=swap" rel="stylesheet">
        <link href="https://fonts.googleapis.com/css2?family=Roboto:wght@300;400;500;700&display=swap" rel="stylesheet">
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;700&family=Roboto:wght@300;400;500;700&display=swap');
            
            .theme-cyberpunk {
                --primary-color: #00fff2;
                --secondary-color: #7700ff;
                --accent-color: #ff00d4;
                --background-dark: #0a0a1f;
                --gradient-bg: linear-gradient(-45deg, #0a0a1f, #1a0b2e, #170b35, #0a0a1f);
                --card-bg: rgba(10, 10, 31, 0.6);
                --glow-color: rgba(0, 255, 242, 0.5);
            }

            .theme-sunset {
                --primary-color: #ff6b6b;
                --secondary-color: #ffd93d;
                --accent-color: #ff8e3c;
                --background-dark: #2d142c;
                --gradient-bg: linear-gradient(-45deg, #2d142c, #4b1818, #662211, #2d142c);
                --card-bg: rgba(45, 20, 44, 0.6);
                --glow-color: rgba(255, 107, 107, 0.5);
            }

            .theme-aurora {
                --primary-color: #a6ff00;
                --secondary-color: #00ff88;
                --accent-color: #00ffcc;
                --background-dark: #001f3f;
                --gradient-bg: linear-gradient(-45deg, #001f3f, #003366, #004080, #001f3f);
                --card-bg: rgba(0, 31, 63, 0.6);
                --glow-color: rgba(166, 255, 0, 0.5);
            }

            .theme-quantum {
                --primary-color: #9d00ff;
                --secondary-color: #ff00ff;
                --accent-color: #00ffff;
                --background-dark: #13001a;
                --gradient-bg: linear-gradient(-45deg, #13001a, #2d0a3b, #380d4a, #13001a);
                --card-bg: rgba(19, 0, 26, 0.6);
                --glow-color: rgba(157, 0, 255, 0.5);
            }

            .theme-fusion {
                --primary-color: #ff3864;
                --secondary-color: #ffffff;
                --accent-color: #2de2e6;
                --background-dark: #261447;
                --gradient-bg: linear-gradient(-45deg, #261447, #3b1b6b, #442359, #261447);
                --card-bg: rgba(38, 20, 71, 0.6);
                --glow-color: rgba(255, 56, 100, 0.5);
            }

            :root {
                --text-light: #ffffff;
                --text-dark: #333333;
                --transition-speed: 0.3s;
            }

            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }

            .theme-switcher {
                position: fixed;
                top: 20px;
                right: 20px;
                z-index: 1000;
                display: flex;
                gap: 15px;
                background: rgba(0, 0, 0, 0.3);
                padding: 10px;
                border-radius: 30px;
                backdrop-filter: blur(10px);
                border: 1px solid rgba(255, 255, 255, 0.1);
            }

            .theme-button {
                width: 45px;
                height: 45px;
                border-radius: 50%;
                border: 3px solid rgba(255, 255, 255, 0.2);
                cursor: pointer;
                transition: all 0.3s ease;
                position: relative;
                overflow: hidden;
                box-shadow: 0 0 10px rgba(0, 0, 0, 0.3);
            }

            .theme-button::before {
                content: '';
                position: absolute;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                background: inherit;
                filter: brightness(1.2);
                opacity: 0;
                transition: opacity 0.3s ease;
            }

            .theme-button:hover {
                transform: scale(1.1);
                box-shadow: 0 0 15px var(--glow-color);
            }

            .theme-button:hover::before {
                opacity: 1;
            }

            .theme-button.active {
                border-color: var(--primary-color);
                box-shadow: 0 0 20px var(--glow-color);
            }

            .theme-cyberpunk-btn {
                background: linear-gradient(45deg, #00fff2, #7700ff);
            }

            .theme-sunset-btn {
                background: linear-gradient(45deg, #ff6b6b, #ffd93d);
            }

            .theme-aurora-btn {
                background: linear-gradient(45deg, #a6ff00, #00ffcc);
            }

            .theme-quantum-btn {
                background: linear-gradient(45deg, #9d00ff, #00ffff);
            }

            .theme-fusion-btn {
                background: linear-gradient(45deg, #ff3864, #2de2e6);
            }

            @keyframes gradientBG {
                0% { background-position: 0% 50%; }
                50% { background-position: 100% 50%; }
                100% { background-position: 0% 50%; }
            }

            @keyframes pulse {
                0% { box-shadow: 0 0 0 0 var(--glow-color); }
                70% { box-shadow: 0 0 20px 10px rgba(0, 255, 242, 0); }
                100% { box-shadow: 0 0 0 0 rgba(0, 255, 242, 0); }
            }

            body {
                font-family: 'Orbitron', 'Roboto', sans-serif;
                background: var(--gradient-bg);
                background-size: 400% 400%;
                animation: gradientBG 15s ease infinite;
                color: var(--text-light);
                min-height: 100vh;
                display: flex;
                flex-direction: column;
                font-family: 'Orbitron', 'Roboto', sans-serif;
                background: var(--gradient-bg);
                background-size: 400% 400%;
                animation: gradientBG 15s ease infinite;
                color: var(--text-light);
                min-height: 100vh;
                display: flex;
                flex-direction: column;
            }

            .container {
                max-width: 1200px;
                margin: 0 auto;
                padding: 20px;
                position: relative;
            }

            .header {
                background: rgba(10, 10, 31, 0.8);
                backdrop-filter: blur(10px);
                padding: 20px 0;
                position: fixed;
                width: 100%;
                top: 0;
                z-index: 100;
                border-bottom: 1px solid rgba(0, 255, 242, 0.2);
                box-shadow: 0 0 20px rgba(0, 255, 242, 0.2);
            }

            .header h1 {
                color: var(--text-light);
                text-align: center;
                font-size: 2.5em;
                font-weight: 700;
                letter-spacing: 3px;
                margin: 0;
                text-transform: uppercase;
                background: linear-gradient(45deg, var(--primary-color), var(--accent-color));
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                animation: pulse 2s infinite;
                top: 0;
                z-index: 100;
                border-bottom: 1px solid rgba(0, 255, 242, 0.2);
                box-shadow: 0 0 20px rgba(0, 255, 242, 0.2);
            }

            .header h1 {
                color: var(--text-light);
                text-align: center;
                font-size: 2.5em;
                font-weight: 700;
                letter-spacing: 3px;
                margin: 0;
                text-transform: uppercase;
                background: linear-gradient(45deg, var(--primary-color), var(--accent-color));
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                animation: pulse 2s infinite;
            }

            .back-button {
                position: fixed;
                top: 20px;
                left: 20px;
                z-index: 1000;
                background: rgba(0, 255, 242, 0.1);
                border: 1px solid var(--primary-color);
                color: var(--primary-color);
                padding: 10px 20px;
                border-radius: 20px;
                cursor: pointer;
                font-family: 'Orbitron', sans-serif;
                font-size: 14px;
                text-transform: uppercase;
                letter-spacing: 1px;
                transition: all 0.3s ease;
                backdrop-filter: blur(10px);
            }

            .back-button:hover {
                background: var(--primary-color);
                color: var(--background-dark);
                box-shadow: 0 0 20px var(--glow-color);
                transform: scale(1.05);
            }

            .back-button svg {
                width: 16px;
                height: 16px;
                margin-right: 8px;
                vertical-align: middle;
            }

            .profile-selection {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
                gap: 30px;
                padding: 120px 20px;
                max-width: 1200px;
                margin: 0 auto;
            }

            @keyframes cardHover {
                0% { transform: translateY(0) scale(1); }
                100% { transform: translateY(-10px) scale(1.02); }
            }

            .profile-card {
                background: rgba(10, 10, 31, 0.6);
                border-radius: 20px;
                padding: 30px;
                text-align: center;
                cursor: pointer;
                transition: all 0.5s cubic-bezier(0.4, 0, 0.2, 1);
                border: 1px solid rgba(0, 255, 242, 0.2);
                backdrop-filter: blur(10px);
                position: relative;
                overflow: hidden;
            }

            .profile-card::before {
                content: '';
                position: absolute;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                background: linear-gradient(45deg, 
                    transparent 0%, 
                    rgba(0, 255, 242, 0.1) 50%, 
                    transparent 100%);
                transform: translateX(-100%);
                transition: transform 0.5s;
                transition: all 0.5s cubic-bezier(0.4, 0, 0.2, 1);
                border: 1px solid rgba(0, 255, 242, 0.2);
                backdrop-filter: blur(10px);
                position: relative;
                overflow: hidden;
            }

            .profile-card::before {
                content: '';
                position: absolute;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                background: linear-gradient(45deg, 
                    transparent 0%, 
                    rgba(0, 255, 242, 0.1) 50%, 
                    transparent 100%);
                transform: translateX(-100%);
                transition: transform 0.5s;
            }

            .profile-card:hover {
                animation: cardHover 0.5s forwards;
                border-color: var(--primary-color);
                box-shadow: 0 0 30px var(--glow-color);
            }

            .profile-card:hover::before {
                transform: translateX(100%);
            }

            .profile-card img {
                width: 150px;
                height: 150px;

            .profile-card:hover {
                animation: cardHover 0.5s forwards;
                border-color: var(--primary-color);
                box-shadow: 0 0 30px var(--glow-color);
            }

            .profile-card:hover::before {
                transform: translateX(100%);
            }

            .profile-card img {
                width: 150px;
                height: 150px;
                border-radius: 50%;
                margin-bottom: 20px;
                border: 3px solid transparent;
                background: linear-gradient(45deg, var(--primary-color), var(--accent-color));
                padding: 3px;
                transition: all 0.3s ease;
            }

            .profile-card:hover img {
                transform: scale(1.1) rotate(5deg);
                box-shadow: 0 0 30px var(--glow-color);
            }

            .profile-card h3 {
                color: var(--text-light);
                margin-bottom: 10px;
                font-size: 1.8em;
                font-weight: 700;
                letter-spacing: 2px;
                background: linear-gradient(45deg, var(--primary-color), var(--accent-color));
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                text-transform: uppercase;
            }

            .profile-description {
                color: var(--text-light);
                opacity: 0.8;
                font-size: 1em;
                margin-top: 10px;
                font-family: 'Roboto', sans-serif;
                transition: all 0.3s ease;
            }

            .profile-card:hover .profile-description {
                opacity: 1;
                transform: translateY(5px);
            }

            .chat-interface {
                display: none;
                padding-top: 80px;
                height: 100vh;
                position: relative;
            }

            .chat-container {
                display: flex;
                flex-direction: column;
                height: calc(100vh - 100px);
                background: rgba(10, 10, 31, 0.6);
                border-radius: 20px;
                overflow: hidden;
                border: 1px solid rgba(0, 255, 242, 0.2);
                backdrop-filter: blur(10px);
                box-shadow: 0 0 30px rgba(0, 255, 242, 0.1);
                margin: 0 20px;
            }

            .chat-messages {
                flex-grow: 1;
                overflow-y: auto;
                padding: 20px;
                scrollbar-width: thin;
                scrollbar-color: var(--primary-color) transparent;
            }

            .chat-messages::-webkit-scrollbar {
                width: 6px;
            }

            .chat-messages::-webkit-scrollbar-track {
                background: transparent;
            }

            .chat-messages::-webkit-scrollbar-thumb {
                background-color: var(--primary-color);
                border-radius: 3px;
            }

            @keyframes messageSlide {
                from {
                    opacity: 0;
                    transform: translateY(30px) scale(0.9);
                }
                to {
                    opacity: 1;
                    transform: translateY(0) scale(1);
                }
            }

            .message {
                margin-bottom: 20px;
                opacity: 0;
                animation: messageSlide 0.5s ease forwards;
            }

            .message.user {
                text-align: right;
            }

            .message-content {
                display: inline-block;
                padding: 15px 25px;
                border-radius: 20px;
                max-width: 70%;
                word-wrap: break-word;
                font-family: 'Roboto', sans-serif;
                position: relative;
                overflow: hidden;
            }

            .message.bot .message-content {
                background: linear-gradient(135deg, var(--primary-color), var(--secondary-color));
                color: var(--background-dark);
                border-radius: 20px 20px 20px 5px;
                box-shadow: 0 5px 15px rgba(0, 255, 242, 0.2);
            }

            .message.user .message-content {
                background: linear-gradient(135deg, var(--secondary-color), var(--accent-color));
                color: white;
                border-radius: 20px 20px 5px 20px;
                box-shadow: 0 5px 15px rgba(119, 0, 255, 0.2);
            }

            .message-content::before {
                content: '';
                position: absolute;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                background: linear-gradient(45deg, 
                    transparent 0%, 
                    rgba(255, 255, 255, 0.1) 50%, 
                    transparent 100%);
                transform: translateX(-100%);
                transition: transform 0.5s;
            }

            .message:hover .message-content::before {
                transform: translateX(100%);
            }
            .chat-input {
                padding: 20px;
                background: rgba(10, 10, 31, 0.8);
                border-top: 1px solid rgba(0, 255, 242, 0.2);
                position: relative;
            }

            .chat-input::before {
                content: '';
                position: absolute;
                top: 0;
                left: 0;
                right: 0;
                height: 1px;
                background: linear-gradient(to right,
                    transparent,
                    var(--primary-color),
                    var(--secondary-color),
                    var(--accent-color),
                    transparent
                );
            }

            .input-group {
                display: flex;
                gap: 15px;
                position: relative;
                z-index: 1;
            }

            .chat-input textarea {
                flex-grow: 1;
                background: rgba(10, 10, 31, 0.6);
                border: 1px solid rgba(0, 255, 242, 0.2);
                border-radius: 15px;
                padding: 15px 20px;
                color: var(--text-light);
                font-size: 16px;
                font-family: 'Roboto', sans-serif;
                resize: none;
                height: 50px;
                transition: all 0.3s ease;
                backdrop-filter: blur(5px);
            }

            .chat-input textarea:focus {
                outline: none;
                border-color: var(--primary-color);
                box-shadow: 0 0 20px rgba(0, 255, 242, 0.2);
                background: rgba(10, 10, 31, 0.8);
            }

            .send-button {
                background: linear-gradient(45deg, var(--primary-color), var(--secondary-color));
                color: var(--background-dark);
                border: none;
                border-radius: 15px;
                padding: 0 30px;
                cursor: pointer;
                transition: all 0.3s ease;
                display: flex;
                align-items: center;
                justify-content: center;
                font-family: 'Orbitron', sans-serif;
                text-transform: uppercase;
                letter-spacing: 1px;
                font-weight: 500;
                position: relative;
                overflow: hidden;
            }

            .send-button::before {
                content: '';
                position: absolute;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                background: linear-gradient(45deg, 
                    transparent 0%, 
                    rgba(255, 255, 255, 0.2) 50%, 
                    transparent 100%);
                transform: translateX(-100%);
                transition: transform 0.5s;
            }

            .send-button:hover {
                transform: scale(1.05);
                box-shadow: 0 0 20px var(--glow-color);
            }

            .send-button:hover::before {
                transform: translateX(100%);
            }

            .profile-switcher {
                position: fixed;
                top: 20px;
                right: 20px;
                background: rgba(255, 255, 255, 0.1);
                backdrop-filter: blur(10px);
                padding: 10px;
                border-radius: 10px;
                display: none;
            }

            .current-profile {
                display: flex;
                align-items: center;
                gap: 10px;
                cursor: pointer;
            }

            .current-profile img {
                width: 30px;
                height: 30px;
                border-radius: 50%;
            }

            .typing-indicator {
                display: none;
                padding: 12px 20px;
                background: rgba(255, 255, 255, 0.1);
                border-radius: 20px;
                margin-bottom: 20px;
            }

            .typing-indicator span {
                display: inline-block;
                width: 8px;
                height: 8px;
                background: var(--primary-color);
                border-radius: 50%;
                margin-right: 5px;
                animation: typing 1s infinite;
            }

            .typing-indicator span:nth-child(2) { animation-delay: 0.2s; }
            .typing-indicator span:nth-child(3) { animation-delay: 0.4s; }

            @keyframes typing {
                0%, 100% { transform: translateY(0); }
                50% { transform: translateY(-5px); }
            }
        </style>
    </head>
    <body class="theme-cyberpunk">
        <div class="header">
            <h1>Digital Twin Chat</h1>
        </div>

        <div class="theme-switcher">
            <button class="theme-button theme-cyberpunk-btn active" onclick="setTheme('cyberpunk')" title="Cyberpunk"></button>
            <button class="theme-button theme-sunset-btn" onclick="setTheme('sunset')" title="Sunset"></button>
            <button class="theme-button theme-aurora-btn" onclick="setTheme('aurora')" title="Aurora"></button>
            <button class="theme-button theme-quantum-btn" onclick="setTheme('quantum')" title="Quantum"></button>
            <button class="theme-button theme-fusion-btn" onclick="setTheme('fusion')" title="Fusion"></button>
        </div>

        <button class="back-button" id="backButton" onclick="showProfileSelection()" style="display: none;">
            <svg viewBox="0 0 24 24" fill="currentColor">
                <path d="M20 11H7.83l5.59-5.59L12 4l-8 8 8 8 1.41-1.41L7.83 13H20v-2z"/>
            </svg>
            Mudar Perfil
        </button>

        <div class="profile-selection" id="profileSelection">
            """ + profile_cards_html + """
        </div>

        <div class="chat-interface" id="chatInterface">
            <div class="profile-switcher" id="profileSwitcher">
                <div class="current-profile">
                    <img id="currentProfileImg" src="" alt="Current Profile">
                    <span id="currentProfileName"></span>
                </div>
            </div>

            <div class="chat-container">
                <div class="chat-messages" id="chatMessages">
                    <div class="typing-indicator">
                        <span></span>
                        <span></span>
                        <span></span>
                    </div>
                </div>
                <div class="chat-input">
                    <div class="input-group">
                        <textarea id="messageInput" placeholder="Escreve a tua mensagem aqui..." rows="1"></textarea>
                        <button class="send-button" onclick="sendMessage()">
                            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                                <path d="M2 21L23 12L2 3V10L17 12L2 14V21Z" fill="currentColor"/>
                            </svg>
                        </button>
                    </div>
                </div>
            </div>
        </div>

        <script>
            let currentProfile = null;

            function selectProfile(profile) {
                currentProfile = profile;
                
                document.getElementById('profileSelection').style.display = 'none';
                document.getElementById('chatInterface').style.display = 'block';
                document.getElementById('backButton').style.display = 'block';
                
                const colors = window.profileColors || """ + profile_colors_js + """;
                const bgColor = colors[profile.toLowerCase()] || '00fff2';
                
                const img = `https://ui-avatars.com/api/?name=${profile}&background=${bgColor}&color=0a0a1f`;
                document.getElementById('currentProfileImg').src = img;
                document.getElementById('currentProfileName').textContent = profile;
                
                resetChat();
                addMessage('bot', `Olá! Eu sou o Digital Twin do ${profile}. Como posso ajudar?`);
            }

            function addMessage(type, content) {
                const messagesDiv = document.getElementById('chatMessages');
                const typingIndicator = messagesDiv.querySelector('.typing-indicator');
                
                const messageDiv = document.createElement('div');
                messageDiv.className = `message ${type}`;
                
                const messageContent = document.createElement('div');
                messageContent.className = 'message-content';
                messageContent.textContent = content;
                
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
                    
                    hideTypingIndicator();
                    
                    if (data.resposta) {
                        addMessage('bot', data.resposta);
                        addMessage('bot', data.resposta);
                    } else {
                        addMessage('bot', 'Desculpa, ocorreu um erro ao processar a mensagem.');
                        addMessage('bot', 'Desculpa, ocorreu um erro ao processar a mensagem.');
                    }
                } catch (error) {
                    hideTypingIndicator();
                    addMessage('bot', 'Desculpa, ocorreu um erro ao processar a mensagem. Verifica se o servidor está a funcionar.');
                }
            }

            // Handle enter key in textarea
            document.getElementById('messageInput').addEventListener('keypress', function(e) {
                if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    sendMessage();
                }
            });

            let currentTheme = 'cyberpunk';

            function setTheme(theme) {
                document.body.classList.remove(`theme-${currentTheme}`);
                document.body.classList.add(`theme-${theme}`);
                currentTheme = theme;

                document.querySelectorAll('.theme-button').forEach(btn => {
                    btn.classList.remove('active');
                });
                document.querySelector(`.theme-${theme}-btn`).classList.add('active');

                localStorage.setItem('preferred-theme', theme);
            }

            function resetChat() {
                const chatMessages = document.getElementById('chatMessages');
                chatMessages.innerHTML = `
                    <div class="typing-indicator">
                        <span></span>
                        <span></span>
                        <span></span>
                    </div>
                `;
                
                document.getElementById('messageInput').value = '';
                hideTypingIndicator();
            }

            function showProfileSelection() {
                loadProfiles();
                
                document.getElementById('profileSelection').style.display = 'grid';
                document.getElementById('chatInterface').style.display = 'none';
                document.getElementById('backButton').style.display = 'none';
                resetChat();
                currentProfile = null;
            }

            async function loadProfiles() {
                try {
                    const response = await fetch('/web/profiles-data');
                    const data = await response.json();
                    
                    const profileSelection = document.getElementById('profileSelection');
                    profileSelection.innerHTML = '';
                    
                    data.profiles.forEach(profile => {
                        const profileCard = document.createElement('div');
                        profileCard.className = 'profile-card';
                        profileCard.onclick = () => selectProfile(profile.nome.toLowerCase());
                        
                        profileCard.innerHTML = `
                            <img src="https://ui-avatars.com/api/?name=${profile.nome}&background=${profile.color}&color=ffffff&size=200" alt="${profile.nome}">
                            <h3>${profile.nome}</h3>
                            <p class="profile-description">Digital Twin do ${profile.nome}</p>
                        `;
                        
                        profileSelection.appendChild(profileCard);
                    });
                    
                    const colors = {};
                    data.profiles.forEach(profile => {
                        colors[profile.nome.toLowerCase()] = profile.color;
                    });
                    window.profileColors = colors;
                    
                } catch (error) {
                    console.error('Erro ao carregar perfis:', error);
                }
            }

            document.addEventListener('DOMContentLoaded', () => {
                loadProfiles();
                
                const savedTheme = localStorage.getItem('preferred-theme') || 'cyberpunk';
                setTheme(savedTheme);

                const themeNames = {
                    'cyberpunk': 'Tema Cyberpunk',
                    'sunset': 'Tema Sunset',
                    'aurora': 'Tema Aurora',
                    'quantum': 'Tema Quantum',
                    'fusion': 'Tema Fusion'
                };

                document.querySelectorAll('.theme-button').forEach(btn => {
                    const themeName = btn.classList[1].replace('theme-', '').replace('-btn', '');
                    btn.title = themeNames[themeName] || themeName;
                });
            });
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@web_router.get("/profiles-data")
def get_profiles_data(db: Session = Depends(get_db)):
    profiles = get_all_profiles(db)
    default_colors = ['00fff2', '7700ff', 'ff00d4', 'ff0066', 'a6ff00', '00ff88', '9d00ff', 'ff3864']
    
    profile_data = []
    for i, profile in enumerate(profiles):
        color = default_colors[i % len(default_colors)]
        profile_data.append({
            "nome": profile.nome,
            "color": color
        })
    
    return {"profiles": profile_data}