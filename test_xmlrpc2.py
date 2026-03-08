import xmlrpc.client
import os
import mimetypes
from dotenv import load_dotenv

load_dotenv()
WP_URL = os.getenv("WP_URL")
WP_USER = os.getenv("WP_USER")
WP_PASSWORD = os.getenv("WP_PASSWORD")

def test_xmlrpc_upload_and_post():
    url = f"{WP_URL.rstrip('/')}/xmlrpc.php"
    server = xmlrpc.client.ServerProxy(url)
    
    # 1. Crear un archivo temporal
    img_path = "test_image.jpg"
    with open(img_path, "wb") as f:
        f.write(os.urandom(1024)) # Dummy jpg
        
    # 2. Upload file
    with open(img_path, 'rb') as f:
        data = {
            'name': 'test_image.jpg',
            'type': 'image/jpeg',
            'bits': xmlrpc.client.Binary(f.read())
        }
        
    print("Subiendo imagen...")
    try:
        response = server.wp.uploadFile(1, WP_USER, WP_PASSWORD, data)
        print(f"Respuesta subida: {response}")
        attachment_id = response.get('id')
        
        # 3. Create post
        print("Creando post...")
        post_data = {
            'post_title': 'XML-RPC Test Post',
            'post_content': 'This is a test post via XML-RPC.',
            'post_status': 'draft',
            'post_thumbnail': attachment_id
        }
        post_id = server.wp.newPost(1, WP_USER, WP_PASSWORD, post_data)
        print(f"Post creado con ID: {post_id}")
    except Exception as e:
        print(f"Error: {e}")
        
    if os.path.exists(img_path):
        os.remove(img_path)

if __name__ == "__main__":
    test_xmlrpc_upload_and_post()
