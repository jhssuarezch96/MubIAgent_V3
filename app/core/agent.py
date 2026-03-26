def ask_agent_stream(question, product_memory=None):
    yield "Pensando...\n"
    yield f"Respuesta simulada para: {question}"