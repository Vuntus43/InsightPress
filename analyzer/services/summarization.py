import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from heapq import nlargest
from typing import List


CUSTOM_STOP_WORDS = list({
    "руб", "рублей", "цена", "стоимость", "процент", "тыс", "млн", "млрд", "евро",
    "решение", "проект", "новость", "компания", "объект",
    "январь", "февраль", "март", "апрель", "май", "июнь", "июль", "август",
    "сентябрь", "октябрь", "ноябрь", "декабрь", "год", "лет", "рф", "Заключение", "Ипотека:"
})


def naive_sent_tokenize(text: str) -> List[str]:
    """
    Простейшая токенизация текста на предложения.
    """
    text = re.sub(r'([.!?])(\s+)', r'\1\n', text)
    sentences = text.strip().split('\n')
    return [s.strip() for s in sentences if len(s.strip()) > 30]


def summarize_text(text: str, num_sentences: int = 3) -> str:
    sentences = naive_sent_tokenize(text)

    if len(sentences) < 2:
        return text  # Текст короткий — возвращаем как есть

    if len(sentences) <= num_sentences:
        return " ".join(sentences)

    vectorizer = TfidfVectorizer(
        stop_words=CUSTOM_STOP_WORDS,
        max_df=0.9,
        min_df=1
    )

    try:
        tfidf_matrix = vectorizer.fit_transform(sentences)
        if tfidf_matrix.shape[1] == 0:
            raise ValueError("Empty TF-IDF matrix")
    except Exception:
        return "Недостаточно содержательного текста для суммаризации."

    similarity_matrix = cosine_similarity(tfidf_matrix)
    sentence_scores = similarity_matrix.sum(axis=1)

    ranked_sentences = nlargest(num_sentences, enumerate(sentence_scores), key=lambda x: x[1])
    selected_sentences = sorted([sentences[idx] for idx, _ in ranked_sentences], key=sentences.index)

    return " ".join(selected_sentences)
