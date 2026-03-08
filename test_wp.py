import os
import requests
from requests.auth import HTTPBasicAuth
from dotenv import load_dotenv

load_dotenv()

WP_URL = os.getenv("WP_URL")
WP_USER = os.getenv("WP_USER")
WP_PASSWORD = os.getenv("WP_PASSWORD")

def test_wp_connection():
    if not WP_URL:
        print("Falta WP_URL")
        return
        
    print(f"Probando conexión a: {WP_URL}")
    url = f"{WP_URL.rstrip('/')}/wp-json/wp/v2/posts"
    print(f"Endpoint: {url}")
    
    # 1. Probar GET sin autenticación
    try:
        res = requests.get(url, timeout=10)
        print(f"\nGET /posts (Sin autenticación)")
        print(f"Status: {res.status_code}")
        if res.status_code == 200:
            print("REST API está abierta para lectura.")
        else:
            print("Respuesta (primeros 200 chars):", res.text[:200])
    except Exception as e:
         print(f"Error en GET: {e}")
         
    # 2. Probar POST con autenticación (post de prueba en borrador)
    try:
        data = {
            "title": "Prueba de API REST",
            "content": "Este es un post de prueba.",
            "status": "draft"
        }
        print(f"\nPOST /posts (Con Autenticación Básica)")
        print(f"Usuario: {WP_USER}")
        print("Intentando publicar un borrador...")
        res = requests.post(url, json=data, auth=HTTPBasicAuth(WP_USER, WP_PASSWORD), timeout=20)
        
        print(f"Status: {res.status_code}")
        if res.status_code == 201:
            print("¡Éxito! Post creado.")
            print("Link:", res.json().get('link'))
        else:
            print("Fallo. Respuesta del servidor:")
            ctype = res.headers.get('content-type', '')
            if 'json' in ctype:
                print(res.json())
            else:
                # Mostrar solo el inicio de la respuesta si es HTML
                print("HTML recibido. Posible bloqueo de seguridad o endpoint incorrecto.")
                print(res.text[:500])
                
    except Exception as e:
         print(f"Error en POST: {e}")

if __name__ == "__main__":
    test_wp_connection()
