# Alice-AI — Moteur NLP « Bookworm »

Moteur de traitement automatique du langage (NLP) qui génère des **fiches de livres** pour aider les éditeurs et les rédacteurs à analyser rapidement de grandes bibliothèques, sans avoir à lire chaque livre en entier.

À partir d'un simple identifiant de livre du catalogue Project Gutenberg, le moteur télécharge automatiquement le texte, le nettoie, puis en extrait automatiquement les informations utiles à sa classification.

## Fonctionnalités

| Commande | Ce qu'elle fait | Technique |
|---|---|---|
| `--lexdiv` | Mesure la richesse du vocabulaire | Diversité lexicale |
| `--topics` | Identifie les grands thèmes du livre | Modélisation de sujets (LDA, Gensim) |
| `--entities` | Extrait les personnages, lieux et organisations | Reconnaissance d'entités nommées (spaCy) |
| `--summarize` | Produit un résumé automatique | Résumé extractif (LSA, Sumy) |
| `--similar` | Trouve les 5 livres les plus proches | TF-IDF + similarité cosinus (scikit-learn) |
| `--card` | Génère la fiche complète du livre | Combine toutes les analyses |

Les textes téléchargés et nettoyés sont mis en cache pour accélérer les analyses suivantes.

## Stack technique

Python 3.12 · spaCy · Gensim · Sumy · NLTK · scikit-learn · Requests

## Installation

```bash
git clone https://github.com/PoulpeHumide/Alice-Ai.git
cd Alice-Ai
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 -m spacy download en_core_web_sm
```

## Utilisation

```bash
# Fiche complète du livre n°11 (Alice's Adventures in Wonderland)
# Le livre est téléchargé automatiquement s'il n'est pas encore en cache
python3 bookworm.py --card 11

# Ou lancer une analyse précise
python3 bookworm.py --topics 11
python3 bookworm.py --entities 11
python3 bookworm.py --summarize 11
python3 bookworm.py --similar 11
python3 bookworm.py --lexdiv 11
```

## Structure du projet

```
.
├── bookworm.py          # Point d'entrée (interface en ligne de commande)
├── requirements.txt
└── source/
    ├── book_download.py # Téléchargement, nettoyage et cache des livres
    ├── lexical.py       # Diversité lexicale
    ├── lda.py           # Modélisation de sujets
    ├── entities.py      # Entités nommées
    ├── summarize.py     # Résumé automatique
    ├── simmilar.py      # Livres similaires
    └── card.py          # Fiche complète
```

## Auteur

Sean Mesman — étudiant en 2e année à Epitech Toulouse (développement web, data et IA).
Projet réalisé dans le cadre du Bachelor Epitech.
