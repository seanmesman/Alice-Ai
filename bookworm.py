import argparse
import json
import os
from source.lexical import load_book, tokenize, lexical_diversity
from source.book_download import chapters, telecharger_livre, clean_livre, ensure_book_exists
from source.summarize import summarizes
from source.lda import get_topics
from source.card import card
from source.entities import parse_entities
from source.simmilar import get_top5


def main():
    """
    Lance le programme en ligne de commande 

    Permet d executer differente analyse sur un livre via des arguments :
    - diversité lexicale
    - résumé
    - topics (LDA)
    - carte complète
    - entités nommées
    - similarité entre livres
    """

    # permet de creer le parser
    parser = argparse.ArgumentParser()

    # Définition des differentes options possibles
    parser.add_argument("--lexdiv", type=str, metavar="ID", help="Lexical diversity metrics")
    parser.add_argument("--summarize", type=str, metavar="ID", help="Book summarization")
    parser.add_argument("--topics", type=str, metavar="ID", help="Topic modeling")
    parser.add_argument("--card", type=str, metavar="ID", help="Book card")
    parser.add_argument("--entities", type=str, metavar="ID", help="Extract named entities from book")
    parser.add_argument("--similar", type=str, metavar="ID", help="Find similar books")

    # Recepure l'argument 
    args = parser.parse_args()

    if args.lexdiv:
        ensure_book_exists(args.lexdiv)
        text = load_book(args.lexdiv)
        tokens = tokenize(text) 
        result = lexical_diversity(tokens)
        print(json.dumps(result, indent=2))

    elif args.summarize:
        ensure_book_exists(args.summarize)
        result = summarizes(args.summarize)
        print(result)

    elif args.topics:
        ensure_book_exists(args.topics)
        sections = chapters(args.topics)
        sections_clean = [tokenize(section) for section in sections]
        # flitre les mots pour eviter de trouver des charactere speciaux ou nombre
        sections_clean = [[t for t in section if t.isalpha()] for section in sections_clean]
        result = get_topics(sections_clean, args.topics)
        print(json.dumps(result, indent=2))

    elif args.card:
        ensure_book_exists(args.card)
        result = card(args.card)
        print(json.dumps(result, indent=2))

    elif args.entities:
        ensure_book_exists(args.entities)
        result = parse_entities(int(args.entities))
        print(json.dumps(result, indent=2))

    elif args.similar:
        result = get_top5(int(args.similar))
        print(json.dumps(result, indent=2))

    # Si erreur dans la commande renvoie le help de la commande
    else:
        parser.print_help()


# Execute le code
if __name__ == "__main__":
    main()
    