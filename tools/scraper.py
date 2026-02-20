import requests
from bs4 import BeautifulSoup

NOISE_TAGS = ["nav", "footer", "script", "style", "aside"]

def scrape(url: str):

    try:
        response = requests.get(url, timeout=10)
        soup = BeautifulSoup(response.text, "html.parser")

        for tag in soup(NOISE_TAGS):
            tag.decompose()

        content = soup.find("article") or soup.find("main") or soup.find("body")
        text = content.get_text(separator="\n", strip=True)

        return {
            "url": url,
            "text": text[:10000]  # truncate to avoid token blowup
        }

    except Exception as e:
        return {"url": url, "text": "", "error": str(e)}
