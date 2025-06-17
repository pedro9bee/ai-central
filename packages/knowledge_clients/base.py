from abc import ABC, abstractmethod
from typing import Dict, List, Any


class KnowledgeClient(ABC):
    """Base class for knowledge database clients."""
    
    @abstractmethod
    def search(self, query: str, **kwargs) -> List[Dict[str, Any]]:
        """Search for relevant knowledge based on query."""
        pass
    
    @abstractmethod
    def ingest(self, data: Dict[str, Any], **kwargs) -> bool:
        """Ingest new data into the knowledge base."""
        pass
    
    @abstractmethod
    def connect(self) -> bool:
        """Establish connection to the knowledge base."""
        pass
    
    @abstractmethod
    def disconnect(self) -> bool:
        """Close connection to the knowledge base."""
        pass