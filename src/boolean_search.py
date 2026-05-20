import time
import pickle
from collections import defaultdict
from parse_posts import iter_posts, clean_html
from analyze_dataset import tokenize  # reuse tokenizer
from nltk.corpus import stopwords

# --- Load NLTK stopwords ---
STOPWORDS = set(stopwords.words("english"))

def remove_stopwords(words):
    return [w for w in words if w not in STOPWORDS]

def build_index(xml_path="data/Posts_small.xml", index_path="results/boolean_index.pkl"):
    index = defaultdict(set)
    doc_map = {}   # doc_id -> (title, full answer)
    q_titles = {}  # question_id -> title

    t0 = time.perf_counter()

    # Pass 1: collect question titles
    for post in iter_posts(xml_path):
        if post.get("PostTypeId") == "1":  # Question
            q_titles[post["Id"]] = post.get("Title", "")

    # Pass 2: index answers
    for post in iter_posts(xml_path):
        if post.get("PostTypeId") == "2":  # Answer
            doc_id = post["Id"]
            body = clean_html(post.get("Body", ""))
            parent_id = post.get("ParentId")
            title = q_titles.get(parent_id, "")
            full_text = title + " " + body

            words = tokenize(full_text)
            words = remove_stopwords(words)  # remove stopwords
            for w in set(words):
                index[w].add(doc_id)

            doc_map[doc_id] = (title, body)

    t1 = time.perf_counter()

    with open(index_path, "wb") as f:
        pickle.dump((index, doc_map), f)

    print(f"Index built in {t1 - t0:.2f} sec, terms: {len(index)}")
    return index, doc_map


def boolean_search(query, index, top_k=50):
    query_terms = tokenize(query)
    query_terms = remove_stopwords(query_terms)  # stopword removal in query

    result = set()
    op = None

    for term in query_terms:
        if term in ("and", "or"):  # keep logical ops
            op = term
        else:
            postings = index.get(term, set())
            if not result:
                result = postings
            elif op == "and":
                result = result & postings
            elif op == "or":
                result = result | postings
    return list(result)[:top_k]


if __name__ == "__main__":
    index, doc_map = build_index()
    q = input("Enter search query: ")
    results = boolean_search(q, index)

    print(f"\nResults for '{q}':")
    for doc_id in results:
        title, full_answer = doc_map[doc_id]
        print(f"- {doc_id}: {title}")
        print(f"  {full_answer}\n")
