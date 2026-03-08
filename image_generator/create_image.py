import os
import json
import requests
from bs4 import BeautifulSoup
import time
from googlenewsdecoder import new_decoderv1

def extract_real_image(url, output_file):
    """
    Intenta extraer la imagen original (og:image) de una noticia descifrando
    el enlace de Google News para ir directamente al periódico y descargarla.
    """
    # Decodificar el enlace de Google News primero
    try:
        decoded = new_decoderv1(url)
        if decoded and decoded.get('status') and decoded.get('decoded_url'):
            url = decoded['decoded_url']
            print(f"URL decodificada: {url[:80]}...")
    except Exception as e:
        print(f"Advertencia: No se pudo decodificar URL de Google News: {e}")

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36',
    }
    try:
        print(f"Buscando imagen real en: {url[:60]}...")
        response = requests.get(url, headers=headers, timeout=15, allow_redirects=True)
        if response.status_code != 200:
            return None
            
        soup = BeautifulSoup(response.content, 'html.parser')
        og_image = soup.find('meta', property='og:image')
        
        if not og_image or not og_image.get('content'):
            return None
            
        img_url = og_image.get('content')
        
        # Truco para mejorar la resolución de las miniaturas proxy de Google News
        if 'googleusercontent.com' in img_url and 'w300' in img_url:
            img_url = img_url.replace('w300', 'w800')
            
        print(f"Encontrada imagen en la fuente: {img_url[:60]}...")
        
        # Descargar la imagen
        img_response = requests.get(img_url, headers=headers, stream=True, timeout=20)
        img_response.raise_for_status()
        
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        with open(output_file, 'wb') as out_file:
            for chunk in img_response.iter_content(chunk_size=8192):
                out_file.write(chunk)
                
        print(f"Imagen original guardada exitosamente en {output_file}")
        return output_file
        
    except Exception as e:
        print(f"No se pudo extraer imagen de la fuente: {e}")
        return None

def main():
    trends_file = "data/trending_topics.json"
    if not os.path.exists(trends_file):
        print(f"No se encontró el archivo de tendencias: {trends_file}")
        return
        
    with open(trends_file, "r", encoding="utf-8") as f:
        trends = json.load(f)
        
    if not trends:
        print("No hay temas en tendencia.")
        return
        
    # Agrupar tendencias por categoría para elegir 1 por categoría
    trends_by_category = {}
    for trend in trends:
        cat = trend.get('category', 'NACIONALES')
        if cat not in trends_by_category:
            trends_by_category[cat] = []
        trends_by_category[cat].append(trend)

    selected_trends = []
    CATEGORIES_TO_PROCESS = ['DEPORTES', 'ECONOMÍA', 'ENTRETENIMIENTO', 'POLÍTICA', 'SALUD', 'TECNOLOGÍA', 'NACIONALES', 'INTERNACIONALES']
    
    # Seleccionamos las tendencias según la categoría
    for cat in CATEGORIES_TO_PROCESS:
        cat_trends = trends_by_category.get(cat, [])
        if cat_trends:
            if cat == 'NACIONALES':
                selected_trends.extend(cat_trends[:3])
            else:
                selected_trends.append(cat_trends[0])
    
    for trend in selected_trends:
        topic_name = trend['topic_name']
        articles = trend['articles']
        category_name = trend.get('category', 'NACIONALES')
        
        import re
        safe_filename = re.sub(r'[^a-zA-Z0-9_\-]', '_', topic_name.lower())[:50]
        output_path = f"data/articles/{safe_filename}.jpg"
        
        if os.path.exists(output_path):
            print(f"La imagen '{safe_filename}.jpg' ya existe. Omitiendo.")
            continue
            
        print(f"\nGenerando imagen para la tendencia ({category_name}): {topic_name}")
        success = False
        for article in articles:
            if 'link' in article:
                result = extract_real_image(article['link'], output_path)
                if result:
                    success = True
                    break
                    
        if not success:
            print(f"ADVERTENCIA: No se pudo obtener ninguna imagen real para '{topic_name}'.")

if __name__ == "__main__":
    main()
