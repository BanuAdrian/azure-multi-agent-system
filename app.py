import streamlit as st
import uuid
from config import ai_client, DEPLOYMENT_NAME, HISTORY_DIM
import database as db  # Import database functions
import agents          # Import agents logic

st.title("Azure Multi-Agent System")
st.caption("Proiect TCC4ML - Memorie persistenta & User Profiles")

# --- STATE MANAGEMENT ---
if "user_id" not in st.session_state:
    # Check if user_id is in query params
    if "user_id" in st.query_params:
        st.session_state.user_id = st.query_params["user_id"]
    else:
        st.session_state.user_id = "Adrian"
        st.query_params["user_id"] = "Adrian"

if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = str(uuid.uuid4())

# Load initial preferences
if "loaded_prefs" not in st.session_state:
    st.session_state.loaded_prefs = db.get_user_preferences(st.session_state.user_id)

def create_new_chat():
    st.session_state.conversation_id = str(uuid.uuid4())

# --- SIDEBAR ---
with st.sidebar:
    st.title("Panou Control")
    
    # 1. Login / Change User
    input_user = st.text_input("Nume Utilizator:", value=st.session_state.user_id)
    
    if input_user != st.session_state.user_id:
        st.session_state.user_id = input_user
        st.query_params["user_id"] = input_user
        create_new_chat()
        st.session_state.loaded_prefs = db.get_user_preferences(input_user)
        st.rerun()
        
    st.divider()
    
    # 2. Conversation Selector
    st.subheader("Istoric Conversatii")
    conversations = db.get_conversations_list(st.session_state.user_id)
    
    options = {c['RowKey']: f"{c.get('Title', 'Fara Titlu')}" for c in conversations}
    if st.session_state.conversation_id not in options:
        options[st.session_state.conversation_id] = "Conversatie Noua (Curenta)"
    
    selected_conv_id = st.selectbox(
        "Alege o conversatie:",
        options=list(options.keys()),
        format_func=lambda x: options[x],
        index=list(options.keys()).index(st.session_state.conversation_id) if st.session_state.conversation_id in options else 0
    )
    
    if selected_conv_id != st.session_state.conversation_id:
        st.session_state.conversation_id = selected_conv_id
        st.rerun()

    if st.button("Chat Nou", type="primary"):
        create_new_chat()
        st.rerun()

    st.divider()
    
    # 3. Preferences
    st.write("**Setari Profil**")
    dynamic_key = f"pref_input_{st.session_state.user_id}"
    
    user_preferences = st.text_area(
        "Preferinte Comportament:", 
        value=st.session_state.loaded_prefs,
        height=100,
        key=dynamic_key
    )
    
    if st.button("💾 Salveaza Preferinte"):
        db.save_user_preferences(st.session_state.user_id, user_preferences)
        st.session_state.loaded_prefs = user_preferences
        st.toast("Preferintele au fost salvate permanent!", icon="✅")

# --- MAIN CHAT AREA ---
current_session_key = f"{st.session_state.user_id}_{st.session_state.conversation_id}"
history = db.get_chat_history(current_session_key)

if not history:
    st.info("Incepe o conversatie noua.")

# Display previous messages
for msg in history:
    with st.chat_message(msg["Role"]):
        if msg["Role"] == "assistant":
            st.write(f"**{msg.get('AgentName', 'AI')}:** {msg['Content']}")
        else:
            st.write(msg["Content"])

# Input and Processing
if prompt := st.chat_input("Scrie mesajul tau..."):
    # Display User
    with st.chat_message("user"):
        st.write(prompt)
    
    # If this is the first message, set the conversation title
    if len(history) == 0:
        db.update_conversation_index(st.session_state.user_id, st.session_state.conversation_id, title=prompt)

    # Save User
    db.save_message(st.session_state.user_id, st.session_state.conversation_id, "user", prompt)

    # 1. Router Agent
    selected_agent_type = agents.determine_agent(prompt)
    agent_display_name, base_instruction = agents.get_agent_config(selected_agent_type)
    
    # 2. Construct Prompt
    final_system_prompt = f"{base_instruction} {user_preferences}"
    
    context_messages = [{"role": "system", "content": final_system_prompt}]
    for msg in history[-HISTORY_DIM:]: 
        context_messages.append({"role": msg["Role"], "content": msg["Content"]})
    context_messages.append({"role": "user", "content": prompt})

    # 3. Generate Response (Stream)
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        
        stream = ai_client.chat.completions.create(
            model=DEPLOYMENT_NAME,
            messages=context_messages,
            stream=True
        )
        
        for chunk in stream:
            if chunk.choices and chunk.choices[0].delta.content:
                full_response += chunk.choices[0].delta.content
                message_placeholder.markdown(f"**{agent_display_name}:** {full_response}|")
        
        message_placeholder.markdown(f"**{agent_display_name}:** {full_response}")
    
    # Save AI
    db.save_message(st.session_state.user_id, st.session_state.conversation_id, "assistant", full_response, agent_display_name)
    
    # Refresh for title on first conversation
    if len(history) == 0:
        st.rerun()