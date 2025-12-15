import csv
import pyodbc
from config import Config

# SQL Queries para el análisis
SQL_QUERIES = {
    "productos_mas_vendidos": """
        SELECT TOP 5
            p.nombre,
            SUM(dp.cantidad) as total_vendido
        FROM detalle_pedidos dp
        JOIN productos p ON dp.id_producto = p.id_producto
        GROUP BY p.nombre
        ORDER BY total_vendido DESC;
    """,
    "ventas_por_hora": """
        SELECT
            DATEPART(hour, p.fecha_hora) as hora,
            COUNT(p.id_pedido) as numero_de_pedidos,
            SUM(p.total) as total_ventas
        FROM pedidos p
        GROUP BY DATEPART(hour, p.fecha_hora)
        ORDER BY hora;
    """,
    "resumen_general": """
        SELECT
            COUNT(id_pedido) as total_pedidos,
            SUM(total) as ingresos_totales,
            AVG(total) as ticket_promedio
        FROM pedidos;
    """
}

def generate_report():
    """Se conecta a la BD, ejecuta las consultas y guarda los resultados en un CSV."""
    print("Generando reporte de ventas...")
    cnxn = None
    try:
        cnxn = pyodbc.connect(Config.CONNECTION_STRING)
        cursor = cnxn.cursor()

        with open('reporte_ventas.csv', 'w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)

            # --- Ejecutando y escribiendo el resumen general ---
            writer.writerow(['--- RESUMEN GENERAL ---'])
            cursor.execute(SQL_QUERIES['resumen_general'])
            writer.writerow(['Total Pedidos', 'Ingresos Totales', 'Ticket Promedio'])
            writer.writerows(cursor.fetchall())
            writer.writerow([]) # Linea en blanco

            # --- Ejecutando y escribiendo productos más vendidos ---
            writer.writerow(['--- 5 PRODUCTOS MÁS VENDIDOS ---'])
            cursor.execute(SQL_QUERIES['productos_mas_vendidos'])
            writer.writerow(['Producto', 'Total Vendido'])
            writer.writerows(cursor.fetchall())
            writer.writerow([]) # Linea en blanco

            # --- Ejecutando y escribiendo ventas por hora ---
            writer.writerow(['--- VENTAS POR HORA DEL DÍA ---'])
            cursor.execute(SQL_QUERIES['ventas_por_hora'])
            writer.writerow(['Hora', 'Numero de Pedidos', 'Total de Ventas'])
            writer.writerows(cursor.fetchall())

        print("\n¡Reporte 'reporte_ventas.csv' generado exitosamente!")

    except Exception as e:
        print(f"Ocurrió un error al generar el reporte: {e}")
    finally:
        if cnxn:
            cnxn.close()

if __name__ == '__main__':
    generate_report()