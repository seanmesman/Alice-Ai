import csv
import string
import re
import os
import requests
import json

# Ce module gère le téléchargement, le nettoyage et la préparation des livres pour les autres analyses.
BOOKS_DIR = "books" 
CACHE_DIR = "cache"
os.makedirs(BOOKS_DIR, exist_ok=True)
os.makedirs(CACHE_DIR, exist_ok=True)

# Définition d'un traducteur pour supprimer la ponctuation tout en conservant les apostrophes et les tirets
keep = "'-"
punct = ''.join(c for c in string.punctuation if c not in keep) # Crée une chaîne de caractères contenant tous les signes de ponctuation sauf les apostrophes et les tirets
translator = str.maketrans('', '', punct)#

# Les fonctions suivantes gèrent le téléchargement, le nettoyage, la division en chapitres, et la gestion du cache des livres.
def _cache_path(book_id: int, suffix: str) -> str:
    return os.path.join(CACHE_DIR, f"{book_id}_{suffix}.json") 

# Load_cache fonction lit un fichier de cache JSON pour un livre donné et un suffixe spécifique. Si le fichier existe, il retourne les données chargées, sinon il retourne None.
def load_cache(book_id: int, suffix: str):
    path = _cache_path(book_id, suffix)
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return None

# Save_cache fonction qui enregistre les données dans un fichier de cache JSON pour un livre donné et un suffixe spécifique.
def save_cache(book_id: int, suffix: str, data) -> None:
    path = _cache_path(book_id, suffix)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

#La fonction nettoyer_texte prend un texte brut d'un livre téléchargé et extrait uniquement le contenu principal du livre en supprimant les sections de début et de fin .
def nettoyer_texte(texte):
    start = re.search(r"\*\*\* ?START OF THE PROJECT GUTENBERG.*?\*\*\*", texte, re.IGNORECASE) # Recherche le début du texte principal en utilisant une expression régulière pour trouver la ligne indiquant le début du livre
    end = re.search(r"\*\*\* ?END OF THE PROJECT GUTENBERG.*?\*\*\*", texte, re.IGNORECASE) # Recherche la fin du texte principal en utilisant une expression régulière pour trouver la ligne indiquant la fin du livre
    #---------------------#
    debut = start.end() if start else 0 # Détermine où commence le texte utile en utilisant la position de fin de la section de début trouvée, ou 0 si elle n'est pas trouvée
    fin   = end.start() if end else len(texte) # Détermine où se termine le texte utile en utilisant la position de début de la section de fin trouvée, ou la longueur totale du texte si elle n'est pas trouvée
    return texte[debut:fin].strip()


def telecharger_livre(book_id):
    path = os.path.join(BOOKS_DIR, f"{book_id}_dur.txt")

    
    if os.path.exists(path):
        print(f"Livre {book_id} déjà présent.")
        return

    # Construction de plusieurs URL possibles pour télécharger le livre depuis le projet Gutenberg, en essayant différentes variantes de l'URL pour maximiser les chances de succès du téléchargement.
    urls = [
        f"https://www.gutenberg.org/files/{book_id}/{book_id}-0.txt",
        f"https://www.gutenberg.org/files/{book_id}/{book_id}.txt",
        f"https://www.gutenberg.org/cache/epub/{book_id}/pg{book_id}.txt"
    ]
    
    # La boucle suivante tente de télécharger le livre à partir de chacune des URL possibles. 
    for url in urls:
        try:
            response = requests.get(url) # Envoie une requête HTTP GET à l'URL pour télécharger le livre
            response.raise_for_status() # Vérifie si la requête a réussi (code de statut 200), sinon elle lève une exception
            texte_brut  = response.text
            texte_clean = nettoyer_texte(texte_brut) # Nettoie le texte brut en extrayant uniquement le contenu principal du livre
            with open(path, "w", encoding="utf-8") as f:
                f.write(texte_clean)
            print(f"Livre {book_id} téléchargé avec succès.") # Affiche un message de succès une fois que le livre a été téléchargé et nettoyé avec succès, puis quitte la fonction
            return
        except requests.exceptions.RequestException:
            continue
    print(f"Erreur : impossible de télécharger le livre {book_id}.")


# La fonction clean_livre lit le livre brut téléchargé, nettoie chaque ligne en supprimant les espaces inutiles et la ponctuation.
def clean_livre(book_id):
    src  = os.path.join(BOOKS_DIR, f"{book_id}_dur.txt")
    dest = os.path.join(CACHE_DIR, f"{book_id}.txt") 
    with open(src, 'r', encoding="utf-8") as csvfile:
        with open(dest, 'w', encoding="utf-8") as outfile:
            reader = csv.reader(csvfile)
            for row in reader:
                if not row:
                    continue
                clean = row[0].strip()
                clean = clean.translate(translator) # Supprime la ponctuation du texte en utilisant le traducteur défini précédemment
                clean = re.sub(r"\s+", " ", clean).strip() # Remplace les multiples espaces par un seul espace et supprime les espaces en début et fin de ligne
                outfile.write(clean + "\n") # Écrit la ligne nettoyée dans le fichier de destination, suivie d'un saut de ligne
    print(f"Livre {book_id} nettoyé avec succès.")

# La fonction chapters divise le texte d'un livre en sections basées sur les titres de chapitres, en utilisant une expression régulière pour identifier les titres de chapitres et en regroupant le contenu associé à chaque chapitre dans une liste de sections.
def chapters(book_id):
    path = os.path.join(BOOKS_DIR, f"{book_id}_dur.txt")
    with open(path, 'r', encoding="utf-8") as f:
        content = f.read()
    split_list = re.split(r'(CHAPTER\s+\w+\.?.*)', content, flags=re.IGNORECASE) # Divise le texte en utilisant une expression régulière qui recherche les titres de chapitres, en capturant les titres eux-mêmes dans la liste résultante. 
         
   # La boucle suivante parcourt la liste résultante de la division du texte, en regroupant les titres de chapitres avec leur contenu associé pour créer une liste finale de sections de chapitre.
    chapters_final = []
    for i in range(1, len(split_list), 2):
        title = split_list[i].strip()
        text  = split_list[i + 1].strip() if i + 1 < len(split_list) else ""
        chapters_final.append(title + "\n" + text)
    return chapters_final

# La fonction ensure_book_exists sert a verifier si le livre et deja download ou pas 
def ensure_book_exists(book_id):
    cache_path = os.path.join("cache", f"{book_id}.txt")
    books_path = os.path.join("books", f"{book_id}_dur.txt")
    
    # Regarde si le livre brut existe, sinon le télécharge
    if not os.path.exists(books_path):
        print(f"Downloading book {book_id}...")
        telecharger_livre(book_id)
    
    # Regarde si le livre nettoyé existe, sinon le nettoie
    if not os.path.exists(cache_path):
        print(f"Nettoyage du livre {book_id}...")
        clean_livre(book_id)