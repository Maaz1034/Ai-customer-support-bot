# AI Customer Support Bot

Company-style AI support bot with:

1. Intent detection (order issue, refund request, product info)
2. Knowledge base retrieval (RAG-style, no hardcoded fixed reply)
3. Context memory from previous messages
4. Response generation using templates
5. Chat history saved in SQLite (multi-session)
6. Product catalog with 1000 products and IDs
7. Product select/search in chat UI

## Tech Stack

- Python
- Flask
- scikit-learn
- SQLite

## Run

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Then open: http://127.0.0.1:5000

## API Endpoints

- `POST /start-session` -> create new chat session
- `POST /chat` -> send message (`session_id`, `message`, optional `product_id`)
- `GET /history/<session_id>` -> get saved chat history
- `GET /sessions` -> list previous chat sessions
- `GET /products?q=<query>&limit=50` -> search products by id/name/category

## Notes

- Update `data/faq.txt` with your company policies, products, and shipping/refund rules.
- Product data is in `data/products.csv` with 1000 records (`PRD0001` to `PRD1000`).
- For advanced response generation, you can replace `bot/responder.py` with an LLM API call.
