"""Political news lookup via FreeNewsApi.io using an API key from .env."""

import json
import os
from pathlib import Path
import urllib.error
import urllib.parse
import urllib.request

from Dictionaries.Weather import WeatherData as weather

FREENEWS_BASE_URL = os.getenv("FREENEWS_BASE_URL", "https://api.freenewsapi.io/v1")
USER_AGENT = os.getenv("NEWS_USER_AGENT", "PythonAPIPoliticalNewsAssistant/1.0")
REQUEST_TIMEOUT = float(os.getenv("NEWS_REQUEST_TIMEOUT", "10"))
ENV_FILE_PATH = Path(__file__).resolve().parent.parent.parent / ".env"

COUNTRY_CODES = {
    "india": "in",
    "in": "in",
    "us": "us",
    "usa": "us",
    "united states": "us",
    "america": "us",
    "uk": "gb",
    "britain": "gb",
    "united kingdom": "gb",
    "england": "gb",
    "canada": "ca",
    "australia": "au",
    "germany": "de",
    "france": "fr",
    "japan": "jp",
    "china": "cn",
    "brazil": "br",
    "russia": "ru",
    "uae": "ae",
    "united arab emirates": "ae",
    "singapore": "sg",
    "new zealand": "nz",
    "south africa": "za",
    "pakistan": "pk",
    "bangladesh": "bd",
    "sri lanka": "lk",
    "nepal": "np",
    "italy": "it",
    "spain": "es",
    "saudi arabia": "sa",
}

NEWS_TEMPLATES = {
    "header": "Latest political news{scope}:",
    "missing_key": (
        "No FreeNewsApi.io API key is configured. Please set FREENEWS_API_KEY "
        "in your .env file."
    ),
    "unauthorized": (
        "Your FreeNewsApi.io API key was rejected. Please verify FREENEWS_API_KEY "
        "in your .env file."
    ),
    "no_results": "I could not find any recent political news{scope}.",
    "network_error": (
        "I could not reach FreeNewsApi.io right now. Please try again later."
    ),
    "political_only": (
        "I only provide political news. Try asking for 'political news', "
        "'political news in India', or 'political news about elections'."
    ),
}

NEWS_DATA = {
    "base_url": FREENEWS_BASE_URL,
    "topic": "politics",
    "supported_countries": sorted(set(COUNTRY_CODES.values())),
    "templates": NEWS_TEMPLATES,
}


class NewsError(Exception):
    """Raised when political news lookup fails with a user-facing message."""


def load_env_value(key: str, env_path: Path = ENV_FILE_PATH) -> str:
    """Read a key from process environment first, then fall back to the .env file."""
    env_val = os.getenv(key, "").strip()
    if env_val:
        return env_val

    if not env_path.is_file():
        return ""

    try:
        content = env_path.read_text(encoding="utf-8")
    except OSError:
        return ""

    for raw_line in content.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        if line.startswith("export "):
            line = line[len("export "):].strip()
        var_name, var_value = line.split("=", 1)
        if var_name.strip() == key:
            cleaned = var_value.strip().strip('"').strip("'")
            if cleaned and cleaned != "your_freenewsapi_key_here":
                return cleaned
    return ""


def get_api_key() -> str:
    """Return the configured FreeNewsApi.io API key or raise NewsError."""
    api_key = load_env_value("FREENEWS_API_KEY")
    if not api_key:
        raise NewsError(NEWS_TEMPLATES["missing_key"])
    return api_key


def normalize_country_code(country: str | None) -> str | None:
    """Map a country name or 2-letter code to an ISO country code."""
    if not country:
        return None
    cleaned = country.strip().lower()
    if cleaned in COUNTRY_CODES:
        return COUNTRY_CODES[cleaned]
    if len(cleaned) == 2 and cleaned.isalpha():
        return cleaned
    return None


def _http_get_news(url: str, api_key: str) -> dict:
    """Perform an authenticated GET request to FreeNewsApi.io."""
    request = urllib.request.Request(
        url,
        headers={
            "x-api-key": api_key,
            "User-Agent": USER_AGENT,
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code in (401, 403):
            raise NewsError(NEWS_TEMPLATES["unauthorized"]) from exc
        raise NewsError(NEWS_TEMPLATES["network_error"]) from exc
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
        raise NewsError(NEWS_TEMPLATES["network_error"]) from exc


def fetch_topic_news(
    topic: str | None = None,
    country: str | None = None,
    keyword: str | None = None,
    limit: int = 5,
) -> list[dict]:
    """Fetch news articles for a FreeNewsApi.io topic (or general news when topic is None)."""
    api_key = get_api_key()
    params: dict[str, str] = {
        "language": "en",
        "order_by": "recent",
    }
    if topic:
        params["topic"] = topic

    country_code = normalize_country_code(country)
    if country_code:
        params["country"] = country_code

    if keyword and keyword.strip():
        # FreeNewsApi.io supports up to 5 space-separated tokens in in_title
        tokens = keyword.strip().split()[:5]
        params["in_title"] = " ".join(tokens)

    url = f"{FREENEWS_BASE_URL.rstrip('/')}/news?{urllib.parse.urlencode(params)}"
    data = _http_get_news(url, api_key)

    raw_articles = data.get("data") or data.get("articles") or []
    if not isinstance(raw_articles, list):
        return []

    articles: list[dict] = []
    for item in raw_articles:
        if not isinstance(item, dict):
            continue
        title = (item.get("title") or "").strip()
        if not title:
            continue
        source_obj = item.get("publisher") or item.get("source") or {}
        if isinstance(source_obj, dict):
            source = (source_obj.get("name") or source_obj.get("domain") or "").strip()
        else:
            source = str(source_obj).strip()
        published_at = (item.get("published_at") or item.get("publishedAt") or "").strip()
        date_part = published_at.split("T")[0] if "T" in published_at else published_at[:10]
        articles.append(
            {
                "title": title,
                "source": source,
                "date": date_part,
                "url": (item.get("url") or item.get("link") or "").strip(),
            }
        )
        if len(articles) >= limit:
            break

    return articles


def fetch_political_news(
    country: str | None = None,
    keyword: str | None = None,
    limit: int = 5,
) -> list[dict]:
    """Fetch political news articles from FreeNewsApi.io."""
    return fetch_topic_news("politics", country=country, keyword=keyword, limit=limit)


def resolve_news_region(
    country: str | None = None,
    keyword: str | None = None,
    client_ip: str | None = None,
) -> tuple[str | None, str | None, str | None, bool]:
    """Resolve news region from explicit user input or fall back to IP location.

    Returns (country_code, region_label, effective_keyword, from_ip).
    """
    if country and country.strip():
        cleaned = country.strip()
        code = normalize_country_code(cleaned)
        if code:
            label = cleaned.upper() if len(cleaned) <= 3 else cleaned.title()
            return code, label, keyword, False
        # Region is a city/state/sub-region: filter by title instead of falling back to IP
        merged_kw = f"{cleaned} {keyword}".strip() if keyword and keyword.strip() else cleaned
        return None, cleaned.title(), merged_kw, False

    try:
        ip_info = weather.get_ip_location(client_ip=client_ip)
    except weather.WeatherError:
        return None, None, keyword, False

    ip_code = (ip_info.get("country_code") or "").strip().lower() or None
    ip_label = (ip_info.get("country") or ip_info.get("label") or "").strip() or None
    if ip_code and not ip_label:
        ip_label = ip_code.upper()
    return ip_code, ip_label, keyword, bool(ip_code or ip_label)


def format_topic_news_response(
    topic: str | None,
    topic_label: str,
    country: str | None = None,
    keyword: str | None = None,
    limit: int = 5,
    client_ip: str | None = None,
) -> str:
    """Fetch and format recent news headlines for a given FreeNewsApi.io topic."""
    country_code, region_label, effective_kw, from_ip = resolve_news_region(
        country=country,
        keyword=keyword,
        client_ip=client_ip,
    )
    try:
        articles = fetch_topic_news(
            topic=topic,
            country=country_code,
            keyword=effective_kw,
            limit=limit,
        )
    except NewsError as exc:
        return str(exc)

    scope_parts: list[str] = []
    if region_label:
        suffix = " (from your IP location)" if from_ip else ""
        scope_parts.append(f"in {region_label}{suffix}")
    if keyword and keyword.strip():
        scope_parts.append(f"about '{keyword.strip()}'")
    scope = f" {' '.join(scope_parts)}" if scope_parts else ""

    if not articles:
        return f"I could not find any recent {topic_label}{scope}."

    formatted_items: list[str] = []
    for idx, art in enumerate(articles, start=1):
        meta = [m for m in (art["source"], art["date"]) if m]
        meta_text = f" ({', '.join(meta)})" if meta else ""
        formatted_items.append(f"{idx}. {art['title']}{meta_text}")

    return f"Latest {topic_label}{scope}: " + "; ".join(formatted_items) + "."


def get_political_news_response(
    country: str | None = None,
    keyword: str | None = None,
    limit: int = 5,
    client_ip: str | None = None,
) -> str:
    """Return a formatted English sentence with recent political news headlines."""
    return format_topic_news_response(
        topic="politics",
        topic_label="political news",
        country=country,
        keyword=keyword,
        limit=limit,
        client_ip=client_ip,
    )
