# nlpbot.py
import json, os, random
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
import joblib

INTENTS_FILE = "intents.json"
MODEL_FILE = "model.pkl"

class NLPBot:
    def __init__(self, model_path=MODEL_FILE, intents_path=INTENTS_FILE, retrain=False):
        self.model_path = model_path
        self.intents_path = intents_path
        self.intents = None
        self.model = None
        if os.path.exists(self.model_path) and not retrain:
            self.model = joblib.load(self.model_path)
            with open(self.intents_path, 'r') as f:
                self.intents = json.load(f)
        else:
            self.train_and_save()

    def load_intents(self):
        with open(self.intents_path, 'r') as f:
            return json.load(f)

    def train_and_save(self):
        data = self.load_intents()
        X, y = [], []
        for intent in data['intents']:
            tag = intent['tag']
            for pat in intent['patterns']:
                X.append(pat)
                y.append(tag)
        pipeline = Pipeline([
            ("tfidf", TfidfVectorizer(ngram_range=(1,2))),
            ("clf", LogisticRegression(max_iter=1000))
        ])
        pipeline.fit(X, y)
        joblib.dump(pipeline, self.model_path)
        self.model = pipeline
        self.intents = data

    def predict(self, text, threshold=0.45):
        # returns (reply_text, confidence)
        probs = self.model.predict_proba([text])[0]
        classes = self.model.classes_
        idx = probs.argmax()
        conf = probs[idx]
        if conf < threshold:
            # low confidence -> fallback
            return None, conf
        tag = classes[idx]
        # pick a random response for the tag
        for intent in self.intents['intents']:
            if intent['tag'] == tag:
                return random.choice(intent['responses']), conf
        return None, conf
