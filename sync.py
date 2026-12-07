"""Mirror only public guides. Direct edits to public/ always deploy without Sites."""
import json
import os
import re
from pathlib import Path
from urllib.request import urlopen, Request

SITE = "https://daily-punchline-guide.brawnypig4096.chatgpt.site"
PAGES = "https://ilyapugachv.github.io/game-guides/"
PUBLIC = Path("public")
EVENT = os.environ["GITHUB_EVENT_NAME"]


def fetch(url, limit):
    with urlopen(Request(url, headers={"Accept": "application/json"}), timeout=15) as response:
        if response.geturl() != url or response.status != 200:
            raise ValueError("Unexpected guide endpoint")
        data = response.read(limit + 1)
        if len(data) > limit:
            raise ValueError("Guide response too large")
        return json.loads(data)


def validate(record):
    slug = record["slug"]
    if len(slug) > 56 or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        raise ValueError("Invalid guide ID")
    path = "/" if slug == "jokers-punchline" else "/guides/" + slug
    if record["pageURL"] != SITE + path or record["schema"] != 1 or type(record["useReserve"]) is not bool:
        raise ValueError("Invalid guide location or schema")
    if not isinstance(record["revision"], int) or record["revision"] < 1 or not record["updatedAt"]:
        raise ValueError("Missing published revision")
    text = record["content"]
    def fields(obj, limits):
        for key, limit in limits.items():
            s = obj[key]
            if not isinstance(s, str) or not s.strip() or len(s.encode("utf-16-le")) > limit * 2:
                raise ValueError("Invalid guide field " + key)
    fields(text, {"name":100, "title":100, "heading":160, "intro":2400})
    example = text["example"]
    if example != {"label":"", "question":"", "answer":""}:
        fields(example, {"label":160, "question":300, "answer":2400})
    for key, limits in [("sections", {"heading":160, "body":2400}), ("faq", {"question":300, "answer":2400})]:
        if not isinstance(text[key], list) or len(text[key]) > 12:
            raise ValueError("Invalid section count")
        for item in text[key]:
            fields(item, limits)
    return slug


local = {}
for file in PUBLIC.glob("*.json"):
    item = json.loads(file.read_text())
    if validate(item) != file.stem:
        raise ValueError("Wrong filename")
    local[file.stem] = item

# A push is the independent emergency channel, including during an outage.
if EVENT != "push":
    items = fetch(SITE + "/api/public-guides", 10_000_000)["guides"]
    if not isinstance(items, list) or not items:
        raise ValueError("No published guides. Keeping the previous version.")
    for item in items:
        slug = validate(item)
        previous = local.get(slug)
        if previous and (previous["useReserve"] or previous["revision"] > item["revision"]):
            continue
        if item["useReserve"] or (previous and previous["content"]["name"] != item["content"]["name"]):
            raise ValueError("Unexpected manual override or game name change")
        if previous != item:
            (PUBLIC / (slug + ".json")).write_text(json.dumps(item, ensure_ascii=False, indent=2) + "\n")
            local[slug] = item
    # Recover when a previous commit succeeded but its Pages deployment didn't.
    if EVENT == "schedule":
        for slug, item in local.items():
            try:
                if fetch(PAGES + slug + ".json", 512000) == item:
                    continue
            except (OSError, ValueError):
                pass
            Path(".retry-pages").touch()
            break
