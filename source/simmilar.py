from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from source.book_download import load_cache, save_cache
import requests
import json
import os

# Mapping of book IDs to their titles
titles = {
    11: "Alice's Adventures in Wonderland",
    12: "Through the Looking-Glass",
    16: "Peter Pan",
    55: "The Wonderful Wizard of Oz",
    113: "The Secret Garden",
    120: "Treasure Island",
    236: "The Jungle Book",
    108: "The Return of Sherlock Holmes",
    834: "The Memoirs of Sherlock Holmes",
    863: "The Mysterious Affair at Styles",
    1661: "The Adventures of Sherlock Holmes",
    61262: "Poirot Investigates",
    69087: "The murder of Roger Ackroyd",
    70114: "The Big Four",
    35: "The Time Machine",
    36: "The War of the Worlds",
    84: "Frankenstein; Or, The Modern Prometheus",
    159: "The island of Doctor Moreau",
    164: "Twenty Thousand Leagues under the Sea",
    345: "Dracula",
    68283: "The call of Cthulhu"
}

id_books = [11,12,16,55,113,120,236,108,834,863,1661,61262,69087,70114,35,36,84,159,164,345,68283]

# Global state for lazy initialization
_corpus = None
_vectorizer = None
_similarity = None
_index_to_id = None
_id_to_index = None


def _download_book(book_id):
    """Download a book from Project Gutenberg."""
    try:
        url = f'https://www.gutenberg.org/files/{book_id}/{book_id}-0.txt'
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.text
    except requests.exceptions.RequestException as e:
        raise ValueError(f"Error downloading book {book_id}: {e}")


def _initialize_corpus():
    """Initialize the corpus with books from id_books (lazy loading)."""
    global _corpus, _vectorizer, _similarity, _index_to_id, _id_to_index
    
    if _corpus is not None:
        return
    
    print("Building similarity matrix...")
    
    # Download all books in id_books
    _corpus = []
    for book_id in id_books:
        try:
            text = _download_book(book_id)
            _corpus.append(text)
        except Exception as e:
            print(f"Warning: {e}")
            _corpus.append("")
    
    # Build vectorizer and similarity matrix
    _vectorizer = TfidfVectorizer(stop_words='english')
    X = _vectorizer.fit_transform(_corpus)
    _similarity = cosine_similarity(X)

    # Create mappings
    _index_to_id = {i: book_id for i, book_id in enumerate(id_books)}
    _id_to_index = {book_id: i for i, book_id in enumerate(id_books)}


def get_top5(book_id):
    _initialize_corpus()
    cached = load_cache(book_id, "similar")
    if cached:
        return cached

    if book_id in _id_to_index:
        book_index = _id_to_index[book_id]
        sim_scores = _similarity[book_index]
    else:

        url = f'https://www.gutenberg.org/files/{book_id}/{book_id}-0.txt'
        text = requests.get(url).text
        new_vec = _vectorizer.transform([text])
        sim_scores = cosine_similarity(new_vec, _vectorizer.transform(_corpus))[0]
    scores = list(enumerate(sim_scores))
    
    if book_id in _id_to_index:
        scores = [s for s in scores if s[0] != book_index]

    scores.sort(key=lambda x: x[1], reverse=True)

    top5_indices = [i for i, score in scores[:5]]
    top5_ids = [_index_to_id[i] for i in top5_indices]

    result = {
        "book_id": book_id,
        "book_title": titles.get(book_id, "Livre externe"),
        "similar_books": [
            {"id": bid, "title": titles.get(bid, "Unknown")}
            for bid in top5_ids
        ]
    }

    save_cache(book_id, "similar", result)
    return result

if __name__ == "__main__":
    result = get_top5(11)
    print(json.dumps(result, indent=2))

