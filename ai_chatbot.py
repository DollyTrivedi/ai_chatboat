import nltk
import sklearn
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB

questions = [
    "hello",
    "hi",
    "how are you",
    "what is your name",
    "bye"
]

answers = [
    "Hello!",
    "Hi there!",
    "I'm doing great!",
    "I am an AI chatbot.",
    "Goodbye!"
]

vectorizer = CountVectorizer()
X = vectorizer.fit_transform(questions)

model = MultinomialNB()
model.fit(X, answers)

print("AI Chatbot is ready! Type 'bye' to exit.")

while True:
    user_input = input("You: ")
    if user_input.lower() == "bye":
        print("Chatbot: Goodbye!")
        break
    user_input_vectorized = vectorizer.transform([user_input])
    prediction = model.predict(user_input_vectorized)
    print(f"Chatbot: {prediction[0]}")
    