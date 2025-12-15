# bot.py
import ai_manager # Solo necesitamos importar nuestro cerebro de IA

def process_message(user_id, message):
    """
    Procesa el mensaje del usuario pasándolo directamente al gestor de IA.
    """
    # Ya no necesitamos ninguna lógica de if/elif aquí.
    # La IA decidirá qué hacer, si saludar, mostrar el catálogo,
    # añadir al carrito o cualquier otra cosa.
    response = ai_manager.get_ai_response(user_id, message)
    
    return response