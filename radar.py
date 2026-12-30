"""Internship Radar. Finds new internships on public job boards and ranks them.

Usage
  python3 radar.py                          all new internships, best match first
  python3 radar.py --where London,Paris     only these places
  python3 radar.py --all                    include postings seen in earlier runs

Needs Python 3.9 or newer and no other packages.
"""
import argparse
import html
import json
import math
import re
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
API = "https://boards-api.greenhouse.io/v1/boards/{}/jobs?content=true"
INTERNSHIP = re.compile(
    r"\bintern(ship)?s?\b|praktik|working student|werkstud", re.IGNORECASE)
KEYWORDS = re.compile(r"consult|strateg", re.IGNORECASE)
TITLE_WEIGHT = 3  # words in the title count three times


def fetch(board):
    with urllib.request.urlopen(API.format(board), timeout=60) as response:
        jobs = json.load(response)["jobs"]
    return [clean(board, job) for job in jobs]


def fetch_all():
    """Read all boards, four at a time, and skip boards that do not answer."""
    def attempt(board):
        try:
            return fetch(board)
        except (OSError, ValueError, KeyError) as error:
            print(f"Skipped {board} ({error})")
            return []
    boards = (HERE / "boards.txt").read_text().split()
    with ThreadPoolExecutor(max_workers=4) as pool:
        return [job for jobs in pool.map(attempt, boards) for job in jobs]


def clean(board, job):
    text = html.unescape(html.unescape(job["content"]))
    return {
        "id": f"{board}-{job['id']}",
        "company": board,
        "title": " ".join(job["title"].split()),
        "place": job["location"]["name"],
        "url": job["absolute_url"],
        "text": re.sub(r"<[^>]+>", " ", text),
    }


def words(text):
    return re.findall(r"[^\W\d_]{2,}", text.lower())


def job_words(job):
    return words(job["title"]) * TITLE_WEIGHT + words(job["text"])


def learn_idf(documents):
    """Rare words get a high weight, words found in every document get zero."""
    df = Counter(word for doc in documents for word in set(doc))
    return {word: math.log(len(documents) / n) for word, n in df.items()}


def vector(doc, idf):
    v = {w: (1 + math.log(n)) * idf.get(w, 0) for w, n in Counter(doc).items()}
    length = math.sqrt(sum(x * x for x in v.values())) or 1
    return {w: x / length for w, x in v.items() if x}


def cosine(a, b):
    return sum(x * b.get(w, 0) for w, x in a.items())


def rank(internships, all_jobs, profile):
    """Titles with a keyword come first, text similarity sorts both groups."""
    idf = learn_idf([job_words(job) for job in all_jobs])
    target = vector(words(profile), idf)
    for job in internships:
        v = vector(job_words(job), idf)
        job["score"] = cosine(target, v)
        shared = sorted(set(target) & set(v), key=lambda w: -target[w] * v[w])
        job["why"] = shared[:4]
        job["keyword"] = bool(KEYWORDS.search(job["title"]))
    return sorted(internships, key=lambda job: (not job["keyword"], -job["score"]))


def main():
    parser = argparse.ArgumentParser(description="Find and rank new internships.")
    parser.add_argument("--where", default="", help="places, separated by commas")
    parser.add_argument("--all", action="store_true", help="include seen postings")
    args = parser.parse_args()

    all_jobs = fetch_all()
    internships = [job for job in all_jobs if INTERNSHIP.search(job["title"])]
    seen_file = HERE / "seen.json"
    seen = set(json.loads(seen_file.read_text())) if seen_file.exists() else set()
    ranked = rank(internships, all_jobs, (HERE / "profile.txt").read_text())

    places = [p.strip().lower() for p in args.where.split(",") if p.strip()]
    show = [job for job in ranked
            if (args.all or job["id"] not in seen)
            and (not places or any(p in job["place"].lower() for p in places))]

    lines = [f"# Internship Radar, {date.today()}", "",
             f"{len(all_jobs)} postings read, {len(internships)} internships, "
             f"{len(show)} shown.", "",
             "| Match | Company | Position | Place | Shared words |",
             "|---|---|---|---|---|"]
    for job in show:
        title = job["title"].replace("|", "/")
        lines.append(f"| {job['score']:.2f} | {job['company']} | [{title}]({job['url']}) "
                     f"| {job['place']} | {', '.join(job['why'])} |")
    (HERE / "report.md").write_text("\n".join(lines) + "\n")
    # Only postings that were shown count as seen, so a place filter hides nothing for good.
    seen_file.write_text(json.dumps(sorted(seen | {job["id"] for job in show})))
    print("\n".join(lines[2:3] + lines[4:16]))
    print("\nFull list in report.md")


if __name__ == "__main__":
    main()
