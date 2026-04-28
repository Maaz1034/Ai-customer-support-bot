from __future__ import annotations

from dataclasses import dataclass

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline


@dataclass
class IntentPrediction:
    intent: str
    confidence: float


class IntentDetector:
    def __init__(self) -> None:
        self._pipeline: Pipeline = self._build_pipeline()

    def _build_pipeline(self) -> Pipeline:
        train_texts = [
            "my order has not arrived",
            "order is late",
            "where is my package",
            "tracking not updating",
            "wrong item received",
            "order issue",
            "mera order late hai",
            "mera order abhi tak deliver nahi hua",
            "status batao order ka",
            "parcel nahi mila",
            "need refund for my purchase",
            "want to return and get money back",
            "how can i request a refund",
            "refund status please",
            "cancel and refund my order",
            "refund request",
            "mujhe refund chahiye",
            "paisay wapas chahiye",
            "order cancel aur refund",
            "return karna hai",
            "tell me about this product",
            "product details needed",
            "is this item available",
            "what is the price",
            "do you have warranty information",
            "product info",
            "is product ki details batao",
            "price kya hai",
            "warranty hai kya",
            "stock available hai",
        ]
        train_labels = [
            "order_issue",
            "order_issue",
            "order_issue",
            "order_issue",
            "order_issue",
            "order_issue",
            "order_issue",
            "order_issue",
            "order_issue",
            "order_issue",
            "refund_request",
            "refund_request",
            "refund_request",
            "refund_request",
            "refund_request",
            "refund_request",
            "refund_request",
            "refund_request",
            "refund_request",
            "refund_request",
            "product_info",
            "product_info",
            "product_info",
            "product_info",
            "product_info",
            "product_info",
            "product_info",
            "product_info",
            "product_info",
            "product_info",
        ]

        pipeline = Pipeline(
            steps=[
                ("vectorizer", TfidfVectorizer(ngram_range=(1, 2))),
                ("classifier", LogisticRegression(max_iter=500)),
            ]
        )
        pipeline.fit(train_texts, train_labels)
        return pipeline

    def predict(self, text: str) -> IntentPrediction:
        lower_text = self._normalize(text)

        # Fast keyword guards for short/roman-urdu messages.
        order_issue_words = [
            "tracking",
            "deliver",
            "delivery",
            "parcel",
            "late",
            "status",
            "wrong item",
            "not arrived",
            "issue",
            "problem",
            "delay",
            "nahi mila",
            "abhi tak",
            "order kaha hai",
            "order kidhar hai",
            "order update",
            "order nahi aya",
            "order nhi aya",
            "mera order nahi mila",
            "mera order nhi mila",
        ]
        refund_words = [
            "refund",
            "return",
            "cancel",
            "money back",
            "wapas",
            "paisay",
            "paise",
            "amount wapas",
            "order cancel",
            "refund do",
        ]
        product_words = [
            "product",
            "price",
            "warranty",
            "stock",
            "available",
            "details",
            "detail",
            "info",
            "feature",
            "color",
            "size",
            "kitne ka",
            "kitny ka",
        ]
        purchase_words = [
            "can i order",
            "place order",
            "buy",
            "purchase",
            "book",
            "chahiye",
            "lena hai",
            "leni hai",
            "order karna hai",
            "order krna hai",
            "mangwana hai",
            "mangwa do",
        ]
        place_order_words = [
            "order kr",
            "order kar",
            "oder kr",
            "oder kar",
            "checkout",
            "confirm order",
            "place order",
            "order karo",
            "order kerdo",
            "order ker do",
        ]
        delete_chat_words = [
            "delete this",
            "delete chat",
            "clear chat",
            "remove chat",
            "chat delete",
            "history delete",
            "isay delete karo",
            "isko delete karo",
        ]

        if any(w in lower_text for w in delete_chat_words):
            return IntentPrediction(intent="delete_chat", confidence=0.95)
        if any(w in lower_text for w in refund_words):
            return IntentPrediction(intent="refund_request", confidence=0.9)
        if any(w in lower_text for w in place_order_words):
            return IntentPrediction(intent="place_order", confidence=0.9)
        if any(w in lower_text for w in order_issue_words):
            return IntentPrediction(intent="order_issue", confidence=0.85)
        if any(w in lower_text for w in purchase_words):
            return IntentPrediction(intent="place_order", confidence=0.8)
        if any(w in lower_text for w in product_words):
            return IntentPrediction(intent="product_info", confidence=0.85)

        probs = self._pipeline.predict_proba([lower_text])[0]
        labels = self._pipeline.classes_
        best_index = probs.argmax()
        return IntentPrediction(intent=labels[best_index], confidence=float(probs[best_index]))

    def _normalize(self, text: str) -> str:
        normalized = text.lower().strip()
        replacements = {
            "oder": "order",
            "detaails": "details",
            "detials": "details",
            "nhi": "nahi",
            "pls": "please",
            "plz": "please",
            "kr": "kar",
        }
        for wrong, right in replacements.items():
            normalized = normalized.replace(wrong, right)
        return " ".join(normalized.split())
