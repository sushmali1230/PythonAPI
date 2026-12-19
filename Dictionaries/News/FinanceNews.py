"""Finance news lookup via FreeNewsApi.io using an API key from .env."""

from Dictionaries.News import PoliticalNews as news_base

FINANCE_TEMPLATES = {
    "header": "Latest finance news{scope}:",
    "missing_key": news_base.NEWS_TEMPLATES["missing_key"],
    "unauthorized": news_base.NEWS_TEMPLATES["unauthorized"],
    "no_results": "I could not find any recent finance news{scope}.",
    "network_error": news_base.NEWS_TEMPLATES["network_error"],
    "supported_only": (
        "I only provide political, sports, and finance news. Try asking for "
        "'finance news', 'sports news', or 'political news'."
    ),
}

FINANCE_NEWS_DATA = {
    "base_url": news_base.FREENEWS_BASE_URL,
    "topic": "finance",
    "supported_countries": news_base.NEWS_DATA["supported_countries"],
    "templates": FINANCE_TEMPLATES,
}


def fetch_finance_news(
    country: str | None = None,
    keyword: str | None = None,
    limit: int = 5,
) -> list[dict]:
    """Fetch finance news articles from FreeNewsApi.io."""
    return news_base.fetch_topic_news(
        topic="finance",
        country=country,
        keyword=keyword,
        limit=limit,
    )


def get_finance_news_response(
    country: str | None = None,
    keyword: str | None = None,
    limit: int = 5,
    client_ip: str | None = None,
) -> str:
    """Return a formatted English sentence with recent finance news headlines."""
    return news_base.format_topic_news_response(
        topic="finance",
        topic_label="finance news",
        country=country,
        keyword=keyword,
        limit=limit,
        client_ip=client_ip,
    )
