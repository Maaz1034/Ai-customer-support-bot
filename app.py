from __future__ import annotations

import re
from pathlib import Path

from flask import Flask, jsonify, render_template, request

from bot.intent import IntentDetector
from bot.kb import KnowledgeBase
from bot.memory import ChatMemory
from bot.products import ProductCatalog
from bot.responder import generate_response

BASE_DIR = Path(__file__).resolve().parent

app = Flask(__name__)
intent_detector = IntentDetector()
kb = KnowledgeBase(BASE_DIR / "data" / "faq.txt")
memory = ChatMemory(BASE_DIR / "chat_history.db")
catalog = ProductCatalog(BASE_DIR / "data" / "products.csv")


@app.get("/")
def home():
    return render_template("index.html")


@app.post("/start-session")
def start_session():
    session_id = memory.create_session()
    return jsonify({"session_id": session_id})


@app.post("/chat")
def chat():
    data = request.get_json(force=True)
    session_id = data.get("session_id")
    user_message = (data.get("message") or "").strip()
    selected_product_id = (data.get("product_id") or "").strip()

    if not session_id:
        return jsonify({"error": "session_id is required"}), 400
    if not user_message:
        return jsonify({"error": "message is required"}), 400

    history = memory.get_history(session_id=session_id, limit=8)
    recent_user_messages = [h["message"] for h in history if h["role"] == "user"][-2:]
    history_summary = " | ".join(recent_user_messages) if recent_user_messages else "new conversation"
    selected_product = None
    if selected_product_id:
        selected_product = catalog.get_by_id(selected_product_id)
    else:
        match = re.search(r"\bPRD\d{4}\b", user_message.upper())
        if match:
            selected_product = catalog.get_by_id(match.group(0))

    if selected_product:
        history_summary = (
            f"{history_summary} | selected product: {selected_product.product_id} {selected_product.name} "
            f"({selected_product.category}) price {selected_product.price} stock {selected_product.stock}"
        )

    prediction = intent_detector.predict(user_message)
    kb_results = kb.retrieve(user_message, top_k=2)
    bot_reply = generate_response(
        intent=prediction.intent,
        confidence=prediction.confidence,
        user_message=user_message,
        history_summary=history_summary,
        kb_results=kb_results,
        selected_product=selected_product,
    )

    memory.save_message(session_id=session_id, role="user", message=user_message)
    memory.save_message(session_id=session_id, role="bot", message=bot_reply)

    return jsonify(
        {
            "intent": prediction.intent,
            "confidence": round(prediction.confidence, 4),
            "response": bot_reply,
            "kb_hits": [{"text": r.text, "score": round(r.score, 4)} for r in kb_results],
        }
    )


@app.get("/history/<session_id>")
def history(session_id: str):
    return jsonify({"session_id": session_id, "messages": memory.get_history(session_id, limit=50)})


@app.get("/sessions")
def sessions():
    return jsonify({"sessions": memory.list_sessions(limit=50)})


@app.delete("/sessions/<session_id>")
def delete_session(session_id: str):
    deleted = memory.delete_session(session_id)
    if not deleted:
        return jsonify({"error": "session not found"}), 404
    return jsonify({"deleted": True, "session_id": session_id})


@app.get("/products")
def products():
    query = request.args.get("q", "")
    limit = min(int(request.args.get("limit", 50)), 200)
    items = catalog.search(query=query, limit=limit)
    return jsonify(
        {
            "products": [
                {
                    "product_id": p.product_id,
                    "name": p.name,
                    "category": p.category,
                    "price": p.price,
                    "stock": p.stock,
                }
                for p in items
            ]
        }
    )


if __name__ == "__main__":
    app.run(debug=True)
