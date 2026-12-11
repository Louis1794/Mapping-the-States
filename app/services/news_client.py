import logging
from datetime import datetime, timedelta

import requests
from flask import current_app

from app.models import ArticleCache

log = logging.getLogger(__name__)

NEWS_URL = "https://newsapi.org/v2/everything"


class NewsClient:
    """Wraps NewsAPI with a MongoDB cache. search() returns (articles, error_message)."""

    def search(self, code, state_name, topic="", keyword="", sort="publishedAt"):
        key = f"{code}:{topic}:{keyword.lower()}:{sort}"
        ttl = timedelta(seconds=current_app.config["CACHE_TTL_SECONDS"])

        cached = self._cache_get(key)
        if cached and datetime.utcnow() - cached.fetched_at < ttl:
            return cached.articles, None

        api_key = current_app.config.get("NEWS_API_KEY")
        if not api_key:
            return (cached.articles if cached else []), \
                "News is not configured yet. Add NEWS_API_KEY to your .env file."

        try:
            articles = self._fetch(api_key, state_name, topic, keyword, sort)
        except (requests.RequestException, ValueError) as exc:
            log.warning("News API error: %s", exc)
            if cached:
                return cached.articles, "Live news is unavailable, so these are saved results."
            return [], f"Couldn't load news right now ({exc})."

        self._cache_set(key, articles)
        return articles, None

    def _fetch(self, api_key, state_name, topic, keyword, sort):
        q = f'"{state_name}" AND ({topic or "policy"})'
        if keyword:
            q += f' AND "{keyword}"'
        resp = requests.get(
            NEWS_URL,
            params={"q": q, "language": "en", "sortBy": sort, "pageSize": 12},
            headers={"X-Api-Key": api_key},
            timeout=8,
        )
        data = resp.json()
        if resp.status_code != 200 or data.get("status") != "ok":
            raise ValueError(data.get("message", f"HTTP {resp.status_code}"))
        return [
            {
                "title": a.get("title") or "Untitled",
                "url": a.get("url"),
                "source": (a.get("source") or {}).get("name", ""),
                "description": a.get("description") or "",
                "image": a.get("urlToImage"),
                "published_at": a.get("publishedAt") or "",
            }
            for a in data.get("articles", [])
            if a.get("url") and a.get("title") != "[Removed]"
        ]

    @staticmethod
    def _cache_get(key):
        try:
            return ArticleCache.objects(cache_key=key).first()
        except Exception as exc:  # Mongo down: skip the cache
            log.warning("Cache read failed: %s", exc)
            return None

    @staticmethod
    def _cache_set(key, articles):
        try:
            ArticleCache.objects(cache_key=key).update_one(
                set__articles=articles, set__fetched_at=datetime.utcnow(), upsert=True
            )
        except Exception as exc:
            log.warning("Cache write failed: %s", exc)
