# src/vector_search.py

import math
import pickle
from collections import defaultdict, Counter
from parse_posts import iter_posts, clean_html
from analyze_dataset import tokenize


def build_vector_index(xml_path="data/Posts.xml", index_path="results/vector_index.pkl"):
    """
    Build inverted index with TF-IDF weights and document norms for cosine similarity.
    """
    index = defaultdict(dict)   # term -> {doc_id: weight}
    doc_map = {}                # doc_id -> (title, preview)
    q_titles = {}

    # First pass: collect question titles
    for post in iter_posts(xml_path):
        if post.get("PostTypeId") == "1":
            q_titles[post["Id"]] = post.get("Title", "")

    # Second pass: process answers
    docs = []
    for post in iter_posts(xml_path):
        if post.get("PostTypeId") == "2":
            doc_id = post["Id"]
            body = clean_html(post.get("Body", ""))
            parent_id = post.get("ParentId")
            title = q_titles.get(parent_id, "")
            full_text = title + " " + body
            docs.append((doc_id, title, body, tokenize(full_text)))

    N = len(docs)
    df = defaultdict(int)

    # Compute document frequencies
    for _, _, _, words in docs:
        for term in set(words):
            df[term] += 1

    doc_norms = {}

    # Compute TF-IDF weights
    for doc_id, title, body, words in docs:
        tf = Counter(words)
        norm = 0.0
        for term, freq in tf.items():
            idf = math.log((N + 1) / (df[term] + 1)) + 1
            weight = freq * idf
            index[term][doc_id] = weight
            norm += weight ** 2
        doc_norms[doc_id] = math.sqrt(norm)
        doc_map[doc_id] = (title, body[:200])

    with open(index_path, "wb") as f:
        pickle.dump((index, doc_map, doc_norms), f)

    print(f"Vector index built with {len(index)} terms, {len(doc_map)} documents.")
    return index, doc_map, doc_norms


def cosine_search(query, index, doc_map, doc_norms, top_k=50):
    """
    Compute cosine similarity between query and all documents.
    """
    terms = tokenize(query)
    tf = Counter(terms)
    N = len(doc_map)

    # Compute query weights
    df = {t: len(index.get(t, {})) for t in terms}
    q_weights = {}
    q_norm = 0.0
    for term, freq in tf.items():
        idf = math.log((N + 1) / (df.get(term, 0) + 1)) + 1
        w = freq * idf
        q_weights[term] = w
        q_norm += w ** 2
    q_norm = math.sqrt(q_norm)

    scores = defaultdict(float)

    for term, q_w in q_weights.items():
        for doc_id, d_w in index.get(term, {}).items():
            scores[doc_id] += q_w * d_w

    # Normalize by query and doc lengths
    results = []
    for doc_id, score in scores.items():
        denom = (q_norm * doc_norms.get(doc_id, 1.0))
        if denom > 0:
            results.append((doc_id, score / denom))

    ranked = sorted(results, key=lambda x: x[1], reverse=True)[:top_k]
    return ranked


if __name__ == "__main__":
    index, doc_map, doc_norms = build_vector_index()
    q = "kings gambit"
    results = cosine_search(q, index, doc_map, doc_norms)

    print(f"\nResults for '{q}':")
    for doc_id, score in results:
        title, preview = doc_map[doc_id]
        print(f"- {doc_id}: {title} | {preview}... (cosine={score:.3f})")
