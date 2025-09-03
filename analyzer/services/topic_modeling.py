from typing import List, Tuple, Any
import os
import spacy
from gensim import corpora, models
from gensim.models import LdaModel
from gensim.corpora import Dictionary, MmCorpus

from news.models import NewsArticle
from analyzer.models import Topic, NewsTopic

# === spaCy: модель лемматизации
nlp = spacy.load("ru_core_news_sm", disable=["parser", "ner"])

CUSTOM_STOPWORDS = {
    "рубль", "тысяча", "работа", "решение", "терминал", "глава", "министр",
    "объём", "новый", "метод", "данные", "вопрос", "сеть", "область",
}

def preprocess_text(text: str) -> List[str]:
    doc = nlp(text.lower())
    return [
        token.lemma_ for token in doc
        if (
            token.pos_ == "NOUN"
            and not token.is_stop
            and not token.is_punct
            and token.is_alpha
            and len(token) > 3
            and token.lemma_ not in CUSTOM_STOPWORDS
        )
    ]

def train_lda_model(
    documents: List[str],
    news_qs: List[NewsArticle],
    num_topics: int = 10,
    passes: int = 10
) -> Tuple[LdaModel, List, Dictionary, List[List[str]], List[NewsArticle]]:
    """Обучает LDA-модель по списку текстов и возвращает отфильтрованные документы и новости"""
    processed_docs = []
    filtered_news_qs = []

    for doc, news in zip(documents, news_qs):
        tokens = preprocess_text(doc)
        if tokens:
            processed_docs.append(tokens)
            filtered_news_qs.append(news)

    dictionary = corpora.Dictionary(processed_docs)
    dictionary.filter_extremes(no_below=3, no_above=0.4)

    corpus = [dictionary.doc2bow(doc) for doc in processed_docs]

    lda_model = models.LdaModel(
        corpus=corpus,
        id2word=dictionary,
        num_topics=num_topics,
        passes=passes,
        random_state=42,
        alpha="auto",
        per_word_topics=True
    )

    return lda_model, corpus, dictionary, processed_docs, filtered_news_qs

MODEL_DIR = os.path.join(os.path.dirname(__file__), '..', 'models', 'topic_modeling')
MODEL_DIR = os.path.abspath(MODEL_DIR)
os.makedirs(MODEL_DIR, exist_ok=True)

def save_lda_model(lda_model: LdaModel, dictionary: Dictionary, corpus):
    lda_model.save(os.path.join(MODEL_DIR, 'lda_model.model'))
    dictionary.save(os.path.join(MODEL_DIR, 'dictionary.dict'))
    MmCorpus.serialize(os.path.join(MODEL_DIR, 'corpus.mm'), corpus)

def load_lda_model():
    model_path = os.path.join(MODEL_DIR, 'lda_model.model')
    dict_path = os.path.join(MODEL_DIR, 'dictionary.dict')
    corpus_path = os.path.join(MODEL_DIR, 'corpus.mm')

    if os.path.exists(model_path) and os.path.exists(dict_path) and os.path.exists(corpus_path):
        lda_model = LdaModel.load(model_path)
        dictionary = Dictionary.load(dict_path)
        corpus = MmCorpus(corpus_path)
        return lda_model, dictionary, corpus
    return None, None, None

def save_topics_to_db(lda_model: LdaModel):
    Topic.objects.all().delete()

    for topic_id in range(lda_model.num_topics):
        terms = lda_model.show_topic(topic_id, topn=3)
        keywords = ", ".join(term for term, _ in terms)
        Topic.objects.create(
            name=f"Тема {topic_id + 1}",
            keywords=keywords
        )

def assign_topics_to_news(
    lda_model: LdaModel,
    corpus: List[Any],
    news_qs: List[NewsArticle]
):
    topic_map = {i: topic for i, topic in enumerate(Topic.objects.all())}

    for idx, bow in enumerate(corpus):
        topic_probs = lda_model.get_document_topics(bow)
        if not topic_probs:
            continue

        main_topic_id = max(topic_probs, key=lambda x: x[1])[0]
        main_topic = topic_map.get(main_topic_id)

        distribution = {
            str(tid): round(float(prob), 4) for tid, prob in topic_probs
        }

        NewsTopic.objects.update_or_create(
            news=news_qs[idx],
            defaults={
                "topic": main_topic,
                "topic_distribution": distribution
            }
        )
