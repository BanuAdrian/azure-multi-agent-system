from config import ai_client, DEPLOYMENT_NAME

def determine_agent(user_input):
    """Router Agent: Decides who answers."""
    router_prompt = """
    Esti un sistem de rutare. Analizeaza intrebarea utilizatorului.
    Daca e despre programare, cloud, erori, SQL -> Raspunde doar: IT_EXPERT
    Daca e despre bani, economie, bursa, investitii -> Raspunde doar: FINANCE_EXPERT
    Pentru orice altceva -> Raspunde doar: GENERAL_ASSISTANT
    """
    response = ai_client.chat.completions.create(
        model=DEPLOYMENT_NAME,
        messages=[{"role": "system", "content": router_prompt}, {"role": "user", "content": user_input}]
    )
    return response.choices[0].message.content.strip()

def get_agent_config(agent_type):
    """Returns the configuration (name and prompt) for the selected agent."""
    if "IT_EXPERT" in agent_type:
        return "IT Expert", "Esti un expert IT."
    elif "FINANCE_EXPERT" in agent_type:
        return "Finance Expert", "Esti un expert financiar."
    else:
        return "Asistent", "Esti un asistent util."