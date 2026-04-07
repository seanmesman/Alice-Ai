# Alice's Adventures in Wonderland — Moteur NLP Bookworm

Dans ce projet nous créons un moteur NLP (Natural Language Processing) léger qui crée des "fiches de livres" pour aider les éditeurs et les rédacteurs à analyser rapidement de grandes bibliothèques, sans avoir à lire les livres en entier. Pour faire fonctionner le tout il vous suffit de suivre etape par etape ce readme .


## Installation

**1. Cloner le dépôt**
```bash
git clone <repo_url>
cd <repo_name>
```

**2. Créer un environnement virtuel**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

**3. Installer les dépendances**
```bash
pip install -r requirements.txt
python3 -m spacy download en_core_web_sm
```

## Utilisation


**Télécharger un livre**
```bash
python3 book_download.py --download <ID>
```

**Diversité lexicale**
```bash
python3 bookworm.py --lexdiv <ID>
```

**Modélisation de sujets**
```bash
python3 bookworm.py --topics <ID>
```

**Reconnaissance d'entités nommées**
```bash
python3 bookworm.py --entities <ID>
```

**Résumé du livre**
```bash
python3 bookworm.py --summarize <ID>
```

**Livres similaires**
```bash
python3 bookworm.py --similar <ID>
```

**Fiche complète du livre**
```bash
python3 bookworm.py --card <ID>
```

## Structure du projet


```
.
├── books/
|        └── livres téléchargés non nettoyés
├── cache/  
|        └── livres nettoyés et cache
|
├──source 
|        └────── lexical.py 
|            ├── lda.py 
|            ├── entities.py 
|            ├── summarize.py
|            ├── card.py 
|            ├── cache.py 
|            └── book_download.py
├─bookworm.py 
├─readme.md
└─requirements.txt
```

## Exemple

```bash
python3 book_download.py --download 11
python3 bookworm.py --card 11
```