from __future__ import annotations

from typing import List, Optional

from bot.kb import RetrievalResult
from bot.products import Product


def generate_response(
    intent: str,
    confidence: float,
    user_message: str,
    history_summary: str,
    kb_results: List[RetrievalResult],
    selected_product: Optional[Product] = None,
) -> str:
    context_lines = "\n".join(f"- {item.text}" for item in kb_results) if kb_results else "- No matching KB entry"
    confidence_note = f"(intent confidence: {confidence:.2f})"

    if intent == "order_issue":
        return (
            f"I understand you have an order issue {confidence_note}.\n"
            f"Based on your query '{user_message}', here is what can help:\n{context_lines}\n"
            f"Recent user context: {history_summary}\n"
            "Please share your order ID so I can give exact status and next steps."
        )
    if intent == "refund_request":
        return (
            f"I can help with your refund request {confidence_note}.\n"
            f"Relevant policy info:\n{context_lines}\n"
            f"Recent user context: {history_summary}\n"
            "Please confirm your order ID and reason, then I can guide the refund timeline."
        )
    if intent == "product_info":
        if selected_product:
            stock_text = "In stock" if selected_product.stock > 0 else "Out of stock"
            return (
                f"Here are details for selected product {confidence_note}:\n"
                f"- Product ID: {selected_product.product_id}\n"
                f"- Name: {selected_product.name}\n"
                f"- Category: {selected_product.category}\n"
                f"- Price: ${selected_product.price:.2f}\n"
                f"- Stock: {selected_product.stock} ({stock_text})\n"
                f"Recent user context: {history_summary}\n"
                "If you want, I can also share refund/replacement policy for this product."
            )
        return (
            f"Here are product details that match your question {confidence_note}:\n"
            f"{context_lines}\n"
            f"Recent user context: {history_summary}\n"
            "Select a product from dropdown (or send product ID like PRD0004) for exact details."
        )
    if intent == "place_order":
        if selected_product:
            return (
                f"I can help place your order {confidence_note}.\n"
                f"- Product ID: {selected_product.product_id}\n"
                f"- Name: {selected_product.name}\n"
                f"- Price: ${selected_product.price:.2f}\n"
                f"- Available stock: {selected_product.stock}\n"
                "Please confirm quantity, full name, phone number, and shipping address."
            )
        return (
            f"I can place an order for you {confidence_note}.\n"
            "Please select a product from dropdown (or send product ID like PRD0004), then share quantity and address."
        )
    if intent == "delete_chat":
        return (
            f"I understand you want to delete chat {confidence_note}.\n"
            "Please click the 'Delete' button next to this conversation in the left Chats panel. "
            "That will permanently remove this chat and its history."
        )

    return (
        "Thanks for your message. I can assist with placing orders, order issues, refund requests, and product info. "
        "Please share a bit more detail."
    )
