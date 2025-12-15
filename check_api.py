# check_api.py
import google.generativeai as genai
from config import Config
import os

# Verificamos que la clave se está cargando correctamente desde config.py
api_key = Config.GEMINI_API_KEY
if not api_key:
    print("--- ¡ERROR! ---")
    print("No se encontró la variable GEMINI_API_KEY en tu archivo .env o config.py.")
    print("Asegúrate de haberla añadido y guardado correctamente.")
else:
    print(f"Clave API encontrada. Intentando conectar a Google AI...")
    try:
        genai.configure(api_key=api_key)

        print("\nModelos disponibles para tu clave API:")
        print("---------------------------------------")
        model_found = False
        for m in genai.list_models():
            # Verificamos si el modelo es compatible con la función que necesitamos ('generateContent')
            if 'generateContent' in m.supported_generation_methods:
                print(f"  - {m.name}")
                model_found = True

        if not model_found:
            print("No se encontraron modelos compatibles. Esto puede indicar un problema con la configuración de tu proyecto en Google Cloud.")

    except Exception as e:
        print(f"\n--- ¡ERROR DE CONEXIÓN! ---")
        print(f"Ocurrió un error al intentar usar la clave API: {e}")
        print("Verifica que la clave esté bien copiada y que tu proyecto de Google Cloud esté activo.")