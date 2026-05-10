"""
News API Wrapper
Handles all communication with NewsAPI
Get free key from: https://newsapi.org/register

Contract:
- Always return a structured dict
- Never hardcode API keys in code
"""

from __future__ import annotations

import os
import requests
from datetime import datetime


class NewsAPI:
    def __init__(self, api_key: str | None = None):
        """Initialize News API with key."""
        self.api_key = api_key or os.getenv("NEWS_API_KEY")
        self.base_url = "https://newsapi.org/v2/everything"

    def get_headlines(self, query: str, max_articles: int = 3) -> dict:
        """Get news headlines for a topic."""
        if not self.api_key:
            return {"success": False, "error": "API key missing. Set NEWS_API_KEY"}

        try:
            response = requests.get(
                self.base_url,
                params={
                    "q": query,
                    "apiKey": self.api_key,
                    "pageSize": max_articles,
                    "sortBy": "publishedAt",
                },
                timeout=10,
            )

            if response.status_code == 200:
                data = response.json()
                articles = data.get("articles", [])

                headlines = []
                for article in articles[:max_articles]:
                    headlines.append(
                        {
                            "title": article.get("title", "No title"),
                            "source": article.get("source", {}).get("name", "Unknown"),
                            "url": article.get("url", "#"),
                        }
                    )

                return {
                    "success": True,
                    "query": query,
                    "total_results": data.get("totalResults", 0),
                    "headlines": headlines,
                    "timestamp": datetime.now().isoformat(),
                }

            return {
                "success": False,
                "error": f"API returned {response.status_code}: {response.json().get('message', 'Unknown error')}",
            }

        except requests.exceptions.Timeout:
            return {"success": False, "error": "Request timed out"}
        except requests.exceptions.ConnectionError:
            return {"success": False, "error": "Connection error. Check internet"}
        except Exception as e:
            return {"success": False, "error": f"Unexpected error: {str(e)}"}

    def get_headlines_simple(self, query: str) -> str:
        """Simplified version - returns just titles as text."""
        result = self.get_headlines(query)
        if result.get("success"):
            headlines = result.get("headlines", [])
            if not headlines:
                return f"No news found for '{query}'"

            output = f"Top {len(headlines)} news for '{query}':\n"
            for i, headline in enumerate(headlines, 1):
                output += f"{i}. {headline['title']} ({headline['source']})\n"
            return output

        return f"Error: {result.get('error')}"


if __name__ == "__main__":
    print("Testing News API...")
    print("=" * 40)

    # Use environment variable only. Do NOT hardcode secrets in code.
    news = NewsAPI()  # requires NEWS_API_KEY

    result = news.get_headlines("technology")
    print(result)

    print("\n" + "=" * 40)
    print(news.get_headlines_simple("artificial intelligence"))

