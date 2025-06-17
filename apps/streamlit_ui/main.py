import streamlit as st
import requests
from typing import List, Dict, Any
from langdetect import detect, LangDetectException

# --- Configuração da Página ---
st.set_page_config(
    page_title="ai-central Assistant",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Constantes e Configuração ---
MCP_SERVER_URL = "http://mcp_server:8000"
AVAILABLE_MODELS = ["gpt-4-turbo", "gpt-3.5-turbo", "claude-3-sonnet-20240229"]

# --- Funções de API ---
def get_profiles_from_mcp() -> List[Dict[str, Any]]:
    """Busca os perfis de persona do servidor MCP."""
    try:
        response = requests.get(f"{MCP_SERVER_URL}/profiles", timeout=10)
        response.raise_for_status()
        return response.json().get("profiles", [])
    except requests.exceptions.RequestException:
        st.sidebar.error("MCP server offline.", icon="🚨")
        return []

def invoke_mcp_agent(payload: dict):
    """Envia um prompt para o servidor MCP e obtém uma resposta."""
    try:
        response = requests.post(f"{MCP_SERVER_URL}/invoke", json=payload, timeout=90)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"Connection to MCP failed: {e}"}

def save_memory_to_mcp(human_input: str, ai_output: str, profile_name: str, language: str):
    """Envia um turno da conversa para o MCP server para ser salvo na memória."""
    try:
        payload = {
            "human_input": human_input,
            "ai_output": ai_output,
            "profile_name": profile_name,
            "language": language
        }
        response = requests.post(f"{MCP_SERVER_URL}/save_memory", json=payload, timeout=15)
        response.raise_for_status()
        st.toast("Memória salva no Mem0!", icon="💾")
    except requests.exceptions.RequestException:
        st.toast("Falha ao salvar memória.", icon="❌")


# --- Inicialização do Estado da Sessão ---
if "messages" not in st.session_state:
    st.session_state.messages = []
if "profiles" not in st.session_state:
    st.session_state.profiles = get_profiles_from_mcp()

# --- Barra Lateral (Sidebar) com UI Melhorada ---
with st.sidebar:
    st.title("🛠️ Configuration")
    
    if st.session_state.profiles:
        profile_options = {p["name"]: p["id"] for p in st.session_state.profiles}
        profile_names = list(profile_options.keys())
        
        selected_profile_name = st.selectbox(
            "👤 Select AI Persona",
            options=profile_names,
            help="Choose the AI personality to interact with."
        )
        selected_profile_id = profile_options[selected_profile_name]
        
        selected_model = st.selectbox(
            "🧠 Select LLM Model",
            options=AVAILABLE_MODELS,
            help="Choose the language model that will power the AI."
        )

        st.divider()
        st.info(f"**Persona Ativa:** {selected_profile_name}\n\n**Modelo:** {selected_model}")
        
        if st.button("Clear Chat History", use_container_width=True):
            st.session_state.messages = []
            st.rerun()
    else:
        st.error("Could not load AI Personas.")

# --- Área Principal do Chat ---
st.title("🤖 ai-central Assistant")
st.caption("Your advanced research partner with persona-based interactions.")

# Mensagem de boas-vindas se o chat estiver vazio
if not st.session_state.messages:
    st.info("Select a Persona and Model from the sidebar and ask me anything to begin!")

# Exibe o histórico de mensagens
for i, msg in enumerate(st.session_state.messages):
    with st.chat_message(msg["role"], avatar="👤" if msg["role"] == "user" else "🤖"):
        st.markdown(msg["content"])
        # Adiciona detalhes e botão de salvar para respostas da IA
        if msg["role"] == "assistant" and "profile_name" in msg:
            st.caption(f"Respondido por {msg['profile_name']} usando {msg['model_used']}")
            if st.button("Salvar na Memória", key=f"save_{i}", help="Salva esta interação no Mem0"):
                user_prompt = st.session_state.messages[i-1]["content"]
                save_memory_to_mcp(
                    human_input=user_prompt,
                    ai_output=msg["content"],
                    profile_name=msg["profile_name"],
                    language=msg.get("language", "en")
                )


# Input do usuário no final da página
if prompt := st.chat_input("Ask me anything..."):
    if 'selected_profile_id' in locals():
        # Adiciona mensagem do usuário ao chat
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # FEATURE: Detecta o idioma do prompt do usuário
        try:
            lang = detect(prompt)
        except LangDetectException:
            lang = "en" # Default para inglês se a detecção falhar

        # Monta o payload para o backend
        payload = {
            "profile_id": selected_profile_id,
            "user_query": prompt,
            "llm_model": selected_model,
            "language": lang,
            "chat_history": [
                {"role": m["role"], "content": m["content"]}
                for m in st.session_state.messages[:-1]
            ],
        }

        # Invoca o agente e obtém a resposta
        with st.chat_message("user", avatar="👤"):
            st.markdown(prompt)

        with st.chat_message("assistant", avatar="🤖"):
            with st.spinner("O Professor está pensando..."):
                response_data = invoke_mcp_agent(payload)

            if "error" in response_data:
                st.error(response_data["error"])
            else:
                ai_response = response_data.get("response", "Desculpe, não consegui processar seu pedido.")
                st.markdown(ai_response)
                # Adiciona a resposta da IA ao histórico com metadados
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": ai_response,
                    "profile_name": selected_profile_name,
                    "model_used": response_data.get("model_used", "unknown"),
                    "language": lang
                })
        
        st.rerun()