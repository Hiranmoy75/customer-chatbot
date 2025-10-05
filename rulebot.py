# rulebot.py
import re
import random

def normalize(text):
    return text.lower().strip()

def extract_order_id(text):
    # matches numbers like 123456 or "order 123456" or "#123456"
    m = re.search(r'(?:order\s*(?:id)?\s*[:#]?\s*|#)?(\d{4,12})', text, re.I)
    if m:
        return m.group(1)
    return None

def get_response_rule(text):
    t = normalize(text)
    oid = extract_order_id(t)
    if any(w in t for w in ["return", "refund", "i want to return", "how to return"]):
        return "Our return policy: You can return items within 15 days of delivery. Would you like to start a return?"
    if any(w in t for w in ["where is my order", "track", "order status", "where is order"]):
        if oid:
            return f"I found order id {oid}. (Demo) The current status is: In transit — expected in 3 days."
        return "Please provide your order id (e.g. 123456) and I will check the status."
    if any(w in t for w in ["cancel", "cancel my order"]):
        if oid:
            return f"Attempting to cancel order {oid}. (Demo) If it hasn't shipped yet, we can cancel it."
        return "Please provide the order id so I can try to cancel it for you."
    if any(g in t for g in ["hi", "hello", "hey"]):
        return random.choice(["Hi! How can I help you today?", "Hello! What can I do for you?"])
    if any(w in t for w in ["thanks", "thank you"]):
        return random.choice(["You're welcome!", "Happy to help!"])
    if any(w in t for w in ["human", "representative", "support", "customer care"]):
        return "I will connect you to a human agent. Please hold on..."
    # fallback
    return "Sorry, I didn't understand that. Could you rephrase or type 'human' to talk to a representative?"
