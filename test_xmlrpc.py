import requests
import xmlrpc.client
import os
from dotenv import load_dotenv

load_dotenv()
WP_URL = os.getenv("WP_URL")
WP_USER = os.getenv("WP_USER")
WP_PASSWORD = os.getenv("WP_PASSWORD")

def test_xmlrpc():
    url = f"{WP_URL.rstrip('/')}/xmlrpc.php"
    print(f"Probando XML-RPC en: {url}")
    try:
        server = xmlrpc.client.ServerProxy(url)
        # Attempt to get a list of blogs using the credentials
        blogs = server.wp.getUsersBlogs(WP_USER, WP_PASSWORD)
        print("XML-RPC autenticación exitosa. Blogs:")
        print(blogs)
    except Exception as e:
        print(f"Error XML-RPC: {e}")

if __name__ == "__main__":
    test_xmlrpc()
