# Alice-AI (Bookworm)

A command-line NLP engine that builds a "book card" from any Project Gutenberg book, so editors can sort and compare large libraries without reading every book.

## Features

- Downloads a book by its Gutenberg ID, strips the Gutenberg header and footer, splits it into chapters and caches every result
- `--lexdiv`: lexical diversity (tokens, unique words, hapaxes, type-token ratio, mean word length)
- `--topics`: main topic keywords per chapter with LDA (Gensim)
- `--entities`: characters and places with named-entity recognition (spaCy `en_core_web_sm`)
- `--summarize`: 5-sentence extractive summary (LSA, Sumy)
- `--similar`: the 5 closest books from a reference set of 21 Gutenberg titles (TF-IDF + cosine similarity, scikit-learn)
- `--card`: one JSON card combining lexical diversity, topics, entities and summary

## Tech stack

Python 3.12 · spaCy · Gensim · Sumy · NLTK · scikit-learn · Requests

## Run locally

```bash
git clone https://github.com/seanmesman/Alice-Ai.git
cd Alice-Ai
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 -m spacy download en_core_web_sm

python3 bookworm.py --card 11      # 11 = Alice's Adventures in Wonderland
python3 bookworm.py --topics 11
python3 bookworm.py --similar 11   # downloads the 21 reference books on first run
```

Results are printed as JSON. Downloaded books go to `books/`, cleaned texts and results to `cache/`.

## Project structure

```
bookworm.py              # command-line entry point
source/
├── book_download.py     # download, cleaning, chapter split, cache
├── lexical.py           # lexical diversity
├── lda.py               # topic modelling
├── entities.py          # named entities
├── summarize.py         # summary
├── simmilar.py          # similar books
└── card.py              # full book card
```

## Context

Epitech school project.
