import os
import json
from google import genai
from dotenv import load_dotenv

load_dotenv()

# Configurar API de Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

prompt_template = """
Eres un periodista profesional y neutral. Escribe un artículo de noticias de 500 palabras basado en los siguientes titulares sobre un tema en tendencia.
El artículo debe tener el siguiente formato estricto:
1. # [Titular optimizado para SEO] (Debe ser la primera línea, iniciada con #)
2. CATEGORIA: {category} (Debe ser la segunda línea EXACTAMENTE ASÍ).
3. ETIQUETAS: [5 a 7 palabras clave separadas por comas para posicionamiento SEO en Google]
4. EXTRACTO: [Una meta-descripción atractiva e impactante de 2 oraciones para los motores de búsqueda]
5. Introducción (Emplea palabras clave del tema de forma natural).
6. Contexto.
7. Detalles.
8. Conclusión.

CRÍTICO: NO devuelvas saludos, ni confirmaciones, ni texto conversacional como "Claro, aquí tienes el artículo". Devuelve ÚNICAMENTE el artículo formateado comenzando por el titular con el signo #.

REGLA ANTI-DUPLICADOS TAJANTE E INQUEBRANTABLE: A continuación te daré una lista de los últimos 100 temas y sucesos que ya se publicaron en nuestra web en los últimos días. 
Si los titulares de este NUEVO tema hablan EXACTAMENTE DEL MISMO SUCESO, EVENTO O NOTICIA que alguno de los 100 temas recientes (sin importar si la fuente original le cambió las palabras, si es un desarrollo menor del mismo evento, o si le cambiaron el título para reciclarlo), tienes PROHIBIDO escribir el artículo.
NO cambies las palabras para volver a publicarlo. Devuelve ÚNICAMENTE la palabra "DUPLICADO" y detente. ¡Solo escribirás sobre SUCESOS NUEVOS que no estén en la lista!

Últimos temas publicados recientemente en la web:
{history}

Tema principal a redactar hoy: {topic}
Titulares de fuentes:
{headlines}

Escribe el artículo en un tono completamente neutral y periodístico, a menos que detectes que es la misma noticia del historial, en cuyo caso responde solo DUPLICADO.
"""

def generate_news_article(topic_name, headlines, category, history_text):
    """Llama a la API de Gemini para generar el artículo."""
    if not GEMINI_API_KEY:
        print("Error: GEMINI_API_KEY no encontrada en el entorno.")
        return None
        
    try:
        client = genai.Client(api_key=GEMINI_API_KEY)
        
        headlines_text = "\n".join([f"- {h}" for h in headlines])
        prompt = prompt_template.format(topic=topic_name, headlines=headlines_text, category=category, history=history_text)
        
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
        )
        return response.text
    except Exception as e:
        print(f"Error generando el artículo: {e}")
        return None

def main():
    trends_file = "data/trending_topics.json"
    if not os.path.exists(trends_file):
        print(f"No se encontró el archivo de tendencias: {trends_file}")
        return
        
    with open(trends_file, "r", encoding="utf-8") as f:
        trends = json.load(f)
        
    if not trends:
        print("No hay temas en tendencia para generar artículos.")
        return
        
    # Crear directorio para artículos
    os.makedirs("data/articles", exist_ok=True)
    
    # Cargar historial de publicaciones
    history_file = "data/published_history.json"
    published_history = []
    if os.path.exists(history_file):
        with open(history_file, "r", encoding="utf-8") as f:
            try:
                published_history = json.load(f)
            except:
                pass
                
    recent_history = published_history[-100:] if published_history else ["No hay publicaciones recientes."]
    history_text = "\n".join([f"- {h}" for h in recent_history])
    
    # Agrupar tendencias por categoría para elegir 1 por categoría
    trends_by_category = {}
    for trend in trends:
        cat = trend.get('category', 'NACIONALES')
        if cat not in trends_by_category:
            trends_by_category[cat] = []
        trends_by_category[cat].append(trend)

    selected_trends = []
    CATEGORIES_TO_PROCESS = ['DEPORTES', 'ECONOMÍA', 'ENTRETENIMIENTO', 'POLÍTICA', 'SALUD', 'TECNOLOGÍA', 'NACIONALES', 'INTERNACIONALES']
    
    # Seleccionamos las tendencias con más artículos de cada categoría disponible
    for cat in CATEGORIES_TO_PROCESS:
        cat_trends = trends_by_category.get(cat, [])
        if cat_trends:
            # Están ordenadas por cantidad de artículos desde detect_trends
            if cat == 'NACIONALES':
                num_to_select = min(3, len(cat_trends))
                selected_trends.extend(cat_trends[:num_to_select])
                for i in range(num_to_select):
                    print(f"Seleccionada tendencia para la categoría {cat} ({i+1}/{num_to_select}): {cat_trends[i]['topic_name']}")
            else:
                selected_trends.append(cat_trends[0])
                print(f"Seleccionada tendencia para la categoría {cat}: {cat_trends[0]['topic_name']}")
    
    for trend in selected_trends:
        topic_name = trend['topic_name']
        category_name = trend.get('category', 'NACIONALES')
        
        # Evaluar localmente si el titular es EXACTAMENTE el mismo para ahorrar API
        if topic_name in published_history:
            print(f"OMITIENDO: '{topic_name}' ({category_name}) coincide exactamente por título con el historial.")
            continue
            
        print(f"\nGenerando artículo para la tendencia ({category_name}): {topic_name}")
        
        # Generar nombre de archivo seguro
        import re
        safe_filename = re.sub(r'[^a-zA-Z0-9_\-]', '_', topic_name.lower())[:50]
        output_path = f"data/articles/{safe_filename}.txt"
        
        # Evitar sobreescribir si ya existe
        if os.path.exists(output_path):
            print(f"El artículo '{safe_filename}' ya existe. Omitiendo generación.")
            continue
            
        headlines = [article['title'] for article in trend['articles']]
        article_content = generate_news_article(topic_name, headlines, category_name, history_text)
        
        if article_content:
            if article_content.strip().upper() == "DUPLICADO" or "DUPLICADO" in article_content.strip()[:20].upper():
                print(f"OMITIENDO: Gemini detectó que '{topic_name}' es un DUPLICADO de una noticia reciente.")
                continue
                
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(article_content)
                
            print(f"Artículo generado exitosamente en: {output_path}")
            
            # Guardar en el historial
            published_history.append(topic_name)
            if len(published_history) > 200:  # Memoria extendida para más categorías
                published_history = published_history[-200:]
                
            with open(history_file, "w", encoding="utf-8") as f:
                json.dump(published_history, f, ensure_ascii=False, indent=4)
                
            # Actualizar historial para el siguiente ciclo del bucle
            recent_history = published_history[-100:]
            history_text = "\n".join([f"- {h}" for h in recent_history])
        
if __name__ == "__main__":
    main()
