from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.tools import Tool


def create_web_search_tool() -> Tool:
    """Cria a tool de web search usando DuckDuckGo"""
    search = DuckDuckGoSearchRun()
    
    tool = Tool(
        name="web_search",
        description="Procura informação atualizada sobre empresas, mercado de trabalho ou tópicos que não estão no teu perfil. Usa quando precisares de informação sobre empresas específicas ou contexto externo.",
        func=search.run,
    )
    
    return tool


def get_all_tools() -> list[Tool]:
    """Retorna todas as tools disponíveis para o agent"""
    return [create_web_search_tool()]
