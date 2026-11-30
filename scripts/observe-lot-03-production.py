import json
import re
import time
import urllib.error
import urllib.request
import urllib.robotparser
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit, urldefrag

ROOT = "https://verahealthnotes.com"
EXPECTED = json.loads(r'''[{"id":"VHN-Q-A036","slug":"how-much-ingredient-in-proprietary-blend","title":"How Much of an Ingredient Is in a Proprietary Blend?","description":"Read a U.S. Supplement Facts proprietary blend by distinguishing the total per serving from any individual amount that is actually disclosed.","alt":"Illustration listing 600 milligrams per serving for the blend and an unknown individual amount for Ingredient X."},{"id":"VHN-Q-A037","slug":"supplement-formula-change-compare-labels","title":"Did the Supplement Formula Change? How to Compare Two Labels","description":"Compare old and new supplement label photos, match the offered version, and decide what an earlier review can tell you.","alt":"Two dated label cards for the older and current supplement formula."},{"id":"VHN-Q-A038","slug":"supplement-capsule-material-other-ingredients","title":"What Is the Capsule Made Of? How to Check a Supplement Label","description":"Check Other Ingredients and the exact listing before treating a plant-based claim as evidence about a capsule shell.","alt":"Illustration of a separated capsule shell with its contents omitted."},{"id":"VHN-Q-A039","slug":"standardized-extract-percentage-supplement-label","title":"What Does Standardized Extract Mean on a Supplement Label?","description":"Read the named marker and extraction basis before comparing the percentages or weights on two botanical supplement labels.","alt":"Checklist pairing the extract weight with the named marker."},{"id":"VHN-Q-A040","slug":"read-fda-warning-letter-supplement","title":"How to Read an FDA Warning Letter About a Supplement","description":"Match the company, product and date in an FDA warning letter, then check separate records for recall instructions or follow-up.","alt":"Two fields for the company and the scope of a warning letter."},{"id":"VHN-Q-A041","slug":"supplement-lot-code-or-expiration-date","title":"Is It a Lot Code or an Expiration Date on Your Supplement?","description":"Find the complete package stamp and ask the seller to confirm whether it records a lot, a manufacture date, or an expiration date.","alt":"Close-up of a fictional package showing separate LOT and EXP fields."},{"id":"VHN-Q-A042","slug":"canadian-npn-us-supplement-shopping","title":"What a Canadian NPN Tells a U.S. Supplement Shopper","description":"Use Health Canada’s records to identify the product behind a Natural Product Number and separate that match from U.S. claims.","alt":"Checklist with distinct fields for Canada and the United States."},{"id":"VHN-Q-A043","slug":"fda-disclaimer-supplement-label-meaning","title":"What Does the FDA Disclaimer on a Supplement Label Mean?","description":"Follow the asterisk from a supplement claim to its FDA disclaimer and keep the statement separate from its supporting evidence.","alt":"A starred claim field beside a separate disclosure field."},{"id":"VHN-Q-A044","slug":"supplement-patent-number-claim","title":"What a Patent Number on a Supplement Ad Can Tell You","description":"Find the record cited by a supplement ad’s patent number and ask what connects it to the product and any claimed outcome.","alt":"Separate document cards for the patent record and the study record."},{"id":"VHN-Q-A045","slug":"document-report-supplement-problem-fda","title":"What to Save Before Reporting a Supplement Problem to the FDA","description":"Organize the package, timeline and order information for an FDA supplement report, healthcare contact or seller follow-up.","alt":"Checklist separating packaging details from the official report."}]''')
RETIRED = json.loads(r'''["compare-added-sugar-in-yogurt","read-percent-daily-value-food-label","whole-grain-bread-ingredient-list","compare-grocery-unit-prices","best-by-date-food-package","what-to-write-on-freezer-labels","match-food-recall-package-lot","find-allergen-information-food-label","plan-grocery-trip-with-perishables","make-a-quick-pantry-inventory"]''')
USER_AGENT = "VeraHealthNotes-ReleaseVerification/1.0"

def request(url, method="GET"):
    query = urllib.request.Request(url, method=method, headers={
        "User-Agent": USER_AGENT,
        "Cache-Control": "no-cache",
    })
    try:
        with urllib.request.urlopen(query, timeout=20) as response:
            assert urlsplit(response.url).hostname == urlsplit(url).hostname, response.url
            return response.status, response.url, response.headers, response.read()
    except urllib.error.HTTPError as error:
        return error.code, error.url, error.headers, b""

def assert_ok(url):
    response = request(url, "HEAD")
    if response[0] in (403, 405):
        response = request(url)
    assert 200 <= response[0] < 300, (url, response[0])
    return response

class Page(HTMLParser):
    def __init__(self, content):
        super().__init__(convert_charrefs=True)
        self.meta, self.links, self.images, self.canonical, self.schema, self.ids = {}, [], [], [], [], set()
        self.title, self.inside_title, self.inside_schema = "", False, False
        self.feed(content.decode("utf-8"))
        self.close()

    def handle_starttag(self, tag, attributes):
        attr = dict(attributes)
        if attr.get("id"):
            self.ids.add(attr["id"])
        if tag == "meta":
            self.meta.setdefault(attr.get("name") or attr.get("property"), []).append(attr.get("content") or "")
        if tag == "link" and attr.get("rel") == "canonical":
            self.canonical.append(attr.get("href"))
        if tag == "a" and attr.get("href"):
            self.links.append(attr["href"])
        if tag == "img" and attr.get("src"):
            self.images.append(attr)
        if tag == "title":
            self.inside_title = True
        if tag == "script" and attr.get("type") == "application/ld+json":
            self.inside_schema = True

    def handle_endtag(self, tag):
        if tag == "title":
            self.inside_title = False
        if tag == "script":
            self.inside_schema = False

    def handle_data(self, data):
        if self.inside_title:
            self.title += data
        if self.inside_schema:
            self.schema.append(json.loads(data))

def visible(slug):
    return f"{ROOT}/articles/{slug}/"

doc_path = f"{ROOT}/astro-sitemap-0.xml"
for attempt in range(24):
    code, _, _, content = request(doc_path)
    if code == 200:
        sitemap = {item.text for item in ET.fromstring(content).findall(".//{*}loc")}
        if all(visible(item["slug"]) in sitemap for item in EXPECTED):
            break
    print(f"Waiting for the ten release URLs in the public sitemap ({attempt + 1}).", flush=True)
    time.sleep(10)
else:
    raise RuntimeError("The expected production sitemap did not arrive.")

index = request(f"{ROOT}/astro-sitemap-index.xml")
assert index[0] == 200 and doc_path in {item.text for item in ET.fromstring(index[3]).findall(".//{*}loc")}
robots = request(f"{ROOT}/robots.txt")
assert robots[0] == 200
robot_rules = urllib.robotparser.RobotFileParser()
robot_rules.parse(robots[3].decode("utf-8").splitlines())

def audit(item):
    url = visible(item["slug"])
    code, final, headers, content = request(url)
    assert code == 200 and final == url, (item["id"], code, final)
    assert url in sitemap and robot_rules.can_fetch("Googlebot", url), item["id"]
    page = Page(content)
    assert page.canonical == [url], (item["id"], page.canonical)
    assert page.title == item["title"] + " | Vera Health Notes", (item["id"], page.title)
    assert page.meta.get("description") == [item["description"]], (item["id"], page.meta.get("description"))
    assert page.meta.get("og:url") == [url], (item["id"], page.meta.get("og:url"))
    assert page.meta.get("og:title") and page.meta.get("og:description"), item["id"]
    directives = headers.get_all("X-Robots-Tag", [])
    directives += page.meta.get("robots", []) + page.meta.get("googlebot", [])
    assert not re.search(r"\b(noindex|nofollow|none)\b", " ".join(directives), re.I), (item["id"], directives)
    articles = [node for node in page.schema if isinstance(node, dict) and node.get("@type") in ("Article", "BlogPosting")]
    assert len(articles) == 1, (item["id"], page.schema)
    article = articles[0]
    assert article["headline"] == item["title"] and article["datePublished"].startswith("2026-11-30"), article
    assert article["mainEntityOfPage"] == url or article["mainEntityOfPage"].get("@id") == url, article
    hero = [image for image in page.images if "article-hero" in image.get("class", "").split()]
    assert len(hero) == 1 and hero[0].get("alt") == item["alt"], (item["id"], hero)
    urls = {urljoin(url, hero[0]["src"]), urljoin(url, page.meta["og:image"][0])}
    for image in urls:
        assert urlsplit(image).hostname == urlsplit(ROOT).hostname, image
        assert assert_ok(image)[2].get_content_type().startswith("image/"), image
    internal = set()
    for href in page.links:
        target = urljoin(url, href)
        parsed = urlsplit(target)
        if parsed.scheme != "https" or parsed.hostname != urlsplit(ROOT).hostname:
            continue
        if href.startswith("#") and parsed.fragment:
            assert parsed.fragment in page.ids, (item["id"], href)
        internal.add(urldefrag(target)[0])
    print(f"PASS {item['id']} HTTP 200 | sitemap | canonical | metadata | Article JSON-LD | {len(urls)} images | robots | local anchors", flush=True)
    return internal

with ThreadPoolExecutor(max_workers=5) as executor:
    links = set().union(*executor.map(audit, EXPECTED))
    list(executor.map(assert_ok, sorted(links)))
    for slug, response in zip(RETIRED, executor.map(lambda key: request(visible(key)), RETIRED)):
        assert visible(slug) not in sitemap and response[0] in (404, 410), (slug, response[0])
        print(f"PASS archived {slug}: HTTP {response[0]}, absent from sitemap", flush=True)
print(f"Verified {len(EXPECTED)} public articles, {len(links)} distinct internal destinations and {len(RETIRED)} archived routes. Sitemap contains {len(sitemap)} URLs.")
