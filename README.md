# 🦛 ai-central

AI-powered knowledge processing monorepo with persona-based interactions

## Overview

ai-central is a sophisticated AI assistant system that combines:
- **Persona-based AI interactions** with customizable profiles
- **Knowledge integration** from Neo4j graph database and Mem0 memory store
- **Microservices architecture** with FastAPI and Streamlit
- **Containerized deployment** with Docker Compose

## Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Streamlit UI  │────│   MCP Server    │────│  Agent Server   │
│     (8501)      │    │     (8000)      │    │     (8001)      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │                       │
                                │                       │
                       ┌─────────────────┐     ┌─────────────────┐
                       │     Neo4j       │     │     Mem0        │
                       │   (7474/7687)   │     │   (External)    │
                       └─────────────────┘     └─────────────────┘
```

### Components

- **Streamlit UI**: Web interface for user interactions
- **MCP Server**: Orchestrates requests, manages profiles and knowledge retrieval
- **Agent Server**: Executes LangChain agents with LLM integration
- **Neo4j**: Graph database for structured knowledge
- **Mem0**: Memory store for conversational context

## Features

- 🎭 **Multiple AI Personas**: Switch between different AI personalities (Physicist, Historian, etc.)
- 🧠 **Knowledge Integration**: Automatic context retrieval from knowledge bases
- 💬 **Chat Interface**: Intuitive conversation experience
- 🔄 **Real-time Processing**: Fast response times with async processing
- 📊 **Observability**: LangSmith integration for tracing and monitoring
- 🐳 **Containerized**: Easy deployment with Docker Compose

## Quick Start

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd ai-central
   ```

2. **Set up environment:**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

3. **Start the application:**
   ```bash
   docker-compose up --build
   ```

4. **Access the UI:**
   Open http://localhost:8501 in your browser

## Available Personas

- **Dr. Quantum (physicist-001)**: Theoretical physicist specializing in quantum mechanics
- **Professor Chronicle (historian-002)**: Distinguished historian with expertise in global history

## API Endpoints

### MCP Server (http://localhost:8000)
- `GET /health` - Health check
- `GET /profiles` - List available personas
- `GET /profiles/{profile_id}` - Get specific persona
- `POST /invoke` - Main orchestration endpoint

### Agent Server (http://localhost:8001)
- `GET /health` - Health check
- `POST /execute_agent` - Execute LangChain agent
- `POST /ingest` - Ingest conversation data

## Development

### Project Structure
```
ai-central/
├── apps/
│   ├── streamlit_ui/          # Web interface
│   ├── mcp_server/            # Orchestration service
│   └── agent_server/          # LLM execution service
├── packages/
│   ├── shared_models/         # Pydantic models
│   ├── knowledge_clients/     # Database clients
│   └── profile_manager/       # Profile management
├── assets/
│   └── profiles/              # AI persona definitions
└── docker-compose.yml         # Container orchestration
```

### Local Development

1. **Install dependencies:**
   ```bash
   pip install -e .
   pip install -e packages/shared_models
   pip install -e packages/knowledge_clients
   pip install -e packages/profile_manager
   ```

2. **Start Neo4j:**
   ```bash
   docker-compose up neo4j
   ```

3. **Run services:**
   ```bash
   # Terminal 1: MCP Server
   cd apps/mcp_server && python main.py

   # Terminal 2: Agent Server
   cd apps/agent_server && python main.py

   # Terminal 3: Streamlit UI
   cd apps/streamlit_ui && streamlit run main.py
   ```

## Configuration

### Environment Variables
- `OPENAI_API_KEY`: OpenAI API key for LLM responses
- `MEM0_API_KEY`: Mem0 API key for memory storage
- `LANGCHAIN_API_KEY`: LangSmith API key for tracing
- `NEO4J_URI`: Neo4j connection URI
- `NEO4J_USER`: Neo4j username
- `NEO4J_PASSWORD`: Neo4j password

### Adding New Personas

1. Create a new JSON file in `assets/profiles/`:
   ```json
   {
     "id": "scientist-003",
     "profile_name": "Dr. Watson",
     "persona": "You are Dr. Watson, a brilliant scientist...",
     "preferred_tools": ["neo4j", "calculation_tools"],
     "knowledge_domains": ["biology", "chemistry"],
     "communication_style": "analytical, curious",
     "constraints": ["Always cite sources", "Explain methodology"]
   }
   ```

2. The new persona will be automatically available in the UI

## Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed deployment instructions including:
- Docker Compose setup
- Cloud deployment (AWS, GCP, Azure)
- Production configuration
- Monitoring and scaling

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'Add amazing feature'`
4. Push to branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

For issues and questions:
- Create an issue on GitHub
- Check the [DEPLOYMENT.md](DEPLOYMENT.md) troubleshooting section
- Review service logs: `docker-compose logs [service_name]`