# sessions.py

# Guardaremos las sesiones de los usuarios en un diccionario en memoria.
# La clave será el número de WhatsApp del usuario.
user_sessions = {}

def get_session(user_id):
    """Obtiene la sesión de un usuario o crea una nueva si no existe."""
    if user_id not in user_sessions:
        # El carrito ahora será un diccionario para guardar producto y cantidad
        user_sessions[user_id] = {'cart': {}}
    return user_sessions[user_id]

def add_to_cart(user_id, product):
    """Añade un producto al carrito de un usuario."""
    session = get_session(user_id)
    product_id = product['id']

    # Si el producto ya está en el carrito, aumentamos la cantidad. Si no, lo añadimos.
    if product_id in session['cart']:
        session['cart'][product_id]['quantity'] += 1
    else:
        session['cart'][product_id] = {
            'name': product['nombre'],
            'price': product['precio'],
            'quantity': 1
        }

        # Pega esto al final de tu archivo sessions.py

#obtener los detalles del carrito y el total de la compra
def get_cart_details(user_id):
    """Obtiene los items del carrito y calcula el total."""
    session = get_session(user_id)
    cart_items = session.get('cart', {})
    
    total = 0
    for item_id, item_details in cart_items.items():
        total += item_details['price'] * item_details['quantity']
        
    return cart_items, total

#función para limpiar el carrito una vez que el pedido se haya confirmado.

def clear_cart(user_id):
    """Vacía el carrito de un usuario después de confirmar el pedido."""
    session = get_session(user_id)
    session['cart'] = {}