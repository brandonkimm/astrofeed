from app.database import create_table, save_articles

def main():
    create_table()
    save_articles()

if __name__ == "__main__":
    main() 