from typing import Dict, List, Any, Optional
import os
from .base import KnowledgeClient

try:
    from mem0 import Memory
    MEM0_AVAILABLE = True
except ImportError:
    MEM0_AVAILABLE = False


class Mem0Client(KnowledgeClient):
    """Mem0 knowledge client with real implementation."""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("MEM0_API_KEY")
        self.memory = None
        self.connected = False
    
    def connect(self) -> bool:
        """Establish connection to Mem0 service."""
        if not MEM0_AVAILABLE:
            print("[MOCK] Mem0 library not available, using mock implementation")
            self.connected = True
            return True
        
        try:
            config = {}
            if self.api_key:
                config["api_key"] = self.api_key
            
            self.memory = Memory(config=config)
            self.connected = True
            print("Connected to Mem0 service")
            return True
        except Exception as e:
            print(f"Failed to connect to Mem0: {e}")
            print("[MOCK] Using mock implementation instead")
            self.connected = True  # Use mock mode
            return True
    
    def disconnect(self) -> bool:
        """Close connection to Mem0 service."""
        self.memory = None
        self.connected = False
        print("Disconnected from Mem0")
        return True
    
    def search(self, query: str, **kwargs) -> List[Dict[str, Any]]:
        """Search Mem0 memory store."""
        if not self.connected:
            self.connect()
        
        if not MEM0_AVAILABLE or not self.memory:
            # Mock implementation
            print(f"[MOCK] Searching Mem0 with query: {query}")
            return [
                {
                    "source": "mem0",
                    "content": f"Mock Mem0 memory result for query: {query}",
                    "confidence": 0.78,
                    "metadata": {"memory_type": "episodic", "recency": "recent"}
                }
            ]
        
        try:
            # Get user_id from kwargs or use default
            user_id = kwargs.get("user_id", "default_user")
            
            # Search memories
            memories = self.memory.search(query, user_id=user_id)
            
            results = []
            for memory in memories:
                results.append({
                    "source": "mem0",
                    "content": memory.get("text", ""),
                    "confidence": memory.get("score", 0.0),
                    "metadata": {
                        "memory_id": memory.get("id"),
                        "memory_type": memory.get("type", "unknown"),
                        "timestamp": memory.get("created_at"),
                        "user_id": user_id
                    }
                })
            
            return results
            
        except Exception as e:
            print(f"Error searching Mem0: {e}")
            return []
    
    def ingest(self, data: Dict[str, Any], **kwargs) -> bool:
        """Ingest data into Mem0 memory store."""
        if not self.connected:
            self.connect()
        
        if not MEM0_AVAILABLE or not self.memory:
            # Mock implementation
            print(f"[MOCK] Storing memory in Mem0: {data.get('content', 'No content')[:50]}...")
            return True
        
        try:
            # Get user_id from kwargs or use default
            user_id = kwargs.get("user_id", "default_user")
            
            # Extract content to store
            content = data.get("content", "")
            if isinstance(content, dict):
                content = str(content)
            
            # Add memory
            result = self.memory.add(content, user_id=user_id)
            
            print(f"Stored memory in Mem0: {content[:50]}...")
            return bool(result)
            
        except Exception as e:
            print(f"Error ingesting data into Mem0: {e}")
            return False