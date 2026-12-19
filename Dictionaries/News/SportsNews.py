"""Sports news lookup via FreeNewsApi.io using an API key from .env."""

from Dictionaries.News import PoliticalNews as news_base

SPORTS_TEMPLATES = {
    "header": "Latest sports news{scope}:",
    "missing_key": news_base.NEWS_TEMPLATES["missing_key"],
    "unauthorized": news_base.NEWS_TEMPLATES["unauthorized"],
    "no_results": "I could not find any recent sports news{scope}.",
    "network_error": news_base.NEWS_TEMPLATES["network_error"],
    "sports_only": (
        "I only provide political news and sports news. Try asking for "
        "'sports news', 'cricket news in India', or 'political news'."
    ),
}

SPORTS_NEWS_DATA = {
    "base_url": news_base.FREENEWS_BASE_URL,
    "topic": "sports",
    "supported_countries": news_base.NEWS_DATA["supported_countries"],
    "templates": SPORTS_TEMPLATES,
}


def fetch_sports_news(
    country: str | None = None,
    keyword: str | None = None,
    limit: int = 5,
) -> list[dict]:
    """Fetch sports news articles from FreeNewsApi.io."""
    return news_base.fetch_topic_news(
        topic="sports",
        country=country,
        keyword=keyword,
        limit=limit,
    )


def get_sports_news_response(
    country: str | None = None,
    keyword: str | None = None,
    limit: int = 5,
    client_ip: str | None = None,
) -> str:
    """Return a formatted English sentence with recent sports news headlines."""
    return news_base.format_topic_news_response(
        topic="sports",
        topic_label="sports news",
        country=country,
        keyword=keyword,
        limit=limit,
        client_ip=client_ip,
    )
