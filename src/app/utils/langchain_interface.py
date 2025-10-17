import os
import logging
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_react_agent, AgentExecutor
from langchain_core.prompts import PromptTemplate
from langchain_core.tools import Tool
from typing import List, Optional

class LangChainGeminiInterface:
    """Interface para usar Gemini com LangChain Agents e Tools"""
    
    def __init__(self, model: str = "gemini-2.5-flash", tools: Optional[List[Tool]] = None):
        self.model = model
        self.api_key = os.getenv("GOOGLE_API_KEY")
        self._llm = None
        self.tools = tools or []
        self._agent_executor = None
    
    def _get_llm(self) -> ChatGoogleGenerativeAI:
        """Inicializa e retorna a instância do ChatGoogleGenerativeAI"""
        if self._llm is None:
            if not self.api_key:
                raise ValueError("GOOGLE_API_KEY não configurada.")
            
            self._llm = ChatGoogleGenerativeAI(
                model=self.model,
                google_api_key=self.api_key,
                temperature=0.7,
                top_p=0.3,
            )   
        return self._llm
    
    def _get_agent_executor(self) -> AgentExecutor:
        """Inicializa e retorna a instância do AgentExecutor com tools"""
        if self._agent_executor is None and self.tools:
            llm = self._get_llm()
            
            # Template para o ReAct agent
            agent_template = """Responde à seguinte pergunta da melhor forma possível. Tens acesso às seguintes tools:

            {tools}

            Usa o seguinte formato:

            Question: a pergunta de entrada que tens de responder
            Thought: deves sempre pensar sobre o que fazer
            Action: a ação a tomar, deve ser uma de [{tool_names}]
            Action Input: o input para a ação
            Observation: o resultado da ação
            ... (podes repetir Thought/Action/Action Input/Observation se necessário, mas tenta ser eficiente)
            Thought: Agora sei a resposta final
            Final Answer: a resposta final à pergunta original

            IMPORTANTE: 
            - Se consegues responder com o contexto fornecido, responde diretamente (Final Answer)
            - Só usa web_search se realmente precisares de informação externa
            - Depois de 1-2 pesquisas, dá a Final Answer com o que conseguiste
            - Sê conciso e objetivo, não divagues nem estendas desnecessariamente as respostas
            - Quando usares informação da web_search, integra-a naturalmente na resposta SEM colocar aspas ou citações
            - Nunca uses aspas quando incorporares informação da web_search na tua resposta

            Contexto da Pessoa:
            {context}

            Question: {input}
            {agent_scratchpad}"""

            prompt = PromptTemplate.from_template(agent_template)
            agent = create_react_agent(llm, self.tools, prompt)
            self._agent_executor = AgentExecutor(
                agent=agent, 
                tools=self.tools, 
                verbose=False,  # True - para mostrar o processo interno do agent para responder às queries
                handle_parsing_errors=True,
                max_iterations=10,
                early_stopping_method="generate"
            )
        
        return self._agent_executor
    
    def query_with_agent(self, context: str, user_input: str) -> str:
        """Executa uma query usando o agent com tools"""
        try:
            agent_executor = self._get_agent_executor()
            response = agent_executor.invoke({
                "context": context,
                "input": user_input
            })
            
            output = response.get("output", "")
            
            # Se atingiu limite, gera resposta direta
            if not output or "iteration limit" in output.lower():
                print("[AVISO] Agent atingiu limite. Gerando resposta direta...")
                llm = self._get_llm()
                prompt = f"{context}\n\nPergunta: {user_input}\n\nResposta:"
                direct_response = llm.invoke(prompt)
                return direct_response.content
            
            return output
            
        except Exception as e:
            print(f"[ERRO] Falha ao usar agent: {e}")
            # Fallback para resposta direta
            llm = self._get_llm()
            prompt = f"{context}\n\nPergunta: {user_input}\n\nResposta:"
            fallback_response = llm.invoke(prompt)
            return fallback_response.content