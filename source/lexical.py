from collections import Counter
import os
import string

CACHE_DIR = "cache"


def load_book(book_id: str) -> str:
    path = os.path.join(CACHE_DIR, f"{book_id}.txt")

    if not os.path.exists(path):
        raise FileNotFoundError(f"Book {book_id} not found.")

    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def tokenize(text):
    text = text.lower()

    # Remplace la ponctuation par des espaces
    for p in string.punctuation:
        text = text.replace(p, " ")

    # Découpe le texte en mots
    words = text.split()
    return words


def lexical_diversity(tokens: list[str]) -> dict:
    """
    Calcule des métriques simples de diversité lexicale
    """

    tok = len(tokens)  # nombre total de mots

    # Cas vide
    if tok == 0:
        return {"tok": 0, "typ": 0, "hap": 0, "ttr": 0.0, "mwl": 0.0, "mwf": 0.0}

    counts = Counter(tokens)  # fréquence des mots
    typ = len(counts)  # nombre de mots uniques

#-----------------------#
    # Compte les mots apparaissant une seule fois
    hap = 0
    for word in counts:
        if counts[word] == 1:
            hap += 1
#-----------------------#

    ttr = typ / tok  # ratio diversité

#-----------------------#
    # Calcule la longueur totale des mots
    total_length = 0
    for word in tokens:
        total_length += len(word)
#-----------------------#

    mwl = total_length / tok  # longueur moyenne des mots

#-----------------------#
    mwf = tok / typ  # fréquence moyenne par mot
#-----------------------#

    return {
        "tok": tok,
        "typ": typ,
        "hap": hap,
        "ttr": round(ttr, 4),
        "mwl": round(mwl, 2),
        "mwf": round(mwf, 2),
    }