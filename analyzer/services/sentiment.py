import os
import joblib

# Получаем путь до директории analyzer/
BASE_DIR = os.path.dirname(os.path.dirname(__file__))

# Путь к файлам модели внутри analyzer/models/
MODELS_DIR = os.path.join(BASE_DIR, 'models')
MODEL_PATH = os.path.join(MODELS_DIR, 'sentiment_model.pkl')
VECTORIZER_PATH = os.path.join(MODELS_DIR, 'sentiment_vectorizer.pkl')

# Загружаем модель и векторизатор один раз при импорте
model = joblib.load(MODEL_PATH)
vectorizer = joblib.load(VECTORIZER_PATH)

def predict_sentiment(text: str) -> str:
    """
    Принимает текст новости, возвращает метку тональности: positive / neutral / negative
    """
    vector = vectorizer.transform([text])
    prediction = model.predict(vector)[0]
    return prediction
