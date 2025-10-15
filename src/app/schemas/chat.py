from __future__ import annotations
from pydantic import BaseModel, Field
from typing import List


class ChatMessage(BaseModel):
    role: str = Field(..., description="Role: 'user' ou 'assistant'")
    content: str = Field(..., description="Conteúdo da mensagem")


class ChatRequest(BaseModel):
    pessoa: str = Field(..., min_length=1)
    pergunta: str = Field(..., min_length=1)


class ChatResponse(BaseModel):
    pessoa: str
    resposta: str
    historico: List[ChatMessage] = Field(default=[], description="Histórico da conversa atual")
