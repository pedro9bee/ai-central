from fastapi import FastAPI, HTTPException
import requests
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field

# --- Modelos de Dados (Pydantic) ---
# (Estes modelos foram movidos para packages/shared_models,
# mas se você os tiver aqui, pode mantê-los ou removê-los se a importação estiver funcionando)
# Se os imports de shared_models não estiverem aqui, adicione-os:
from shared_models import Profile, APIRequest, APIResponse, ChatMessage

class MemoryPayload(BaseModel):
    human_input: str
    ai_output: str
    profile_name: str
    language: str = "en"

# --- Inicialização ---
app = FastAPI(title="MCP Orchestrator")
from profile_manager import ProfileManager
profile_manager = ProfileManager()
AGENT_SERVER_URL = "http://agent_server:8001"

# --- Endpoints ---
@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.get("/profiles")
def list_profiles_endpoint():
    """
    Busca os perfis e os formata corretamente para a UI.
    """
    # CORREÇÃO: Usando o nome de método correto 'list_profiles'
    profiles_data = profile_manager.list_profiles() 
    
    # Formata a lista de objetos Pydantic para uma lista de dicionários
    formatted_profiles = [{"id": p.id, "name": p.profile_name} for p in profiles_data]
    
    return {"profiles": formatted_profiles}

@app.post("/invoke", response_model=APIResponse)
def invoke_agent_endpoint(request: APIRequest):
    # Usando load_profile do ProfileManager
    profile = profile_manager.load_profile(request.profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")

    context_info = "Some context from knowledge base..."
    
    # Acessando atributos do objeto Pydantic
    system_prompt = f"{profile.persona}\n\nContext: {context_info}"

    agent_payload = {
        "system_prompt": system_prompt,
        "user_query": request.user_query,
        "chat_history": [msg.dict() for msg in request.chat_history],
        "llm_model": request.llm_model,
        "language": request.language
    }

    try:
        response = requests.post(f"{AGENT_SERVER_URL}/execute_agent", json=agent_payload, timeout=90)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=500, detail=f"Agent Server connection failed: {e}")

@app.post("/save_memory")
def save_memory_endpoint(payload: MemoryPayload):
    """Envia um turno da conversa para o Agent Server para ingestão."""
    ingest_payload = {
        "conversation_data": {
            "user": payload.human_input,
            "ai": payload.ai_output,
            "profile": payload.profile_name,
            "language": payload.language,
        },
        "knowledge_client": "mem0"
    }
    try:
        response = requests.post(f"{AGENT_SERVER_URL}/ingest", json=ingest_payload, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=500, detail=f"Failed to send memory to Agent Server: {e}")