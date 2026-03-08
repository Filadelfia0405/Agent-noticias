import os
import glob
import xmlrpc.client
import markdown
from dotenv import load_dotenv

load_dotenv()

WP_URL = os.getenv("WP_URL")
WP_USER = os.getenv("WP_USER")
WP_PASSWORD = os.getenv("WP_PASSWORD")

def upload_image(image_path, server):
    """Sube una imagen a WordPress usando XML-RPC."""
    filename = os.path.basename(image_path)
    with open(image_path, 'rb') as f:
        data = {
            'name': filename,
            'type': 'image/jpeg',
            'bits': xmlrpc.client.Binary(f.read())
        }
    
    try:
        response = server.wp.uploadFile(1, WP_USER, WP_PASSWORD, data)
        attachment_id = response.get('id')
        print(f"Imagen subida exitosamente con ID: {attachment_id}")
        return attachment_id
    except Exception as e:
        print(f"Error subiendo imagen vía XML-RPC: {e}")
        return None

def publish_post(title, category, tags, excerpt, content, featured_image_id, server):
    """Publica un artículo en WordPress usando XML-RPC."""
    # Prevenir duplicados (forma básica: obtener posts recientes y verificar títulos)
    try:
        recent_posts = server.wp.getPosts(1, WP_USER, WP_PASSWORD, {'number': 20})
        for post in recent_posts:
            if post.get('post_title') == title:
                print(f"El post '{title}' probablemente ya existe. Omitiendo.")
                return False
    except Exception as e:
        print("Error verificando duplicados, continuando con la publicación.")

    post_data = {
        'post_title': title,
        'post_content': content,
        'post_status': 'publish',
        'mt_excerpt': excerpt,
        'mt_keywords': tags,
        'terms_names': {
            'category': [category],
            'post_tag': tags
        }
    }
    
    if featured_image_id:
        post_data['post_thumbnail'] = featured_image_id

    try:
        post_id = server.wp.newPost(1, WP_USER, WP_PASSWORD, post_data)
        print(f"Post '{title}' publicado con éxito. ID: {post_id}")
        return True
    except Exception as e:
        print(f"Error publicando post vía XML-RPC: {e}")
        return False

def main():
    if not WP_URL or not WP_USER or not WP_PASSWORD:
        print("Faltan credenciales de WordPress en el archivo .env")
        return
        
    articles_dir = "data/articles"
    if not os.path.exists(articles_dir):
        print("No hay artículos generados para publicar.")
        return
        
    # Inicializar cliente XML-RPC
    xmlrpc_url = f"{WP_URL.rstrip('/')}/xmlrpc.php"
    server = xmlrpc.client.ServerProxy(xmlrpc_url)
        
    article_files = glob.glob(f"{articles_dir}/*.txt")
    for article_file in article_files:
        print(f"\nProcesando artículo: {article_file}")
        
        base_name = os.path.splitext(article_file)[0]
        image_file = f"{base_name}.jpg"
        
        with open(article_file, 'r', encoding='utf-8') as f:
            content_raw = f.read()
            
        lines = content_raw.split('\n')
        title = lines[0].replace("#", "").strip() if lines else "Noticia Automatizada"

        featured_image_id = None
        if os.path.exists(image_file):
            featured_image_id = upload_image(image_file, server)
            
        if not featured_image_id:
            print(f"OMITIENDO PUBLICACIÓN: No se generó imagen para '{title}'. No se permiten artículos sin imagen.")
            # Eliminar archivo de texto para no apilarlos sin procesar
            try:
                os.remove(article_file)
            except:
                pass
            continue
        
        category = "INTERNACIONALES" # default
        tags = []
        excerpt = ""
        content_lines = []
        for line in lines[1:]:
            if line.upper().startswith("CATEGORIA:") or line.upper().startswith("CATEGORÍA:"):
                cat_str = line.split(":", 1)[1].strip().upper()
                for c in ['DEPORTES', 'ECONOMÍA', 'ENTRETENIMIENTO', 'INTERNACIONALES', 'NACIONALES', 'POLÍTICA', 'SALUD', 'TECNOLOGÍA']:
                    if c in cat_str:
                        category = c
                        break
            elif line.upper().startswith("ETIQUETAS:"):
                tags_str = line.split(":", 1)[1].strip()
                tags = [t.strip() for t in tags_str.split(',')]
            elif line.upper().startswith("EXTRACTO:"):
                excerpt = line.split(":", 1)[1].strip()
            else:
                content_lines.append(line)
        
        html_content = markdown.markdown('\n'.join(content_lines))
        
        publish_post(title, category, tags, excerpt, html_content, featured_image_id, server)
        
        # Eliminar los archivos una vez procesados y publicados
        try:
            os.remove(article_file)
            if os.path.exists(image_file):
                os.remove(image_file)
            print("Archivos temporales eliminados.")
        except:
            pass

if __name__ == "__main__":
    main()
