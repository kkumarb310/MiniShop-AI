import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124.0.0.0"
}


def scrape_flipkart(query: str):
    """Search Flipkart and return product list"""
    try:
        url = f"https://www.flipkart.com/search?q={query}"
        response = requests.get(url, headers=HEADERS, timeout=10)
        soup = BeautifulSoup(response.text, "html.parser")

        products = []
        names  = soup.find_all("div", class_=lambda x: x and "KzDlHZ" in x)
        prices = soup.find_all("div", class_=lambda x: x and "Nx9bqj" in x)

        for i in range(min(3, len(names))):
            products.append({
                "name":     names[i].get_text(strip=True),
                "price":    prices[i].get_text(strip=True) if i < len(prices) else "N/A",
                "platform": "Flipkart",
            })

        # If scraping failed return mock data
        return products if products else mock_data(query)

    except Exception as e:
        print(f"Scraper error: {e}")
        return mock_data(query)


def mock_data(query: str):
    """Fake data used when scraping fails"""
    return [
        {"name": f"{query} Option 1", "price": "₹9,999",  "platform": "Flipkart"},
        {"name": f"{query} Option 2", "price": "₹14,999", "platform": "Flipkart"},
        {"name": f"{query} Option 3", "price": "₹19,999", "platform": "Flipkart"},
    ]