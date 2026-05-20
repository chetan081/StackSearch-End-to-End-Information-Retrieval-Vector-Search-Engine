# src/taat_search.py

import time
import math
import pickle
from collections import defaultdict, Counter
from parse_posts import iter_posts, clean_html
from analyze_dataset import tokenize


def build_index(xml_path="data/Posts.xml", index_path="results/taat_index.pkl"):
    """
    Build inverted index with term frequencies (TF).
    index[term] = {doc_id: frequency}
    """
    index = defaultdict(dict)
    doc_map = {}  # doc_id -> (title, preview)
    q_titles = {}

    t0 = time.perf_counter()

    # First pass: collect question titles
    for post in iter_posts(xml_path):
        if post.get("PostTypeId") == "1":  # Question
            q_titles[post["Id"]] = post.get("Title", "")

    # Second pass: process answers
    for post in iter_posts(xml_path):
        if post.get("PostTypeId") == "2":  # Answer
            doc_id = post["Id"]
            body = clean_html(post.get("Body", ""))
            parent_id = post.get("ParentId")
            title = q_titles.get(parent_id, "")
            full_text = title + " " + body

            words = tokenize(full_text)
            tf = Counter(words)  # term frequencies for this doc

            for term, freq in tf.items():
                index[term][doc_id] = freq

            doc_map[doc_id] = (title, body[:200])

    t1 = time.perf_counter()

    with open(index_path, "wb") as f:
        pickle.dump((index, doc_map), f)

    print(f"TAAT Index built in {t1 - t0:.2f} sec, terms: {len(index)}")
    return index, doc_map


def taat_search(query, index, doc_map, top_k=50, use_tfidf=False):
    """
    Term-at-a-Time retrieval with scoring.
    - query: string of terms
    - use_tfidf: if True, use TF-IDF scoring, else just TF
    """
    terms = query.lower().split()
    accumulators = defaultdict(float)
    N = len(doc_map)  # total number of docs

    for term in terms:
        postings = index.get(term, {})
        if not postings:
            continue

        # For IDF
        df = len(postings)
        idf = math.log((N + 1) / (df + 1)) + 1 if use_tfidf else 1

        for doc_id, tf in postings.items():
            score = tf * idf
            accumulators[doc_id] += score

    # Rank documents by score
    ranked = sorted(accumulators.items(), key=lambda x: x[1], reverse=True)
    results = ranked[:top_k]

    return results


if __name__ == "__main__":
    index, doc_map = build_index()
    q = "queen sacrifice"
    results = taat_search(q, index, doc_map, use_tfidf=True)

    print(f"\nResults for '{q}':")
    for doc_id, score in results:
        title, preview = doc_map[doc_id]
        print(f"- {doc_id}: {title} | {preview}... (score={score:.2f})")
