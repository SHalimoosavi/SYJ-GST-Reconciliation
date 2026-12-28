"""Check local static-site links, page metadata, and sitemap targets."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse
import re

ROOT = Path(__file__).resolve().parents[1]
PAGES = ["index.html", "how-it-works.html", "faq.html", "privacy.html", "contact.html"]
class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(); self.links=[]; self.titles=0; self.description=False; self.canonical=False
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if tag in ("a", "link") and a.get("href"): self.links.append(a["href"])
        if tag=="title": self.titles += 1
        if tag=="meta" and a.get("name")=="description" and a.get("content"): self.description=True
        if tag=="link" and a.get("rel")=="canonical": self.canonical=True
errors=[]; titles=set(); descriptions=set()
for page in PAGES:
    path=ROOT/page
    if not path.is_file(): errors.append(f"missing page: {page}"); continue
    parser=PageParser(); parser.feed(path.read_text(encoding="utf-8"))
    if parser.titles != 1: errors.append(f"{page}: expected one title")
    if not parser.description: errors.append(f"{page}: missing description")
    if not parser.canonical: errors.append(f"{page}: missing canonical")
    html=path.read_text(encoding="utf-8")
    title=re.search(r"<title>(.*?)</title>",html,re.I|re.S)
    desc=re.search(r'<meta name="description" content="([^"]+)',html,re.I)
    if title:
        if title.group(1) in titles: errors.append(f"duplicate title: {title.group(1)}")
        titles.add(title.group(1))
    if desc:
        if desc.group(1) in descriptions: errors.append(f"duplicate description: {page}")
        descriptions.add(desc.group(1))
    for href in parser.links:
        parsed=urlparse(href)
        if parsed.scheme or href.startswith("#"): continue
        target=(ROOT / parsed.path).resolve()
        if not str(target).startswith(str(ROOT.resolve())): errors.append(f"{page}: path escapes root: {href}")
        elif not target.exists(): errors.append(f"{page}: broken link: {href}")
for required in ["sitemap.xml","robots.txt","llms.txt","assets/site.css","assets/site.js","assets/og-reconciliation.svg","dashboard/index.html"]:
    if not (ROOT/required).exists(): errors.append(f"missing required asset: {required}")
sitemap=(ROOT/"sitemap.xml").read_text(encoding="utf-8")
for page in PAGES:
    slug="" if page=="index.html" else page
    url="https://shalimoosavi.github.io/SYJ-GST-Reconciliation/"+slug
    if url not in sitemap: errors.append(f"sitemap missing {page}")
if errors:
    raise SystemExit("\\n".join(errors))
print(f"Static site check passed: {len(PAGES)} pages, unique metadata, local links and sitemap.")
