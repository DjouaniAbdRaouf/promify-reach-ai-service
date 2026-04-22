import requests
from bs4 import BeautifulSoup

def get_website_text(url: str):
    try:
        res = requests.get(url, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")
        return soup.get_text()[:5000]
    except Exception as e:
        return f"Error: {str(e)}"