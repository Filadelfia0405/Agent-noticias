import os
import json
import sys
import re

# Add root folder to sys path to import the existing modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from article_writer.generate_article import generate_news_article
from image_generator.create_image import extract_real_image
from wordpress_publisher.publish_post import main as publish_all

def force_publish_sports():
    topic_name = "Clásico Mundial 2026: República Dominicana aplasta a Países Bajos con cuadrangular de Soto"
    category = "DEPORTES"
    headlines = [
        "República Dominicana aplasta 12-1 a Países Bajos; Soto define con cuadrangular - De Ultimo Minuto",
        "República Dominicana noquea a los Países Bajos en Miami - enfoquenoticias.com.mx - enfoquenoticias.com.mx",
        "Vladimir Guerrero Jr. conecta su primer jonrón del Clásico Mundial con República Dominicana ante Países Bajos - Sports Illustrated - Sports Illustrated"
    ]
    
    # We will pass an empty history so it doesn't skip it
    print(f"Generando artículo para: {topic_name}")
    article_content = generate_news_article(topic_name, headlines, category, "No history for forced execution.")
    
    if not article_content or article_content.strip().upper() == "DUPLICADO":
        print("La IA se rehusó a generar el artículo.")
        return
        
    safe_filename = re.sub(r'[^a-zA-Z0-9_\-]', '_', topic_name.lower())[:50]
    txt_path = f"data/articles/forced_{safe_filename}.txt"
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(article_content)
    
    print(f"Artículo escrito en {txt_path}")
    
    # Generate image
    print("Buscando imagen...")
    jpg_path = f"data/articles/forced_{safe_filename}.jpg"
    image_url = "https://remolacha.net/2026/03/clasico-mundial-rd-va-contra-paises-bajos-este-domingo/" 
    
    with open("data/latest_news.json", "r") as f:
        news = json.load(f)
        for n in news:
            if "aplasta" in n["title"] and "Bajos" in n["title"]:
                image_url = n["link"]
                break
                
    img_success = extract_real_image(image_url, jpg_path)
    if not img_success:
        print("Error al descargar imagen. Se cancelará la publicación para respetar la regla y evitar posts sin foto.")
        return
        
    print(f"Imagen guardada en {jpg_path}")
    
    print("Subiendo a WordPress...")
    publish_all()
    print("¡Proceso de forcado terminado!")
        
if __name__ == "__main__":
    force_publish_sports()
