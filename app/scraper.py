import feedparser
from bs4 import BeautifulSoup

# article = {
#     "title": "...",
#     "url": "...",
#     "source": "...",
#     "published_at": "...",
#     "description": "...",
#     "image_url": None,
#     "image_alt": None
# }

nasa_feed = feedparser.parse("https://www.nasa.gov/feed/")
esa_feed = feedparser.parse("https://www.esa.int/rss/TopNews.xml")

def extract_nasa_article(entry):
    article = {}

    content_list = entry.get("content", [])
    content = content_list[0].get("value", "") if content_list else ""

    soup = BeautifulSoup(content, "html.parser")

    headline_element = soup.find("h1")
    headline = headline_element.get_text(strip=True) if headline_element else ""

    description_element = soup.find(
        "p",
        class_="media-detail-hero__description"
    )
    description = description_element.get_text(strip=True) if description_element else ""

    image = soup.find("img")
    
    image_url = None
    image_alt = None
    
    if image:
        image_url = image.get("src")
        image_alt = image.get("alt")

    article["title"] = headline
    article["url"] = entry.get("link", "")
    article["source"] = "NASA"
    article["published_at"] = entry.get("published", None)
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
    article["published_at"] = entry.get("published", None)
    article["description"] = description
    article["image_url"] = image_url
    article["image_alt"] = image_alt

    return article

nasa_article = extract_nasa_article(nasa_feed.entries[0])
esa_article = extract_esa_article(esa_feed.entries[0])

print(nasa_article)
print(esa_article)