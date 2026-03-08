import schedule
import time
import subprocess
import os
import sys

# Asegurar que ejecutamos dentro del entorno virtual si es necesario
# Si se ejecuta este script directamente, usará el python actual.
PYTHON_BIN = sys.executable

def job():
    print(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] Iniciando ciclo completo del Agente AI de Noticias...")
    
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.chdir(base_dir)
    
    try:
        # 1. Recolectar noticias
        print("\n--- PASO 1: Recolectar Noticias ---")
        subprocess.run([PYTHON_BIN, "news_collector/fetch_news.py"], check=True)
        
        # 2. Detectar tendencias
        print("\n--- PASO 2: Detectar Tendencias ---")
        subprocess.run([PYTHON_BIN, "trend_detector/detect_trends.py"], check=True)
        
        # 3. y 4. Generar Artículos e Imágenes
        print("\n--- PASO 3 y 4: Generar Artículos y sus Imágenes ---")
        subprocess.run([PYTHON_BIN, "article_writer/generate_article.py"], check=True)
        subprocess.run([PYTHON_BIN, "image_generator/create_image.py"], check=True)
        
        # 5. y 6. Publicar en WordPress
        print("\n--- PASO 5 y 6: Publicar en WordPress ---")
        subprocess.run([PYTHON_BIN, "wordpress_publisher/publish_post.py"])
        
        print("\nCiclo completado con éxito. Esperando a la siguiente ejecución...")
    except subprocess.CalledProcessError as e:
        print(f"\n[Error en el pipeline] El script {e.cmd} falló con código {e.returncode}.")
    except Exception as e:
        print(f"\n[Error] {e}")

if __name__ == "__main__":
    print("Iniciando Programador del Agente AI de Noticias")
    print("El agente se ejecutará cada 60 minutos (1 hora).")
    
    # Ejecutar la primera vez inmediatamente
    job()
    
    # Programar cada 60 minutos (1 hora)
    schedule.every(60).minutes.do(job)
    
    while True:
        schedule.run_pending()
        time.sleep(60)
