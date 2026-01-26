from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer

class VectorMemory:
    def __init__(self):
        self.texts = []
        self.vectorizer = TfidfVectorizer()
        self.vectors = None

    def add(self, text: str):
        self.texts.append(text)
        self.vectors = self.vectorizer.fit_transform(self.texts)

    def query(self, text: str, k=3):
        if self.vectors is None:
            return []
        q = self.vectorizer.transform([text])
        sims = cosine_similarity(q, self.vectors)[0]
        top = sims.argsort()[-k:][::-1]
        return [self.texts[i] for i in top]
