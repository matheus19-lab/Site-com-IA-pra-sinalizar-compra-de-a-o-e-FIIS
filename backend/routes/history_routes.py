from flask import Blueprint, request, jsonify
from database.db import list_analyses, get_analysis, delete_analysis, get_stats

history_bp = Blueprint("history", __name__)


@history_bp.route("/api/history", methods=["GET"])
def list_history():
    limit = min(int(request.args.get("limit", 20)), 100)
    rows = list_analyses(limit=limit)
    return jsonify(rows), 200


@history_bp.route("/api/history/stats", methods=["GET"])
def history_stats():
    return jsonify(get_stats()), 200


@history_bp.route("/api/history/<int:analysis_id>", methods=["GET"])
def get_one(analysis_id):
    row = get_analysis(analysis_id)
    if not row:
        return jsonify({"error": "Análise não encontrada"}), 404
    return jsonify(row), 200


@history_bp.route("/api/history/<int:analysis_id>", methods=["DELETE"])
def delete_one(analysis_id):
    ok = delete_analysis(analysis_id)
    if not ok:
        return jsonify({"error": "Análise não encontrada"}), 404
    return jsonify({"deleted": True, "id": analysis_id}), 200
