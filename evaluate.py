"""Compares four ways to order the internships in labels.csv.

The postings are fetched live, so results change when companies change their job boards.
Ties are counted as if they were in random order.
"""
import csv

import radar

labels = {r["id"]: int(r["relevant"])
          for r in csv.DictReader((radar.HERE / "labels.csv").open())}
jobs = radar.fetch_all()
interns = [j for j in jobs if j["id"] in labels]
relevant = sum(labels[j["id"]] for j in interns)
ranked = radar.rank(interns, jobs, (radar.HERE / "profile.txt").read_text())


def expected_hits(key, size):
    """Relevant postings in the first places, ties shared out evenly."""
    groups = {}
    for job in interns:
        groups.setdefault(key(job), []).append(labels[job["id"]])
    hits, left = 0, size
    for value in sorted(groups):
        group = groups[value]
        hits += sum(group) * min(1, left / len(group))
        left -= min(left, len(group))
    return hits


print(f"{len(jobs)} postings, {len(interns)} labelled internships, {relevant} relevant\n")
print(f"{'Order':<22}{'Top 10':>8}{'Top ' + str(relevant):>8}")
for name, key in [
    ("Random", lambda j: 0),
    ("Title keywords only", lambda j: not j["keyword"]),
    ("Text similarity only", lambda j: -j["score"]),
    ("Both combined", lambda j: (not j["keyword"], -j["score"])),
]:
    print(f"{name:<22}{expected_hits(key, 10):>8.1f}{expected_hits(key, relevant):>8.1f}")

print()
for place, job in enumerate(ranked, 1):
    print(f"{place:>2} {'yes' if labels[job['id']] else ' no'} {job['score']:.2f} "
          f"{job['company']:<13}{job['title'][:70]}")
