import json
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import DBSCAN
import numpy as np

def load_news(input_file="data/latest_news.json"):
    """Carga las noticias desde el archivo JSON de entrada."""
    if not os.path.exists(input_file):
        print(f"Error: No se encontró el archivo {input_file}")
        return []
    with open(input_file, 'r', encoding='utf-8') as f:
        return json.load(f)

def detect_trends_for_category(category_articles, category_name, min_samples=2):
    """Agrupa titulares por TF-IDF y DBSCAN para una categoría específica."""
    if not category_articles:
        return []

    titles = [article['title'] for article in category_articles]
    
    # Si hay muy pocos titulares para clusterizar (ej. menos de min_samples),
    # simplemente tratamos a cada titular como un tema de tendencia único
    if len(titles) < min_samples:
        trends = []
        for i, article in enumerate(category_articles):
            trends.append({
                "topic_id": i,
                "topic_name": article['title'],
                "article_count": 1,
                "category": category_name,
                "articles": [article]
            })
        return trends

    vectorizer = TfidfVectorizer(stop_words='english', max_features=1000)
    X = vectorizer.fit_transform(titles)

    db = DBSCAN(eps=1.0, min_samples=min_samples, metric='euclidean')
    labels = db.fit_predict(X)

    clusters = {}
    
    # Manejar ruido o artículos que no se agruparon (-1) y los clusters
    # Hacemos que los artículos sin agrupar sean sus propias tendencias
    # para no perder noticias importantes en categorías pequeñas.
    next_topic_id = max(labels) + 1 if max(labels) >= 0 else 0
    
    for idx, label in enumerate(labels):
        if label == -1:
            clusters[next_topic_id] = [category_articles[idx]]
            next_topic_id += 1
        else:
            if label not in clusters:
                clusters[label] = []
            clusters[label].append(category_articles[idx])

    trends = []
    for label, items in clusters.items():
        tema = sorted([item['title'] for item in items], key=len)[0]
        trends.append({
            "topic_id": int(label),
            "topic_name": tema,
            "article_count": len(items),
            "category": category_name,
            "articles": items
        })

    return sorted(trends, key=lambda x: x['article_count'], reverse=True)

def detect_trends(articles, min_samples=2):
    """
    Agrupa los titulares separándolos por su categoría.
    """
    if not articles:
        return []

    # Agrupar artículos por categoría preasignada
    articles_by_category = {}
    for a in articles:
        cat = a.get('category', 'NACIONALES')
        if cat not in articles_by_category:
            articles_by_category[cat] = []
        articles_by_category[cat].append(a)

    all_trends = []
    for cat, cat_articles in articles_by_category.items():
        cat_trends = detect_trends_for_category(cat_articles, cat, min_samples)
        all_trends.extend(cat_trends)
        print(f"  -> {len(cat_trends)} temas en tendencia detectados para {cat}.")

    print(f"Se detectaron {len(all_trends)} temas en tendencia en total.")
    return all_trends

def save_trends(trends, output_file="data/trending_topics.json"):
    """Guarda las tendencias en un archivo JSON."""
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(trends, f, indent=4, ensure_ascii=False)
    print(f"Tendencias guardadas en {output_file}")

if __name__ == "__main__":
    print("Iniciando detección de tendencias por categoría...")
    news = load_news()
    if news:
        print(f"Buscando tendencias en {len(news)} titulares...")
        detected_trends = detect_trends(news, min_samples=2)
        if detected_trends:
            save_trends(detected_trends)
            for trend in detected_trends[:5]:
                print(f"- ({trend['category']}) Tendencia: {trend['topic_name']} ({trend['article_count']} artículos)")
        else:
            print("No se encontraron tendencias.")

