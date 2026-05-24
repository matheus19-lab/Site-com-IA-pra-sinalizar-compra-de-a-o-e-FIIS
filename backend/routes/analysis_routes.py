from flask import Blueprint, request, jsonify
from services.news_service import get_news_for_ticker
from services.sentiment_service import aggregate_news_sentiment
from services.stock_service import validate_ticker
from database.db import save_analysis

analysis_bp = Blueprint("analysis", __name__)


@analysis_bp.route("/api/analyze", methods=["POST"])
def analyze():
    body = request.get_json(silent=True) or {}
    ticker = (body.get("ticker") or "").strip().upper()
    news_limit = min(int(body.get("news_limit", 10)), 20)

    if not ticker:
        return jsonify({"error": "Ticker obrigatório"}), 400

    # Optional: validate ticker
    val = validate_ticker(ticker)
    if not val.get("valid"):
        # Still proceed — might be a new/small ticker with limited info
        print(f"[ANALYZE] Ticker {ticker} may be invalid: {val}")

    # 1. Fetch real news
    news = get_news_for_ticker(ticker, limit=news_limit)

    if not news:
        return jsonify({
            "error": f"Nenhuma notícia encontrada para {ticker}. Verifique o ticker e tente novamente."
        }), 404

    # 2. Sentiment analysis
    result = aggregate_news_sentiment(news)

    # 3. Persist
    payload = {
        "ticker": ticker,
        **result,
        "company_name": val.get("name", ""),
    }
    analysis_id = save_analysis(payload)

    return jsonify({"analysis_id": analysis_id, "ticker": ticker, **result, "company_name": val.get("name", "")}), 200
