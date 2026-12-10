"""Crawl the official KJSIT site (+ its PDF files host) into data/pages.jsonl.

Usage (from backend/):  python scripts/crawl.py [--max-pages 800] [--delay 0.6]
Polite: respects robots.txt, rate-limits, only follows the two official hosts.
"""
import argparse, io, json, sys, time, urllib.robotparser
from pathlib import Path
from urllib.parse import urljoin, urldefrag, urlparse

import httpx
from bs4 import BeautifulSoup
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "pages.jsonl"
START = ["https://kjsit.somaiya.edu.in/en/", "https://kjsit.somaiya.edu.in/en/introduction"]
HOSTS = {"kjsit.somaiya.edu.in", "kjsit-files.somaiya.edu.in"}
SKIP_EXT = (".jpg", ".jpeg", ".png", ".gif", ".svg", ".webp", ".zip", ".mp4", ".css", ".js", ".docx", ".xlsx", ".pptx")
SKIP_PARTS = ("/login", "myaccount", "mailto:", "tel:", "javascript:")


def clean_html(html: str):
    soup = BeautifulSoup(html, "lxml")
    for t in soup(["script", "style", "nav", "header", "footer", "noscript", "form", "svg"]):
        t.decompose()
    title = (soup.title.get_text(" ", strip=True) if soup.title else "") or ""
    main = soup.find("main") or soup.find(id="content") or soup.body or soup
    lines = []
    for el in main.find_all(["h1", "h2", "h3", "h4", "p", "li", "td", "th"]):
        t = el.get_text(" ", strip=True)
        if t and len(t) > 2:
            lines.append(("\n" if el.name.startswith("h") else "") + t)
    text = "\n".join(dict.fromkeys(lines))  # de-dupe repeated lines (menus)
    links = [a["href"] for a in soup.find_all("a", href=True)]
    return title, text, links


def pdf_text(data: bytes) -> str:
    try:
        r = PdfReader(io.BytesIO(data))
        return "\n\n".join((p.extract_text() or "") for p in r.pages)
    except Exception:
        return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-pages", type=int, default=800)
    ap.add_argument("--delay", type=float, default=0.6)
    a = ap.parse_args()

    rp = urllib.robotparser.RobotFileParser("https://kjsit.somaiya.edu.in/robots.txt")
    try:
        rp.read()
    except Exception:
        rp = None

    seen, queue, n = set(), list(START), 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    client = httpx.Client(timeout=30, follow_redirects=True, headers={"User-Agent": "KJSIT-FAQ-Student-Project/1.0"})
    with open(OUT, "w", encoding="utf-8") as f:
        while queue and n < a.max_pages:
            url = urldefrag(queue.pop(0))[0].rstrip("/")
            if url in seen:
                continue
            seen.add(url)
            p = urlparse(url)
            if p.netloc not in HOSTS or url.lower().endswith(SKIP_EXT) or any(s in url.lower() for s in SKIP_PARTS):
                continue
            if rp and not rp.can_fetch("*", url):
                continue
            try:
                r = client.get(url)
                ct = r.headers.get("content-type", "")
                if r.status_code != 200:
                    continue
                if "pdf" in ct or url.lower().endswith(".pdf"):
                    text, title, links = pdf_text(r.content), Path(p.path).name.replace("+", " "), []
                elif "html" in ct:
                    title, text, links = clean_html(r.text)
                else:
                    continue
            except Exception as e:
                print("ERR", url, type(e).__name__, file=sys.stderr)
                continue
            if len(text.split()) >= 25:
                f.write(json.dumps({"url": url, "title": title.strip(), "text": text}, ensure_ascii=False) + "\n")
                n += 1
                print(f"[{n}] {url}")
            for l in links:
                queue.append(urljoin(url, l))
            time.sleep(a.delay)
    print(f"Saved {n} pages -> {OUT}")


if __name__ == "__main__":
    main()
