from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any
from langchain_openai import ChatOpenAI
from langchain.schema import SystemMessage, HumanMessage, AIMessage
import os

# --- Modelos de Dados (Pydantic) ---
class ChatMessage(BaseModel):
    role: str
    content: str

class AgentRequest(BaseModel):
    system_prompt: str
    user_query: str
    chat_history: List[ChatMessage]
    llm_model: str
    language: str = "en" # <-- NOVO: Recebe o idioma do MCP

class AgentResponse(BaseModel):
    response: str
    model_used: str

class IngestRequest(BaseModel):
    conversation_data: Dict[str, Any]
    knowledge_client: str

# --- Inicialização ---
app = FastAPI(title="Agent Execution Server")
# Supondo que os clientes de conhecimento existam como antes
# from knowledge_clients import Neo4jClient, Mem0Client
# neo4j_client = Neo4jClient()
# mem0_client = Mem0Client()

# --- Endpoints ---
@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.post("/execute_agent", response_model=AgentResponse)
def execute_agent(request: AgentRequest):
    try:
        llm = ChatOpenAI(model=request.llm_model, temperature=0.7)

        # Adiciona a instrução de idioma ao prompt do sistema
        language_instruction = f"IMPORTANT: You MUST respond in the following language, and only in that language: {request.language}"
        final_system_prompt = f"{request.system_prompt}\n\n---\n\n{language_instruction}"

        messages = [SystemMessage(content=final_system_prompt)]
        for msg in request.chat_history:
            if msg.role == "user":
                messages.append(HumanMessage(content=msg.content))
            elif msg.role == "assistant":
                messages.append(AIMessage(content=msg.content))
        messages.append(HumanMessage(content=request.user_query))

        ai_response = llm.invoke(messages)
        
        return AgentResponse(
            response=ai_response.content,
            model_used=request.llm_model
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/ingest")
def ingest_data(request: IngestRequest):
    # Lógica de ingestão (usando os clientes de conhecimento)
    client_name = request.knowledge_client
    # if client_name == "mem0":
    #     mem0_client.ingest(request.conversation_data)
    # elif client_name == "neo4j":
    #     neo4j_client.ingest(request.conversation_data)
    # else:
    #     raise HTTPException(status_code=400, detail="Invalid knowledge client")
    
    print(f"Data received for ingestion in {client_name}: {request.conversation_data}")
    return {"status": "success", "message": f"Data sent for ingestion to {client_name}."}