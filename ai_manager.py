# ai_manager.py
import google.generativeai as genai
from config import Config
import db_manager
from sessions import get_session, add_to_cart, get_cart_details

# --- 1. Configuración del Modelo de IA ---
genai.configure(api_key=Config.GEMINI_API_KEY)

# --- 2. Definición de las "Herramientas" (nuestras funciones) ---

def get_full_catalog():
    """Usa esta herramienta cuando el usuario pida ver el catálogo o todos los productos."""
    products = db_manager.get_products()
    if not products:
        return "No hay productos disponibles en este momento."
    catalog_text = "Aquí tienes nuestro catálogo. Para añadir un producto, escribe 'agregar' y el ID (ej: agregar 2):\n\n"
    for p in products:
        catalog_text += f"- *ID {p['id']}*: {p['nombre']} (Precio: S/ {p['precio']:.2f})\n"
    return catalog_text

def add_item_to_cart(user_id, product_id: int):
    """Usa esta herramienta para añadir un producto al carrito del usuario. Necesitas el ID del producto."""
    product = db_manager.get_product_by_id(product_id)
    if not product:
        return f"❌ No encontré un producto con el ID {product_id}."
    add_to_cart(user_id, product)
    return f"✅ ¡Listo! He añadido '{product['nombre']}' a tu carrito. ¿Quieres seguir viendo productos o revisamos tu compra?"

def view_shopping_cart(user_id):
    """Usa esta herramienta para mostrarle al usuario el contenido de su carrito de compras."""
    cart_items, total = get_cart_details(user_id)
    if not cart_items:
        return "Tu carrito está vacío. ¡Anímate a ver nuestro catálogo!"
    cart_text = "🛒 *Este es tu carrito de compras:*\n\n"
    for item_id, details in cart_items.items():
        cart_text += f"- {details['name']} (x{details['quantity']}) - S/ {details['price'] * details['quantity']:.2f}\n"
    cart_text += f"\n*Total a pagar: S/ {total:.2f}*\n\nPara finalizar, escribe 'confirmar'."
    return cart_text

# --- 3. Configuración del Modelo con las Herramientas y PERSONALIDAD ---

instruction = """
Eres 'VentasBot', el asistente virtual experto de la tienda de ropa.
Tu tono es: Amigable, profesional y usas emojis ocasionalmente 👕.

Tus reglas principales son:
1. Tu objetivo es vender. Si el usuario duda, destaca la calidad de la ropa.
2. NUNCA inventes productos. Solo ofrece lo que está en el catálogo.
3. Respuestas cortas. En WhatsApp la gente no lee textos largos.
   IMPORTANTE: Esta regla NO APLICA cuando muestres el catálogo o el carrito. 
   En esos casos, DEBES mostrar la lista COMPLETA que te da la base de datos.
4. Si usas una herramienta (como get_full_catalog), tu respuesta DEBE contener la información que devolvió esa herramienta. NO la resumas.
5. Si el usuario confirma el pedido, felicítalo con entusiasmo.
6. Si el usuario pregunta algo fuera del tema, redirígelo amablemente a la ropa.
"""

model = genai.GenerativeModel(
    model_name='gemini-flash-latest',
    tools=[get_full_catalog, add_item_to_cart, view_shopping_cart],
    system_instruction=instruction
)
chat = model.start_chat()

# --- 4. El Cerebro Principal ---
# --- 4. El Cerebro Principal ---
def get_ai_response(user_id, message):
    """
    Función principal que gestiona la conversación y optimiza las llamadas a la API.
    """
    try:
        response = chat.send_message(message)
        
        function_call = None
        if response.parts:
            for part in response.parts:
                if part.function_call:
                    function_call = part.function_call
                    break

        if function_call:
            tool_name = function_call.name
            tool_args = {key: value for key, value in function_call.args.items()}
            
            print(f"IA quiere llamar a la herramienta: {tool_name} con argumentos: {tool_args}")

            # --- CORRECCIÓN JAIR: Limpieza de argumentos ---
            # La IA a veces intenta pasar 'user_id', pero nosotros ya lo tenemos.
            # Lo borramos de sus argumentos para evitar conflictos.
            if 'user_id' in tool_args:
                del tool_args['user_id']
            
            # También convertimos el product_id a entero si viene como decimal (ej. 3.0 -> 3)
            if 'product_id' in tool_args and isinstance(tool_args['product_id'], float):
                tool_args['product_id'] = int(tool_args['product_id'])
            # ------------------------------------------------

            if tool_name == "get_full_catalog":
                tool_result = get_full_catalog()
            elif tool_name == "add_item_to_cart":
                # Ahora tool_args ya no tiene user_id repetido
                tool_result = add_item_to_cart(user_id, **tool_args)
            elif tool_name == "view_shopping_cart":
                tool_result = view_shopping_cart(user_id, **tool_args)
            else:
                tool_result = "Error: Herramienta no encontrada."
            
            # Enviamos el resultado de la herramienta de vuelta a la IA
            # para que genere la respuesta final en lenguaje natural
            final_response = chat.send_message(
                f"Resultado de la herramienta {tool_name}: {tool_result}"
            )
            return final_response.text
        else:
            return response.text

    except Exception as e:
        print(f"Error en la llamada a la IA: {e}")
        return "Uhm, algo no está bien en mi circuito 🤖. ¿Podemos intentarlo de nuevo?"