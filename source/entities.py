import spacy
from collections import Counter
import os
import json
from source.book_download import load_cache, save_cache

# Initialisation de spaCy et du cache
CACHE_DIR = "cache"
nlp = spacy.load("en_core_web_sm")

# Fonctions pour lire le texte, extraire les entités, et gérer le cache
def read_text(path):
    with open(path, 'r', encoding='utf-8') as f:
        book = f.read()
    return book


def extract_entities(text):
    doc = nlp(text) # Traite le texte avec spaCy pour extraire les entités nommées

    persons = []
    locations = []

    blacklist = {
        "Project Gutenberg", "Gutenberg", "License", "START", "END", "CHAPTER", "Project Gutenberg License","Longitude", "Latitude"
    } # Liste de mots à ignorer pour éviter les faux positifs

    for ent in doc.ents: # Parcourt les entités extraites par spaCy
        entity = ent.text.strip() # Nettoie l'entité en supprimant les espaces superflus
        if len(entity.split()) >= 4: # Ignore les entités trop longues (plus de 3 mots) pour éviter les erreurs d'extraction
            continue
        if entity in blacklist:# Ignore les entités présentes dans la liste de mots à ignorer
            continue
        if len(entity) <= 2: # Ignore les entités très courtes (2 caractères ou moins) pour éviter les erreurs d'extraction
            continue
        if entity.isupper(): # Ignore les entités entièrement en majuscules, souvent des titres ou des sections plutôt que des noms propres
            continue
        if ent.label_ == "PERSON":
            persons.append(entity) # Ajoute les entités de type "PERSON" à la liste des personnages
        elif ent.label_ in ["GPE", "LOC"]:
            locations.append(entity) # Ajoute les entités de type "GPE" (entités géopolitiques) ou "LOC" (lieux) à la liste des lieux

    # Remove duplicates
    persons = list(set(persons))
    locations = list(set(locations))

    result = {
        "characters": persons,
        "locations": locations
    }

    return result


def parse_entities(book_id):
    cached = load_cache(book_id, "entities")
    if cached:
        return cached
    
    text = read_text(os.path.join("cache", f"{book_id}.txt"))
    result = extract_entities(text)
    
    
    save_cache(book_id, "entities", result)
    
    return result


if __name__ == "__main__":
    book_id = 1342  
    result = parse_entities(book_id)
    print(json.dumps(result, indent=2))