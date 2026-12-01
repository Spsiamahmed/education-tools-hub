#!/usr/bin/env python3
"""Education Tools Hub — multi-page static SEO site generator.
Generates every HTML page + sitemap.xml + robots.txt from one template
and a page registry. Run: python3 build.py
Base URL: https://education-tools-hub.netlify.app
"""
import os, json, html

BASE = "https://education-tools-hub.netlify.app"
OUT = os.path.dirname(os.path.abspath(__file__))
KEYWORDS = "SP Siam Ahmed project, sp siam ahmed, md siam, md siam project, nlith agency"
SITE_NAME = "এডুকেশন টুলস হাব"
SITE_NAME_EN = "Education Tools Hub"

# ---------- inline SVG icons (no emoji anywhere) ----------
def ico(name):
    paths = {
        "calc": '<rect x="5" y="3" width="14" height="18" rx="2"/><line x1="9" y1="7" x2="15" y2="7"/><line x1="9" y1="12" x2="9" y2="12"/><line x1="12" y1="12" x2="12" y2="12"/><line x1="15" y1="12" x2="15" y2="12"/><line x1="9" y1="16" x2="9" y2="16"/><line x1="12" y1="16" x2="12" y2="16"/><line x1="15" y1="16" x2="15" y2="16"/>',
        "book": '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>',
        "cap": '<path d="M22 10L12 5 2 10l10 5 10-5z"/><path d="M6 12v5c0 1.5 2.7 3 6 3s6-1.5 6-3v-5"/>',
        "chart": '<line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/>',
        "percent": '<line x1="19" y1="5" x2="5" y2="19"/><circle cx="6.5" cy="6.5" r="2.5"/><circle cx="17.5" cy="17.5" r="2.5"/>',
        "target": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
        "scale": '<path d="M12 3v18"/><path d="M5 7h14"/><path d="M5 7l-3 7a3.5 3.5 0 0 0 6 0L5 7z"/><path d="M19 7l-3 7a3.5 3.5 0 0 0 6 0l-3-7z"/>',
        "building": '<path d="M3 21h18"/><path d="M5 21V7l7-4 7 4v14"/><path d="M9 9h.01M9 12h.01M9 15h.01M15 9h.01M15 12h.01M15 15h.01"/>',
        "user": '<path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
        "home": '<path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/>',
        "check": '<polyline points="20 6 9 17 4 12"/>',
        "search": '<circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>',
    }
    return ('<svg class="svg-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
            paths.get(name, paths["calc"]) + '</svg>')

# ---------- SSC subject lists (EXACTLY as in ~/workspace/ssc-gpa-calculator/js/script.js) ----------
SSC_PRESETS = {
    "science": [
        ("Bangla 1st Paper (বাংলা ১ম পত্র)", False),
        ("Bangla 2nd Paper (বাংলা ২য় পত্র)", False),
        ("English 1st Paper", False),
        ("English 2nd Paper", False),
        ("Mathematics (গণিত)", False),
        ("Physics (পদার্থবিজ্ঞান)", False),
        ("Chemistry (রসায়ন)", False),
        ("Biology (জীববিজ্ঞান)", False),
        ("Bangladesh & Global Studies (বাংলাদেশ ও বিশ্বপরিচয়)", False),
        ("Religion & Moral Education (ধর্ম ও নৈতিক শিক্ষা)", False),
        ("Information & Communication Technology (তথ্য ও যোগাযোগ প্রযুক্তি)", False),
        ("Higher Mathematics (উচ্চতর গণিত)", True),
    ],
    "business": [
        ("Bangla 1st Paper (বাংলা ১ম পত্র)", False),
        ("Bangla 2nd Paper (বাংলা ২য় পত্র)", False),
        ("English 1st Paper", False),
        ("English 2nd Paper", False),
        ("Mathematics (গণিত)", False),
        ("Accounting (হিসাববিজ্ঞান)", False),
        ("Finance & Banking (ফিন্যান্স ও ব্যাংকিং)", False),
        ("Business Entrepreneurship (ব্যবসায় উদ্যোগ)", False),
        ("Bangladesh & Global Studies (বাংলাদেশ ও বিশ্বপরিচয়)", False),
        ("Religion & Moral Education (ধর্ম ও নৈতিক শিক্ষা)", False),
        ("Information & Communication Technology (তথ্য ও যোগাযোগ প্রযুক্তি)", False),
        ("Agriculture Studies (কৃষিশিক্ষা)", True),
    ],
    "humanities": [
        ("Bangla 1st Paper (বাংলা ১ম পত্র)", False),
        ("Bangla 2nd Paper (বাংলা ২য় পত্র)", False),
        ("English 1st Paper", False),
        ("English 2nd Paper", False),
        ("Mathematics (গণিত)", False),
        ("History of Bangladesh & World Civilization (বাংলাদেশের ইতিহাস ও বিশ্বসভ্যতা)", False),
        ("Geography & Environment (ভূগোল ও পরিবেশ)", False),
        ("Civics & Citizenship (পৌরনীতি ও নাগরিকতা)", False),
        ("Economics (অর্থনীতি)", False),
        ("Religion & Moral Education (ধর্ম ও নৈতিক শিক্ষা)", False),
        ("Information & Communication Technology (তথ্য ও যোগাযোগ প্রযুক্তি)", False),
        ("Agriculture Studies (কৃষিশিক্ষা)", True),
    ],
}

# ---------- HSC subject lists (standard lists — editable in the calculator) ----------
HSC_PRESETS = {
    "science": [
        ("Bangla 1st Paper (বাংলা ১ম পত্র)", False),
        ("Bangla 2nd Paper (বাংলা ২য় পত্র)", False),
        ("English 1st Paper", False),
        ("English 2nd Paper", False),
        ("Information & Communication Technology (তথ্য ও যোগাযোগ প্রযুক্তি)", False),
        ("Physics 1st Paper (পদার্থবিজ্ঞান ১ম পত্র)", False),
        ("Physics 2nd Paper (পদার্থবিজ্ঞান ২য় পত্র)", False),
        ("Chemistry 1st Paper (রসায়ন ১ম পত্র)", False),
        ("Chemistry 2nd Paper (রসায়ন ২য় পত্র)", False),
        ("Biology 1st Paper (জীববিজ্ঞান ১ম পত্র)", False),
        ("Biology 2nd Paper (জীববিজ্ঞান ২য় পত্র)", False),
        ("Higher Mathematics 1st Paper (উচ্চতর গণিত ১ম পত্র)", True),
        ("Higher Mathematics 2nd Paper (উচ্চতর গণিত ২য় পত্র)", True),
    ],
    "business": [
        ("Bangla 1st Paper (বাংলা ১ম পত্র)", False),
        ("Bangla 2nd Paper (বাংলা ২য় পত্র)", False),
        ("English 1st Paper", False),
        ("English 2nd Paper", False),
        ("Information & Communication Technology (তথ্য ও যোগাযোগ প্রযুক্তি)", False),
        ("Accounting 1st Paper (হিসাববিজ্ঞান ১ম পত্র)", False),
        ("Accounting 2nd Paper (হিসাববিজ্ঞান ২য় পত্র)", False),
        ("Finance & Banking 1st Paper (ফিন্যান্স ও ব্যাংকিং ১ম পত্র)", False),
        ("Finance & Banking 2nd Paper (ফিন্যান্স ও ব্যাংকিং ২য় পত্র)", False),
        ("Business Organization & Management 1st Paper (ব্যবসায় সংগঠন ও ব্যবস্থাপনা ১ম পত্র)", False),
        ("Business Organization & Management 2nd Paper (ব্যবসায় সংগঠন ও ব্যবস্থাপনা ২য় পত্র)", False),
        ("Marketing 1st Paper (বিপণন ১ম পত্র)", True),
        ("Marketing 2nd Paper (বিপণন ২য় পত্র)", True),
    ],
    "humanities": [
        ("Bangla 1st Paper (বাংলা ১ম পত্র)", False),
        ("Bangla 2nd Paper (বাংলা ২য় পত্র)", False),
        ("English 1st Paper", False),
        ("English 2nd Paper", False),
        ("Information & Communication Technology (তথ্য ও যোগাযোগ প্রযুক্তি)", False),
        ("History 1st Paper (ইতিহাস ১ম পত্র)", False),
        ("History 2nd Paper (ইতিহাস ২য় পত্র)", False),
        ("Civics & Good Governance 1st Paper (পৌরনীতি ও সুশাসন ১ম পত্র)", False),
        ("Civics & Good Governance 2nd Paper (পৌরনীতি ও সুশাসন ২য় পত্র)", False),
        ("Economics 1st Paper (অর্থনীতি ১ম পত্র)", False),
        ("Economics 2nd Paper (অর্থনীতি ২য় পত্র)", False),
        ("Geography 1st Paper (ভূগোল ১ম পত্র)", True),
        ("Geography 2nd Paper (ভূগোল ২য় পত্র)", True),
    ],
}

UGC_TABLE = [
    ("A+", "4.00", "80–100"), ("A", "3.75", "75–79"), ("A-", "3.50", "70–74"),
    ("B+", "3.25", "65–69"), ("B", "3.00", "60–64"), ("B-", "2.75", "55–59"),
    ("C+", "2.50", "50–54"), ("C", "2.25", "45–49"), ("D", "2.00", "40–44"),
    ("F", "0.00", "0–39"),
]
GPA5_TABLE = [
    ("A+", "5.00", "80–100"), ("A", "4.00", "70–79"), ("A-", "3.50", "60–69"),
    ("B", "3.00", "50–59"), ("C", "2.00", "40–49"), ("D", "1.00", "33–39"),
    ("F", "0.00", "0–32"),
]

def grade_table(rows, title):
    tr = "".join("<tr><td><strong>%s</strong></td><td>%s</td><td>%s</td></tr>" % r for r in rows)
    return ('<table class="grade-table"><caption style="text-align:left;font-weight:700;padding-bottom:8px">%s</caption>'
            '<thead><tr><th>গ্রেড</th><th>গ্রেড পয়েন্ট</th><th>নম্বরের সীমা</th></tr></thead><tbody>%s</tbody></table>') % (title, tr)

# ---------- page registry ----------
# kind: home | cgpa | gpa5 | uni | convert4 | convert5 | semester | target | grading | developer
PAGES = [
    dict(slug="", kind="home",
         title="এডুকেশন টুলস হাব | CGPA GPA Calculator BD",
         h1="এডুকেশন টুলস হাব", en="Education Tools Hub — CGPA & GPA Calculators for Bangladesh",
         desc="বাংলাদেশের শিক্ষার্থীদের জন্য বিনামূল্যে CGPA ও GPA ক্যালকুলেটর — UGC ৪.০০ স্কেল, SSC ও HSC ৫.০০ স্কেল, ভার্সিটি-ভিত্তিক CGPA, শতকরা রূপান্তর ও টার্গেট CGPA।",
         kw="cgpa calculator, gpa calculator, education tools hub, ssc gpa calculator, hsc gpa calculator, cgpa calculator bd",
         icon="home",
         faqs=[
            ("এই সাইটের ক্যালকুলেটরগুলো কি বিনামূল্যে?", "হ্যাঁ, সব ক্যালকুলেটর সম্পূর্ণ বিনামূল্যে। কোনো রেজিস্ট্রেশন লাগে না, আপনার দেওয়া তথ্য শুধু আপনার ব্রাউজারেই থাকে — সার্ভারে পাঠানো হয় না।"),
            ("CGPA আর GPA-র মধ্যে পার্থক্য কী?", "GPA এক সেমিস্টার বা এক পরীক্ষার গড় ফল; CGPA হলো সব সেমিস্টার মিলিয়ে মোট গড়। বিশ্ববিদ্যালয়ে ৪.০০ স্কেলে CGPA হিসাব হয়, আর SSC/HSC-তে ৫.০০ স্কেলে GPA হিসাব হয়।"),
            ("কোন স্কেলে হিসাব করবো?", "বিশ্ববিদ্যালয়ের জন্য UGC-র ৪.০০ স্কেল (A+ = ৪.০০), আর SSC/HSC-র জন্য ৫.০০ স্কেল (A+ = ৫.০০)। প্রতিটি ক্যালকুলেটর পেজে সংশ্লিষ্ট স্কেলের টেবিল দেওয়া আছে।"),
            ("ভার্সিটি-ভিত্তিক পেজগুলো কি আলাদা স্কেল ব্যবহার করে?", "না — সব ভার্সিটি পেজ UGC-র মানসম্মত ৪.০০ স্কেলেই হিসাব করে। চূড়ান্ত ফলাফলের জন্য আপনার বিশ্ববিদ্যালয়ের রেজিস্ট্রার বা বিভাগের নিয়ম মিলিয়ে নিন।"),
         ]),
    dict(slug="cgpa-calculator", kind="cgpa",
         title="CGPA Calculator BD | UGC 4.00 Scale",
         h1="CGPA ক্যালকুলেটর", en="CGPA Calculator — UGC 4.00 Scale",
         desc="বাংলাদেশের বিশ্ববিদ্যালয়ের জন্য CGPA ক্যালকুলেটর — UGC ৪.০০ স্কেলে বিষয়ভিত্তিক ক্রেডিট ও গ্রেড দিয়ে সেমিস্টার GPA ও মোট CGPA হিসাব করুন।",
         kw="cgpa calculator, cgpa calculator bd, ugc cgpa calculator, university cgpa calculator, semester cgpa calculator",
         icon="calc",
         faqs=[
            ("CGPA কীভাবে হিসাব করা হয়?", "CGPA = Σ(ক্রেডিট × গ্রেড পয়েন্ট) ÷ Σ(ক্রেডিট)। প্রতিটি বিষয়ের ক্রেডিটকে তার গ্রেড পয়েন্ট দিয়ে গুণ করে যোগ করুন, তারপর মোট ক্রেডিট দিয়ে ভাগ করুন।"),
            ("UGC গ্রেডিং স্কেল কী?", "A+ = ৪.০০ (৮০–১০০), A = ৩.৭৫ (৭৫–৭৯), A- = ৩.৫০ (৭০–৭৪), B+ = ৩.২৫ (৬৫–৬৯), B = ৩.০০ (৬০–৬৪), B- = ২.৭৫ (৫৫–৫৯), C+ = ২.৫০ (৫০–৫৪), C = ২.২৫ (৪৫–৪৯), D = ২.০০ (৪০–৪৪), F = ০.০০ (০–৩৯)।"),
            ("একটি বিষয়ে F থাকলে কী হয়?", "কোনো বিষয়ে F থাকলে সেই সেমিস্টারের ফলাফল F ধরা হয়। এই ক্যালকুলেটর F থাকলে স্পষ্ট সতর্কতা দেখায় — চুপচাপ গড় করে দেয় না।"),
            ("একাধিক সেমিস্টারের CGPA কীভাবে বের করবো?", "নিচের Overall CGPA অংশে প্রতিটি সেমিস্টারের GPA ও মোট ক্রেডিট দিন — সব সেমিস্টার মিলিয়ে মোট CGPA বের হবে।"),
         ]),
    dict(slug="ssc-gpa-calculator", kind="gpa5", level="ssc",
         title="SSC GPA Calculator BD",
         h1="SSC GPA ক্যালকুলেটর", en="SSC GPA Calculator — 5.00 Scale",
         desc="বাংলাদেশের SSC পরীক্ষার GPA হিসাব করুন ৫.০০ স্কেলে — Science, Business Studies ও Humanities গ্রুপ, ৪র্থ বিষয়ের বোনাসসহ।",
         kw="ssc gpa calculator, ssc gpa calculator bd, এসএসসি জিপিএ ক্যালকুলেটর, ssc 4th subject gpa, ssc result gpa calculator",
         icon="book",
         faqs=[
            ("SSC GPA কীভাবে হিসাব করা হয়?", "GPA = (মূল বিষয়গুলোর গ্রেড পয়েন্টের যোগফল + ৪র্থ বিষয়ের বোনাস) ÷ মূল বিষয়ের সংখ্যা। ৪র্থ বিষয়ের বোনাস = (৪র্থ বিষয়ের গ্রেড পয়েন্ট − ২.০০), যখন গ্রেড পয়েন্ট ২.০০-এর বেশি হয়। চূড়ান্ত GPA কখনো ৫.০০-এর বেশি হয় না।"),
            ("৪র্থ বিষয়ের বোনাস কী?", "ঐচ্ছিক (৪র্থ) বিষয়ে ২.০০-এর বেশি গ্রেড পয়েন্ট পেলে অতিরিক্ত অংশ বোনাস হিসেবে যোগ হয়। যেমন ৪র্থ বিষয়ে A+ (৫.০০) পেলে বোনাস ৩.০০, A (৪.০০) পেলে ২.০০, A- (৩.৫০) পেলে ১.৫০।"),
            ("কোনো বিষয়ে ফেল করলে কী হয়?", "যেকোনো একটি মূল বিষয়ে ফেল (F) করলে সামগ্রিক ফলাফল F হয়। ৪র্থ বিষয়ে ফেল করলে বোনাস শূন্য হয়, কিন্তু মূল বিষয়গুলো পাস থাকলে ফলাফল F হয় না। প্রতিটি মূল বিষয় আলাদাভাবে পাস করতে হয়।"),
            ("নম্বর দিয়ে কি GPA বের করা যায়?", "হ্যাঁ। প্রতিটি বিষয়ে নম্বর (০–১০০) দিলে ক্যালকুলেটর অফিশিয়াল স্কেলে গ্রেডে রূপান্তর করে: ৮০+ = A+, ৭০–৭৯ = A, ৬০–৬৯ = A-, ৫০–৫৯ = B, ৪০–৪৯ = C, ৩৩–৩৯ = D, ৩২-এর নিচে = F।"),
         ]),
    dict(slug="hsc-gpa-calculator", kind="gpa5", level="hsc",
         title="HSC GPA Calculator BD",
         h1="HSC GPA ক্যালকুলেটর", en="HSC GPA Calculator — 5.00 Scale",
         desc="বাংলাদেশের HSC পরীক্ষার GPA হিসাব করুন ৫.০০ স্কেলে — Science, Business Studies ও Humanities গ্রুপ, ৪র্থ বিষয়ের বোনাসসহ।",
         kw="hsc gpa calculator, hsc gpa calculator bd, এইচএসসি জিপিএ ক্যালকুলেটর, hsc 4th subject gpa, hsc result gpa calculator",
         icon="book",
         faqs=[
            ("HSC GPA কীভাবে হিসাব করা হয়?", "GPA = (মূল বিষয়গুলোর গ্রেড পয়েন্টের যোগফল + ৪র্থ বিষয়ের বোনাস) ÷ মূল বিষয়ের সংখ্যা। ৪র্থ বিষয়ের প্রতিটি পত্রের গ্রেড পয়েন্ট ২.০০-এর বেশি হলে অতিরিক্ত অংশ বোনাস হিসেবে যোগ হয়। চূড়ান্ত GPA কখনো ৫.০০-এর বেশি হয় না।"),
            ("HSC-তে ৪র্থ বিষয়ের বোনাস কীভাবে ধরা হয়?", "৪র্থ বিষয়ের দুটি পত্রের প্রতিটিতে গ্রেড পয়েন্ট ২.০০-এর বেশি হলে অতিরিক্ত অংশ বোনাস হিসেবে যোগ হয়। যেমন একটি পত্রে A+ (৫.০০) হলে বোনাস ৩.০০।"),
            ("কোনো বিষয়ে ফেল করলে কী হয়?", "যেকোনো একটি মূল বিষয়ে ফেল (F) করলে সামগ্রিক ফলাফল F হয়। ৪র্থ বিষয়ে ফেল করলে বোনাস শূন্য হয়, কিন্তু মূল বিষয়গুলো পাস থাকলে ফলাফল F হয় না। প্রতিটি মূল বিষয় আলাদাভাবে পাস করতে হয়।"),
            ("বিষয়ের তালিকা আমার সঙ্গে না মিললে কী করবো?", "তালিকাটি মানসম্মত বিষয় তালিকা — প্রয়োজনে যেকোনো বিষয় যোগ, বাদ বা নাম বদলে নিতে পারবেন। গ্রেডের ঘরে নম্বর, গ্রেড বা সরাসরি পয়েন্ট — যেকোনোভাবে দিতে পারবেন।"),
         ]),
    dict(slug="iub-cgpa-calculator", kind="uni", uni="IUB", uni_full="Independent University, Bangladesh",
         intro="Independent University, Bangladesh (IUB) — ঢাকার একটি বেসরকারি বিশ্ববিদ্যালয়।",
         title="IUB CGPA Calculator BD",
         h1="IUB CGPA ক্যালকুলেটর", en="IUB CGPA Calculator — Independent University, Bangladesh",
         desc="IUB (Independent University, Bangladesh) শিক্ষার্থীদের জন্য CGPA ক্যালকুলেটর — UGC ৪.০০ স্কেলে ক্রেডিট ও গ্রেড দিয়ে CGPA হিসাব করুন।",
         kw="iub cgpa calculator, iub cgpa calculator bd, independent university cgpa, iub gpa calculator",
         icon="building",
         faqs=[
            ("IUB CGPA কীভাবে হিসাব করা হয়?", "IUB CGPA হিসাব হয় UGC-র মানসম্মত ৪.০০ স্কেলে: CGPA = Σ(ক্রেডিট × গ্রেড পয়েন্ট) ÷ Σ(ক্রেডিট)। প্রতিটি কোর্সের ক্রেডিট ও গ্রেড দিন — ক্যালকুলেটর মোট CGPA বের করে দেবে।"),
            ("IUB-র গ্রেডিং স্কেল কি আলাদা?", "এই ক্যালকুলেটর UGC-র মানসম্মত ৪.০০ স্কেল ব্যবহার করে (A+ = ৪.০০, A = ৩.৭৫, A- = ৩.৫০)। চূড়ান্ত ফলাফলের জন্য IUB-র রেজিস্ট্রার বা বিভাগের নিয়ম মিলিয়ে নিন।"),
            ("একাধিক সেমিস্টারের CGPA কীভাবে বের করবো?", "মূল CGPA ক্যালকুলেটর পেজে Overall CGPA অংশে প্রতিটি সেমিস্টারের GPA ও ক্রেডিট দিন — সব সেমিস্টার মিলিয়ে মোট CGPA পাবেন।"),
         ]),
    dict(slug="ewu-cgpa-calculator", kind="uni", uni="EWU", uni_full="East West University",
         intro="East West University (EWU) — ঢাকার একটি বেসরকারি বিশ্ববিদ্যালয়।",
         title="EWU CGPA Calculator BD",
         h1="EWU CGPA ক্যালকুলেটর", en="EWU CGPA Calculator — East West University",
         desc="EWU (East West University) শিক্ষার্থীদের জন্য CGPA ক্যালকুলেটর — UGC ৪.০০ স্কেলে ক্রেডিট ও গ্রেড দিয়ে CGPA হিসাব করুন।",
         kw="ewu cgpa calculator, ewu cgpa calculator bd, east west university cgpa, ewu gpa calculator",
         icon="building",
         faqs=[
            ("EWU CGPA কীভাবে হিসাব করা হয়?", "EWU CGPA হিসাব হয় UGC-র মানসম্মত ৪.০০ স্কেলে: CGPA = Σ(ক্রেডিট × গ্রেড পয়েন্ট) ÷ Σ(ক্রেডিট)। প্রতিটি কোর্সের ক্রেডিট ও গ্রেড দিন।"),
            ("EWU-র গ্রেডিং স্কেল কি আলাদা?", "এই ক্যালকুলেটর UGC-র মানসম্মত ৪.০০ স্কেল ব্যবহার করে (A+ = ৪.০০, A = ৩.৭৫, A- = ৩.৫০)। চূড়ান্ত ফলাফলের জন্য EWU-র রেজিস্ট্রার বা বিভাগের নিয়ম মিলিয়ে নিন।"),
            ("EWU-তে CGPA কত হলে ভালো ধরা হয়?", "সাধারণত ৩.৫০ বা তার বেশি CGPA ভালো ধরা হয়, আর ৩.৭৫+ হলে তা উচ্চ ফলাফল হিসেবে গণ্য হয় — তবে বিভাগ ও প্রোগ্রামভেদে মূল্যায়ন আলাদা হতে পারে।"),
         ]),
    dict(slug="nsu-cgpa-calculator", kind="uni", uni="NSU", uni_full="North South University",
         intro="North South University (NSU) — ঢাকার একটি বেসরকারি বিশ্ববিদ্যালয়।",
         title="NSU CGPA Calculator BD",
         h1="NSU CGPA ক্যালকুলেটর", en="NSU CGPA Calculator — North South University",
         desc="NSU (North South University) শিক্ষার্থীদের জন্য CGPA ক্যালকুলেটর — UGC ৪.০০ স্কেলে ক্রেডিট ও গ্রেড দিয়ে CGPA হিসাব করুন।",
         kw="nsu cgpa calculator, nsu cgpa calculator bd, north south university cgpa, nsu gpa calculator",
         icon="building",
         faqs=[
            ("NSU CGPA কীভাবে হিসাব করা হয়?", "NSU CGPA হিসাব হয় UGC-র মানসম্মত ৪.০০ স্কেলে: CGPA = Σ(ক্রেডিট × গ্রেড পয়েন্ট) ÷ Σ(ক্রেডিট)।"),
            ("NSU-র গ্রেডিং স্কেল কি আলাদা?", "এই ক্যালকুলেটর UGC-র মানসম্মত ৪.০০ স্কেল ব্যবহার করে (A+ = ৪.০০, A = ৩.৭৫, A- = ৩.৫০)। চূড়ান্ত ফলাফলের জন্য NSU-র রেজিস্ট্রার বা বিভাগের নিয়ম মিলিয়ে নিন।"),
            ("NSU-তে CGPA কত হলে স্কলারশিপ পাওয়া যায়?", "স্কলারশিপের শর্ত প্রোগ্রাম ও সেমিস্টারভেদে বদলায় — সঠিক তথ্যের জন্য NSU-র অফিশিয়াল নোটিশ দেখুন।"),
         ]),
    dict(slug="brac-cgpa-calculator", kind="uni", uni="BRAC", uni_full="BRAC University",
         intro="BRAC University — ঢাকার একটি বেসরকারি বিশ্ববিদ্যালয়।",
         title="BRAC CGPA Calculator BD",
         h1="BRAC CGPA ক্যালকুলেটর", en="BRAC CGPA Calculator — BRAC University",
         desc="BRAC University শিক্ষার্থীদের জন্য CGPA ক্যালকুলেটর — UGC ৪.০০ স্কেলে ক্রেডিট ও গ্রেড দিয়ে CGPA হিসাব করুন।",
         kw="brac cgpa calculator, brac cgpa calculator bd, brac university cgpa, bracu gpa calculator",
         icon="building",
         faqs=[
            ("BRAC CGPA কীভাবে হিসাব করা হয়?", "BRAC CGPA হিসাব হয় UGC-র মানসম্মত ৪.০০ স্কেলে: CGPA = Σ(ক্রেডিট × গ্রেড পয়েন্ট) ÷ Σ(ক্রেডিট)।"),
            ("BRAC-এর গ্রেডিং স্কেল কি আলাদা?", "এই ক্যালকুলেটর UGC-র মানসম্মত ৪.০০ স্কেল ব্যবহার করে (A+ = ৪.০০, A = ৩.৭৫, A- = ৩.৫০)। চূড়ান্ত ফলাফলের জন্য BRAC University-র রেজিস্ট্রার বা বিভাগের নিয়ম মিলিয়ে নিন।"),
         ]),
    dict(slug="aiub-cgpa-calculator", kind="uni", uni="AIUB", uni_full="American International University-Bangladesh",
         intro="American International University-Bangladesh (AIUB) — ঢাকার একটি বেসরকারি বিশ্ববিদ্যালয়।",
         title="AIUB CGPA Calculator BD",
         h1="AIUB CGPA ক্যালকুলেটর", en="AIUB CGPA Calculator — American International University-Bangladesh",
         desc="AIUB (American International University-Bangladesh) শিক্ষার্থীদের জন্য CGPA ক্যালকুলেটর — UGC ৪.০০ স্কেলে ক্রেডিট ও গ্রেড দিয়ে CGPA হিসাব করুন।",
         kw="aiub cgpa calculator, aiub cgpa calculator bd, american international university cgpa, aiub gpa calculator",
         icon="building",
         faqs=[
            ("AIUB CGPA কীভাবে হিসাব করা হয়?", "AIUB CGPA হিসাব হয় UGC-র মানসম্মত ৪.০০ স্কেলে: CGPA = Σ(ক্রেডিট × গ্রেড পয়েন্ট) ÷ Σ(ক্রেডিট)।"),
            ("AIUB-র গ্রেডিং স্কেল কি আলাদা?", "এই ক্যালকুলেটর UGC-র মানসম্মত ৪.০০ স্কেল ব্যবহার করে (A+ = ৪.০০, A = ৩.৭৫, A- = ৩.৫০)। চূড়ান্ত ফলাফলের জন্য AIUB-র রেজিস্ট্রার বা বিভাগের নিয়ম মিলিয়ে নিন।"),
         ]),
    dict(slug="uiu-cgpa-calculator", kind="uni", uni="UIU", uni_full="United International University",
         intro="United International University (UIU) — ঢাকার একটি বেসরকারি বিশ্ববিদ্যালয়।",
         title="UIU CGPA Calculator BD",
         h1="UIU CGPA ক্যালকুলেটর", en="UIU CGPA Calculator — United International University",
         desc="UIU (United International University) শিক্ষার্থীদের জন্য CGPA ক্যালকুলেটর — UGC ৪.০০ স্কেলে ক্রেডিট ও গ্রেড দিয়ে CGPA হিসাব করুন।",
         kw="uiu cgpa calculator, uiu cgpa calculator bd, united international university cgpa, uiu gpa calculator",
         icon="building",
         faqs=[
            ("UIU CGPA কীভাবে হিসাব করা হয়?", "UIU CGPA হিসাব হয় UGC-র মানসম্মত ৪.০০ স্কেলে: CGPA = Σ(ক্রেডিট × গ্রেড পয়েন্ট) ÷ Σ(ক্রেডিট)।"),
            ("UIU-র গ্রেডিং স্কেল কি আলাদা?", "এই ক্যালকুলেটর UGC-র মানসম্মত ৪.০০ স্কেল ব্যবহার করে (A+ = ৪.০০, A = ৩.৭৫, A- = ৩.৫০)। চূড়ান্ত ফলাফলের জন্য UIU-র রেজিস্ট্রার বা বিভাগের নিয়ম মিলিয়ে নিন।"),
         ]),
    dict(slug="du-cgpa-calculator", kind="uni", uni="DU", uni_full="University of Dhaka",
         intro="University of Dhaka (ঢাকা বিশ্ববিদ্যালয়) — ঢাকার একটি সরকারি বিশ্ববিদ্যালয়।",
         title="DU CGPA Calculator BD",
         h1="DU CGPA ক্যালকুলেটর", en="DU CGPA Calculator — University of Dhaka",
         desc="ঢাকা বিশ্ববিদ্যালয় (University of Dhaka) শিক্ষার্থীদের জন্য CGPA ক্যালকুলেটর — UGC ৪.০০ স্কেলে ক্রেডিট ও গ্রেড দিয়ে CGPA হিসাব করুন।",
         kw="du cgpa calculator, du cgpa calculator bd, dhaka university cgpa, university of dhaka gpa calculator",
         icon="building",
         faqs=[
            ("ঢাকা বিশ্ববিদ্যালয়ের CGPA কীভাবে হিসাব করা হয়?", "ঢাকা বিশ্ববিদ্যালয়ের CGPA হিসাব হয় UGC-র মানসম্মত ৪.০০ স্কেলে: CGPA = Σ(ক্রেডিট × গ্রেড পয়েন্ট) ÷ Σ(ক্রেডিট)।"),
            ("DU-র গ্রেডিং স্কেল কি আলাদা?", "এই ক্যালকুলেটর UGC-র মানসম্মত ৪.০০ স্কেল ব্যবহার করে (A+ = ৪.০০, A = ৩.৭৫, A- = ৩.৫০)। চূড়ান্ত ফলাফলের জন্য ঢাকা বিশ্ববিদ্যালয়ের বিভাগ বা পরীক্ষা নিয়ন্ত্রকের নিয়ম মিলিয়ে নিন।"),
         ]),
    dict(slug="private-university-cgpa-calculator", kind="uni", uni="Private", uni_full="Private University (বেসরকারি বিশ্ববিদ্যালয়)",
         intro="বাংলাদেশের যেকোনো বেসরকারি বিশ্ববিদ্যালয়ের শিক্ষার্থীদের জন্য — ঢাকা বা দেশের যেকোনো জেলার বেসরকারি বিশ্ববিদ্যালয়ে একই UGC স্কেল প্রযোজ্য।",
         title="Private University CGPA Calculator",
         h1="বেসরকারি বিশ্ববিদ্যালয় CGPA ক্যালকুলেটর", en="Private University CGPA Calculator — Bangladesh",
         desc="বাংলাদেশের যেকোনো বেসরকারি বিশ্ববিদ্যালয়ের শিক্ষার্থীদের জন্য CGPA ক্যালকুলেটর — UGC ৪.০০ স্কেলে ক্রেডিট ও গ্রেড দিয়ে CGPA হিসাব করুন।",
         kw="private university cgpa calculator, private university cgpa calculator bd, private university gpa calculator bangladesh",
         icon="building",
         faqs=[
            ("বেসরকারি বিশ্ববিদ্যালয়ের CGPA কীভাবে হিসাব করা হয়?", "বাংলাদেশের বেসরকারি বিশ্ববিদ্যালয়গুলো UGC-র মানসম্মত ৪.০০ স্কেল অনুসরণ করে: CGPA = Σ(ক্রেডিট × গ্রেড পয়েন্ট) ÷ Σ(ক্রেডিট)।"),
            ("আমার বিশ্ববিদ্যালয়ের নাম তালিকায় নেই — কী করবো?", "এই পেজটি যেকোনো বেসরকারি বিশ্ববিদ্যালয়ের জন্য কাজ করে। আপনার বিশ্ববিদ্যালয়ের নিজস্ব গ্রেডিং নিয়ম থাকলে চূড়ান্ত ফলাফলের জন্য বিভাগের নিয়ম মিলিয়ে নিন।"),
            ("UGC CGPA স্কেল কী?", "UGC স্কেলে A+ = ৪.০০, A = ৩.৭৫, A- = ৩.৫০, B+ = ৩.২৫, B = ৩.০০, B- = ২.৭৫, C+ = ২.৫০, C = ২.২৫, D = ২.০০, F = ০.০০।"),
         ]),
    dict(slug="ugc-cgpa-calculator", kind="uni", uni="UGC", uni_full="University Grants Commission (UGC) Standard",
         intro="University Grants Commission (UGC)-র মানসম্মত ৪.০০ স্কেল — বাংলাদেশের বিশ্ববিদ্যালয়গুলোতে ব্যবহৃত অফিশিয়াল গ্রেডিং স্কেল।",
         title="UGC CGPA Calculator BD",
         h1="UGC CGPA ক্যালকুলেটর", en="UGC CGPA Calculator — Standard 4.00 Scale",
         desc="UGC-র মানসম্মত ৪.০০ স্কেলে CGPA ক্যালকুলেটর — বাংলাদেশের যেকোনো বিশ্ববিদ্যালয়ের শিক্ষার্থীদের জন্য ক্রেডিট ও গ্রেড দিয়ে CGPA হিসাব করুন।",
         kw="ugc cgpa calculator, ugc cgpa calculator bd, ugc grading scale, ugc 4.00 scale cgpa calculator",
         icon="scale",
         faqs=[
            ("UGC CGPA স্কেল কী?", "বাংলাদেশ বিশ্ববিদ্যালয় মঞ্জুরি কমিশনের (UGC) মানসম্মত স্কেল: A+ = ৪.০০ (৮০–১০০), A = ৩.৭৫ (৭৫–৭৯), A- = ৩.৫০ (৭০–৭৪), B+ = ৩.২৫ (৬৫–৬৯), B = ৩.০০ (৬০–৬৪), B- = ২.৭৫ (৫৫–৫৯), C+ = ২.৫০ (৫০–৫৪), C = ২.২৫ (৪৫–৪৯), D = ২.০০ (৪০–৪৪), F = ০.০০ (০–৩৯)।"),
            ("UGC স্কেলে CGPA কীভাবে হিসাব করা হয়?", "CGPA = Σ(ক্রেডিট × গ্রেড পয়েন্ট) ÷ Σ(ক্রেডিট)। প্রতিটি কোর্সের ক্রেডিটকে তার গ্রেড পয়েন্ট দিয়ে গুণ করে যোগ করুন, তারপর মোট ক্রেডিট দিয়ে ভাগ করুন।"),
            ("সব বিশ্ববিদ্যালয় কি UGC স্কেল মানে?", "বেশিরভাগ বিশ্ববিদ্যালয় UGC-র মানসম্মত স্কেল অনুসরণ করে, তবে কিছু বিশ্ববিদ্যালয়ের নিজস্ব ছোটখাটো পার্থক্য থাকতে পারে — চূড়ান্ত ফলাফলের জন্য নিজ বিশ্ববিদ্যালয়ের নিয়ম মিলিয়ে নিন।"),
         ]),
    dict(slug="cgpa-to-percentage-calculator", kind="convert4",
         title="CGPA to Percentage Calculator BD",
         h1="CGPA থেকে শতকরা ক্যালকুলেটর", en="CGPA to Percentage Calculator",
         desc="৪.০০ বা ৫.০০ স্কেলের CGPA/GPA-কে শতকরা নম্বরে রূপান্তর করুন — মানসম্মত সূত্রে, এক ক্লিকে।",
         kw="cgpa to percentage calculator, cgpa to percentage calculator bd, cgpa percentage converter, 4.00 cgpa to percentage",
         icon="percent",
         faqs=[
            ("CGPA থেকে শতকরা কীভাবে বের করা হয়?", "মানসম্মত রূপান্তরে শতকরা = CGPA × ২৫ (৪.০০ স্কেলে) অথবা GPA × ২০ (৫.০০ স্কেলে)। যেমন CGPA ৩.৭৫ = ৯৩.৭৫%।"),
            ("সব বিশ্ববিদ্যালয় কি একই সূত্র ব্যবহার করে?", "না — কিছু বিশ্ববিদ্যালয় নিজস্ব সূত্র ব্যবহার করে। এই ক্যালকুলেটর মানসম্মত রূপান্তর দেয়; চূড়ান্ত হিসাবের জন্য আপনার বিশ্ববিদ্যালয়ের নিয়ম মিলিয়ে নিন।"),
            ("৫.০০ স্কেলের GPA-কেও কি শতকরায় নেওয়া যায়?", "হ্যাঁ — স্কেল বেছে নিন ৫.০০, তাহলে শতকরা = GPA × ২০ হিসাব হবে।"),
         ]),
    dict(slug="percentage-to-cgpa-calculator", kind="convert5",
         title="Percentage to CGPA Calculator BD",
         h1="শতকরা থেকে CGPA ক্যালকুলেটর", en="Percentage to CGPA Calculator",
         desc="শতকরা নম্বরকে CGPA/GPA-তে রূপান্তর করুন — ৪.০০ বা ৫.০০ স্কেলে, মানসম্মত সূত্রে।",
         kw="percentage to cgpa calculator, percentage to cgpa calculator bd, percentage to gpa calculator, marks to cgpa converter",
         icon="percent",
         faqs=[
            ("শতকরা থেকে CGPA কীভাবে বের করা হয়?", "মানসম্মত রূপান্তরে CGPA = শতকরা ÷ ২৫ (৪.০০ স্কেলে) অথবা GPA = শতকরা ÷ ২০ (৫.০০ স্কেলে)। যেমন ৮০% = ৩.২০ CGPA।"),
            ("এই রূপান্তর কি সব জায়গায় গ্রহণযোগ্য?", "এটি মানসম্মত রূপান্তর; কিছু প্রতিষ্ঠান নিজস্ব সূত্র ব্যবহার করে। অফিশিয়াল কাজে সংশ্লিষ্ট প্রতিষ্ঠানের নিয়ম মিলিয়ে নিন।"),
         ]),
    dict(slug="semester-gpa-calculator", kind="semester",
         title="Semester GPA Calculator BD",
         h1="সেমিস্টার GPA ক্যালকুলেটর", en="Semester GPA Calculator — UGC 4.00 Scale",
         desc="এক সেমিস্টারের GPA হিসাব করুন — UGC ৪.০০ স্কেলে বিষয়ভিত্তিক ক্রেডিট ও গ্রেড দিয়ে।",
         kw="semester gpa calculator, semester gpa calculator bd, semester cgpa calculator, one semester gpa",
         icon="chart",
         faqs=[
            ("সেমিস্টার GPA আর CGPA-র পার্থক্য কী?", "সেমিস্টার GPA শুধু এক সেমিস্টারের ফল; CGPA হলো সব সেমিস্টার মিলিয়ে মোট গড়। একাধিক সেমিস্টারের CGPA-র জন্য মূল CGPA ক্যালকুলেটর পেজের Overall CGPA অংশ ব্যবহার করুন।"),
            ("সেমিস্টার GPA কীভাবে হিসাব করা হয়?", "GPA = Σ(ক্রেডিট × গ্রেড পয়েন্ট) ÷ Σ(ক্রেডিট) — UGC ৪.০০ স্কেলে।"),
         ]),
    dict(slug="target-cgpa-calculator", kind="target",
         title="Target CGPA Calculator BD",
         h1="টার্গেট CGPA ক্যালকুলেটর", en="Target CGPA Calculator — Plan Your Grades",
         desc="লক্ষ্য CGPA অর্জনে বাকি সেমিস্টারে কত GPA লাগবে তা হিসাব করুন — অর্জনযোগ্য কি না, তাও দেখাবে।",
         kw="target cgpa calculator, target cgpa calculator bd, cgpa planner, required gpa calculator, how to increase cgpa",
         icon="target",
         faqs=[
            ("টার্গেট CGPA কীভাবে কাজ করে?", "বর্তমান CGPA, অর্জিত ক্রেডিট, লক্ষ্য CGPA ও মোট ক্রেডিট দিন — ক্যালকুলেটর বলে দেবে বাকি ক্রেডিটে গড়ে কত GPA লাগবে এবং তা অর্জনযোগ্য কি না।"),
            ("লক্ষ্য অর্জন অসম্ভব দেখালে কী করবো?", "লক্ষ্য CGPA কিছুটা কমান, অথবা মোট ক্রেডিট বাড়িয়ে দেখুন — বেশি ক্রেডিট থাকলে একই লক্ষ্য অর্জন সহজ হয়।"),
         ]),
    dict(slug="grading-scale", kind="grading",
         title="Grading Scale Bangladesh | CGPA GPA",
         h1="গ্রেডিং স্কেল গাইড", en="Grading Scale Guide — Bangladesh (UGC 4.00 & 5.00)",
         desc="বাংলাদেশের গ্রেডিং স্কেল গাইড — UGC ৪.০০ স্কেল (বিশ্ববিদ্যালয়) ও ৫.০০ স্কেল (SSC/HSC), গ্রেড, গ্রেড পয়েন্ট, নম্বরের সীমা ও পাসের নিয়ম।",
         kw="grading scale bangladesh, ugc grading scale, ssc grading scale, hsc grading scale, cgpa grading system bd",
         icon="scale",
         faqs=[
            ("UGC ৪.০০ স্কেলে A+ কত নম্বরে?", "৮০–১০০ নম্বরে A+ (৪.০০)। এরপর A = ৭৫–৭৯ (৩.৭৫), A- = ৭০–৭৪ (৩.৫০), B+ = ৬৫–৬৯ (৩.২৫), B = ৬০–৬৪ (৩.০০)।"),
            ("SSC/HSC ৫.০০ স্কেলে A+ কত নম্বরে?", "৮০–১০০ নম্বরে A+ (৫.০০)। এরপর A = ৭০–৭৯ (৪.০০), A- = ৬০–৬৯ (৩.৫০), B = ৫০–৫৯ (৩.০০), C = ৪০–৪৯ (২.০০), D = ৩৩–৩৯ (১.০০), ৩২-এর নিচে F।"),
            ("ফেলের নিয়ম কী?", "যেকোনো একটি মূল বিষয়ে ফেল (F) করলে সামগ্রিক ফলাফল F হয়। ৪র্থ বিষয়ে ফেল করলে বোনাস শূন্য হয়, কিন্তু মূল বিষয়গুলো পাস থাকলে ফলাফল F হয় না। প্রতিটি মূল বিষয় আলাদাভাবে পাস করতে হয় — ৪র্থ বিষয়ের বোনাস মূল বিষয়ের ফেল ঢাকতে পারে না।"),
         ]),
    dict(slug="developer", kind="developer",
         title="Developer | SP Siam Ahmed",
         h1="ডেভেলপার", en="Developer — SP Siam Ahmed",
         desc="এডুকেশন টুলস হাব তৈরি করেছেন SP Siam Ahmed — Full Stack Web Developer, CEO Nlith Agency।",
         kw="sp siam ahmed, md siam, developer sp siam ahmed, nlith agency",
         icon="user",
         faqs=[]),
]

NAV_GROUPS = [
    ("মূল টুল", ["", "cgpa-calculator", "ssc-gpa-calculator", "hsc-gpa-calculator"]),
    ("ভার্সিটি", ["iub-cgpa-calculator", "ewu-cgpa-calculator", "nsu-cgpa-calculator", "brac-cgpa-calculator", "aiub-cgpa-calculator", "uiu-cgpa-calculator", "du-cgpa-calculator", "private-university-cgpa-calculator", "ugc-cgpa-calculator"]),
    ("রূপান্তর ও লক্ষ্য", ["cgpa-to-percentage-calculator", "percentage-to-cgpa-calculator", "semester-gpa-calculator", "target-cgpa-calculator", "grading-scale"]),
]
PAGES_BY_SLUG = {p["slug"]: p for p in PAGES}

# ---------- shared page parts ----------

def page_url(slug):
    return BASE + "/" if slug == "" else BASE + "/" + slug + "/"

def nav_html(active_slug):
    links = []
    for group in NAV_GROUPS:
        for slug in group[1]:
            p = PAGES_BY_SLUG[slug]
            cls = ' class="active"' if slug == active_slug else ""
            links.append('<a href="%s"%s>%s</a>' % (page_url(slug), cls, p["h1"]))
    links.append('<a href="%s"%s>ডেভেলপার</a>' % (page_url("developer"), ' class="active"' if active_slug == "developer" else ""))
    return "".join(links)

def footer_html():
    cols = []
    for label, slugs in NAV_GROUPS:
        items = "".join('<a href="%s">%s</a>' % (page_url(s), PAGES_BY_SLUG[s]["h1"]) for s in slugs)
        cols.append('<div><h3>%s</h3>%s</div>' % (label, items))
    return ('<footer><div class="container"><div class="foot-grid">'
            '<div><h3>এডুকেশন টুলস হাব</h3><p class="muted">বাংলাদেশের শিক্ষার্থীদের জন্য বিনামূল্যে CGPA ও GPA ক্যালকুলেটর। '
            'সব হিসাব আপনার ব্রাউজারেই হয় — কোনো রেজিস্ট্রেশন লাগে না, কোনো তথ্য সার্ভারে যায় না।</p></div>'
            + "".join(cols) +
            '</div><div class="foot-bottom">© 2026 এডুকেশন টুলস হাব &nbsp;|&nbsp; '
            '<a href="%s">ডেভেলপার: SP Siam Ahmed</a> &nbsp;|&nbsp; '
            'Project by <a href="https://nlith-agency.netlify.app/">Nlith Agency</a></div></div></footer>'
            % page_url("developer"))

def json_ld(p):
    app = {
        "@context": "https://schema.org",
        "@type": "WebApplication",
        "name": p["title"],
        "applicationCategory": "EducationalApplication",
        "operatingSystem": "Web",
        "url": page_url(p["slug"]),
        "description": p["desc"],
        "inLanguage": "bn",
        "author": {"@type": "Person", "name": "SP Siam Ahmed", "url": page_url("developer")},
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "BDT"},
    }
    blocks = [app]
    if p.get("faqs"):
        blocks.append({
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in p["faqs"]
            ],
        })
    if p["slug"] == "":
        blocks.append({
            "@context": "https://schema.org",
            "@type": "WebSite",
            "name": SITE_NAME,
            "url": BASE + "/",
            "inLanguage": "bn",
            "author": {"@type": "Person", "name": "SP Siam Ahmed"},
        })
    return "\n".join(
        '<script type="application/ld+json">%s</script>' % json.dumps(b, ensure_ascii=False)
        for b in blocks
    )

def faq_html(faqs):
    if not faqs:
        return ""
    items = "".join(
        '<div class="faq-item"><button type="button">%s</button><div class="faq-a"><p>%s</p></div></div>'
        % (html.escape(q), html.escape(a)) for q, a in faqs
    )
    return '<section><div class="container"><h2>সচরাচর জিজ্ঞাসা</h2>%s</div></section>' % items

def related_html(current_slug, slugs):
    cards = []
    for s in slugs:
        if s == current_slug:
            continue
        p = PAGES_BY_SLUG[s]
        cards.append(
            '<a class="tool-card" href="%s"><span class="cat">%s</span><h3>%s</h3><p>%s</p></a>'
            % (page_url(s), p["en"], p["h1"], html.escape(p["desc"][:90]) + "…")
        )
    if not cards:
        return ""
    return ('<section><div class="container"><div class="section-head"><h2>আরও টুল</h2></div>'
            '<div class="rel-grid">%s</div></div></section>') % "".join(cards)

def head_html(p):
    url = page_url(p["slug"])
    return ('<!DOCTYPE html><html lang="bn"><head><meta charset="UTF-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            '<title>%s</title>'
            '<meta name="description" content="%s">'
            '<meta name="keywords" content="%s, %s">'
            '<link rel="canonical" href="%s">'
            '<meta name="robots" content="index, follow">'
            '<meta name="author" content="SP Siam Ahmed">'
            '<meta name="geo.region" content="BD"><meta name="geo.country" content="Bangladesh">'
            '<meta property="og:title" content="%s">'
            '<meta property="og:description" content="%s">'
            '<meta property="og:url" content="%s">'
            '<meta property="og:type" content="website">'
            '<meta property="og:site_name" content="%s">'
            '<meta property="og:locale" content="bn_BD">'
            '<meta name="twitter:card" content="summary">'
            '<meta name="twitter:title" content="%s">'
            '<meta name="twitter:description" content="%s">'
            '<link rel="stylesheet" href="/assets/css/style.css">'
            '%s</head>') % (
                html.escape(p["title"]), html.escape(p["desc"]),
                html.escape(p["kw"]), KEYWORDS, url,
                html.escape(p["title"]), html.escape(p["desc"]), url, SITE_NAME,
                html.escape(p["title"]), html.escape(p["desc"]),
                json_ld(p))

def header_html(active_slug):
    return ('<body><header class="site-header"><div class="header-bar">'
            '<a class="logo" href="%s"><span class="logo-tile">%s</span>'
            '<span><span class="logo-name">এডুকেশন টুলস হাব</span><br>'
            '<span class="logo-tag">CGPA • GPA • শিক্ষার হিসাব</span></span></a>'
            '<button id="menuBtn" aria-label="মেনু"><svg class="svg-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/></svg></button>'
            '<nav id="mainNav">%s</nav></div></header>') % (
                BASE + "/", ico("cap"), nav_html(active_slug))

def calc_head_html(p):
    return ('<div class="container"><p class="breadcrumb"><a href="%s">হোম</a> &nbsp;/&nbsp; %s</p>'
            '<div class="calc-head"><h1>%s</h1><p class="en">%s</p></div></div>') % (
                BASE + "/", html.escape(p["h1"]), html.escape(p["h1"]), html.escape(p["en"]))

# ---------- calculator body fragments ----------

def cgpa_calc_panel(prefix, title, subtitle):
    return ('<div class="panel"><h2>%s</h2><p class="muted">%s</p>'
            '<div id="%s-rows"></div>'
            '<div class="btn-row"><button type="button" class="btn small" id="%s-add">+ বিষয় যোগ করুন</button>'
            '<button type="button" class="btn ghost small" id="%s-clear">সব মুছুন</button></div>'
            '<div class="res-box" id="%s-result"></div></div>') % (
                title, subtitle, prefix, prefix, prefix, prefix)

def overall_panel():
    return ('<div class="panel"><h2>Overall CGPA — সব সেমিস্টার মিলিয়ে</h2>'
            '<p class="muted">প্রতিটি সেমিস্টারের GPA ও মোট ক্রেডিট দিন — সব সেমিস্টার মিলিয়ে মোট CGPA বের হবে।</p>'
            '<div id="overall-rows"></div>'
            '<div class="btn-row"><button type="button" class="btn small" id="overall-add">+ সেমিস্টার যোগ করুন</button></div>'
            '<div class="res-box" id="overall-result"></div></div>')

def ugc_side_panel():
    return ('<div class="panel"><h2>UGC গ্রেডিং স্কেল (৪.০০)</h2>%s</div>'
            '<div class="panel"><h2>সূত্র</h2><div class="formula"><h3>CGPA-র সূত্র</h3>'
            '<p><strong>CGPA = Σ (ক্রেডিট × গ্রেড পয়েন্ট) ÷ Σ ক্রেডিট</strong></p></div>'
            '<div class="example"><h3>উদাহরণ</h3><p>গণিত: ৩ ক্রেডিট × ৪.০০ = ১২.০০<br>'
            'পদার্থবিজ্ঞান: ৩ ক্রেডিট × ৩.৭৫ = ১১.২৫<br>রসায়ন: ৩ ক্রেডিট × ৩.৫০ = ১০.৫০<br>'
            '<strong>মোট:</strong> ৯ ক্রেডিট, ৩৩.৭৫ গ্রেড পয়েন্ট<br><strong>CGPA:</strong> ৩৩.৭৫ ÷ ৯ = <strong>৩.৭৫</strong></p></div></div>'
            '<div class="note-box"><p><strong>মনে রাখবেন:</strong> কোনো বিষয়ে F থাকলে সেই সেমিস্টারের ফলাফল F ধরা হয়। '
            'চূড়ান্ত ফলাফলের জন্য আপনার বিশ্ববিদ্যালয়ের রেজিস্ট্রার বা বিভাগের নিয়ম মিলিয়ে নিন।</p></div>') % grade_table(UGC_TABLE, "UGC গ্রেডিং স্কেল")

def gpa5_panel(prefix, level):
    group_opts = ('<option value="science">Science (বিজ্ঞান)</option>'
                  '<option value="business">Business Studies (ব্যবসায় শিক্ষা)</option>'
                  '<option value="humanities">Humanities (মানবিক)</option>')
    return ('<div class="panel"><h2>গ্রুপ বেছে নিন</h2>'
            '<div class="field"><label for="%s-group">গ্রুপ</label><select id="%s-group">%s</select></div>'
            '<div class="btn-row"><button type="button" class="btn" id="%s-load">মানসম্মত বিষয় তালিকা লোড করুন</button></div>'
            '<p class="muted small" style="margin-top:10px">মানসম্মত বিষয় তালিকা — প্রয়োজনে যোগ/বাদ দিন। '
            'প্রতিটি বিষয়ে নম্বর, গ্রেড বা সরাসরি পয়েন্ট দিতে পারবেন। ৪র্থ বিষয়ের ঘরে টিক দিন।</p></div>'
            '<div class="panel"><h2>বিষয়গুলোর গ্রেড দিন</h2>'
            '<div id="%s-rows"></div>'
            '<div class="btn-row"><button type="button" class="btn small" id="%s-add">+ বিষয় যোগ করুন</button></div>'
            '<div class="res-box" id="%s-result"></div>'
            '<div id="%s-bonus" style="margin-top:10px"></div></div>') % (
                prefix, prefix, group_opts, prefix, prefix, prefix, prefix, prefix)

def gpa5_side_panel(level):
    example = ('<div class="example"><h3>উদাহরণ (Science, ১১ মূল বিষয় + উচ্চতর গণিত ৪র্থ বিষয়)</h3>'
               '<p>মূল বিষয়ের মোট গ্রেড পয়েন্ট: ৪৬.৫০<br>৪র্থ বিষয় উচ্চতর গণিত: A+ (৫.০০) → বোনাস = ৫.০০ − ২.০০ = ৩.০০<br>'
               '<strong>মোট:</strong> ৪৬.৫০ + ৩.০০ = ৪৯.৫০<br><strong>GPA:</strong> ৪৯.৫০ ÷ ১১ = <strong>৪.৫০</strong></p></div>') if level == "ssc" else (
               '<div class="example"><h3>উদাহরণ (HSC Science, ১১ মূল বিষয় + উচ্চতর গণিত ৪র্থ বিষয়)</h3>'
               '<p>মূল বিষয়ের মোট গ্রেড পয়েন্ট: ৪৬.৫০<br>৪র্থ বিষয় উচ্চতর গণিত: ১ম পত্র A (৪.০০) → বোনাস ২.০০, ২য় পত্র A+ (৫.০০) → বোনাস ৩.০০<br>'
               '<strong>মোট:</strong> ৪৬.৫০ + ৫.০০ = ৫১.৫০<br><strong>GPA:</strong> ৫১.৫০ ÷ ১১ = ৪.৬৮ (৫.০০-এ আটকে থাকে)</p></div>')
    return ('<div class="panel"><h2>SSC/HSC গ্রেডিং স্কেল (৫.০০)</h2>%s</div>'
            '<div class="panel"><h2>সূত্র</h2><div class="formula"><h3>GPA-র সূত্র</h3>'
            '<p><strong>GPA = (মূল বিষয়ের গ্রেড পয়েন্টের যোগফল + ৪র্থ বিষয়ের বোনাস) ÷ মূল বিষয়ের সংখ্যা</strong></p>'
            '<p>৪র্থ বিষয়ের বোনাস = (৪র্থ বিষয়ের গ্রেড পয়েন্ট − ২.০০), যখন গ্রেড পয়েন্ট ২.০০-এর বেশি হয়। '
            'চূড়ান্ত GPA কখনো ৫.০০-এর বেশি হয় না।</p></div>%s</div>'
            '<div class="note-box"><p><strong>মনে রাখবেন:</strong> যেকোনো একটি মূল বিষয়ে ফেল (F) করলে সামগ্রিক ফলাফল F হয় — '
            '৪র্থ বিষয়ের বোনাস তা বদলাতে পারে না। ৪র্থ বিষয়ে ফেল করলে বোনাস শূন্য হয়, কিন্তু মূল বিষয়গুলো পাস থাকলে ফলাফল F হয় না। প্রতিটি মূল বিষয় আলাদাভাবে পাস করতে হয়।</p></div>') % (
                grade_table(GPA5_TABLE, "SSC/HSC গ্রেডিং স্কেল"), example)

def presets_js(level):
    presets = SSC_PRESETS if level == "ssc" else HSC_PRESETS
    data = {k: [{"name": n, "isFourth": f} for n, f in v] for k, v in presets.items()}
    return "var PRESETS = %s;" % json.dumps(data, ensure_ascii=False)

# ---------- page bodies ----------

def body_home(p):
    groups = [("বিশ্ববিদ্যালয়", ["cgpa-calculator", "iub-cgpa-calculator", "ewu-cgpa-calculator", "nsu-cgpa-calculator", "brac-cgpa-calculator", "aiub-cgpa-calculator", "uiu-cgpa-calculator", "du-cgpa-calculator", "private-university-cgpa-calculator", "ugc-cgpa-calculator"], "cap"),
              ("স্কুল ও কলেজ", ["ssc-gpa-calculator", "hsc-gpa-calculator"], "book"),
              ("রূপান্তর ও লক্ষ্য", ["cgpa-to-percentage-calculator", "percentage-to-cgpa-calculator", "semester-gpa-calculator", "target-cgpa-calculator", "grading-scale"], "target")]
    sections = []
    for label, slugs, icon in groups:
        cards = "".join(
            '<a class="tool-card" href="%s" data-tool-name="%s %s"><span class="ico-tile">%s</span><span class="cat">%s</span><h3>%s</h3><p>%s</p></a>'
            % (page_url(s), PAGES_BY_SLUG[s]["h1"], PAGES_BY_SLUG[s]["en"], ico(PAGES_BY_SLUG[s]["icon"]),
               PAGES_BY_SLUG[s]["en"], PAGES_BY_SLUG[s]["h1"], html.escape(PAGES_BY_SLUG[s]["desc"][:100]) + "…")
            for s in slugs)
        sections.append('<section><div class="container"><div class="section-head"><h2>%s</h2></div><div class="grid">%s</div></div></section>' % (label, cards))
    return ('<div class="hero"><div class="container">'
            '<span class="hero-badge">বাংলা ভাষায় সম্পূর্ণ বিনামূল্যে</span>'
            '<h1>সব শিক্ষার হিসাব, <span class="grad-text">এক জায়গায়</span></h1>'
            '<p class="sub">CGPA, GPA, শতকরা রূপান্তর, টার্গেট CGPA — বাংলাদেশের শিক্ষার্থীদের জন্য ১৯টি টুল, বাংলায়, এক প্ল্যাটফর্মে।</p>'
            '<div class="search-box"><input id="toolSearch" type="search" placeholder="টুল খুঁজুন — যেমন: SSC, IUB, CGPA…" aria-label="টুল খুঁজুন"></div>'
            '<div class="stats">'
            '<div class="stat"><b>১৯</b><span>ক্যালকুলেটর</span></div>'
            '<div class="stat"><b>২</b><span>গ্রেডিং স্কেল</span></div>'
            '<div class="stat"><b>১০০%</b><span>বিনামূল্যে</span></div>'
            '<div class="stat"><b>বাংলা</b><span>ভাষায়</span></div>'
            '</div></div></div>'
            + "".join(sections) +
            '<section><div class="container"><div class="section-head"><h2>কীভাবে কাজ করে</h2></div>'
            '<div class="steps">'
            '<div class="step"><div class="n">১</div><h3>ক্যালকুলেটর বেছে নিন</h3><p>খুঁজুন বা তালিকা থেকে পছন্দের ক্যালকুলেটরটি খুলুন।</p></div>'
            '<div class="step"><div class="n">২</div><h3>মান দিন</h3><p>ঘরগুলোতে আপনার মান লিখুন — হিসাব আপনার ব্রাউজারেই হবে, কোথাও পাঠানো হয় না।</p></div>'
            '<div class="step"><div class="n">৩</div><h3>ফলাফল পান</h3><p>সঙ্গে সঙ্গে ফলাফল, সূত্র ও উদাহরণ দেখাবে।</p></div>'
            '</div></div></section>'
            + faq_html(p["faqs"]))

def body_cgpa(p):
    return (calc_head_html(p) +
            '<div class="container"><div class="calc-grid"><div>'
            + cgpa_calc_panel("cgpa", "সেমিস্টার GPA হিসাব করুন", "প্রতিটি বিষয়ের ক্রেডিট ও গ্রেড দিন — সেমিস্টারের GPA বের হবে।")
            + overall_panel() +
            '</div><div>' + ugc_side_panel() + '</div></div></div>'
            + faq_html(p["faqs"])
            + related_html(p["slug"], ["ssc-gpa-calculator", "semester-gpa-calculator", "target-cgpa-calculator", "cgpa-to-percentage-calculator", "grading-scale"])
            + '<script src="/assets/js/calc.js"></script>'
            '<script>EDU.wireCGPA("cgpa");EDU.wireOverall("overall");</script>')

def body_gpa5(p):
    level = p["level"]
    return (calc_head_html(p) +
            '<div class="container"><div class="calc-grid"><div>'
            + gpa5_panel(level, level) +
            '</div><div>' + gpa5_side_panel(level) + '</div></div></div>'
            + faq_html(p["faqs"])
            + related_html(p["slug"], ["cgpa-calculator", "grading-scale", "target-cgpa-calculator", "cgpa-to-percentage-calculator", "semester-gpa-calculator"])
            + '<script src="/assets/js/calc.js"></script>'
            '<script>%s EDU.wireGPA5("%s", PRESETS);</script>' % (presets_js(level), level))

def body_uni(p):
    return (calc_head_html(p) +
            '<div class="container"><div class="calc-grid"><div>'
            '<div class="panel"><p><strong>%s</strong> '
            'নিচের ক্যালকুলেটরে আপনার কোর্সগুলোর ক্রেডিট ও গ্রেড দিন — UGC-র মানসম্মত ৪.০০ স্কেলে CGPA বের হবে।</p></div>'
            % html.escape(p["intro"])
            + cgpa_calc_panel("uni", p["uni"] + " CGPA হিসাব করুন", "প্রতিটি কোর্সের ক্রেডিট ও গ্রেড দিন।")
            + '</div><div>' + ugc_side_panel() + '</div></div></div>'
            '<div class="container"><div class="note-box"><p><strong>সতর্কতা:</strong> এই ক্যালকুলেটর UGC-র মানসম্মত ৪.০০ স্কেলে হিসাব করে; '
            'চূড়ান্ত ফলাফলের জন্য আপনার বিশ্ববিদ্যালয়ের রেজিস্ট্রার/বিভাগের নিয়ম মিলিয়ে নিন।</p></div></div>'
            + faq_html(p["faqs"])
            + related_html(p["slug"], ["cgpa-calculator", "semester-gpa-calculator", "target-cgpa-calculator", "cgpa-to-percentage-calculator", "grading-scale"])
            + '<script src="/assets/js/calc.js"></script>'
            '<script>EDU.wireCGPA("uni");</script>')

def body_convert(p, direction):
    if direction == 4:
        fields = ('<div class="field"><label for="conv-in">CGPA / GPA (০–৫.০০)</label>'
                  '<input id="conv-in" type="number" min="0" max="5" step="0.01" value="3.75" placeholder="যেমন: 3.75"></div>'
                  '<div class="field"><label for="conv-scale">স্কেল</label>'
                  '<select id="conv-scale"><option value="4">৪.০০ স্কেল (বিশ্ববিদ্যালয়)</option><option value="5">৫.০০ স্কেল (SSC/HSC)</option></select></div>')
        wire = '<script>EDU.wireConvert("conv", 4);</script>'
    else:
        fields = ('<div class="field"><label for="conv-in">শতকরা নম্বর (০–১০০)</label>'
                  '<input id="conv-in" type="number" min="0" max="100" step="0.01" value="80" placeholder="যেমন: 80"></div>'
                  '<div class="field"><label for="conv-scale">স্কেল</label>'
                  '<select id="conv-scale"><option value="4">৪.০০ স্কেল (বিশ্ববিদ্যালয়)</option><option value="5">৫.০০ স্কেল (SSC/HSC)</option></select></div>')
        wire = '<script>EDU.wireConvert("conv", 5);</script>'
    return (calc_head_html(p) +
            '<div class="container"><div class="calc-grid"><div>'
            '<div class="panel"><h2>রূপান্তর করুন</h2>' + fields +
            '<div class="res-box" id="conv-result"></div></div></div>'
            '<div><div class="panel"><h2>সূত্র</h2><div class="formula"><h3>মানসম্মত রূপান্তর</h3>'
            '<p><strong>৪.০০ স্কেল:</strong> শতকরা = CGPA × ২৫ &nbsp;|&nbsp; CGPA = শতকরা ÷ ২৫<br>'
            '<strong>৫.০০ স্কেল:</strong> শতকরা = GPA × ২০ &nbsp;|&nbsp; GPA = শতকরা ÷ ২০</p>'
            '<p class="muted small">উদাহরণ: CGPA ৩.৭৫ = ৯৩.৭৫% &nbsp;|&nbsp; ৮০% = ৩.২০ CGPA</p></div></div>'
            '<div class="note-box"><p><strong>মনে রাখবেন:</strong> এটি মানসম্মত রূপান্তর। কোনো কোনো বিশ্ববিদ্যালয় নিজস্ব সূত্র ব্যবহার করে — '
            'চূড়ান্ত হিসাবের জন্য বিভাগের নিয়ম মিলিয়ে নিন।</p></div></div></div></div>'
            + faq_html(p["faqs"])
            + related_html(p["slug"], ["cgpa-calculator", "semester-gpa-calculator", "target-cgpa-calculator", "grading-scale"])
            + '<script src="/assets/js/calc.js"></script>' + wire)

def body_semester(p):
    return (calc_head_html(p) +
            '<div class="container"><div class="calc-grid"><div>'
            + cgpa_calc_panel("sem", "এক সেমিস্টারের GPA", "এই সেমিস্টারের বিষয়গুলোর ক্রেডিট ও গ্রেড দিন।")
            + '</div><div>' + ugc_side_panel() + '</div></div></div>'
            + faq_html(p["faqs"])
            + related_html(p["slug"], ["cgpa-calculator", "target-cgpa-calculator", "cgpa-to-percentage-calculator", "grading-scale"])
            + '<script src="/assets/js/calc.js"></script>'
            '<script>EDU.wireCGPA("sem");</script>')

def body_target(p):
    return (calc_head_html(p) +
            '<div class="container"><div class="calc-grid"><div>'
            '<div class="panel"><h2>লক্ষ্য CGPA পরিকল্পনা</h2>'
            '<div class="field"><label for="target-current">বর্তমান CGPA</label><input id="target-current" type="number" min="0" max="4" step="0.01" value="3.50"></div>'
            '<div class="field"><label for="target-earned">অর্জিত ক্রেডিট (এ পর্যন্ত)</label><input id="target-earned" type="number" min="0" step="0.5" value="60"></div>'
            '<div class="field"><label for="target-want">লক্ষ্য CGPA</label><input id="target-want" type="number" min="0" max="4" step="0.01" value="3.75"></div>'
            '<div class="field"><label for="target-total">মোট ক্রেডিট (ডিগ্রি শেষে)</label><input id="target-total" type="number" min="0" step="0.5" value="90"></div>'
            '<div class="res-box" id="target-result"></div></div></div>'
            '<div><div class="panel"><h2>সূত্র</h2><div class="formula"><h3>প্রয়োজনীয় GPA</h3>'
            '<p><strong>প্রয়োজনীয় GPA = (লক্ষ্য CGPA × মোট ক্রেডিট − অর্জিত গ্রেড পয়েন্ট) ÷ বাকি ক্রেডিট</strong></p>'
            '<p class="muted small">উদাহরণ: বর্তমান ৩.৫০ (৬০ ক্রেডিট), লক্ষ্য ৩.৭৫ (মোট ৯০ ক্রেডিট) → '
            'প্রয়োজন (৩.৭৫×৯০ − ৩.৫০×৬০) ÷ ৩০ = ৪.২৫ — ৪.০০-এর বেশি, তাই এই লক্ষ্য অর্জন সম্ভব নয়।</p></div></div></div></div></div>'
            + faq_html(p["faqs"])
            + related_html(p["slug"], ["cgpa-calculator", "semester-gpa-calculator", "cgpa-to-percentage-calculator", "grading-scale"])
            + '<script src="/assets/js/calc.js"></script>'
            '<script>EDU.wireTarget();</script>')

def body_grading(p):
    return (calc_head_html(p) +
            '<div class="container"><div class="calc-grid"><div>'
            '<div class="panel"><h2>UGC গ্রেডিং স্কেল — বিশ্ববিদ্যালয় (৪.০০)</h2>%s'
            '<p class="muted">বাংলাদেশের বিশ্ববিদ্যালয়গুলোতে ব্যবহৃত UGC-র মানসম্মত স্কেল। '
            'CGPA = Σ (ক্রেডিট × গ্রেড পয়েন্ট) ÷ Σ ক্রেডিট।</p></div>'
            '<div class="panel"><h2>SSC/HSC গ্রেডিং স্কেল (৫.০০)</h2>%s'
            '<p class="muted">SSC ও HSC পরীক্ষায় ব্যবহৃত স্কেল। GPA = (মূল বিষয়ের গ্রেড পয়েন্ট + ৪র্থ বিষয়ের বোনাস) ÷ মূল বিষয়ের সংখ্যা।</p></div>'
            '</div><div>'
            '<div class="panel"><h2>পাসের নিয়ম</h2><p>যেকোনো একটি মূল বিষয়ে ফেল (F) করলে সামগ্রিক ফলাফল F হয়। '
            '৪র্থ বিষয়ে ফেল করলে বোনাস শূন্য হয়, কিন্তু মূল বিষয়গুলো পাস থাকলে ফলাফল F হয় না। '
            'প্রতিটি মূল বিষয় আলাদাভাবে পাস করতে হয় — ৪র্থ বিষয়ের বোনাস মূল বিষয়ের ফেল ঢাকতে পারে না।</p>'
            '<p>৪র্থ বিষয়ের বোনাস = (৪র্থ বিষয়ের গ্রেড পয়েন্ট − ২.০০), যখন গ্রেড পয়েন্ট ২.০০-এর বেশি হয়। '
            'HSC-তে ৪র্থ বিষয়ের দুটি পত্রের প্রতিটির বোনাস আলাদাভাবে যোগ হয়। চূড়ান্ত GPA কখনো ৫.০০-এর বেশি হয় না।</p></div>'
            '<div class="panel"><h2>এই স্কেলে হিসাব করুন</h2><p>'
            '<a href="%s">CGPA ক্যালকুলেটর</a><br><a href="%s">SSC GPA ক্যালকুলেটর</a><br>'
            '<a href="%s">HSC GPA ক্যালকুলেটর</a><br><a href="%s">সেমিস্টার GPA ক্যালকুলেটর</a></p></div>'
            '</div></div></div>'
            + faq_html(p["faqs"])
            + related_html(p["slug"], ["cgpa-calculator", "ssc-gpa-calculator", "hsc-gpa-calculator", "cgpa-to-percentage-calculator"])
            + '<script src="/assets/js/calc.js"></script>'
            ) % (grade_table(UGC_TABLE, "UGC গ্রেডিং স্কেল (৪.০০)"),
                 grade_table(GPA5_TABLE, "SSC/HSC গ্রেডিং স্কেল (৫.০০)"),
                 page_url("cgpa-calculator"), page_url("ssc-gpa-calculator"),
                 page_url("hsc-gpa-calculator"), page_url("semester-gpa-calculator"))

def body_developer(p):
    return (calc_head_html(p) +
            '<div class="container"><div class="dev-card">'
            '<span class="badge">Full Stack Web Developer</span>'
            '<h1 style="margin-top:14px">SP Siam Ahmed</h1>'
            '<p class="muted">এমডি সিয়াম — SP Siam Ahmed নামে পরিচিত। Full Stack Web Developer, CEO — Nlith Agency। '
            'বাংলাদেশের শিক্ষার্থীদের জন্য বিনামূল্যে শিক্ষামূলক টুল তৈরি করেন।</p>'
            '<h2 style="margin-top:20px">এই সাইট সম্পর্কে</h2>'
            '<p>এডুকেশন টুলস হাব বাংলাদেশের শিক্ষার্থীদের জন্য তৈরি — CGPA, GPA, শতকরা রূপান্তর ও টার্গেট CGPA-র '
            '১৯টি টুল, বাংলায়, সম্পূর্ণ বিনামূল্যে। সব হিসাব আপনার ব্রাউজারেই হয়; কোনো রেজিস্ট্রেশন লাগে না।</p>'
            '<p><a class="btn" href="https://nlith-agency.netlify.app/">Nlith Agency দেখুন</a></p>'
            '</div></div>'
            '<script src="/assets/js/calc.js"></script>')

BODY_BUILDERS = {
    "home": body_home, "cgpa": body_cgpa, "gpa5": body_gpa5, "uni": body_uni,
    "convert4": lambda p: body_convert(p, 4), "convert5": lambda p: body_convert(p, 5),
    "semester": body_semester, "target": body_target, "grading": body_grading,
    "developer": body_developer,
}

def render_page(p):
    body = BODY_BUILDERS[p["kind"]](p)
    tail = "" if p["kind"] == "home" else ""
    # home page still needs calc.js for search + FAQ accordion
    script = '<script src="/assets/js/calc.js"></script>' if p["kind"] == "home" else ""
    return head_html(p) + header_html(p["slug"]) + body + footer_html() + script + "</body></html>"

def build():
    built = []
    for p in PAGES:
        out_dir = OUT if p["slug"] == "" else os.path.join(OUT, p["slug"])
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(render_page(p))
        built.append(p["slug"] or "/")
    # sitemap.xml
    urls = "".join(
        '  <url><loc>%s</loc><changefreq>weekly</changefreq><priority>%s</priority></url>\n'
        % (page_url(p["slug"]), "1.0" if p["slug"] == "" else "0.8")
        for p in PAGES)
    with open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + '</urlset>\n')
    # robots.txt
    with open(os.path.join(OUT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write("User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % BASE)
    print("Built %d pages: %s" % (len(built), ", ".join(built)))

if __name__ == "__main__":
    build()
