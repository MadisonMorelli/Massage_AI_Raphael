from duckduckgo_search import DDGS
import requests
from bs4 import BeautifulSoup


def search_web(query):

    results = []

    with DDGS() as ddgs:
        for r in ddgs.text(query, max_results=5):
            results.append(r)

    return results


def read_webpage(url):

    try:

        page = requests.get(url, timeout=6)

        soup = BeautifulSoup(page.text, "html.parser")

        paragraphs = soup.find_all("p")

        text = " ".join(p.get_text() for p in paragraphs)

        return text[:3000]

    except:
        return ""