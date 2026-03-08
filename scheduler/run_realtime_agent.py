import time
import sys
import os
import random

# Add root folder to sys path to import the existing modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from news_collector.fetch_news import fetch_news, load_processed_urls, save_processed_urls
from article_writer.process_single_article import process_single_article

# Configuración del bot en tiempo real
POLL_INTERVAL_MINUTES = 5
MAX_NEW_ARTICLES_PER_CATEGORY_PER_CYCLE = 1 # Para evitar hacer spam en el sitio de golpe

def run_realtime_cycle():
    print(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] Iniciando escaneo en tiempo real de fuentes de noticias...")
    
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.chdir(base_dir)
    
    # 1. Obtener SÓLO las noticias que nunca hemos visto antes
    processed_urls = load_processed_urls()
    initial_count = len(processed_urls)
    
    try:
        new_articles = fetch_news(return_only_new=True)
    except Exception as e:
        print(f"Error obteniendo noticias: {e}")
        return
        
    if not new_articles:
        print("No se detectaron noticias nuevas en este ciclo.")
        return
        
    # Agrupar por categoría
    articles_by_category = {}
    for article in new_articles:
        cat = article['category']
        if cat not in articles_by_category:
            articles_by_category[cat] = []
        articles_by_category[cat].append(article)
        
    print(f"Encontradas {len(new_articles)} noticias nuevas en total.")
    
    # 2. Procesar noticias nuevas (con límite para no saturar)
    processed_in_this_cycle = 0
    
    for category, articles in articles_by_category.items():
        # Mezclar un poco para no agarrar siempre el mismo sub-feed primero si hay varios
        random.shuffle(articles)
        
        processed_for_category = 0
        for article in articles:
            if processed_for_category >= MAX_NEW_ARTICLES_PER_CATEGORY_PER_CYCLE:
                break
                
            print(f"\n--- Procesando nueva alerta ({category}) ---")
            print(f"Titular: {article['title']}")
            print(f"Fuente: {article['source']}")
            
            # Ejecutar el pipeline de un solo artículo
            success = process_single_article(article)
            
            # Sin importar si fue un éxito o si falló (ej. IA lo marcó como duplicado o no tenía foto),
            # lo marcamos como procesado para no volver a intentar NUNCA MÁS con esta URL.
            processed_urls.add(article['link'])
            
            if success:
                processed_for_category += 1
                processed_in_this_cycle += 1
                
    # 3. Guardar estado
    save_processed_urls(processed_urls)
    final_count = len(processed_urls)
    
    print(f"\nCiclo en tiempo real completado.")
    print(f"Artículos publicados exitosamente: {processed_in_this_cycle}")
    print(f"URLs cacheadas en memoria: {final_count} (+{final_count - initial_count} nuevas descartadas/procesadas)")

if __name__ == "__main__":
    print("=" * 60)
    print("  INICIANDO AGENTE AI DE NOTICIAS EN TIEMPO REAL")
    print("=" * 60)
    print(f"El bot escaneará las fuentes cada {POLL_INTERVAL_MINUTES} minutos.")
    print("El detector de tendencias masivas está desactivado.")
    print("Las noticias se publicarán individualmente apenas sean detectadas.")
    print("=" * 60)
    
    # Primera ejecución
    run_realtime_cycle()
    
    # Loop de tiempo real
    while True:
        print(f"\nEsperando {POLL_INTERVAL_MINUTES} minutos para el próximo escaneo...")
        time.sleep(POLL_INTERVAL_MINUTES * 60)
        run_realtime_cycle()
