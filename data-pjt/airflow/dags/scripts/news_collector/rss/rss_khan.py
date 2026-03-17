from .rss_base import RSSCollector

class KhanRSSCollector(RSSCollector):
    def get_article_content(self, url: str):
        try:
            soup = self.get_html(url)
            div = soup.find('div', {'class': 'art_body'})
            return div.get_text().replace("\n\n\n\n\n\n\n\n", "\n").replace("\n\n", "\n").strip() if div else None
        except Exception as e:
            print(f"[Khan 에러] {e}")
            return None
