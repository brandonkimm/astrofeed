import feedparser
from bs4 import BeautifulSoup
from datetime import datetime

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


nasa_feed = fetch_feed("https://www.nasa.gov/feed/")
esa_feed = fetch_feed("https://www.esa.int/rss/TopNews.xml")

# =================================================================
# Helper functions to check usability of the retrieved article data
# =================================================================

def normalize_date(date):
    if not date:
        return None
    
    try:
        parsed_date = datetime.strptime(
            date,
            "%a, %d %b %Y %H:%M:%S %z"
        )
        return parsed_date.isoformat()
    except ValueError:
        return None

# =================================================================
# Data extraction code
# =================================================================

def extract_nasa_article(entry):
    article = {}

    content_list = entry.get("content", [])
    content = content_list[0].get("value", "") if content_list else ""

    soup = BeautifulSoup(content, "html.parser")

    headline = entry.get("title", "")

    description_element = soup.find(
        "p",
        class_="media-detail-hero__description"
    )
    description = description_element.get_text(" ", strip=True) if description_element else ""

    image = soup.find("img")
    
    image_url = None
    image_alt = None
    
    if image:
        image_url = image.get("src")
        image_alt = image.get("alt")

    article["title"] = headline
    article["url"] = entry.get("link", "")
    article["source"] = "NASA"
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
# =================================================================

def scrape_articles():
    articles = []

    nasa_feed = fetch_feed("https://www.nasa.gov/feed/")
    esa_feed = fetch_feed("https://www.esa.int/rss/TopNews.xml")

    if nasa_feed is not None:
        for entry in nasa_feed.entries:
            nasa_article = extract_nasa_article(entry)
            if is_valid_article(nasa_article):
                articles.append(nasa_article)

    if esa_feed is not None:
        for entry in esa_feed.entries:
            esa_article = extract_esa_article(entry)
            if is_valid_article(esa_article):
                articles.append(esa_article)

    return remove_duplicates(articles)

articles = scrape_articles()

print(f"Total articles: {len(articles)}")

for article in articles[:5]:
    print(article)