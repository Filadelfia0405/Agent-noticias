import xmlrpc.client
import os
from dotenv import load_dotenv

load_dotenv()
WP_URL = os.getenv("WP_URL")
WP_USER = os.getenv("WP_USER")
WP_PASSWORD = os.getenv("WP_PASSWORD")

def test():
    xmlrpc_url = f"{WP_URL.rstrip('/')}/xmlrpc.php"
    server = xmlrpc.client.ServerProxy(xmlrpc_url)
    try:
        cats = server.wp.getTerms(1, WP_USER, WP_PASSWORD, 'category')
        print("Categorías existentes:", [c['name'] for c in cats])
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test()
