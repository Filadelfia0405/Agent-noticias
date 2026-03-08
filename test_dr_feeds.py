import feedparser

dr_feeds = [
    "https://news.google.com/rss?hl=es-419&gl=DO&ceid=DO:es-419",
    "https://news.google.com/rss/headlines/section/topic/NATION?hl=es-419&gl=DO&ceid=DO:es-419",
    "https://news.google.com/rss/search?q=Republica+Dominicana&hl=es-419&gl=DO&ceid=DO:es-419"
]

for url in dr_feeds:
    print(f"Buscando en {url}")
    feed = feedparser.parse(url)
    print(f"Encontradas {len(feed.entries)} entradas.")
    if len(feed.entries) > 0:
        print(f"Ejemplo 1: {feed.entries[0].title}")
        print(f"Ejemplo 2: {feed.entries[1].title}")
    print("-" * 50)
