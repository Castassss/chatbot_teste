import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate


class LangChainGeminiInterface:
    """Interface simplificada para usar Gemini através do LangChain"""
    
    def __init__(self, model: str = "gemini-2.5-flash"):
        self.model = model
        self.api_key = os.getenv("GOOGLE_API_KEY")
        self.dev_mock = os.getenv("DEV_MOCK_LLM", "0").lower() in ("1", "true", "yes")
        self._llm = None
    
    def _get_llm(self) -> ChatGoogleGenerativeAI:
        """Inicializa e retorna a instância do ChatGoogleGenerativeAI"""
        if self._llm is None:
            if not self.api_key:
                raise ValueError("GOOGLE_API_KEY não configurada. Configure a variável de ambiente GOOGLE_API_KEY.")
            
            self._llm = ChatGoogleGenerativeAI(
                model=self.model,
                google_api_key=self.api_key,
                temperature=0.1,
                top_p=0.3,
                max_tokens=256,
            )
        return self._llm
    
    def query_with_template(self, template: str, **kwargs) -> str:
        """Executa uma query usando um template de prompt"""
        if self.dev_mock:
            return f"[MOCK] Resposta simulada para template: {template[:100]}..."
        
        try:
            llm = self._get_llm()
            prompt_template = PromptTemplate.from_template(template)
            
            # Criar e executar chain simplificado
            chain = prompt_template | llm
            response = chain.invoke(kwargs)
            
            return response.content
            
        except Exception as e:
            return f"[ERRO] Falha ao consultar o modelo: {e}"