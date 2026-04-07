from sumy.parsers.plaintext import PlaintextParser
from sumy.nlp.tokenizers import Tokenizer
from sumy.summarizers.lsa import LsaSummarizer
import nltk
import os
import re
from source.book_download import load_cache, save_cache


# Télécharge les ressources nécessaires pour la tokenization (NLTK)
nltk.download('punkt_tab')


def nettoyer_pour_resume(text):
    """
    Nettoie le texte avant résumé :
    - Supprime les copyright mis en place par le site Project Gutenberg
    - Retire les espaces inutiles
    - Limite la taille du texte (pour performance)
    """

    # Retire le début qui ne fais pas parti du livre
    start = re.search(r"\*\*\* ?START OF THE PROJECT GUTENBERG.*?\*\*\*", text, re.IGNORECASE)

    # idem pour la fin on retire ce qui ne fais pas parti du livre
    end   = re.search(r"\*\*\* ?END OF THE PROJECT GUTENBERG.*?\*\*\*", text, re.IGNORECASE)

    # Détermine où commence le texte utile
    if start:
        debut = start.end()
    else:
        debut = 0

    # Détermine où se termine le texte utile
    if end:
        fin = end.start()
    else:
        fin = len(text)

    # Extraction du texte principal
    text = text[debut:fin].strip()
    
    # Remplace les multiples espaces / retours ligne par un seul espace
    text = re.sub(r"\s+", " ", text)

    # prendre uniquement les 10000 premier charactere pour avoir plus de cohérence et rapider dans l'éxucution et renvoie du programme
    return text[:10000]


def summarizes(book_id, n_sentences=5):
    """
    Génère un résumé automatique d’un livre :
    1. Vérifie le cache
    2. Charge le texte
    3. Nettoie le contenu
    4. Applique un algorithme de résumé (LSA)
    5. Retourne les phrases les plus importantes
    """

    cached = load_cache(book_id, "summary")
    if cached:
        return cached
    path = os.path.join("books", f"{book_id}_dur.txt")
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    text = nettoyer_pour_resume(text)

    # Création du parser pour analyser le texte
    parser = PlaintextParser.from_string(text, Tokenizer("english"))

    # Initialisation du résumeur LSA (Latent Semantic Analysis)
    summarizer = LsaSummarizer()

    # Génération des phrases les plus importantes
    sentences  = summarizer(parser.document, sentences_count=n_sentences)

    # Construction du résumé final sous forme de texte
    result = ""
    for sentence in sentences:
        result = result + " " + str(sentence)

    # Nettoyage du résultat final (supprime espace initial)
    result = result.strip()

    # Sauvegarde du résumé pour éviter recalcul futur
    save_cache(book_id, "summary", result)

    return result