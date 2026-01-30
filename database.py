from datetime import datetime
from azure.data.tables import UpdateMode
from config import table_client  # Import the already configured client

# --- USER PREFERENCES ---
def get_user_preferences(user_id):
    """Reads the saved user preferences."""
    try:
        entity = table_client.get_entity(partition_key="USER_PROFILES", row_key=user_id)
        return entity.get("Preferences", "Esti un asistent util.")
    except Exception:
        return "Esti un asistent util."

def save_user_preferences(user_id, preferences_text):
    """Saves the user preferences."""
    entity = {
        "PartitionKey": "USER_PROFILES", 
        "RowKey": user_id,               
        "Preferences": preferences_text,
        "LastUpdated": datetime.now().isoformat()
    }
    table_client.upsert_entity(entity=entity, mode=UpdateMode.REPLACE)

# --- CONVERSATIONS INDEX ---
def get_conversations_list(user_id):
    """Retrieves the list of conversations."""
    index_partition = f"{user_id}_INDEX"
    filter_query = f"PartitionKey eq '{index_partition}'"
    try:
        entities = table_client.query_entities(filter_query)
        return sorted(list(entities), key=lambda x: x.get('LastActive', ''), reverse=True)
    except Exception:
        return []

def update_conversation_index(user_id, conversation_id, title=None):
    """Updates the conversation index."""
    index_partition = f"{user_id}_INDEX"
    entity = {
        "PartitionKey": index_partition,
        "RowKey": conversation_id,
        "LastActive": datetime.now().isoformat()
    }
    if title:
        entity["Title"] = title[:30] + "..."
        
    table_client.upsert_entity(entity=entity, mode=UpdateMode.MERGE)

# --- CHAT MESSAGES ---
def get_chat_history(session_key):
    """Reads the history."""
    filter_query = f"PartitionKey eq '{session_key}'"
    try:
        entities = table_client.query_entities(filter_query)
        history = sorted(list(entities), key=lambda x: x['RowKey'], reverse=True)
        return history
    except Exception:
        return []

def save_message(user_id, conversation_id, role, content, agent_name="System"):
    """Saves the message."""
    session_key = f"{user_id}_{conversation_id}"
    inverted_time = str(10**13 - int(datetime.now().timestamp() * 1000))
    
    entity = {
        "PartitionKey": session_key,
        "RowKey": inverted_time,
        "Role": role,
        "Content": content,
        "AgentName": agent_name
    }
    table_client.create_entity(entity=entity)
    
    # Always update LastActive, but do not overwrite Title here (handled in app.py for first msg)
    update_conversation_index(user_id, conversation_id)