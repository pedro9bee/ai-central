from datetime import datetime
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: str = Field(..., description="Message role: 'user', 'assistant', or 'system'")
    content: str = Field(..., description="Message content")
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class Profile(BaseModel):
    id: str = Field(..., description="Unique profile identifier")
    profile_name: str = Field(..., description="Display name for the profile")
    persona: str = Field(..., description="Detailed persona description")
    preferred_tools: List[str] = Field(default_factory=list, description="List of preferred tools")
    knowledge_domains: List[str] = Field(default_factory=list, description="Areas of expertise")
    communication_style: str = Field(..., description="Communication style description")
    constraints: List[str] = Field(default_factory=list, description="Operating constraints")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class APIRequest(BaseModel):
    profile_id: str = Field(..., description="Selected profile ID")
    llm_model: str = Field(..., description="Selected LLM model")
    user_query: str = Field(..., description="User's query")
    chat_history: List[ChatMessage] = Field(default_factory=list, description="Previous chat messages")
    context: Optional[Dict[str, Any]] = Field(None, description="Additional context")


class APIResponse(BaseModel):
    response: str = Field(..., description="Generated response")
    profile_used: str = Field(..., description="Profile ID that was used")
    model_used: str = Field(..., description="LLM model that was used")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Response metadata")
    knowledge_sources: List[str] = Field(default_factory=list, description="Sources used for knowledge")