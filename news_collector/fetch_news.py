import feedparser
import json
import os
import requests
from datetime import datetime

# Feeds por categoría (Google News RSS)
RSS_FEEDS_BY_CATEGORY = {
    "DEPORTES": [
        "https://news.google.com/rss/search?q=Deportes&hl=es-419&gl=DO&ceid=DO:es-419",
        "https://news.google.com/rss/headlines/section/topic/SPORTS?hl=es-419&gl=DO&ceid=DO:es-419"
    ],
    "ECONOMÍA": [
        "https://news.google.com/rss/search?q=Economia+Negocios&hl=es-419&gl=DO&ceid=DO:es-419",
        "https://news.google.com/rss/headlines/section/topic/BUSINESS?hl=es-419&gl=DO&ceid=DO:es-419"
    ],
    "ENTRETENIMIENTO": [
        "https://news.google.com/rss/search?q=Entretenimiento+Espectaculos&hl=es-419&gl=DO&ceid=DO:es-419",
        "https://news.google.com/rss/headlines/section/topic/ENTERTAINMENT?hl=es-419&gl=DO&ceid=DO:es-419"
    ],
    "POLÍTICA": [
        "https://news.google.com/rss/search?q=Politica&hl=es-419&gl=DO&ceid=DO:es-419",
        "https://news.google.com/rss/search?q=Politica+Republica+Dominicana&hl=es-419&gl=DO&ceid=DO:es-419"
    ],
    "SALUD": [
        "https://news.google.com/rss/search?q=Salud+Medicina&hl=es-419&gl=DO&ceid=DO:es-419",
        "https://news.google.com/rss/headlines/section/topic/HEALTH?hl=es-419&gl=DO&ceid=DO:es-419"
    ],
    "TECNOLOGÍA": [
        "https://news.google.com/rss/search?q=Tecnologia&hl=es-419&gl=DO&ceid=DO:es-419",
        "https://news.google.com/rss/headlines/section/topic/TECHNOLOGY?hl=es-419&gl=DO&ceid=DO:es-419"
    ],
    "NACIONALES": [
        "https://www.diariolibre.com/rss/actualidad.xml",
        "https://noticiassin.com/feed/",
        "https://remolacha.net/feed/",
        "https://deultimominuto.net/feed/"
    ],
    "INTERNACIONALES": [
        "https://news.google.com/rss/headlines/section/topic/WORLD?hl=es-419&gl=DO&ceid=DO:es-419",
        "https://news.google.com/rss?hl=es-419&gl=US&ceid=US:es-419"
    ]
}

PROCESSED_URLS_FILE = "data/processed_urls.json"

def load_processed_urls():
    if os.path.exists(PROCESSED_URLS_FILE):
        try:
            with open(PROCESSED_URLS_FILE, 'r') as f:
                return set(json.load(f))
        except:
            return set()
    return set()

def save_processed_urls(urls_set):
    os.makedirs(os.path.dirname(PROCESSED_URLS_FILE), exist_ok=True)
    with open(PROCESSED_URLS_FILE, 'w') as f:
        json.dump(list(urls_set), f)

def fetch_feed_articles(feed_urls, category, current_batch_links, historically_processed_links):
    articles = []
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36'}
    for feed_url in feed_urls:
        print(f"Buscando noticias ({category}) en: {feed_url}")
        try:
            response = requests.get(feed_url, headers=headers, timeout=10)
            feed = feedparser.parse(response.content)
            
            for entry in feed.entries:
                if entry.link not in current_batch_links and entry.link not in historically_processed_links:
                    title = entry.title
                    
                    # Identificar la fuente si no viene explícitamente (común en RSS directos)
                    source = "Google News"
                    if hasattr(entry, 'source'):
                        source = entry.source.title
                    elif "diariolibre.com" in feed_url:
                        source = "Diario Libre"
                    elif "noticiassin.com" in feed_url:
                        source = "Noticias SIN"
                    elif "remolacha.net" in feed_url:
                        source = "Remolacha"
                    elif "deultimominuto.net" in feed_url:
                        source = "De Ultimo Minuto"
                        
                    article_data = {
                        "title": title,
                        "link": entry.link,
                        "published": entry.published if hasattr(entry, 'published') else str(datetime.now()),
                        "source": source,
                        "category": category
                    }
                    
                    articles.append(article_data)
                    current_batch_links.add(entry.link)
        except Exception as e:
            print(f"Error obteniendo {feed_url}: {e}")
    return articles

def fetch_news(return_only_new=False):
    """Obtiene titulares y los etiqueta por categoría específica."""
    current_batch_links = set()
    all_articles = []
    historically_processed_links = load_processed_urls() if return_only_new else set()
    
    for category, feeds in RSS_FEEDS_BY_CATEGORY.items():
        category_articles = fetch_feed_articles(feeds, category, current_batch_links, historically_processed_links)
        all_articles.extend(category_articles)
        print(f"  -> {len(category_articles)} artículos {'nuevos ' if return_only_new else ''}encontrados para {category}")
                
    print(f"Total de noticias obtenidas en todas las categorías: {len(all_articles)}")
    return all_articles

def save_news(articles, output_file="data/latest_news.json"):
    """Guarda las noticias en un archivo JSON."""
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(articles, f, indent=4, ensure_ascii=False)
    print(f"Noticias guardadas en {output_file}")

if __name__ == "__main__":
    print("Iniciando recolección de noticias por categoría...")
    news = fetch_news()
    save_news(news)

