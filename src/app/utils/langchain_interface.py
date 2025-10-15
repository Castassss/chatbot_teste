import os
from langchain_ollama import ChatOllama
from langchain_core.prompts import PromptTemplate
import requests


class LangChainOllamaInterface:
    """Interface simplificada para usar Ollama através do LangChain"""
    
    def __init__(self, model: str = "llama3.2:3b"):
        self.model = model
        self.base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.dev_mock = os.getenv("DEV_MOCK_LLM", "0").lower() in ("1", "true", "yes")
        self._llm = None
    
    def _get_llm(self) -> ChatOllama:
        """Inicializa e retorna a instância do ChatOllama"""
        if self._llm is None:
            self._llm = ChatOllama(
                model=self.model,
                base_url=self.base_url,
                temperature=0.1,
                top_p=0.3,
                repeat_penalty=1.2,
                num_predict=256,
            )
        return self._llm
    
    def _check_ollama_availability(self) -> tuple[bool, str]:
        """Verifica se o Ollama está disponível"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200, "OK" if response.status_code == 200 else "Ollama não disponível"
            
        except requests.exceptions.ConnectionError:
            return False, f"Não foi possível conectar ao Ollama em {self.base_url}"
        except Exception as e:
            return False, f"Erro ao verificar Ollama: {e}"
    
    def query_with_template(self, template: str, **kwargs) -> str:
        """Executa uma query usando um template de prompt"""
        if self.dev_mock:
            return f"[MOCK] Resposta simulada para template: {template[:100]}..."
        
        # Verificar disponibilidade do Ollama
        is_available, message = self._check_ollama_availability()
        if not is_available:
            return f"[ERRO] {message}"
        
        try:
            llm = self._get_llm()
            prompt_template = PromptTemplate.from_template(template)
            
            # Criar e executar chain simplificado
            chain = prompt_template | llm
            response = chain.invoke(kwargs)
            
            return response.content
            
        except Exception as e:
            return f"[ERRO] Falha ao consultar o modelo: {e}"