# StackSearch: End-to-End Information Retrieval & Vector Search Engine

An end-to-end Information Retrieval (IR) system built entirely from scratch in Python to process, index, and query forum data. This project demonstrates a complete data engineering and search architecture, progressing from raw XML parsing and Exploratory Data Analysis (EDA) to advanced semantic retrieval using Vector Space Models.

This specific implementation is tuned using the **Chess Stack Exchange** data dump, demonstrating how to extract context (linking tactical questions to their underlying answers) to build a highly relevant, domain-specific search engine.

## 🏗 Architecture & Core Features

The pipeline is divided into three distinct phases:

### 1. Data Ingestion & NLP Preprocessing
* **Streaming XML Parser:** Utilizes `xml.etree.ElementTree.iterparse` with memory-safe element clearing to process massive datasets sequentially without Out-Of-Memory (OOM) errors.
* **HTML Cleansing & Tokenization:** Integrates `BeautifulSoup` and regex to strip markup, decode entities, and normalize text into clean tokens.
* **Corpus Profiling:** Generates term-frequency matrices, validates natural language distributions via Zipf's Law plots, calculates average document lengths, and analyzes metadata distributions (faceted tags) to inform indexing strategies.

### 2. Indexing Engine
* **Inverted Index Construction:** Maps vocabulary to document postings in $O(1)$ lookup time, preserving the contextual relationship between a forum question and its underlying answers.
* **Stopword Management:** Integrates NLTK to reduce index bloat and improve signal-to-noise ratios.

### 3. Retrieval Models
The system evaluates queries across three distinct generations of search algorithms:
* **Boolean Retrieval:** High-speed, strict set-theory (AND/OR) intersections for precise matching.
* **Term-at-a-Time (TAAT) with TF-IDF:** Statistical scoring that ranks documents based on term rarity (IDF) and document frequency (TF) using custom-built score accumulators.
* **Vector Space Semantic Search:** Maps queries and documents into multi-dimensional space, utilizing Cosine Similarity and length normalization to return results based on semantic meaning rather than exact keyword matches.

---

## 📊 Exploratory Data Analysis (EDA) Visualizations

The pre-processing engine automatically analyzes the dataset's linguistic properties and generates visual proofs of integrity.

### Natural Language Distribution (Zipf's Law)
Validates that the forum dataset follows standard linguistic term frequencies, crucial for tuning TF-IDF weights.
![Zipf's Law Plot](results/zipf.png)<img width="640" height="480" alt="zipf" src="https://github.com/user-attachments/assets/974aa3d7-dcd8-4430-9abf-52daefc55ee5" />


### Domain Metadata & Faceted Tags
Analysis of the most common user-generated tags (e.g., openings, rules, tactics) to prepare for faceted search filtering.
![Top Tags Distribution](results/top_tags.png)<img width="1000" height="600" alt="top_tags" src="https://github.com/user-attachments/assets/9e5ad9a9-0430-4643-9536-3969fb232ed9" />


### Corpus Vocabulary Profiling
Visual verification of domain-specific topics extracted after aggressive NLTK stopword filtering.
![Word Cloud](results/wordcloud.png)
<img width="640" height="480" alt="wordcloud" src="https://github.com/user-attachments/assets/11a7b317-527e-43b8-ad52-a2fbf31947ff" />


---

## 🛠️ Tech Stack
* **Language:** Python 3.x
* **Data Processing:** BeautifulSoup4, XML ElementTree
* **NLP:** NLTK (Stopwords, Tokenization)
* **Data Visualization:** Matplotlib, WordCloud

## 📂 Project Structure

```text
├── data/
│   ├── Posts.xml                 # Full Stack Exchange data dump
│   └── Posts_small.xml           # Sample dump for testing
├── results/                      # Generated indices, plots, and CSVs
├── src/
│   ├── parse_posts.py            # Core streaming XML parser and HTML cleaner
│   ├── analyze_dataset.py        # EDA: Tokenization, WordClouds, Zipf's Law
│   ├── count_words_sentences.py  # EDA: Document length and structure analysis
│   ├── analyze_tags.py           # EDA: Faceted metadata and tag extraction
│   ├── boolean_search.py         # Boolean Inverted Index and retrieval logic
│   ├── taat_search.py            # TAAT Indexing and TF-IDF ranking algorithm
│   ├── vector_search.py          # Vector Space indexing and Cosine Similarity
│   └── compare_models.py         # Evaluation script comparing all three engines
├── .gitignore
└── README.md
