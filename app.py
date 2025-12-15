from flask import Flask, request, render_template, redirect, url_for
from twilio.twiml.messaging_response import MessagingResponse
import bot
import traceback
import db_manager 

app = Flask(__name__)

# --- WEBHOOK DE WHATSAPP ---
@app.route('/whatsapp', methods=['POST'])
def whatsapp_webhook():
    """Webhook para los mensajes entrantes de WhatsApp."""
    try:
        incoming_msg = request.values.get('Body', '').lower().strip()
        sender_id = request.values.get('From', '')

        response_text = bot.process_message(sender_id, incoming_msg)

        resp = MessagingResponse()
        resp.message(response_text)
        return str(resp)

    except Exception as e:
        print("!!! OCURRIÓ UN ERROR GRAVE !!!")
        print(traceback.format_exc())
        
        error_message_for_whatsapp = f"Ocurrió un error en el bot: {e}"
        resp = MessagingResponse()
        resp.message(error_message_for_whatsapp)
        return str(resp)

# --- RUTAS DEL PANEL DE ADMINISTRADOR ---
@app.route('/admin')
def admin_dashboard():
    """Muestra el panel de administración."""
    stats = db_manager.get_sales_stats()
    products = db_manager.get_products()
    return render_template('admin.html', stats=stats, products=products)

@app.route('/admin/add_product', methods=['POST'])
def add_new_product():
    """Ruta para procesar el formulario de nuevo producto."""
    nombre = request.form.get('nombre')
    descripcion = request.form.get('descripcion')
    precio = request.form.get('precio')
    stock = request.form.get('stock')
    
    if precio and stock:
        db_manager.add_product(nombre, descripcion, float(precio), int(stock))
    
    return redirect(url_for('admin_dashboard'))

if __name__ == '__main__':
    app.run(port=5000, debug=True)