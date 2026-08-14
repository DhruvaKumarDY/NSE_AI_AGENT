import requests
import feedparser


def get_company_news(company, limit=5):
    """
    Get recent news related to a company.
    """

    url = "https://news.google.com/rss/search"

    params = {
        "q": f"{company} stock India NSE",
        "hl": "en-IN",
        "gl": "IN",
        "ceid": "IN:en"
    }

    try:

        response = requests.get(
            url,
            params=params,
            timeout=10
        )

        response.raise_for_status()

        feed = feedparser.parse(
            response.content
        )

        news = []

        for item in feed.entries[:limit]:

            news.append(
                {
                    "title": item.get(
                        "title",
                        "No title"
                    ),
                    "link": item.get(
                        "link",
                        ""
                    ),
                    "published": item.get(
                        "published",
                        ""
                    )
                }
            )

        return news

    except Exception as e:

        print(f"News error: {e}")

        return []