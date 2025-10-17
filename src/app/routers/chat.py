from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from src.app.services.chatbot import DigitalTwinChatbot
from src.app.schemas.chat import ChatRequest, ChatResponse
from src.app.schemas.profile import ProfileBaseSchema, Experience
from src.app.database.db import SessionLocal
from src.app.database.load_bd_profiles import get_profile_by_name

router = APIRouter(prefix="/chat", tags=["Chat"])

# Cache global para manter instâncias dos chatbots por perfil
_chatbot_cache = {}

# Dependency para obter sessão DB
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=ChatResponse)
def chat_with_twin(req: ChatRequest, db: Session = Depends(get_db)):
    # Get profile from database
    profile = get_profile_by_name(db, req.pessoa)
    if not profile:
        raise HTTPException(status_code=404, detail=f"Perfil '{req.pessoa}' não encontrado.")

    # Convert SQLAlchemy model to Pydantic schema
    experiencia_list = []
    if profile.experiencia:
        for exp in profile.experiencia:
            if isinstance(exp, dict):
                experiencia_list.append(Experience(**exp))
            else:
                experiencia_list.append(exp)
    
    profile_data = {
        "nome": profile.nome,
        "idade": profile.idade,
        "formacao": profile.formacao or [],
        "experiencia": experiencia_list,
        "habilidades": profile.habilidades or [],
        "objetivos": profile.objetivos,
        "hobbies": profile.hobbies or []
    }
    
    person = ProfileBaseSchema(**profile_data)
    
    # Usar cache para manter instância do chatbot e preservar histórico
    profile_key = req.pessoa.lower()
    if profile_key not in _chatbot_cache:
        _chatbot_cache[profile_key] = DigitalTwinChatbot(person)
    
    chatbot = _chatbot_cache[profile_key]
    
    # Chat com memória preservada
    resposta, historico = chatbot.chat(req.pergunta)

    return ChatResponse(
        pessoa=person.nome, 
        resposta=resposta, 
        historico=historico
    )