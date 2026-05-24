from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from config import Config

# Extended Brazilian financial lexicon
BR_FINANCIAL_LEXICON = {
    # Muito positivos
    "valorização": 3.0,
    "valorizou": 2.8,
    "valorizar": 2.6,
    "lucro": 2.5,
    "lucros": 2.5,
    "lucrou": 2.4,
    "dividendo": 2.0,
    "dividendos": 2.2,
    "alta": 1.8,
    "subiu": 1.8,
    "crescimento": 2.3,
    "cresceu": 2.1,
    "expansão": 2.0,
    "recorde": 2.5,
    "superou": 2.0,
    "positivo": 1.9,
    "aprovação": 1.8,
    "aprovado": 1.7,
    "compra": 1.5,
    "comprar": 1.4,
    "recomendação": 1.2,
    "forte": 1.5,
    "sólido": 1.6,
    "robusto": 1.8,
    "recuperação": 1.9,
    "recuperou": 1.8,
    "melhora": 1.7,
    "melhorou": 1.6,
    "otimismo": 2.1,
    "otimista": 1.9,
    "confiança": 1.8,
    "prêmio": 1.5,
    "ganho": 2.0,
    "ganhos": 2.0,
    "rentabilidade": 1.9,
    "rentável": 1.8,
    "investimento": 1.2,
    "aceleração": 1.7,
    "eficiência": 1.5,
    "parceria": 1.4,
    "acordo": 1.3,
    "contrato": 1.2,
    "proventos": 2.0,
    "bonificação": 2.0,
    "ipo": 1.5,

    # Negativos
    "queda": -1.8,
    "caiu": -1.8,
    "cair": -1.6,
    "baixa": -1.5,
    "perda": -2.2,
    "perdas": -2.3,
    "prejuízo": -2.8,
    "prejuízos": -2.9,
    "déficit": -2.4,
    "dívida": -1.5,
    "dívidas": -1.6,
    "endividamento": -2.0,
    "falência": -3.8,
    "recuperação judicial": -3.0,
    "crise": -2.5,
    "risco": -1.8,
    "riscos": -1.9,
    "incerteza": -1.7,
    "incertezas": -1.8,
    "fraude": -3.5,
    "corrupção": -3.2,
    "investigação": -2.0,
    "multa": -2.2,
    "embargo": -2.0,
    "sanção": -2.1,
    "rebaixamento": -2.5,
    "downgrade": -2.5,
    "venda": -1.2,
    "vender": -1.1,
    "derramamento": -2.5,
    "acidente": -2.2,
    "escândalo": -3.0,
    "volatilidade": -1.3,
    "instabilidade": -1.8,
    "deterioração": -2.3,
    "desaceleração": -1.9,
    "inflação": -1.5,
    "recessão": -2.8,
    "desemprego": -2.0,
    "demissão": -1.8,
    "demissões": -2.0,
    "corte": -1.6,
    "cortes": -1.7,
    "suspensão": -1.5,
    "cancelamento": -1.6,
    "adiamento": -1.2,
    "impasse": -1.5,
    "conflito": -1.8,
    "tensão": -1.6,
    "pressão": -1.3,

    # Neutros / técnicos
    "pregão": 0.0,
    "bolsa": 0.0,
    "mercado": 0.0,
    "ação": 0.0,
    "ações": 0.0,
    "ticker": 0.0,
    "fii": 0.0,
    "fundo": 0.0,
    "imobiliário": 0.0,
    "b3": 0.0,
    "ibovespa": 0.0,
    "selic": 0.0,
    "copom": 0.0,
    "resultado": 0.1,
    "relatório": 0.0,
    "balanço": 0.0,
    "demonstração": 0.0,
    "trimestre": 0.0,
    "semestre": 0.0,
    "anual": 0.0,
}


_analyzer = None


def get_analyzer() -> SentimentIntensityAnalyzer:
    global _analyzer
    if _analyzer is None:
        _analyzer = SentimentIntensityAnalyzer()
        _analyzer.lexicon.update(BR_FINANCIAL_LEXICON)
    return _analyzer


def analyze_text(text: str) -> dict:
    """Analyze a single text and return scores."""
    analyzer = get_analyzer()
    scores = analyzer.polarity_scores(text)
    compound = scores["compound"]

    if compound >= Config.SENTIMENT_POSITIVE_THRESHOLD:
        label = "POSITIVO"
    elif compound <= Config.SENTIMENT_NEGATIVE_THRESHOLD:
        label = "NEGATIVO"
    else:
        label = "NEUTRO"

    return {
        "compound": round(compound, 4),
        "positive": round(scores["pos"], 4),
        "negative": round(scores["neg"], 4),
        "neutral": round(scores["neu"], 4),
        "label": label,
    }


def aggregate_news_sentiment(news_list: list) -> dict:
    """
    Aggregate sentiment from multiple news with temporal decay weighting.
    More recent news gets higher weight.
    """
    if not news_list:
        return {
            "score": 0.0,
            "label": "NEUTRO",
            "trend": "NEUTRA",
            "confidence": 0.0,
            "positive": 0,
            "negative": 0,
            "neutral": 0,
        }

    analyzed = []
    for i, item in enumerate(news_list):
        text = f"{item.get('title', '')} {item.get('summary', '')}"
        sentiment = analyze_text(text)
        # decay: most recent (index 0) gets weight 1.0, decreasing
        weight = 1.0 / (1.0 + i * 0.15)
        analyzed.append({**sentiment, "weight": weight, **item})

    total_weight = sum(a["weight"] for a in analyzed)
    weighted_score = sum(a["compound"] * a["weight"] for a in analyzed) / total_weight

    pos_count = sum(1 for a in analyzed if a["label"] == "POSITIVO")
    neg_count = sum(1 for a in analyzed if a["label"] == "NEGATIVO")
    neu_count = sum(1 for a in analyzed if a["label"] == "NEUTRO")
    n = len(analyzed)

    # Overall label
    if weighted_score >= Config.SENTIMENT_POSITIVE_THRESHOLD:
        overall_label = "POSITIVO"
    elif weighted_score <= Config.SENTIMENT_NEGATIVE_THRESHOLD:
        overall_label = "NEGATIVO"
    else:
        overall_label = "NEUTRO"

    # Trend (stricter thresholds)
    if weighted_score >= Config.TREND_HIGH_THRESHOLD:
        trend = "ALTA"
    elif weighted_score <= Config.TREND_LOW_THRESHOLD:
        trend = "BAIXA"
    else:
        trend = "NEUTRA"

    # Confidence: agreement ratio
    dominant = max(pos_count, neg_count, neu_count)
    confidence = dominant / n if n > 0 else 0.0

    return {
        "score": round(weighted_score, 4),
        "label": overall_label,
        "trend": trend,
        "confidence": round(confidence, 4),
        "news_count": n,
        "positive": pos_count,
        "negative": neg_count,
        "neutral": neu_count,
        "news": [
            {
                "title": a.get("title", ""),
                "source": a.get("source", ""),
                "url": a.get("url", ""),
                "score": a["compound"],
                "sentiment": a["label"],
                "published": a.get("published", ""),
                "summary": a.get("summary", ""),
            }
            for a in analyzed
        ],
    }
