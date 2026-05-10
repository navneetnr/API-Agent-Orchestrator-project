"""
APIs module for Multi-Agent Orchestrator System
Contains all external API wrappers: Weather, News, GitHub
"""

from .weather_api import WeatherAPI
from .news_api import NewsAPI
from .github_api import GitHubAPI

__all__ = [
    "WeatherAPI",
    "NewsAPI",
    "GitHubAPI"
]
