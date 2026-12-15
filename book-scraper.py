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

"""
Reflection:
Web scraping is essentially just using a program to read a web page and collect the information you want from it.  It works by downlading the page's HTML, then finding the tags that hold the data (in our example a book is <article class="product_pod">), then pull those values, and return them organized how you dictate it to be.  You find the right tags by right clicking the page & choosing the Inspect option.
To create the program I had to use a number of libraries, `requests` to download each page, `BeautifulSoup` to search the HTML for the book information like title, price, rating etc., `pandas` to create a table and calculate the metrics, and exported `books.csv`, then `time` which pauses for 1 second between pages to ensure the server is not overloaded.  The main challenges I ran into were laregely based around typos like missing () and adding 90 instead, then struggling to document the Pound symbol instead of dollar sign.  I knew a handful of the ethical & legal considerations in regard to scraping websites because of an outside of class.  It's important to always check the terms of service on a website to ensure that scraping is allowed, and never bypass safety measures intented to stop scraping actions like CAPTCHAs, logins, and paywalls, do not overload a server by omitting pauses like this project used `time.sleep(1)` to do, always respect personal data & privacy, never use a scraper to steal information at all, let alone private or personal protected information.  Books.toscrape.com was a perfect candidate for this project particularly becuase it's created with the intent to be scraped for practice.  Finally, just becuase something is publically available or free information, does not mean that it is necessarily okay to scrape it, I learned this while studying to create a data scraper for real estate title records.  Overall, Python is awesome, it is so much more powerful than some of the other languages I've learned so far, and it's so much faster & more streamlined to use.  I am so excited to dig deeply into it during my winter break to facilitate future career prospects and professional capabilities. 


"""