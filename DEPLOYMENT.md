# ai-central Deployment Guide

This guide explains how to deploy the ai-central AI assistant system using Docker.

## Prerequisites

- Docker and Docker Compose installed
- API keys for external services (optional but recommended for full functionality)

## Quick Start

1. **Clone and navigate to the project:**
   ```bash
   git clone <repository-url>
   cd ai-central
   ```

2. **Set up environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env file with your API keys
   ```

3. **Build and start all services:**
   ```bash
   docker-compose up --build
   ```

4. **Access the application:**
   - Streamlit UI: http://localhost:8501
   - MCP API: http://localhost:8000
   - Agent API: http://localhost:8001
   - Neo4j Browser: http://localhost:7474

## Environment Variables

Create a `.env` file in the project root with the following variables:

```bash
# OpenAI API Key (required for real LLM responses)
OPENAI_API_KEY=your_openai_api_key_here

# Mem0 API Key (optional, uses mock if not provided)
MEM0_API_KEY=your_mem0_api_key_here

# LangSmith Configuration (optional, for tracing)
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=your_langsmith_api_key_here
LANGCHAIN_PROJECT=ai-central
LANGCHAIN_ENDPOINT=https://api.smith.langchain.com

# Neo4j Configuration (automatically configured in docker-compose)
NEO4J_URI=bolt://neo4j:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=password123
```

## Services

### 1. Neo4j Database
- **Port:** 7474 (HTTP), 7687 (Bolt)
- **Credentials:** neo4j/password123
- **Purpose:** Graph database for structured knowledge storage

### 2. MCP Server (Orchestrator)
- **Port:** 8000
- **Purpose:** Coordinates between UI, profiles, and knowledge bases
- **Health Check:** http://localhost:8000/health

### 3. Agent Server
- **Port:** 8001
- **Purpose:** Executes LangChain agents and manages LLM interactions
- **Health Check:** http://localhost:8001/health

### 4. Streamlit UI
- **Port:** 8501
- **Purpose:** User interface for interacting with the AI assistant
- **Health Check:** http://localhost:8501/_stcore/health

## Development Mode

For development with hot reloading:

```bash
# Start only the database
docker-compose up neo4j

# Run services locally with auto-reload
cd apps/mcp_server && python main.py &
cd apps/agent_server && python main.py &
cd apps/streamlit_ui && streamlit run main.py
```

## Production Deployment

### Using Docker Compose (Simple)

1. **Set production environment variables:**
   ```bash
   export OPENAI_API_KEY=your_production_key
   export MEM0_API_KEY=your_production_key
   # ... other variables
   ```

2. **Deploy with production settings:**
   ```bash
   docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
   ```

### Cloud Deployment (AWS/GCP/Azure)

1. **Build and push images to container registry:**
   ```bash
   # Tag images
   docker tag ai-central-mcp:latest your-registry/ai-central-mcp:latest
   docker tag ai-central-agent:latest your-registry/ai-central-agent:latest
   docker tag ai-central-ui:latest your-registry/ai-central-ui:latest

   # Push to registry
   docker push your-registry/ai-central-mcp:latest
   docker push your-registry/ai-central-agent:latest
   docker push your-registry/ai-central-ui:latest
   ```

2. **Deploy using cloud-specific methods:**
   - **AWS ECS:** Use task definitions with the pushed images
   - **GCP Cloud Run:** Deploy each service as a separate Cloud Run service
   - **Azure Container Instances:** Deploy using container groups
   - **Kubernetes:** Use the provided k8s manifests (if available)

### Using Paperspace

1. **Create a new Paperspace project**
2. **Upload the project files**
3. **Set environment variables in Paperspace dashboard**
4. **Run deployment command:**
   ```bash
   docker-compose up --build -d
   ```

## Monitoring and Logging

### Health Checks
All services include health checks. Monitor service status:
```bash
docker-compose ps
```

### Logs
View logs for debugging:
```bash
# All services
docker-compose logs

# Specific service
docker-compose logs mcp_server
docker-compose logs agent_server
docker-compose logs streamlit_ui
```

### LangSmith Tracing
If LangSmith is configured, traces will be available at:
https://smith.langchain.com/

## Data Persistence

### Neo4j Data
Neo4j data is persisted in Docker volumes:
- `neo4j_data`: Database files
- `neo4j_logs`: Log files

### Backup Neo4j Data
```bash
docker-compose exec neo4j neo4j-admin database dump --to-path=/backups system
docker-compose exec neo4j neo4j-admin database dump --to-path=/backups neo4j
```

## Scaling

### Horizontal Scaling
- **MCP Server:** Can be scaled behind a load balancer
- **Agent Server:** Can be horizontally scaled for concurrent requests
- **Streamlit UI:** Can run multiple instances behind a load balancer

### Vertical Scaling
- Increase memory/CPU allocations in docker-compose.yml
- Adjust Neo4j heap size with `NEO4J_dbms_memory_heap_initial_size`

## Troubleshooting

### Common Issues

1. **Services not starting:**
   ```bash
   docker-compose down
   docker-compose up --build
   ```

2. **Neo4j connection issues:**
   - Check Neo4j is healthy: `docker-compose ps`
   - Verify credentials in environment variables

3. **API key issues:**
   - Ensure `.env` file is properly configured
   - Check that environment variables are loaded

4. **Port conflicts:**
   - Modify ports in docker-compose.yml if needed
   - Ensure ports 7474, 7687, 8000, 8001, 8501 are available

### Getting Help

- Check service logs: `docker-compose logs [service_name]`
- Verify health endpoints are responding
- Ensure all environment variables are set correctly

## Security Considerations

- Change default Neo4j password in production
- Use strong API keys and rotate them regularly
- Consider using Docker secrets for sensitive data
- Enable TLS/SSL for production deployments
- Restrict network access using firewalls

## Updates and Maintenance

1. **Update application:**
   ```bash
   git pull
   docker-compose down
   docker-compose up --build
   ```

2. **Update dependencies:**
   - Modify pyproject.toml files
   - Rebuild containers: `docker-compose build --no-cache`

3. **Database maintenance:**
   - Regular Neo4j database backups
   - Monitor disk space usage
   - Clean up old logs and temporary files