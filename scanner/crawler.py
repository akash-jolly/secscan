import requests
from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup
import time

REQUEST_TIMEOUT = (3, 6)
USER_AGENT = "Miden"

def is_same_host(base_netloc, candidate_url):
    try:
        p = urlparse(candidate_url)
        return p.netloc == "" or p.netloc == base_netloc
    except Exception:
        return False

def extract_links_and_forms(html, base_url):
    soup = BeautifulSoup(html, "html.parser")
    links = set()

    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        abs_url = urljoin(base_url, href)
        links.add(abs_url)

    for tag in soup.find_all(["link", "script"]):
        href = tag.get("href") or tag.get("src")
        if href:
            links.add(urljoin(base_url, href.strip()))

    forms = []
    for form in soup.find_all("form"):
        action = form.get("action") or ""
        method = (form.get("method") or "get").lower()
        action_abs = urljoin(base_url, action)
        inputs = []
        has_csrf = False

        for inp in form.find_all(["input", "textarea", "select"]):
            name = inp.get("name")
            if name:
                inputs.append(name)
                if any(k in name.lower() for k in ("csrf", "token")):
                    has_csrf = True

        forms.append({
            "action": action_abs,
            "method": method,
            "inputs": inputs,
            "has_csrf": has_csrf,
        })

    return links, forms

def crawl(start_url, max_depth=2, max_pages=100, delay=0.2):
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})

    parsed_start = urlparse(start_url)
    base_netloc = parsed_start.netloc

    queue = [(start_url, 0)]
    visited = set()
    pages = {}
    discovered_links = set()
    errors = []

    while queue and len(visited) < max_pages:
        url, depth = queue.pop(0)

        if url in visited:
            continue
        if depth > max_depth:
            continue

        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            continue
        if not is_same_host(base_netloc, url):
            continue

        try:
            resp = session.get(url, timeout=REQUEST_TIMEOUT, allow_redirects=True)
        except requests.RequestException as e:
            errors.append((url, str(e)))
            visited.add(url)
            pages[url] = {"status": None, "links": [], "forms": []}
            continue

        status = resp.status_code
        content_type = resp.headers.get("content-type", "")
        body = resp.text or ""

        if "text/html" in content_type or "<html" in body.lower():
            links, forms = extract_links_and_forms(body, resp.url)

            same_host_links = set()
            for link in links:
                lp = urlparse(link)
                if lp.scheme not in ("http", "https"):
                    continue
                normalized = link.split("#")[0]
                if is_same_host(base_netloc, normalized):
                    same_host_links.add(normalized)
                    discovered_links.add(normalized)

            for link in sorted(same_host_links):
                if link not in visited and link not in [q[0] for q in queue]:
                    queue.append((link, depth + 1))

            pages[url] = {
                "status": status,
                "links": list(same_host_links),
                "forms": forms
            }
        else:
            pages[url] = {"status": status, "links": [], "forms": []}

        visited.add(url)
        time.sleep(delay)

    return {
        "start_url": start_url,
        "pages": pages,
        "discovered_links": discovered_links,
        "errors": errors,
    }
