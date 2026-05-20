# src/analyze_tags.py
"""
Safe tag-analysis for StackExchange Posts.xml (small or full).
- Counts tags for questions (PostTypeId == "1")
- Prints top tags, saves results/top_tags.csv and results/top_tags.png
- Avoids crashing if there are no tags (handles your earlier error)
"""

import re
import os
import csv
from collections import Counter
import matplotlib.pyplot as plt

# import iter_posts from your parser (assumes parse_posts.py is in same folder)
from parse_posts import iter_posts

TAG_RE = re.compile(r"<([^>]+)>")

def extract_tags(tag_str):
    """Return list of tags extracted from a Tags attribute like '<tag1><tag2>'."""
    if not tag_str:
        return []
    return [t for t in tag_str.strip("|").split("|") if t]

def analyze_tags(xml_path="data/Posts_small.xml", top_k=20, results_dir="results"):
    if not os.path.exists(xml_path):
        print(f"[ERROR] XML file not found: {xml_path}")
        return

    tag_counter = Counter()
    q_count = 0
    a_count = 0
    sample_with_tags = 0

    # iterate posts (streaming)
    for post in iter_posts(xml_path):
        ptype = post.get("PostTypeId")
        if ptype == "1":  # question
            q_count += 1
            tags = extract_tags(post.get("Tags", ""))
            if tags:
                sample_with_tags += 1
            tag_counter.update(tags)
        else:
            a_count += 1

    print(f"Processed file: {xml_path}")
    print(f"Questions: {q_count}, Answers: {a_count}, Questions-with-tags: {sample_with_tags}")
    print(f"Unique tags found: {len(tag_counter)}")

    if len(tag_counter) == 0:
        print("\nNo tags found in this sample. Possible causes:")
        print("- Your sample file contains mostly answers (not questions).")
        print("- Tags field is empty for the questions in this sample.")
        print("Try recreating Posts_small.xml with more rows (e.g. 5000) or run on the full Posts.xml.")
        return

    # Top-K tags
    top_tags = tag_counter.most_common(top_k)

    # Print top 10 in console (or top_k if you prefer)
    print("\nTop tags:")
    for tag, cnt in top_tags[:10]:
        print(f"{tag}: {cnt}")

    # Ensure results directory exists
    os.makedirs(results_dir, exist_ok=True)

    # Save CSV
    csv_path = os.path.join(results_dir, "top_tags.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["tag", "count"])
        for tag, cnt in top_tags:
            writer.writerow([tag, cnt])
    print(f"Saved tag counts to: {csv_path}")

    # Plot bar chart (safe because top_tags is non-empty)
    tags, counts = zip(*top_tags)
    plt.figure(figsize=(10, 6))
    plt.bar(tags, counts)
    plt.xticks(rotation=45, ha="right")
    plt.title(f"Top {top_k} Tags")
    plt.ylabel("Frequency")
    plt.tight_layout()
    png_path = os.path.join(results_dir, "top_tags.png")
    plt.savefig(png_path)
    print(f"Saved chart to: {png_path}")
    plt.show()


if __name__ == "__main__":
    analyze_tags(xml_path="data/Posts_small.xml", top_k=20, results_dir="results")
