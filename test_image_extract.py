import feedparser
import requests
from bs4 import BeautifulSoup
import json

def test_extract_image():
    feed = feedparser.parse("https://news.google.com/rss")
    if not feed.entries:
        return
    entry = feed.entries[0]
    link = entry.link
    print(f"URL Original: {link}")
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    }
    
    # Resolver la URL final
    try:
        response = requests.get(link, headers=headers, timeout=15, allow_redirects=True)
        final_url = response.url
        print(f"URL Final: {final_url}")
        
        soup = BeautifulSoup(response.content, 'html.parser')
        og_image = soup.find('meta', property='og:image')
        if og_image:
            img_url = og_image.get('content')
            print(f"Imagen Encontrada: {img_url}")
        else:
            print("No se encontró og:image")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_extract_image()
