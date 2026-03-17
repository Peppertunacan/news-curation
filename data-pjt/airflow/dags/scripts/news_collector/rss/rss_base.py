import feedparser
import requests
from bs4 import BeautifulSoup
from abc import ABC, abstractmethod
from datetime import datetime

class RSSCollector(ABC):
    def __init__(self, feed_url: str):
        self.feed_url = feed_url

    def fetch_feed(self):
        feed = feedparser.parse(self.feed_url)
        articles = []

        for entry in feed.entries:
            title = entry.title
            url = entry.link
            pub_date = entry.get('published_parsed')
            write_date = datetime(*pub_date[:6]) if pub_date else datetime.now()
            writer = entry.get('author', '알 수 없음')
            content = self.get_article_content(url)

            if not content:
                continue

            articles.append({
                "title": title,
                "writer": writer,
                "write_date": write_date.isoformat(),
                "content": content,
                "url": url
            })

        return articles

    def get_html(self, url):
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        }
        res = requests.get(url, headers=headers, timeout=5)
        res.raise_for_status()
        return BeautifulSoup(res.content, 'html.parser')

    @abstractmethod
    def get_article_content(self, url: str) -> str:
        pass
