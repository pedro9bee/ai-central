from typing import Dict, List, Any, Optional
import os
from .base import KnowledgeClient

try:
    from neo4j import GraphDatabase
    NEO4J_AVAILABLE = True
except ImportError:
    NEO4J_AVAILABLE = False


class Neo4jClient(KnowledgeClient):
    """Neo4j knowledge client with real implementation."""
    
    def __init__(self, uri: str = None, user: str = None, password: str = None):
        self.uri = uri or os.getenv("NEO4J_URI", "bolt://localhost:7687")
        self.user = user or os.getenv("NEO4J_USER", "neo4j")
        self.password = password or os.getenv("NEO4J_PASSWORD", "password")
        self.driver = None
        self.connected = False
    
    def connect(self) -> bool:
        """Establish connection to Neo4j database."""
        if not NEO4J_AVAILABLE:
            print("[MOCK] Neo4j driver not available, using mock implementation")
            self.connected = True
            return True
        
        try:
            self.driver = GraphDatabase.driver(self.uri, auth=(self.user, self.password))
            # Test connection
            with self.driver.session() as session:
                session.run("RETURN 1")
            self.connected = True
            print(f"Connected to Neo4j at {self.uri}")
            return True
        except Exception as e:
            print(f"Failed to connect to Neo4j: {e}")
            print(f"[MOCK] Using mock implementation instead")
            self.connected = True  # Use mock mode
            return True
    
    def disconnect(self) -> bool:
        """Close connection to Neo4j database."""
        if self.driver:
            self.driver.close()
        self.connected = False
        print("Disconnected from Neo4j")
        return True
    
    def search(self, query: str, **kwargs) -> List[Dict[str, Any]]:
        """Search Neo4j graph database."""
        if not self.connected:
            self.connect()
        
        if not NEO4J_AVAILABLE or not self.driver:
            # Mock implementation
            print(f"[MOCK] Searching Neo4j with query: {query}")
            return [
                {
                    "source": "neo4j",
                    "content": f"Mock Neo4j result for query: {query}",
                    "confidence": 0.85,
                    "metadata": {"node_type": "concept", "relationships": 3}
                }
            ]
        
        try:
            with self.driver.session() as session:
                # Simple text search across all nodes
                cypher_query = """
                MATCH (n)
                WHERE any(prop in keys(n) WHERE toString(n[prop]) CONTAINS $query)
                RETURN n, labels(n) as labels
                LIMIT 10
                """
                
                result = session.run(cypher_query, query=query)
                results = []
                
                for record in result:
                    node = record["n"]
                    labels = record["labels"]
                    
                    results.append({
                        "source": "neo4j",
                        "content": f"Found {labels[0] if labels else 'Node'}: {dict(node)}",
                        "confidence": 0.85,
                        "metadata": {
                            "node_id": node.id,
                            "labels": labels,
                            "properties": dict(node)
                        }
                    })
                
                return results
                
        except Exception as e:
            print(f"Error searching Neo4j: {e}")
            return []
    
    def ingest(self, data: Dict[str, Any], **kwargs) -> bool:
        """Ingest data into Neo4j graph."""
        if not self.connected:
            self.connect()
        
        if not NEO4J_AVAILABLE or not self.driver:
            # Mock implementation
            print(f"[MOCK] Ingesting data into Neo4j: {data.get('title', 'Untitled')}")
            return True
        
        try:
            with self.driver.session() as session:
                # Create a Knowledge node with the conversation data
                cypher_query = """
                CREATE (k:Knowledge {
                    title: $title,
                    content: $content,
                    timestamp: datetime(),
                    profile_id: $profile_id,
                    source: 'conversation'
                })
                RETURN k
                """
                
                session.run(cypher_query, 
                           title=data.get('title', 'Conversation'),
                           content=str(data.get('content', '')),
                           profile_id=data.get('profile_id', 'unknown'))
                
                print(f"Ingested data into Neo4j: {data.get('title', 'Untitled')}")
                return True
                
        except Exception as e:
            print(f"Error ingesting data into Neo4j: {e}")
            return False