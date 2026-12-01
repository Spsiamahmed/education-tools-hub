#!/usr/bin/env python3
"""Education Tools Hub — generated-page tests.
Runs build.py, then checks every generated page:
  - exists, unique <title> (<=60 chars), canonical, valid JSON-LD
  - sitemap.xml lists all 19 URLs, robots.txt references the sitemap
  - no emoji anywhere, no fake-claim phrases, lang="bn", footer credit present
Run: python3 tests/test_pages.py
"""
import json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://education-tools-hub.netlify.app"
EXPECTED_SLUGS = ["", "cgpa-calculator", "ssc-gpa-calculator", "hsc-gpa-calculator",
    "iub-cgpa-calculator", "ewu-cgpa-calculator", "nsu-cgpa-calculator",
    "brac-cgpa-calculator", "aiub-cgpa-calculator", "uiu-cgpa-calculator",
    "du-cgpa-calculator", "private-university-cgpa-calculator", "ugc-cgpa-calculator",
    "cgpa-to-percentage-calculator", "percentage-to-cgpa-calculator",
    "semester-gpa-calculator", "target-cgpa-calculator", "grading-scale", "developer"]

fails, passes = [], 0
def check(name, cond, detail=""):
    global passes
    if cond:
        passes += 1
        print("PASS:", name)
    else:
        fails.append(name)
        print("FAIL:", name, "-", detail)

r = subprocess.run([sys.executable, os.path.join(ROOT, "build.py")],
                   capture_output=True, text=True)
check("build.py runs clean", r.returncode == 0, r.stderr[-500:])

titles = []
for slug in EXPECTED_SLUGS:
    path = os.path.join(ROOT, slug, "index.html") if slug else os.path.join(ROOT, "index.html")
    check(f"page exists: /{slug or '(home)'}", os.path.exists(path))
    if not os.path.exists(path):
        continue
    src = open(path, encoding="utf-8").read()
    m = re.search(r"<title>(.*?)</title>", src)
    check(f"title present: /{slug or '(home)'}", bool(m))
    if m:
        titles.append(m.group(1))
        check(f"title <=60 chars: /{slug or '(home)'} ({len(m.group(1))})",
              len(m.group(1)) <= 60, m.group(1))
    url = BASE + "/" if not slug else BASE + "/" + slug + "/"
    check(f"canonical correct: /{slug or '(home)'}",
          f'<link rel="canonical" href="{url}">' in src)
    check(f"lang=bn: /{slug or '(home)'}", '<html lang="bn">' in src)
    check(f"footer Nlith credit: /{slug or '(home)'}",
          "Project by" in src and "https://nlith-agency.netlify.app/" in src)
    check(f"no emoji: /{slug or '(home)'}",
          not re.search(r"[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF]", src),
          "emoji found")
    check(f"no fake claims: /{slug or '(home)'}",
          not re.search(r"10,000\+|1247 ratings|4\.8/5|#1|#2|১ নম্বরে|২ নম্বরে|গ্যারান্টি", src),
          "fake-claim phrase found")
    # JSON-LD blocks parse
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', src, re.S)
    check(f"JSON-LD present: /{slug or '(home)'}", len(blocks) >= 1)
    for b in blocks:
        try:
            json.loads(b)
            check(f"JSON-LD valid: /{slug or '(home)'}", True)
        except json.JSONDecodeError as e:
            check(f"JSON-LD valid: /{slug or '(home)'}", False, str(e))
    check(f"calc.js linked: /{slug or '(home)'}", "/assets/js/calc.js" in src)

check("all titles unique", len(titles) == len(set(titles)),
      f"{len(titles)} titles, {len(set(titles))} unique")

# 4th-subject fail rule corrected: F in 4th = 0 bonus, NOT overall fail
wrong_claims = ["মূল বা ৪র্থ) ফেল", "যেকোনো একটি বিষয়ে ফেল (F) করলে সামগ্রিক ফলাফল F হয়"]
all_src = ""
for slug in ["ssc-gpa-calculator", "hsc-gpa-calculator", "grading-scale"]:
    all_src += open(os.path.join(ROOT, slug, "index.html"), encoding="utf-8").read()
check("no wrong 4th-subject fail claim remains",
      not any(w in all_src for w in wrong_claims))
check("corrected 4th-subject fail rule present",
      "৪র্থ বিষয়ে ফেল করলে বোনাস শূন্য হয়" in all_src)

sitemap = open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read()
for slug in EXPECTED_SLUGS:
    url = BASE + "/" if not slug else BASE + "/" + slug + "/"
    check(f"sitemap lists {url}", f"<loc>{url}</loc>" in sitemap)
check("sitemap has 19 urls", sitemap.count("<url>") == 19, str(sitemap.count("<url>")))

robots = open(os.path.join(ROOT, "robots.txt"), encoding="utf-8").read()
check("robots.txt has sitemap", f"Sitemap: {BASE}/sitemap.xml" in robots)

# shared assets exist
check("style.css exists", os.path.exists(os.path.join(ROOT, "assets/css/style.css")))
check("calc.js exists", os.path.exists(os.path.join(ROOT, "assets/js/calc.js")))
check("calc.js has no emoji", not re.search(
    r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", open(os.path.join(ROOT, "assets/js/calc.js"), encoding="utf-8").read()))

print(f"\n{passes} page checks passed, {len(fails)} failed")
if fails:
    print("FAILED:", fails)
    sys.exit(1)
