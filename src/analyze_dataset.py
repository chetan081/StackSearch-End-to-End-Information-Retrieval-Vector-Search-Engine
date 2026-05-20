import re
import nltk
from nltk.corpus import stopwords
import matplotlib.pyplot as plt
from collections import Counter
from wordcloud import WordCloud
from parse_posts import iter_posts, clean_html

# makes sure NLTK stopwords are available
try:
    STOPWORDS = set(stopwords.words("english"))
except LookupError:
    nltk.download("stopwords")
    STOPWORDS = set(stopwords.words("english"))

# Regex tokenizer: words with letters, digits, apostrophes
word_re = re.compile(r"\b[a-z0-9']+\b")

def tokenize(text):
    words = word_re.findall(text.lower())
    return [w for w in words if not w.isdigit()]

if __name__ == "__main__":
    counter_all = Counter()
    counter_no_stop = Counter()

    for i, post in enumerate(iter_posts("data/Posts_small.xml")):
        body = clean_html(post.get("Body", ""))
        title = post.get("Title", "")
        words = tokenize(title + " " + body)

        counter_all.update(words)  # raw count with stopwords
        counter_no_stop.update([w for w in words if w not in STOPWORDS])  # filtered

    # --- Top 20 words WITH stopwords ---
    print("Top 20 words (with stopwords):")
    print(counter_all.most_common(20), "\n")

    # --- Top 20 words WITHOUT stopwords ---
    print("Top 20 words (without stopwords):")
    print(counter_no_stop.most_common(20), "\n")

    # --- Word Cloud WITHOUT stopwords (better visualization) ---
    wc = WordCloud(width=800, height=400, background_color="white")
    wc.generate_from_frequencies(counter_no_stop)
    plt.imshow(wc, interpolation="bilinear")
    plt.axis("off")
    plt.title("Word Cloud (without stopwords)")
    plt.savefig("results/wordcloud.png")
    plt.show()

        # --- Word Cloud WITH stopwords ---
    wc_all = WordCloud(width=800, height=400, background_color="white")
    wc_all.generate_from_frequencies(counter_all)
    plt.imshow(wc_all, interpolation="bilinear")
    plt.axis("off")
    plt.title("Word Cloud (with stopwords)")
    plt.savefig("results/wordcloud_with_stopwords.png")
    plt.show()

  

    # --- Zipf's Law plot (without stopwords) ---
    freqs = [freq for word, freq in counter_no_stop.most_common()]
    plt.plot(range(1, len(freqs)+1), freqs)
    plt.xscale("log")
    plt.yscale("log")
    plt.xlabel("Rank")
    plt.ylabel("Frequency")
    plt.title("Zipf's Law Plot (without stopwords)")
    plt.savefig("results/zipf.png")
    plt.show()
