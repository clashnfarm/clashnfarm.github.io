"""Run from any directory with Python 3. Checks generated site consistency."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, urljoin, urlsplit
from xml.etree import ElementTree
import json

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://clashnfarm.github.io/"
class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.ids, self.tags, self.nodes = [], set(), [], []
        self.capture = None
        self.title = ""
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append((tag, a))
        if "id" in a:
            assert a["id"] not in self.ids, a["id"]
            self.ids.add(a["id"])
        self.links.extend(a[k] for k in ("href","src") if k in a)
        if tag == "title" or (tag == "script" and a.get("type") == "application/ld+json"):
            self.capture = tag
    def handle_endtag(self, tag):
        if tag == self.capture:
            self.capture = None
    def handle_data(self, text):
        if self.capture == "title":
            self.title += text
        if self.capture == "script":
            self.nodes.extend(json.loads(text)["@graph"])

pages, canonical, descriptions, titles = {}, set(), set(), set()
for file in ROOT.rglob("*.html"):
    if file.parent == ROOT and file.name == "google91bc2ec1ceb7f1e8.html":
        assert file.read_text().strip() == "google-site-verification: " + file.name
        continue
    p = Page()
    p.feed(file.read_text(encoding="utf-8"))
    url = BASE + file.relative_to(ROOT).as_posix().removesuffix("index.html")
    pages[url] = p
    assert p.title and p.title not in titles, url
    titles.add(p.title)
    desc, = [a["content"] for t,a in p.tags if t=="meta" and a.get("name")=="description"]
    assert desc and desc not in descriptions, url
    descriptions.add(desc)
    assert sum(t=="h1" for t,a in p.tags)==1, url
    for node in p.nodes:
        if node["@type"] == "VideoObject":
            video_id, = parse_qs(urlsplit(node["url"]).query)["v"]
            assert node.get("embedUrl") == "https://www.youtube.com/embed/" + video_id, url
    types = {n["@type"] for n in p.nodes}
    assert types & {"WebPage","ProfilePage"}, url
    assert ("BreadcrumbList" in types) == (url != BASE), url
    c = [a["href"] for t,a in p.tags if t=="link" and a.get("rel")=="canonical"]
    if c:
        assert c == [url], url
        canonical.add(url)
    else:
        assert any(a.get("content","").startswith("noindex") for t,a in p.tags), url
for url,p in pages.items():
    for href in p.links:
        dest = urlsplit(urljoin(url,href))
        if dest.netloc != "clashnfarm.github.io":
            continue
        target = ROOT / dest.path.lstrip("/")
        assert target.exists(), (url,href)
        if target.is_dir():
            assert (target / "index.html").is_file()
        if dest.fragment:
            assert dest.fragment in pages[BASE + dest.path.lstrip("/")].ids, (url,href)
sitemap = ElementTree.parse(ROOT/"sitemap.xml")
assert canonical == {n.text for n in sitemap.findall(".//{*}loc")}
print(f"{len(pages)} pages and {len(canonical)} sitemap entries passed link, metadata and JSON-LD checks.")


