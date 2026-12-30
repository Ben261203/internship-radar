# Internship Radar

Final project for the Building AI course (Building AI course project)

## Summary

Internship Radar reads the public job boards of companies you choose, picks out the internships and puts the ones that fit you first. It remembers what it has shown, so each new run only lists new openings. A working demo in Python is included.

![From 2,216 postings to 47 internships, with the ten best matches on top](overview.svg)

## Background

Anyone who looks for an internship has to watch many careers pages, because every company has its own and openings appear at any time. Checking the pages by hand is dull, and a missed week can mean a missed deadline.

Internships are also hard to spot among all the other jobs. On 30 December 2026 the demo ran on twelve example companies. They had 2,216 open positions, and only 47 of them (2.1%) were internships or working student jobs.

The project deals with three problems.

* Openings are spread over many websites.
* Most postings on a careers page are not internships.
* Titles can hide a good match. "Performance | Internship" at AlixPartners is a consulting job, but a search for "consulting" in the title does not find it.

## How is it used?

You describe the internship you want in `profile.txt` and list the companies in `boards.txt`. Both files come with example entries, here a search for consulting and strategy. Then you run one command. Python 3.9 or newer is enough, there is nothing to install.

```
python3 radar.py
python3 radar.py --where London,Paris
```

The result is a table in `report.md` with a link to each posting and the words it shares with your profile, so you can see why something is on the list. Titles with a keyword come first. These are the first three rows of the run for London and Paris.

| Match | Company | Position | Place |
| ----- | ------- | -------- | ----- |
| 0.08 | Celonis | Intern AI & Management Consulting (Value Engineering) | Paris |
| 0.13 | AlixPartners | Eight Week MBA Internship, London 2027 | London |
| 0.10 | AlixPartners | Performance Internship | Paris |

The users are students, and a university career service could run it for a whole class. Recruiters are affected too. They may get applications sooner, and postings with unusual wording may end up lower on the list than they deserve.

## Data sources and AI methods

The postings come from the [Greenhouse Job Board API](https://developers.greenhouse.io/job-board.html), which companies use to publish their openings. Reading it needs no account. The demo stores only the IDs of postings it has shown and collects no data about people.

| Step | Method |
| ---- | ------ |
| Find internships | Search pattern for English and German job titles |
| Compare a posting with the profile | TF-IDF and cosine similarity |
| Sort | Titles with "consult" or "strateg" first, then by similarity |

TF-IDF gives a high weight to words that are rare across all 2,216 postings and almost none to words that appear everywhere. Cosine similarity then measures how close a posting is to the profile. Both are written out in `radar.py` without a machine learning library.

The order was tested with 47 internships. Each was labelled as relevant or not from its title before the first ranking was made, and 15 were relevant.

| Order | Relevant in top 10 | Relevant in top 15 |
| ----- | ------------------ | ------------------ |
| Random | 3.2 | 4.8 |
| Title keywords only | 8.4 | 9.3 |
| Text similarity only | 8.0 | 10.0 |
| Both combined | 10.0 | 11.0 |

Text similarity alone was about as good as a plain keyword search. The two make different mistakes, though. The keywords found 8 of the 15 relevant postings, and similarity moved three of the other seven up to places 9 to 11. You can repeat the test with `python3 evaluate.py`, but the numbers will change as companies update their job boards.

## Challenges

* The test is small. The combined order was chosen after seeing the results on the same 47 postings, so 10 out of 10 is probably too optimistic for new ones.
* The labels are based on titles, which favours the keyword search.
* It only reads companies that use Greenhouse. Many consulting firms run their own careers pages and are missing.
* TF-IDF compares words and knows nothing about their meaning. A software internship at Wolt landed on place 12 because its text shares general words with the profile. A German posting also scores low against an English profile, so the profile contains both languages.
* It cannot tell whether you meet the requirements or whether the job is any good. A low place on the list is no reason to skip a posting you like.

## What next?

* Send the list by email every Monday.
* Read more job board systems, so that more consulting firms are covered.
* Let users mark postings as interesting or not and train a naive Bayes classifier on their answers.
* Replace TF-IDF with sentence embeddings, which can match "Beratung" with "consulting", and test them on fresh labels.

The last two steps need someone with machine learning experience and a few students who are willing to label postings.

## Acknowledgments

* [Building AI](https://buildingai.elementsofai.com/) by Reaktor Innovations and the University of Helsinki, for the course and the README template
* [Greenhouse](https://developers.greenhouse.io/job-board.html) for the public job board API
* The code, the labels, the image and the first draft of this text were made with Claude Code by Anthropic
* The postings belong to the companies that published them, and none of their text is stored here
