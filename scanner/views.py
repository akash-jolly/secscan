# scanner/views.py
from django.shortcuts import render, redirect, get_object_or_404
import requests
import json
from urllib.parse import urlparse
from .models import Scan, Endpoint, FormEntry
from .crawler import crawl

def home(request):
    if request.method == "POST":
        url = request.POST.get("url", "").strip()
        if not url:
            return render(request, "scanner/home.html", {"error": "Enter URL"})

        # Ensure scheme
        if not (url.startswith("http://") or url.startswith("https://")):
            url = "http://" + url

        resp = None
        try:
            resp = requests.get(url, timeout=6, allow_redirects=True)
        except requests.RequestException:
            resp = None

        # Default values
        reachable = False
        status_code = None
        is_https = False
        has_csp = has_hsts = has_xfo = has_xcto = False
        admin_found = login_found = False

        if resp:
            reachable = True
            status_code = getattr(resp, "status_code", None)

            # use final URL after redirects to determine HTTPS
            final_url = getattr(resp, "url", url)
            is_https = final_url.lower().startswith("https://")

            # normalize headers into dict of lowercase keys
            headers = {k.lower(): v for k, v in resp.headers.items()}

            has_csp = "content-security-policy" in headers
            has_hsts = "strict-transport-security" in headers
            has_xfo = "x-frame-options" in headers
            has_xcto = "x-content-type-options" in headers

            # naive admin/login HEAD checks (non-invasive)
            parsed = urlparse(final_url)
            base = f"{parsed.scheme}://{parsed.netloc}"
            for p in ("/admin", "/login", "/wp-admin", "/wp-login.php", "/administrator"):
                try:
                    h = requests.head(base + p, timeout=3, allow_redirects=True)
                    code = getattr(h, "status_code", 999)
                    if code and code < 400:
                        if "admin" in p:
                            admin_found = True
                        if "login" in p:
                            login_found = True
                except requests.RequestException:
                    pass

        # compute risk score
        score = 0
        if not is_https:
            score += 30
        if not has_hsts:
            score += 20
        if not has_csp:
            score += 20
        if not has_xfo:
            score += 10
        if not has_xcto:
            score += 10
        if admin_found or login_found:
            score += 10
        risk_score = min(100, score)

        # build summary
        summary_parts = []
        if not is_https:
            summary_parts.append("Site not using HTTPS.")
        if not has_csp:
            summary_parts.append("Missing Content-Security-Policy.")
        if not has_hsts:
            summary_parts.append("Missing Strict-Transport-Security.")
        if admin_found:
            summary_parts.append("Public admin/login path detected.")
        summary = " ".join(summary_parts) if summary_parts else "Basic checks look okay."

        # Save Scan
        scan = Scan.objects.create(
            url=url,
            reachable=reachable,
            status_code=status_code,
            is_https=is_https,
            has_csp=has_csp,
            has_hsts=has_hsts,
            has_xfo=has_xfo,
            has_xcto=has_xcto,
            admin_path_found=admin_found,
            login_path_found=login_found,
            risk_score=risk_score,
            summary=summary,
        )

        # Crawl site and persist endpoints/forms (use small defaults)
        result = crawl(url, max_depth=1, max_pages=50)
        pages = result.get("pages", {})

        for page_url, meta in pages.items():
            status = meta.get("status")
            links = meta.get("links") or []
            forms = meta.get("forms") or []

            ep = Endpoint.objects.create(
                scan=scan,
                url=page_url,
                status_code=status,
                internal_links_count=len(links),
                forms_count=len(forms),
                has_html=bool(links or forms),
            )

            for f in forms:
                FormEntry.objects.create(
                    endpoint=ep,
                    action=f.get("action") or "",
                    method=(f.get("method") or "GET").upper(),
                    input_names=json.dumps(f.get("inputs", [])),
                    has_csrf=bool(f.get("has_csrf")),
                )

        return redirect("scan_detail", scan_id=scan.id)

    # render correct template path
    return render(request, "home.html")


def scan_detail(request, scan_id):
    scan = get_object_or_404(Scan, id=scan_id)
    endpoints = scan.endpoints.all()
    return render(request, "scan_detail.html", {"scan": scan, "endpoints": endpoints})


def history(request):
    scans = Scan.objects.order_by("-created_at")
    return render(request, "history.html", {"scans": scans})
