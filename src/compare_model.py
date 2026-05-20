# src/compare_models.py

from boolean_search import build_index as build_boolean, boolean_search
from taat_search import build_index as build_taat, taat_search
from vector_search import build_vector_index, cosine_search

def compare(query):
    print(f"\n=== Query: {query} ===")

    # Boolean
    b_index, b_docmap = build_boolean()
    b_results = boolean_search(query, b_index, top_k=10)
    print("\nBoolean results:")
    for doc_id in b_results:
        title, preview = b_docmap[doc_id]
        print(f"- {title}")

    # TAAT (TF-IDF)
    t_index, t_docmap = build_taat()
    t_results = taat_search(query, t_index, t_docmap, use_tfidf=True, top_k=10)
    print("\nTAAT (TF-IDF) results:")
    for doc_id, score in t_results:
        title, preview = t_docmap[doc_id]
        print(f"- {title} (score={score:.2f})")

    # Vector space model
    v_index, v_docmap, v_norms = build_vector_index()
    v_results = cosine_search(query, v_index, v_docmap, v_norms, top_k=10)
    print("\nVector space model results:")
    for doc_id, score in v_results:
        title, preview = v_docmap[doc_id]
        print(f"- {title} (cosine={score:.3f})")


if __name__ == "__main__":
    compare("queen sacrifice")
    compare("endgame tactics")
    compare("castling rules")
