import re
from parse_posts import iter_posts, clean_html

def count_words_sentences(text):
    words = re.findall(r"\b\w+\b", text)
    sentences = re.split(r"[.!?]+", text)
    sentences = [s.strip() for s in sentences if s.strip()]
    return len(words), len(sentences)

if __name__ == "__main__":
    q_word_total, q_sent_total, q_count = 0, 0, 0
    a_word_total, a_sent_total, a_count = 0, 0, 0
    total_answers, no_answer_count, accepted_count = 0, 0, 0

    for post in iter_posts("data/Posts.xml"):
        ptype = post.get("PostTypeId")

        if ptype == "1":  # Question
            title = post.get("Title", "")
            body = clean_html(post.get("Body", ""))
            words, sents = count_words_sentences(title + " " + body)
            q_word_total += words
            q_sent_total += sents
            q_count += 1

            ans_count = int(post.get("AnswerCount", "0"))
            total_answers += ans_count
            if ans_count == 0:
                no_answer_count += 1
            if post.get("AcceptedAnswerId"):
                accepted_count += 1

        elif ptype == "2":  # Answer
            body = clean_html(post.get("Body", ""))
            words, sents = count_words_sentences(body)
            a_word_total += words
            a_sent_total += sents
            a_count += 1

    # Results
    print("Average words per Question:", q_word_total // q_count)
    print("Average sentences per Question:", q_sent_total // q_count)
    print("Average words per Answer:", a_word_total // a_count)
    print("Average sentences per Answer:", a_sent_total // a_count)

    print("\nAnswer statistics:")
    print("Average answers per question:", total_answers / q_count)
    print("Questions with no answers:", no_answer_count)
    print("Questions with accepted answers:", accepted_count)
