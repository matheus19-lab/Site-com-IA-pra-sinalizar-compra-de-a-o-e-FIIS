from flask import Blueprint, request, jsonify
from services.stock_service import get_historical_prices, get_stock_info, validate_ticker

stock_bp = Blueprint("stock", __name__)


@stock_bp.route("/api/stock/<ticker>", methods=["GET"])
def stock_prices(ticker):
    days = min(int(request.args.get("days", 90)), 365)
    data = get_historical_prices(ticker, days=days)
    if "error" in data and not data.get("prices"):
        return jsonify(data), 404
    return jsonify(data), 200


@stock_bp.route("/api/stock/<ticker>/info", methods=["GET"])
def stock_info(ticker):
    data = get_stock_info(ticker)
    return jsonify(data), 200


@stock_bp.route("/api/stock/<ticker>/validate", methods=["GET"])
def validate(ticker):
    data = validate_ticker(ticker)
    return jsonify(data), 200
