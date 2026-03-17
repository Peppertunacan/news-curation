from .rss_base import RSSCollector

class YnaRSSCollector(RSSCollector):
    def get_article_content(self, url: str):
        try:
            soup = self.get_html(url)
            div = soup.find('div', {'class': 'story-news'})
            return "\n".join(p.get_text(strip=True) for p in div.find_all('p')) if div else None
        except Exception as e:
            print(f"[YNA 에러] {e}")
            return None
