import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB
import pickle

data = pd.read_csv("disease_data.csv")

X = data["symptoms"]
y = data["disease"]

vectorizer = CountVectorizer()
X_vec = vectorizer.fit_transform(X)

model = MultinomialNB()
model.fit(X_vec, y)

with open("model.pkl", "wb") as f:
    pickle.dump((model, vectorizer), f)

print("✅ AI model trained successfully")
