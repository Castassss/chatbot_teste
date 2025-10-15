from src.app.utils.langchain_interface import LangChainGeminiInterface
from src.app.utils.prompts import DigitalTwinPrompts
from src.app.schemas.profile import ProfileBaseSchema as ProfileBase
from src.app.schemas.chat import ChatMessage
from typing import List


class DigitalTwinChatbot:
    def __init__(self, profile: ProfileBase, model: str = "gemini-2.5-flash"):
        self.profile = profile
        self.llm_interface = LangChainGeminiInterface(model=model)
        self.prompts = DigitalTwinPrompts()
        # Armazenamento temporário de conversas por pessoa (em memória)
        self._conversations = {}

    def chat(self, user_input: str) -> tuple[str, List[ChatMessage]]:
        person_name = self.profile.nome
        
        # Obter ou criar histórico da conversa para esta pessoa
        if person_name not in self._conversations:
            self._conversations[person_name] = []
        
        conversation_history = self._conversations[person_name]
        
        # Preparar contexto
        template = self.prompts.get_chat_template()
        context = self.prompts.format_profile_context(self.profile)
        
        # Adicionar histórico e pergunta atual ao contexto
        context["historico_conversa"] = self.prompts.format_conversation_history(conversation_history)
        context["pergunta"] = user_input
        
        # Obter resposta do LLM
        resposta = self.llm_interface.query_with_template(template.template, **context)
        
        # Adicionar nova interação ao histórico
        conversation_history.append(ChatMessage(role="user", content=user_input))
        conversation_history.append(ChatMessage(role="assistant", content=resposta))
        
        # Limitar histórico para evitar crescimento excessivo (últimas 20 mensagens)
        if len(conversation_history) > 20:
            self._conversations[person_name] = conversation_history[-20:]
        
        return resposta, self._conversations[person_name]
    
    def get_conversation_history(self, person_name: str = None) -> List[ChatMessage]:
        """Obter histórico de uma conversa"""
        if person_name is None:
            person_name = self.profile.nome
        return self._conversations.get(person_name, [])
