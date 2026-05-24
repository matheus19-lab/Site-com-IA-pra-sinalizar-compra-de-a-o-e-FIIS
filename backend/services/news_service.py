import requests
from bs4 import BeautifulSoup
from datetime import datetime
from dateutil import parser as dateparser
import re
import html


GNEWS_URL = "https://news.google.com/rss/search"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0 Safari/537.36"
    ),
    "Accept-Language": "pt-BR,pt;q=0.9",
}
REQUEST_TIMEOUT = 10


def _clean_text(text: str) -> str:
    """Remove HTML tags and decode entities."""
    if not text:
        return ""
    text = html.unescape(text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _parse_date(date_str: str) -> str:
    try:
        dt = dateparser.parse(date_str)
        return dt.isoformat() if dt else date_str
    except Exception:
        return date_str


def _extract_source(item) -> str:
    """Try to extract source name from RSS item."""
    source_tag = item.find("source")
    if source_tag:
        return source_tag.get_text(strip=True)
    title = item.find("title")
    if title:
        txt = _clean_text(title.get_text())
        # Google News format: "Title - Source Name"
        if " - " in txt:
            return txt.rsplit(" - ", 1)[-1]
    return "Google News"


def _fetch_gnews(query: str, limit: int = 10) -> list:
    """Fetch news from Google News RSS (free, no API key)."""
    params = {
        "q": query,
        "hl": "pt-BR",
        "gl": "BR",
        "ceid": "BR:pt",
    }
    try:
        resp = requests.get(GNEWS_URL, params=params, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
    except requests.RequestException as e:
        print(f"[NEWS] Google News RSS error: {e}")
        return []

    soup = BeautifulSoup(resp.content, "lxml-xml")
    items = soup.find_all("item")

    news = []
    for item in items[:limit]:
        title_tag = item.find("title")
        link_tag = item.find("link")
        pub_tag = item.find("pubDate")
        desc_tag = item.find("description")

        raw_title = _clean_text(title_tag.get_text() if title_tag else "")
        # Remove source suffix from title
        title = raw_title.rsplit(" - ", 1)[0] if " - " in raw_title else raw_title

        summary = _clean_text(desc_tag.get_text() if desc_tag else "")
        # Sometimes description is a full HTML block — strip it down
        if len(summary) > 300:
            summary = summary[:297] + "..."

        news.append({
            "title": title,
            "source": _extract_source(item),
            "url": link_tag.get_text(strip=True) if link_tag else "",
            "published": _parse_date(pub_tag.get_text() if pub_tag else ""),
            "summary": summary,
        })

    return news


def get_news_for_ticker(ticker: str, limit: int = 10) -> list:
    """
    Fetch real news for a B3 ticker or FII from Google News RSS.
    Tries multiple query strategies to maximize coverage.
    """
    # Remove .SA suffix if present
    clean_ticker = ticker.upper().replace(".SA", "")

    queries = [
        f"{clean_ticker} ação bolsa",
        f"{clean_ticker} B3 investimentos",
        f'"{clean_ticker}"',
    ]

    seen_titles = set()
    all_news = []

    for query in queries:
        if len(all_news) >= limit:
            break
        batch = _fetch_gnews(query, limit=limit)
        for item in batch:
            key = item["title"].lower()[:60]
            if key not in seen_titles:
                seen_titles.add(key)
                all_news.append(item)
        if len(all_news) >= limit:
            break

    return all_news[:limit]
