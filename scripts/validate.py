"""Validate the static portfolio. Run with Python 3 from the repository root."""
import ipaddress
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote

class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = set()
        self.links = []
        self.errors = []
        self.headings = 0
        self.title = False
    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if "id" in attr:
            value = attr["id"]
            if not value or value in self.ids:
                self.errors.append("Empty or duplicate ID")
            self.ids.add(value)
        if tag == "h1":
            self.headings += 1
        if tag == "title":
            self.title = True
        for key in ("href", "src"):
            if attr.get(key):
                self.links.append(attr[key])
        if tag == "img" and "alt" not in attr:
            self.errors.append("Image missing alt text")

def validate(source, root):
    page = Page()
    page.feed(source)
    page.close()
    errors = page.errors
    if page.headings != 1 or not page.title:
        errors.append("Expected exactly one h1 and a title")
    for link in page.links:
        if link.startswith("#") and len(link) > 1 and unquote(link[1:]) not in page.ids:
            errors.append("Broken section link")
        elif not link.startswith("#"):
            try:
                url = urlsplit(link)
                host = url.hostname or ""
            except ValueError:
                errors.append("Invalid URL")
                continue
            if url.scheme not in ("", "https", "mailto", "tel"):
                errors.append("Unsafe or non-HTTPS URL")
            if host == "localhost" or host.endswith((".local", ".internal", ".lan", ".home.arpa")):
                errors.append("Private host URL")
            if url.scheme == "mailto" and url.path.lower() != "contact@osirispc.com":
                errors.append("Unapproved email address")
            if host == "github.com" and url.path.lower().rstrip("/").startswith("/osirispc/portfolio-site"):
                errors.append("Legacy repository link")
            if url.username or url.password:
                errors.append("Credentials in URL")
            if not url.scheme and not url.netloc and url.path:
                local = (root / unquote(url.path)).resolve()
                if not local.is_relative_to(root.resolve()) or not local.exists():
                    errors.append("Missing or invalid local asset")
    for match in re.findall(r"(?<![\w.])(?:\d{1,3}\.){3}\d{1,3}(?![\w.])", source):
        try:
            if not ipaddress.ip_address(match).is_global:
                errors.append("Non-public IPv4 address")
        except ValueError:
            pass
    if re.search(r"-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[A-Z0-9]{16}", source):
        errors.append("Potential credential")
    return sorted(set(errors))

def validate_public_pages(root):
    """Reject additional HTML pages until they have been explicitly approved."""
    allowed = {"index.html"}
    found = {
        path.relative_to(root).as_posix()
        for path in root.rglob("*.html")
        if ".git" not in path.relative_to(root).parts
    }
    return ["Unexpected public HTML page"] if found - allowed else []

def main():
    root = Path(__file__).resolve().parents[1]
    errors = validate((root / "index.html").read_text(encoding="utf-8"), root)
    errors.extend(validate_public_pages(root))
    if (root / "CNAME").exists() and (root / "CNAME").read_text().strip() != "portfolio.osirispc.com":
        errors.append("Unexpected custom domain")
    for error in errors:
        print("FAIL:", error)
    if not errors:
        print("PASS: portfolio checks")
    return bool(errors)

if __name__ == "__main__":
    sys.exit(main())
