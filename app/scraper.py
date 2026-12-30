import feedparser
from bs4 import BeautifulSoup
from datetime import datetime
from email.utils import parsedate_to_datetime
import requests

# article = {
#     "title": "...",
#     "url": "...",
#     "source": "...",
#     "published_at": "...",
#     "description": "...",
#     "image_url": None,
#     "image_alt": None,
#     --- for relevance evaluation ---
#     "is_relevant": Boolean,
#     "category": "...",
#     "content_type": "...",
#     "classification_confidence": "...",
#     "classification_reason": "...",
#     "classification_status": "..."
# }

# =================================================================
# Source feeds
# =================================================================

# Nasa feeds
NASAFEED = {
    # "NASA Science": "https://science.nasa.gov/feed/",
    "NASA News": "https://www.nasa.gov/news-release/feed/",
    "NASA Technology": "https://www.nasa.gov/technology/feed/",
    "NASA Artemis": "https://www.nasa.gov/missions/artemis/feed/",
    "NASA Goddard": "https://www.nasa.gov/centers-and-facilities/goddard/feed/",
    "NASA Space Station": "https://www.nasa.gov/missions/station/feed/",
}

# Jet Propulsion Lab feeds
JPLFEED = {
    # "JPL News": "https://www.jpl.nasa.gov/feeds/news/",
    "CNEOS News": "https://cneos.jpl.nasa.gov/feed/news.xml",
}

# =================================================================
# Feed parsing function
# =================================================================

def fetch_feed(url):
    try:
        feed = feedparser.parse(url)

        if feed.bozo:
            print(f"Warning: Problem parsing {url}")
            print(feed.get("bozo_exception"))

        return feed
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return None

# =================================================================
# Webpage fetching function 
# =================================================================

def fetch_article_page(url):
    try:
        response = requests.get(
            url,
            timeout=10,
            headers={"User-Agent": "AstroCaptured/1.0"}
        )
        response.raise_for_status() 
        return BeautifulSoup(response.text, "html.parser")
    except requests.RequestException as error:
        print(f"Failed to fetch article: {url} ({error})")
        return None

# =================================================================
# Helper functions to check usability of the retrieved article data
# =================================================================

def normalize_date(date):
    if not date:
        return None

    # ISO 8601
    try:
        parsed_date = datetime.fromisoformat(
            date.replace("Z", "+00:00")
        )
        return parsed_date.isoformat()
    except ValueError:
        pass

    # Fall back to the RSS/RFC 2822 date format
    try:
        parsed_date = parsedate_to_datetime(date)
        return parsed_date.isoformat()
    except (ValueError, TypeError, OverflowError):
        return None

# =================================================================
# Data extraction code
# =================================================================

def extract_nasa_article(entry, source):
    article = {}

    content_list = entry.get("content", [])
    content = content_list[0].get("value", "") if content_list else ""

    soup = BeautifulSoup(content, "html.parser")

    headline = entry.get("title", "")

    description_element = soup.find(
        "p",
        class_="media-detail-hero__description"
    )
    description = description_element.get_text(" ", strip=True) if description_element else entry.get("summary", "")

    image = soup.find("img")
    
    image_url = None
    image_alt = None
    
    if image:
        image_url = image.get("src")
        image_alt = image.get("alt")

    article["title"] = headline
    article["url"] = entry.get("link", "")
    article["source"] = source
    article["published_at"] = normalize_date(entry.get("published", None))
    article["description"] = description
    article["image_url"] = image_url
    article["image_alt"] = image_alt

    return article

def extract_esa_article(entry):
    article = {}
    summary = entry.get("summary", "")

    soup = BeautifulSoup(summary, "html.parser")

    image = soup.find("img")

    image_url = None
    image_alt = None

    if image:
        image_url = image.get("src")
        image_alt = image.get("alt")

    description = soup.get_text(" ", strip=True)

    article["title"] = entry.get("title", "")
    article["url"] = entry.get("link", "")
    article["source"] = "ESA"
    article["published_at"] = normalize_date(entry.get("published", None))
    article["description"] = description
    article["image_url"] = image_url
    article["image_alt"] = image_alt

    return article

def is_valid_article(article):
    if not article.get("title") or not article.get("url") or not article.get("source"):
        return False
    
    article["description"] = article.get("description") or ""
    article["image_url"] = article.get("image_url") or None
    article["image_alt"] = article.get("image_alt") or None
    return True

def remove_duplicates(articles):
    removed_articles = []
    articles_set = set()

    for article in articles:
        if article["url"] in articles_set:
            continue
        removed_articles.append(article)
        articles_set.add(article["url"])
    
    return removed_articles

# =================================================================
# Articles scraping function
# All network calls are concentrated here
# =================================================================

def scrape_articles():
    articles = []

    feeds = {**NASAFEED, **JPLFEED}

    for source, url in feeds.items():
        feed = fetch_feed(url)

        if feed is None:
            continue

        for entry in feed.entries:
            article_url = entry.get("link", "")

            if article_url.endswith(".js"):
                continue

            article = extract_nasa_article(entry, source)

            if is_valid_article(article):
                articles.append(article)

    return remove_duplicates(articles)

if __name__ == "__main__":
    articles = scrape_articles()

    print(f"\nTotal unique articles: {len(articles)}")

    sources = {}

    for article in articles:
        source = article["source"]
        sources[source] = sources.get(source, 0) + 1

    print("\nArticles per source:")

    for source, count in sources.items():
        print(f"{source}: {count}")

    print("\nArticle titles:")

    for article in articles:
        print(f"[{article['source']}] {article['title']}")