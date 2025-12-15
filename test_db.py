# test_db.py
import db_manager

print("Intentando obtener productos de la base de datos...")

try:
    lista_de_productos = db_manager.get_products()

    if lista_de_productos:
        print("\n¡Conexión exitosa! Se encontraron los siguientes productos:")
        for producto in lista_de_productos:
            print(f"  - ID: {producto['id']}, Nombre: {producto['nombre']}, Precio: {producto['precio']}")
    else:
        print("\nConexión exitosa, pero no se encontraron productos en la tabla.")
        print("Asegúrate de haber ejecutado el script SQL para insertar los productos de ejemplo.")

except Exception as e:
    print(f"\n--- ¡ERROR! No se pudo conectar a la base de datos. ---")
    print(f"Detalle del error: {e}")