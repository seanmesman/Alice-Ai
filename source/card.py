from source.book_download import load_cache, save_cache
from source.lexical import load_book, tokenize, lexical_diversity
from source.summarize import summarizes
from source.book_download import chapters
from source.lda import get_topics
from source.entities import extract_entities
import requests


def get_metadata(book_id):

    # Construction de l’URL de requête
    url = f"https://gutendex.com/books/{book_id}"
    # Envoi de la requête HTTP
    response = requests.get(url)
    data = response.json()
    authors_list = []

    # recupere les noms des auteurs
    for author in data.get("authors", []):
        authors_list.append(author["name"])

    # recupere les donne du livre
    bookshelves_list = data.get("bookshelves", [])

    # Renvoie donne sous dorme de dico
    return {
        "id": str(book_id),
        "authors": ", ".join(authors_list),
        "bookshelves": ", ".join(bookshelves_list)
    }
    
    
def card(book_id):
    """
    Fonction principale qui construit une "fiche" complète d'un livre :
    - informations générales
    - diversité lexicale
    - topics (LDA)
    - entités nommées
    - résumé
    - (placeholder pour similarité)
    """

    # verifie si le cache a deja la card
    cached = load_cache(book_id, "card")
    if cached:
        return cached

    # Chargement du texte complet du livre
    text = load_book(book_id)
    tokens = tokenize(text)
    sections = chapters(book_id)

    # Nettoyage + tokenisation de chaque section
    sections_clean = [tokenize(section) for section in sections]
    result = {
        "info": {
            "id": book_id,
            "authors": "",
            "bookshelves": ""
        },
        "lexdiv": lexical_diversity(tokens),
        "topics": get_topics(sections_clean, book_id),
        "entities": extract_entities(text),
        "summary": summarizes(book_id),
        "similar": []
    }

    save_cache(book_id, "card", result)

    return result