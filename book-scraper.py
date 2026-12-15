# Book Scraper: collects books from books.toscrape.com

import time
import requests
from bs4 import BeautifulSoup
import pandas as pd

BASE_URL = "https://books.toscrape.com/catalogue/page-{}.html"
PAGES = 3
RATINGS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}

def fetch_page(url):
    """Downloads one page and returns its HTML text."""
    response = requests.get(url, timeout=20)
    response.raise_for_status()
    return response.text

def parse_price(text):
    """Turn '\u00a351.77' into 51.77 by keeping only digits and the decimal point."""
    return float("".join(ch for ch in text if ch.isdigit() or ch == "."))

def parse_books(html):
    """Pulls title, price, rating and stock status"""
    soup = BeautifulSoup(html, "html.parser")
    books = []
    for card in soup.select("article.product_pod"):
        rating_word = card.select_one("p.star-rating")["class"][1]
        books.append({
            "Title": card.h3.a["title"],
            "Price": parse_price(card.select_one("p.price_color").text),
            "Rating": RATINGS.get(rating_word, 0),
            "InStock": "In stock" in card.select_one("p.availability").text,
        })
    return books

def main():
    all_books = []
    for page in range(1, PAGES + 1):
        url = BASE_URL.format(page)
        try:
            html = fetch_page(url)
        except requests.RequestException as error:
            print(f"Skipping page {page}: {error}")
            continue
        all_books.extend(parse_books(html))
        time.sleep(1)

    if not all_books:
        raise SystemExit("No books were collected. Check your internet connection.")

    df =  pd.DataFrame(all_books)
    print(df.head(10).to_string(index=False))

    priciest = df.loc[df["Price"].idxmax()]
    print(f"\nBooks collected: {len(df)}")
    print(f"Average price: \u00a3{df['Price'].mean():.2f}")
    print(f"Average rating: {df['Rating'].mean():.2f} / 5")
    print(f"Most expensive: {priciest['Title']} (\u00a3{priciest['Price']:.2f})")
    print("\nBooks per star rating:")
    print(df["Rating"].value_counts().sort_index().to_string())

    df.to_csv("books.csv", index=False)
    print("\nSaved books.csv")


if __name__ == "__main__":
    main()