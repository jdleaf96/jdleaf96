"""README.md의 최근 글 목록을 블로그 RSS로 갱신한다."""
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

SITE = "https://jdleaf.com/"
COUNT = 5
README = Path(__file__).resolve().parent.parent / "README.md"
START, END = "<!-- posts:start -->", "<!-- posts:end -->"
KST = timezone(timedelta(hours=9))


def fetch():
    req = urllib.request.Request(SITE + "rss.xml", headers={"User-Agent": "profile-readme-updater"})
    with urllib.request.urlopen(req, timeout=30) as res:
        return res.read()


def recent_posts(xml):
    posts = []
    for item in ET.fromstring(xml).iter("item"):
        title = " ".join((item.findtext("title") or "").split())
        link = (item.findtext("link") or "").strip()
        date = item.findtext("pubDate")
        if title and date and re.fullmatch(re.escape(SITE) + r"[^\s()<>]*", link):
            posts.append((parsedate_to_datetime(date), title, link))
    return sorted(posts, reverse=True)[:COUNT]


def render(posts):
    lines = []
    for date, title, link in posts:
        title = re.sub(r"([\\`*_\[\]<>])", r"\\\1", title)
        lines.append(f"- [{title}]({link}) · {date.astimezone(KST):%Y-%m-%d}")
    return "\n".join(lines)


def main():
    posts = recent_posts(fetch())
    if not posts:
        raise SystemExit("RSS에서 글을 찾지 못해 README를 그대로 둡니다.")
    text = README.read_text(encoding="utf-8")
    head, rest = text.split(START, 1)
    tail = rest.split(END, 1)[1]
    README.write_text(f"{head}{START}\n{render(posts)}\n{END}{tail}", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
