import os

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "investia-dev-2024")
    DATABASE_PATH = os.path.join(os.path.dirname(__file__), "database", "investia.db")
    DEBUG = os.environ.get("FLASK_DEBUG", "true").lower() == "true"
    PORT = int(os.environ.get("PORT", 5000))
    VERSION = "2.0.0"

    # VADER thresholds
    SENTIMENT_POSITIVE_THRESHOLD = 0.05
    SENTIMENT_NEGATIVE_THRESHOLD = -0.05

    # Trend thresholds
    TREND_HIGH_THRESHOLD = 0.15
    TREND_LOW_THRESHOLD = -0.15

    # yfinance: append .SA for B3 tickers
    B3_SUFFIX = ".SA"

    # Google News RSS
    GNEWS_BASE = "https://news.google.com/rss/search"
    GNEWS_PARAMS = "hl=pt-BR&gl=BR&ceid=BR:pt"
