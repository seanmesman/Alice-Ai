from gensim import corpora
from gensim.models import LdaModel
from source.book_download import load_cache, save_cache


def corpus_create(sections_clean):
    """
    Transforme une liste de sections (texte nettoyé) en :
    - un dictionnaire (mapping mot -> id)
    - un corpus au format Bag-of-Words
    """

    # Création du dictionnaire à partir de tous les mots des sections
    dictionary = corpora.Dictionary(sections_clean)
    
    corpus = []

    # Conversion de chaque section en quel mot apparaisse en quel quantite
    for section in sections_clean:
        # doc2bow transforme une liste de mots en liste (id_mot, fréquence)
        bow = dictionary.doc2bow(section)
        corpus.append(bow)

    return dictionary, corpus


def train_lda(corpus, dictionary, n_topics=4):
    """
    Entraîne un modèle LDA sur le corpus.
    """

    model = LdaModel(
        corpus=corpus, # données d'entrée (documents en BoW)
        id2word=dictionary, # correspondance id -> mot
        num_topics=n_topics, # nombre de topics à extraire
        passes=10, # nombre de passages sur le corpus (qualité vs temps)
        random_state=42, # reproductibilité des résultats
    )

    return model


def get_topics(sections_clean, book_id):
    """
    Fonction principale :
    - récupère les topics depuis le cache si dispo
    - sinon calcule les topics avec LDA
    - associe à chaque section les mots clés de son topic principal
    """

    # ici on s'assure que ce que l'on va faire n'as pas deja était fait pour optimiser le programme
    cached = load_cache(book_id, "topics")
    if cached:
        return cached

    # Création du corpus et du dictionnaire
    dictionary, corpus = corpus_create(sections_clean)

    # Ici le nombre de topics est egale au nombre de sections
    model = train_lda(corpus, dictionary, n_topics=len(sections_clean))

    result = {}
    """
    Pour chaque document du corpus :
    1. On récupère la distribution des topics donnée par le modèle LDA
    2. On sélectionne le topic dominant (celui avec la plus forte probabilité)
    3. On extrait les mots les plus représentatifs de ce topic
    4. On associe ces mots à la section correspondante

    Le résultat final est un dictionnaire :
    clé = index de la section
    valeur = liste de mots clés du topic principal
    """

    for i in range(len(corpus)):

        topics_with_proba = model.get_document_topics(corpus[i])

        best_topic_id = 0
        best_proba = 0

        # Sélection du topic avec la probabilité maximale
        for topic_id, proba in topics_with_proba:
            if proba > best_proba:
                best_proba = proba
                best_topic_id = topic_id

        top_words = []

        # Récupération des mots les plus importants du topic
        for item in model.show_topic(best_topic_id, topn=10):
            top_words.append(item[0])

        result[i + 1] = top_words

    # Sauvegarde pour éviter de recalculer plus tard
    save_cache(book_id, "topics", result)

    return result