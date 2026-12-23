import ipaddress, socket
from urllib.parse import urlparse
import httpx
from bs4 import BeautifulSoup
from app.config import settings

def validate_public_url(url: str):
    p = urlparse(url)
    if p.scheme not in ("http", "https") or not p.hostname:
        raise ValueError("Only public HTTP(S) URLs are supported.")
    if p.hostname == "localhost" or p.hostname.endswith(".local"):
        raise ValueError("Local network destinations are not allowed.")
    try:
        for item in socket.getaddrinfo(p.hostname, None):
            if not ipaddress.ip_address(item[4][0]).is_global:
                raise ValueError("Private network destinations are not allowed.")
    except socket.gaierror as exc:
        raise ValueError("Could not resolve source hostname.") from exc
    return url

def fetch_public_url(url: str):
    validate_public_url(url)
    with httpx.Client(follow_redirects=False, timeout=settings.request_timeout_seconds,
                      headers={"User-Agent": "EquityCatalystResearchBot/0.1"}) as client:
        response = client.get(url)
        response.raise_for_status()
        if len(response.content) > 5_000_000:
            raise ValueError("Source exceeds 5 MB.")
        ctype = response.headers.get("content-type", "")
        if "text/html" not in ctype and "text/plain" not in ctype:
            raise ValueError("Only HTML and plain-text URLs are supported. Paste extracted PDF text.")
        soup = BeautifulSoup(response.text, "html.parser")
        for tag in soup(["script", "style", "nav", "footer", "header", "noscript"]):
            tag.decompose()
        title = soup.title.get_text(" ", strip=True) if soup.title else url
        return title, soup.get_text(" ", strip=True)[:settings.max_source_chars]
