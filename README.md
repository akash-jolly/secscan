
# 🛡️ **Django Web Security Scanner**

A lightweight web-application security scanner built with Django.
Performs crawling, form discovery, and basic security header checks to map the attack surface of any given website.

---

## ✅ **Features (Developed)**

* **Crawler (BFS)** for internal link discovery
* **HTML form extraction** (method, action, input fields)
* **Security header checks:**

  * Content-Security-Policy
  * Strict-Transport-Security
  * X-Frame-Options
  * X-Content-Type-Options
* **HTTPS & reachability validation**
* **Admin/login path exposure detection**
* **Risk scoring** with summary
* **Relational data model:** Scan → Endpoints → Forms
* **Scan history + detailed report UI**
* **Django Admin integration**

---

## 🚧 **Currently Developing (Upcoming Modules)**

* **Cookie security analysis** (Secure, HttpOnly, SameSite)
* **CORS misconfiguration detection**
* **Allowed HTTP methods audit** (OPTIONS, TRACE, PUT/DELETE)
* **robots.txt and sitemap.xml inspection**
* **Technology fingerprinting** (Server, X-Powered-By, framework hints)
* **Reflected XSS probe** (safe token-based detection)
* **SQL Injection heuristic tests** (error-based detection)
* **Open redirect test**
* **Exportable reports** (JSON/PDF)

These additions will evolve the tool from a recon-only scanner into a beginner-friendly **web security auditing suite**.

---

## 🧰 **Tech Stack**

* **Backend:** Django, Python
* **Crawler:** Requests + BeautifulSoup4
* **Database:** SQLite
* **UI:** Django Templates

---

## ▶️ **Running the Project**

```bash
git clone <repo-url>
cd secscan

python -m venv venv
venv\Scripts\activate

pip install -r requirements.txt

python manage.py migrate
python manage.py runserver
```

Visit:

```
http://127.0.0.1:8000/
```

---

## 📌 **Project Status**

Actively being developed with new security modules added step-by-step.
Focused on learning real AppSec concepts while building a working tool.

---

