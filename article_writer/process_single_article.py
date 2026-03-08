import os
import sys
import re
import json

# Add root folder to sys path to import the existing modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from article_writer.generate_article import generate_news_article
from image_generator.create_image import extract_real_image
from wordpress_publisher.publish_post import publish_post, upload_image
import xmlrpc.client
from dotenv import load_dotenv
import markdown

load_dotenv()
WP_URL = os.getenv("WP_URL")
WP_USER = os.getenv("WP_USER")
WP_PASSWORD = os.getenv("WP_PASSWORD")

def load_published_history():
    history_file = "data/published_history.json"
    if os.path.exists(history_file):
        try:
            with open(history_file, 'r', encoding='utf-8') as f:
                history = json.load(f)
                return "\n".join([f"- {item}" for item in history])
        except Exception as e:
            print(f"Error cargando historial: {e}")
    return "No hay historial previo."

def process_single_article(article_data):
    """
    Takes an article dict (with title, link, source, category), 
    generates content, downloads image, and publishes to WP.
    Returns True if fully published, False otherwise.
    """
    category = article_data['category']
    topic_name = article_data['title']
    
    # We pass the title as the only headline, since we are doing 1-to-1 processing
    headlines = [f"{article_data['title']} - {article_data['source']}"]
    
    print(f"\nGenerando artículo en tiempo real para: {topic_name} ({category})")
    
    # 1. Generate Content
    history_text = load_published_history()
    article_content = generate_news_article(topic_name, headlines, category, history_text)
    
    if not article_content or article_content.strip().upper() == "DUPLICADO":
        print("-> Omitido: La IA detectó que es un tema duplicado en el historial reciente.")
        return False
        
    safe_filename = re.sub(r'[^a-zA-Z0-9_\-]', '_', topic_name.lower())[:50]
    txt_path = f"data/articles/realtime_{safe_filename}.txt"
    
    os.makedirs("data/articles", exist_ok=True)
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(article_content)
        
    # 2. Generate Image
    print("-> Buscando imagen original...")
    jpg_path = f"data/articles/realtime_{safe_filename}.jpg"
    img_success = extract_real_image(article_data['link'], jpg_path)
    
    if not img_success:
        print("-> Omitido: No se pudo extraer la imagen original de la fuente. No se permiten posts sin foto.")
        try: os.remove(txt_path)
        except: pass
        return False
        
    # 3. Publish to WordPress
    print("-> Subiendo a WordPress...")
    try:
        xmlrpc_url = f"{WP_URL.rstrip('/')}/xmlrpc.php"
        server = xmlrpc.client.ServerProxy(xmlrpc_url)
    except Exception as e:
        print(f"Error conectando a WordPress: {e}")
        return False
        
    image_id = upload_image(jpg_path, server)
    if not image_id:
        print("-> Error subiendo la imagen al servidor. Abortando.")
        try: 
            os.remove(txt_path)
            os.remove(jpg_path)
        except: pass
        return False
        
    # Parse the generated content
    lines = article_content.split('\n')
    title = lines[0].replace("#", "").strip() if lines else "Noticia Automatizada"
    
    tags = []
    excerpt = ""
    content_lines = []
    
    for line in lines[1:]:
        if line.upper().startswith("CATEGORIA:") or line.upper().startswith("CATEGORÍA:"):
            # We already know the category, but we can read it if needed
            pass
        elif line.upper().startswith("ETIQUETAS:"):
            tags_str = line.split(":", 1)[1].strip()
            tags = [t.strip() for t in tags_str.split(',')]
        elif line.upper().startswith("EXTRACTO:"):
            excerpt = line.split(":", 1)[1].strip()
        else:
            content_lines.append(line)
            
    html_content = markdown.markdown('\n'.join(content_lines))
    
    post_id = publish_post(title, category, tags, excerpt, html_content, image_id, server)
    
    # Cleanup
    try:
        os.remove(txt_path)
        os.remove(jpg_path)
    except:
        pass
        
    if post_id:
        print(f"-> ¡ÉXITO! Artículo publicado en tiempo real. ID: {post_id}")
        return True
    else:
        print("-> Error final publicando el artículo en WP.")
        return False
