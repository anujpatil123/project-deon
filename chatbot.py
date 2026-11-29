
import json
import re
from pathlib import Path

DATA_FILE = Path(__file__).with_name("sample_faq.json")

DEFAULT_DATA = {
    "greetings": ["hello", "hi", "hey"],
    "faqs": [
        {
            "question": "What are your hours of operation?",
            "answer": "Monday to Friday, 9 AM to 6 PM IST."
        },
        {
            "question": "How do I submit my internship project?",
            "answer": "Submit your public GitHub repository link through your Student Workspace."
        },
        {
            "question": "When will I receive my certificate?",
            "answer": "Certificates are issued within 3-5 business days after code review."
        }
    ]
}


def load_data():
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        print("Using default FAQ data.")
        return DEFAULT_DATA


def normalize_input(user_input):
    text = user_input.lower().strip()
    keywords = set(re.findall(r"[a-z0-9]+", text))
    return text, keywords


def identify_intent(text, keywords, data):

    if text in ["bye", "exit", "quit", "goodbye"]:
        return "exit", "Goodbye! Have a great day.", 1.0

    if keywords.intersection({"thanks", "thank", "thx"}):
        return "thanks", "You're welcome!", 1.0

    if keywords.intersection({"help", "options"}):
        return "help", (
            "I can answer questions about operating hours, "
            "internship submission and certificates."
        ), 1.0

    greetings = data.get("greetings", [])

    if text in greetings or keywords.intersection(
        {"hello", "hi", "hey"}
    ):
        return "greeting", "Hello! How can I help you?", 1.0

    best_answer = None
    best_score = 0

    for faq in data.get("faqs", []):
        question = faq.get("question", "")
        answer = faq.get("answer", "")

        _, question_keywords = normalize_input(question)

        if not question_keywords:
            continue

        common = keywords.intersection(question_keywords)
        score = len(common) / len(question_keywords)

        if score > best_score:
            best_score = score
            best_answer = answer

    if best_answer and best_score >= 0.25:
        return "faq", best_answer, best_score

    return "unknown", (
        "Sorry, I didn't understand your question. "
        "Please try asking differently or type 'help'."
    ), best_score


def run_chatbot():

    data = load_data()
    state = "greeting"

    print("=" * 45)
    print("          WELCOME TO FAQ CHATBOT")
    print("=" * 45)
    print("Bot: Hello! Type 'help' for assistance.")
    print("Bot: Type 'bye' to exit.")

    while state != "exit":

        user_input = input("\nYou: ")

        if not user_input.strip():
            print("Bot: Please enter something.")
            continue

        text, keywords = normalize_input(user_input)

        state = "intent_identification"

        intent, response, confidence = identify_intent(
            text, keywords, data
        )

        state = "resolution"

        print("Bot:", response)

        if intent == "faq":
            print(f"Confidence: {confidence:.0%}")

        if intent == "unknown":
            print("Bot: You can type 'help' to see available topics.")

        if intent == "exit":
            state = "exit"


if __name__ == "__main__":
    try:
        run_chatbot()
    except (KeyboardInterrupt, EOFError):
        print("\nBot: Chat session ended. Goodbye!")
