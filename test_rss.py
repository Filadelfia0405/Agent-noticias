import feedparser

def test_rss():
    feed = feedparser.parse("https://news.google.com/rss")
    if feed.entries:
        entry = feed.entries[0]
        print(f"Título: {entry.title}")
        print(f"Keys: {entry.keys()}")
        if 'media_content' in entry:
            print(f"Media Content: {entry.media_content}")
        if 'description' in entry:
            print(f"Description HTML: {entry.description}")

if __name__ == "__main__":
    test_rss()
