from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS

from config import Config
from database.db import init_db
from routes.analysis_routes import analysis_bp
from routes.history_routes import history_bp
from routes.stock_routes import stock_bp


def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)

    CORS(app, resources={r"/api/*": {"origins": "*"}})

    app.register_blueprint(analysis_bp)
    app.register_blueprint(history_bp)
    app.register_blueprint(stock_bp)

    @app.route("/")
    def index():
        return send_from_directory("../frontend", "index.html")

    @app.route("/<path:path>")
    def static_files(path):
        return send_from_directory("../frontend", path)

    @app.route("/api/health")
    def health():
        return jsonify({"status": "ok", "version": Config.VERSION, "service": "InvestIA"}), 200

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "Rota não encontrada"}), 404

    @app.errorhandler(500)
    def server_error(e):
        return jsonify({"error": "Erro interno do servidor", "detail": str(e)}), 500

    return app


if __name__ == "__main__":
    print("=" * 50)
    print("  InvestIA Backend v2.0 — APIs Reais")
    print("  yfinance (B3) + Google News RSS + VADER NLP")
    print("=" * 50)
    init_db()
    app = create_app()
    app.run(host="0.0.0.0", port=Config.PORT, debug=Config.DEBUG)
