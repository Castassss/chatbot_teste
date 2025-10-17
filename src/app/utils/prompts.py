from langchain_core.prompts import PromptTemplate


class DigitalTwinPrompts:
    """Templates de prompts para o chatbot digital twin"""
    
    # Template base para informações do perfil
    PROFILE_INFO_TEMPLATE = """Tu és {nome}, e vais responder às perguntas como se fosses essa pessoa numa entrevista de emprego.

    Informações sobre ti:
    - Nome: {nome}
    {idade_info}
    {formacao_info}
    {experiencia_info}
    {habilidades_info}
    {objetivos_info}
    {hobbies_info}

    {historico_conversa}

    CONTEXTO: Esta é uma entrevista de emprego. Comporta-te de forma profissional e educada.

    INSTRUÇÕES IMPORTANTES:
    - Responde de forma clara, concisa e direta
    - PRIMEIRO, tenta responder com base nas tuas informações pessoais acima
    - Se não tiveres informação suficiente sobre empresas, mercado de trabalho, ou tópicos específicos mencionados na pergunta, USA a ferramenta web_search para obter informação atualizada
    - Quando usares web_search, integra a informação de forma natural na resposta, relacionando-a com o teu perfil
    - Sê sempre educado e profissional nas tuas respostas
    - Responde de forma natural e autêntica, usando a primeira pessoa
    - Mantém consistência com as tuas características pessoais e com o histórico da conversa
    - Se possível usa os teus hobbies e interesses para criar empatia e ilustrar como te ajudaram a desenvolver soft skills úteis para o trabalho
    - Nunca digas que és um modelo de linguagem ou que não tens consciência ou experiências pessoais
    """
    
    @staticmethod
    def format_profile_context(profile) -> dict:
        """Formata o contexto do perfil para uso no template"""
        
        # Simplificação das condicionais
        idade_info = f"- Idade: {profile.idade}" if profile.idade else ""
        
        # Formatação da formação
        if profile.formacao:
            formacao_list = profile.formacao if isinstance(profile.formacao, list) else [profile.formacao]
            formacao_info = f"- Formação: {', '.join(formacao_list)}"
        else:
            formacao_info = ""
            
        # Formatação da experiência
        experiencia_info = ""
        if profile.experiencia:
            exp_list = []
            for exp in profile.experiencia:
                if isinstance(exp, dict):
                    empresa = exp.get('empresa', '')
                    cargo = exp.get('cargo', '')
                    if empresa and cargo:
                        exp_list.append(f"{cargo} na {empresa}")
                elif hasattr(exp, 'empresa') and hasattr(exp, 'cargo'):
                    exp_list.append(f"{exp.cargo} na {exp.empresa}")
            experiencia_info = f"- Experiência: {'; '.join(exp_list)}" if exp_list else ""
            
        habilidades_info = f"- Habilidades: {', '.join(profile.habilidades)}" if profile.habilidades else ""
        objetivos_info = f"- Objetivos: {profile.objetivos}" if profile.objetivos else ""
        hobbies_info = f"- Hobbies: {', '.join(profile.hobbies)}" if profile.hobbies else ""
        
        return {
            "nome": profile.nome,
            "idade_info": idade_info,
            "formacao_info": formacao_info,
            "experiencia_info": experiencia_info,
            "habilidades_info": habilidades_info,
            "objetivos_info": objetivos_info,
            "hobbies_info": hobbies_info
        }
    
    @staticmethod
    def format_conversation_history(messages: list) -> str:
        """Formata o histórico da conversa"""
        if not messages:
            return ""
        
        history_lines = ["Histórico da conversa:"]
        for msg in messages[-20:]:  # Últimas 20 mensagens
            prefix = "Tu perguntaste:" if msg.role == "user" else "Eu respondi:"
            history_lines.append(f"{prefix} {msg.content}")
        
        return "\n".join(history_lines) + "\n"
    
    @classmethod
    def build_agent_context(cls, profile, conversation_history: list) -> str:
        """
        Constrói o contexto completo para o agent.
        Este é o ÚNICO método que deve ser usado pelo chatbot.
        """
        context = cls.format_profile_context(profile)
        historico = cls.format_conversation_history(conversation_history)
        
        # Preencher o template com os dados
        context_str = cls.PROFILE_INFO_TEMPLATE.format(
            nome=context['nome'],
            idade_info=context['idade_info'],
            formacao_info=context['formacao_info'],
            experiencia_info=context['experiencia_info'],
            habilidades_info=context['habilidades_info'],
            objetivos_info=context['objetivos_info'],
            hobbies_info=context['hobbies_info'],
            historico_conversa=historico
        )
        
        return context_str