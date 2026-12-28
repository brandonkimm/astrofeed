from pathlib import Path
import sqlite3
from .scraper import scrape_articles

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = BASE_DIR / "astrocaptured.db"

def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    return connection

def create_table():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            url TEXT NOT NULL UNIQUE,
            source TEXT NOT NULL,
            published_at TEXT,
            description TEXT,
            image_url TEXT,
            image_alt TEXT,
            summary TEXT,
            category TEXT,
            is_relevant INTEGER,
            content_type TEXT,
            classification_confidence REAL,
            classification_reason TEXT,
            classification_status TEXT NOT NULL DEFAULT 'pending'
        )
    """)

    # Migrate existing databases by adding missing columns 
    existing_columns = {
        row[1] for row in cursor.execute("PRAGMA table_info(articles)")
    }

    new_columns = {
        "is_relevant": "INTEGER",
        "content_type": "TEXT",
        "classification_confidence": "REAL",
        "classification_reason": "TEXT",
        "classification_status": "TEXT NOT NULL DEFAULT 'pending'"
    }

    for column, data_type in new_columns.items():
        if column not in existing_columns:
            cursor.execute(
                f"ALTER TABLE articles ADD COLUMN {column} {data_type}"
            )

    connection.commit()
    connection.close()

def get_articles():
    connection = get_connection()
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM articles
        ORDER BY published_at DESC
    """)

    articles = [dict(row) for row in cursor.fetchall()]

    connection.close()
    return articles

def insert_article(article):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT OR IGNORE INTO articles (
            title,
            url,
            source,
            published_at,
            description,
            image_url,
            image_alt
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        article["title"],
        article["url"],
        article["source"],
        article["published_at"],
        article["description"],
        article["image_url"],
        article["image_alt"]
    ))

    # 1 for new article and 0 for existing article (used for debugging)
    inserted = cursor.rowcount

    connection.commit()
    connection.close()

    return inserted

def save_articles():
    articles = scrape_articles()

    inserted = 0
    skipped = 0

    for article in articles:
        result = insert_article(article)

        if result == 1:
            inserted += 1
        else:
            skipped += 1

    print(f"Fetched: {len(articles)}")
    print(f"Inserted: {inserted}")
    print(f"Skipped: {skipped}")

def delete_article(url):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM articles WHERE url = ?",
        (url,)
    )

    connection.commit()
    connection.close()

def get_article_by_id(article_id):
    connection = get_connection()
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM articles WHERE id = ?",
        (article_id,)
    )

    row = cursor.fetchone()

    connection.close()

    return dict(row) if row else None

# ====================================================
# Tests
# ====================================================

# connection = get_connection()
# print("Database connected!")
# connection.close()

if __name__ == "__main__":
    create_table()
    save_articles()

    articles = get_articles()
    print(f"Articles in database: {len(articles)}")