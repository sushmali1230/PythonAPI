"""General news lookup via FreeNewsApi.io using an API key from .env."""

from Dictionaries.News import PoliticalNews as news_base

GENERAL_TEMPLATES = {
    "header": "Latest general news{scope}:",
    "missing_key": news_base.NEWS_TEMPLATES["missing_key"],
    "unauthorized": news_base.NEWS_TEMPLATES["unauthorized"],
    "no_results": "I could not find any recent general news{scope}.",
    "network_error": news_base.NEWS_TEMPLATES["network_error"],
}

GENERAL_NEWS_DATA = {
    "base_url": news_base.FREENEWS_BASE_URL,
    "topic": "general",
    "supported_countries": news_base.NEWS_DATA["supported_countries"],
    "templates": GENERAL_TEMPLATES,
}


def fetch_general_news(
    country: str | None = None,
    keyword: str | None = None,
    limit: int = 5,
) -> list[dict]:
    """Fetch general news articles from FreeNewsApi.io."""
    return news_base.fetch_topic_news(
        topic=None,
        country=country,
        keyword=keyword,
        limit=limit,
    )


def get_general_news_response(
    country: str | None = None,
    keyword: str | None = None,
    limit: int = 5,
    client_ip: str | None = None,
) -> str:
    """Return a formatted English sentence with recent general news headlines."""
    return news_base.format_topic_news_response(
        topic=None,
        topic_label="general news",
        country=country,
        keyword=keyword,
        limit=limit,
        client_ip=client_ip,
    )
