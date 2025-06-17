# Usar uma imagem base do Python
FROM python:3.11-slim

# Definir o diretório de trabalho
WORKDIR /app

# Instalar o Poetry (gerenciador de pacotes)
RUN pip install poetry

# Configurar o Poetry para não criar ambientes virtuais dentro do contêiner
RUN poetry config virtualenvs.create false

# Copiar os arquivos de dependências E os pacotes locais antes da instalação
COPY ./pyproject.toml ./poetry.lock* ./
COPY ./packages ./packages/

# Instalar TODAS as dependências, incluindo as locais em modo editável
RUN poetry install --without dev --no-interaction --no-ansi

# Agora, copie o resto do código da aplicação (a pasta "apps")
COPY ./apps ./apps/
COPY ./assets ./assets/

# Expor a porta (altere conforme o serviço)
EXPOSE 8000

# Comando para iniciar o serviço (altere conforme o serviço)
CMD ["poetry", "run", "uvicorn", "apps.agent_server.main:app", "--host", "0.0.0.0", "--port", "8000"]