#!/usr/bin/env python3
"""Production quality checks. Stdlib only. Run: python3 tests.py"""
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
passed, failed = 0, []


def check(name, condition):
    global passed
    if condition:
        passed += 1
        print(f"PASS  {name}")
    else:
        failed.append(name)
        print(f"FAIL  {name}")


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


# Required files
required = [
    "index.html", "admin/index.html", "assets/css/main.css", "assets/js/main.js",
    "assets/images/developer-dark-ibrahim-logo.png",
    "assets/images/hospital-logo.jpg", "assets/images/hospital-logo-mark.jpg",
    "assets/images/hospital-building.jpg",
    "assets/images/favicon.png", "assets/images/apple-touch-icon.png",
    "data/site-config.example.json",
    "docs/ARCHITECTURE.md", "docs/BACKEND_PLAN.md", "docs/DATA_VERIFICATION.md",
    "README.md", "404.html", "robots.txt", "sitemap.xml", "tests.py",
]
for rel in required:
    check(f"exists: {rel}", (ROOT / rel).is_file())

index = read("index.html")
admin = read("admin/index.html")
css = read("assets/css/main.css")
js = read("assets/js/main.js")
all_text = index + admin + css + js

# Document basics
check("index lang=bn (Bengali-first)", '<html lang="bn">' in index)
check("index viewport meta", 'name="viewport"' in index)
check("index charset", 'charset="UTF-8"' in index)
check("index title has hospital name", "Chittagong Rural Eye Hospital" in index.split("</title>")[0])
check("index indexable for production", 'name="robots" content="index, follow"' in index and "noindex" not in index)
check("admin noindex", 'name="robots" content="noindex' in admin)
check("skip link present", "skip-link" in index and "skip-link" in admin)
check("production canonical URL", 'rel="canonical" href="https://ibrahim-web-studio.github.io/chittagong-rural-eye-hospital/"' in index)
check("production sitemap + robots", "https://ibrahim-web-studio.github.io/chittagong-rural-eye-hospital/" in read("sitemap.xml")
      and "Sitemap: https://ibrahim-web-studio.github.io/chittagong-rural-eye-hospital/sitemap.xml" in read("robots.txt")
      and "Disallow: /admin/" in read("robots.txt")
      and "Disallow: /\n" not in read("robots.txt"))

# 10 public sections
for anchor in ["home", "about", "services", "specialists", "schedules",
               "appointment", "phaco", "why-choose", "gallery", "contact", "faq"]:
    check(f"public section #{anchor}", f'id="{anchor}"' in index)

# Admin sections
for label in ["Overview", "Doctors", "Appointments", "Schedules", "Services",
              "Gallery", "Website Content", "Inquiries", "Settings",
              "Doctor Management", "Appointment Management", "Admin Profile"]:
    check(f"admin section: {label}", label in admin)
check("admin labelled Backend Not Connected", "Backend Not Connected" in admin)
check("admin labelled Authentication Not Activated", "Authentication Not Activated" in admin)

# Phase 02/03: client-ready public copy, no unfinished phrases
for phrase in ["তথ্য নিশ্চিত হওয়ার বাকি", "পরে যোগ করা হবে", "তথ্য পরে দেওয়া হবে",
               "প্রিভিউ সংস্করণ", "চূড়ান্ত ওয়েবসাইট নয়", "অফিসিয়াল ছবি এখনো যোগ হয়নি",
               "এখনো চালু হয়নি", "এখনো নিশ্চিত হয়নি", "কাঠামো তৈরি", "badge-pending",
               "photo-note", "যোগ করা হবে", "জানানো হবে"]:
    check(f"unfinished public phrase absent: {phrase}", phrase not in index and phrase not in js)
check("neutral contact message present", index.count("বিস্তারিত জানতে হাসপাতালের সাথে যোগাযোগ করুন") >= 1)
check("WhatsApp appointment workflow copy", all(x in index for x in [
      "হোয়াটসঅ্যাপে অ্যাপয়েন্টমেন্টের অনুরোধ পাঠান",
      "ওয়েবসাইটে আপনার তথ্য জমা হবে না",
      "অ্যাপয়েন্টমেন্ট নিশ্চিত হবে হাসপাতালের উত্তর পাওয়ার পর"]))
check("WhatsApp workflow JS encoding + open", "encodeURIComponent" in js
      and "https://wa.me/8801618834235?text=" in js and "window.open" in js)
check("owner confirmation doc exists", (ROOT / "docs/OWNER_CONFIRMATION_NEEDED.md").is_file()
      and "Opening hours" in read("docs/OWNER_CONFIRMATION_NEEDED.md"))
check("form does not claim success", "successfully" not in (index + js).lower()
      and "booking confirmed" not in (index + js).lower())
check("js stores no personal data", "localStorage" not in js and "sessionStorage" not in js)
check("js sends nothing", "fetch(" not in js and "XMLHttpRequest" not in js)
# No Bangladeshi mobile numbers invented (01[3-9] + 8 digits), excluding FB id URL
scrubbed = index.replace("61597188071401", "")
check("no invented phone number", not re.search(r"\b01[3-9]\d{8}\b", scrubbed + admin))
# MD explicitly confirmed Shafiqul consultant line naming Fatikchhari
# Eye Hospital 2026-12-15; allow that exact line only, no other copied content.
check("no Fatikchhari content copied except MD-confirmed consultant line",
      "fatikchhari" not in all_text.lower()
      and all_text.count("ফটিকছড়ি") == 1
      and "কনসালট্যান্ট, ফটিকছড়ি চক্ষু হসপিটাল" in all_text)
check("no other-religion greeting", "নমস্কার" not in all_text and "namaskar" not in all_text.lower())
check("no hardcoded password/secret",
      not re.search(r"(password|api[_-]?key|secret)\s*[:=]\s*['\"][^'\"]+['\"]", all_text, re.I))

# Developer credit
for text in ["DARK IBRAHIM", "Website Developer", "Cyber Security Expert",
             "Bug Hunter", "Cyber Security Tools Developer",
             "https://t.me/Hunter_1B4H14", "@Hunter_1B4H14",
             "https://www.facebook.com/profile.php?id=61597188071401"]:
    check(f"developer credit: {text}", text in index)
logo_path = ROOT / "assets/images/developer-dark-ibrahim-logo.png"
check("developer logo is real PNG",
      logo_path.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n")
check("developer logo referenced in footer",
      'src="assets/images/developer-dark-ibrahim-logo.png"' in index
      and 'alt="DARK IBRAHIM logo"' in index)
check("old developer photo not referenced in public page",
      "developer-dark-ibrahim.jpg" not in index)
check("old developer photo asset removed",
      not (ROOT / "assets/images/developer-dark-ibrahim.jpg").exists())
check("wrong logo not referenced", "7766_0_gxl0" not in all_text)
check("developer credit heading in English",
      index.count("Website Developed By") >= 3
      and "ওয়েবসাইট তৈরি করেছেন" not in index
      and "ওয়েবসাইট নির্মাতার তথ্য" not in index
      and "DARK IBRAHIM-এর লোগো" not in index)
check("developer aria-label in English",
      'aria-label="Website developer information"' in index)
check("404 developer credit in English",
      "Website Developed By DARK IBRAHIM" in read("404.html")
      and "ওয়েবসাইট তৈরি করেছেন" not in read("404.html"))

# Hospital CGCH logo (supplied 2026-12-15, trimmed/cropped only)
for rel in ["assets/images/hospital-logo.jpg", "assets/images/hospital-logo-mark.jpg"]:
    check(f"hospital logo real JPEG: {rel}",
          (ROOT / rel).read_bytes()[:3] == b"\xff\xd8\xff")
check("hospital logo mark in header with CGCH alt",
      'src="assets/images/hospital-logo-mark.jpg"' in index
      and 'alt="হাসপাতালের লোগো"' in index)
check("full hospital logo in footer with CGCH alt",
      'src="assets/images/hospital-logo.jpg"' in index
      and 'alt="হাসপাতালের লোগো — CGCH"' in index)
check("favicon + apple-touch from hospital logo",
      'href="assets/images/favicon.png"' in index
      and 'href="assets/images/apple-touch-icon.png"' in index
      and (ROOT / "assets/images/favicon.png").read_bytes()[:8] == b"\x89PNG\r\n\x1a\n")
check("approved site names unchanged",
      "Chittagong Rural Eye Hospital &amp; Phaco Center" in index
      and "চট্টগ্রাম গ্রামীণ চক্ষু হাসপাতাল এন্ড ফ্যাকো সেন্টার" in index)

# Design tokens
for token in ["--navy:#071a33", "--royal:#1450b4", "--teal:#0e9b8a",
              "prefers-reduced-motion", ":focus-visible"]:
    check(f"css token/feature: {token}", token in css)

# Images have alt; internal anchors resolve
class Parser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.hrefs, self.imgs_no_alt = set(), [], []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        if tag == "a" and a.get("href", "").startswith("#"):
            self.hrefs.append(a["href"][1:])
        if tag == "img" and not a.get("alt", "").strip():
            self.imgs_no_alt.append(a.get("src", "?"))

for name, html in [("index", index), ("admin", admin)]:
    p = Parser(); p.feed(html)
    check(f"{name}: all images have alt", not p.imgs_no_alt)
    unresolved = [h for h in p.hrefs if h and h not in p.ids]
    check(f"{name}: internal anchors resolve", not unresolved)
    if unresolved:
        print("   unresolved:", unresolved)

# Local asset references exist
for ref in re.findall(r'(?:href|src)="((?:assets|\.\./assets)/[^"]+)"', index + admin):
    rel = ref.replace("../", "")
    check(f"asset exists: {ref}", (ROOT / rel).is_file())

# Data config structure
data = json.loads(read("data/site-config.example.json"))
check("config gallery has supplied building+logo+20 photos", len(data["gallery"]) == 22
      and any(g["src"] == "assets/images/hospital-building.jpg" for g in data["gallery"])
      and any(g["src"] == "assets/images/hospital-logo.jpg" for g in data["gallery"]))
check("config booking disabled", data["appointment"]["onlineBookingEnabled"] is False)
check("config hospital pending", data["hospital"]["verificationStatus"] == "pending")
check("config developer telegram", data["developer"]["telegram"] == "https://t.me/Hunter_1B4H14")

# Approved doctor directory (supplied 2026-12-15)
active_doctors = [d for d in data["doctors"] if d["section"] == "doctor" and d["status"] == "active"]
advisors = [d for d in data["doctors"] if d["section"] == "advisor" and d["status"] == "active"]
inactive = [d for d in data["doctors"] if d["status"] == "inactive"]
check("config exactly 5 active doctors + 1 advisor", len(active_doctors) == 5 and len(advisors) == 1 and len(data["doctors"]) == 6)
check("config no inactive doctor profiles", len(inactive) == 0)
check("config directory counts 5 doctors + 1 advisor, no inactive count",
      data["doctorDirectory"]["activeDoctorCount"] == 5
      and data["doctorDirectory"]["advisorCount"] == 1
      and "inactiveCount" not in data["doctorDirectory"])
check("config schedules for 5 doctors", len(data["schedules"]) == 5)
# DARK IBRAHIM correction 2026-12-15: Shafiqul Islam has no Sunday chamber.
shafiqul_schedules = ["প্রতি শুক্রবার সকাল ১০টা - দুপুর ২টা পর্যন্ত।",
                      "সোমবার সন্ধ্যা ৬টা থেকে রাত ৯টা পর্যন্ত।"]
shafiqul_profile = next(d for d in data["doctors"] if d["id"] == "shafiqul-islam")
shafiqul_schedule = next(s for s in data["schedules"] if s["doctorId"] == "shafiqul-islam")
check("Shafiqul profile schedules Friday+Monday only",
      shafiqul_profile["schedules_bn"] == shafiqul_schedules)
check("Shafiqul schedule record Friday+Monday only",
      shafiqul_schedule["schedules_bn"] == shafiqul_schedules)
check("Shafiqul Sunday entry absent from index",
      "রবিবার" not in index
      and all(phrase in index for phrase in shafiqul_schedules))

expected_doctors = {
    "ডাঃ মোঃ রাফায়েত হোসেন": ["এ-৭৪৭১৯", "সহকারী অধ্যাপক",
        "সহকারী অধ্যাপক, লায়ন্স চক্ষু হসপিটাল চট্টগ্রাম",
        "ফেলো অকুলোপ্লাস্টি এবং অকুলার অনকোলজি",
        "জাতীয় চক্ষু বিজ্ঞান ইন্সটিটিউট",
        "প্রতি শুক্রবার সন্ধ্যা ৬টা থেকে রাত ৯টা পর্যন্ত।", "মঙ্গলবার সন্ধ্যা ৬টা থেকে রাত ৯টা পর্যন্ত।"],
    "ডাঃ মোঃ শফিকুল ইসলাম": ["এ-৬৯০৩৮", "বিসিএস (স্বাস্থ্য)", "চট্টগ্রাম মেডিকেল কলেজ ও হাসপাতাল",
        "কনসালট্যান্ট, ফটিকছড়ি চক্ষু হসপিটাল",
        "প্রতি শুক্রবার সকাল ১০টা - দুপুর ২টা পর্যন্ত।",
        "সোমবার সন্ধ্যা ৬টা থেকে রাত ৯টা পর্যন্ত।"],
    "ডাঃ শারমিন আক্তার": ["এ-৭৬২২৩", "সিনিয়র মেডিকেল অফিসার",
        "প্রতি শনি ও বৃহস্পতিবার সন্ধ্যা ৬টা থেকে রাত ৮.৩০ মিঃ পর্যন্ত"],
    "ডাঃ জান্নাতুল ফেরদৌস": ["এ-১১৩১৪৬", "চক্ষু বিশেষজ্ঞ",
        "প্রতি শনিবার সকাল ১০টা থেকে দুপুর ২টা।"],
    "ডাঃ ওমর ফারুক": ["এ-৭৫২৯৫", "এমপি এইচ",
        "চেম্বারের সময় জানতে হাসপাতালে কল করুন"],
}
for name, phrases in expected_doctors.items():
    check(f"doctor published: {name}", name in index)
    for phrase in phrases:
        check(f"doctor detail exact: {phrase[:40]}", phrase in index)
check("5 doctor cards + 1 advisor card", index.count('class="doctor-card"') == 5
      and index.count("advisor-card") >= 1)
check("advisor separate section", "হাসপাতালের উপদেষ্টা" in index and "advisor-block" in index)
avatar_bodies = re.findall(r'class="doctor-avatar[^"]*" aria-hidden="true">(.*?)</span>', index)
check("4 remaining doctor/advisor avatars use eye SVG icon",
      len(avatar_bodies) == 4
      and all(b.startswith('<svg class="doctor-avatar-icon"') for b in avatar_bodies))
check("no initial-letter avatar placeholders",
      not any(re.search(r"[ঀ-৿]", re.sub(r"<[^>]+>", "", b)) for b in avatar_bodies))
check("no official-photo note on doctor cards", "অফিসিয়াল ছবি" not in index)
check("no poster wording anywhere in public index",
      "পোস্টার" not in index and "poster" not in index.lower())
for phrase in ["অধ্যাপক ডাঃ মোহাম্মদ শওকত কবির", "এমবিবিএস, ডিও (ঢিইউ), এমএস (বিএসএমএমইউ)",
               "চেয়ারম্যান ও বিভাগীয় প্রধান, কমিউনিটি অফথালমোলজি, বিএসএমএমইউ, ঢাকা"]:
    check(f"advisor detail exact: {phrase[:40]}", phrase in index)
doctor_select = index.split('id="doctorSelect"')[1].split("</select>")[0]
doctor_option_values = re.findall(r'<option value="([^"]*)">', doctor_select)
check("appointment dropdown has exactly 5 doctor options",
      doctor_option_values == ["", "rafayet-hossain", "shafiqul-islam",
                               "sharmin-aktar", "jannatul-ferdous", "omar-faruk"])
schedule_body = index.split('class="schedule-table"')[1].split("</tbody>")[0]
schedule_rows = re.findall(r'<th scope="row">([^<]+)</th>', schedule_body)
check("schedule table has exactly 5 doctor rows in directory order",
      schedule_rows == list(expected_doctors.keys()))
check("admin counts 5 active doctors + 1 advisor, no inactive record",
      "5 active doctor profiles" in admin and "1 hospital advisor profile" in admin
      and "inactive, unpublished profile" not in admin
      and "inactive unpublished profile" not in admin)
preview_path = ROOT.parent / "your_files/chittagong-rural-eye-hospital-phase03/chittagong-rural-eye-hospital-phase03-preview.html"
if preview_path.is_file():
    preview = preview_path.read_text(encoding="utf-8")
    check("preview dropdown has exactly 5 doctor options",
          re.findall(r'<option value="([^"]*)">',
                     preview.split('id="doctorSelect"')[1].split("</select>")[0])
          == ["", "rafayet-hossain", "shafiqul-islam", "sharmin-aktar",
              "jannatul-ferdous", "omar-faruk"])
    check("no poster wording in standalone preview",
          "পোস্টার" not in preview and "poster" not in preview.lower())
    check("preview has 5 doctors + advisor", all(n in preview for n in expected_doctors)
          and "অধ্যাপক ডাঃ মোহাম্মদ শওকত কবির" in preview)
    check("Shafiqul Sunday entry absent from preview",
          "রবিবার" not in preview
          and all(phrase in preview for phrase in shafiqul_schedules))
    check("preview embeds developer logo", "data:image/png;base64," in preview
          and 'alt="DARK IBRAHIM logo"' in preview)
    check("preview has no old developer photo", "developer-dark-ibrahim.jpg" not in preview)
    check("preview developer credit in English",
          preview.count("Website Developed By") >= 3
          and "ওয়েবসাইট তৈরি করেছেন" not in preview)
    check("preview avatars use eye SVG, no initials",
          preview.count('class="doctor-avatar-icon"') == 4)
    check("preview embeds hospital + developer logos",
          preview.count("data:image/jpeg;base64,") >= 2
          and "data:image/png;base64," in preview
          and 'alt="হাসপাতালের লোগো"' in preview
          and 'alt="হাসপাতালের লোগো — CGCH"' in preview)
    check("preview has address + why-choose + building alt",
          "শাহ আমানত টাওয়ার" in preview and "কেন আমাদের বেছে নেবেন" in preview
          and "ভবন ও সাইনবোর্ড" in preview and "রবিবার" not in preview)

# Address approved 2026-12-15; phaco outcome/cost claims still NOT approved
for phrase in ["সেলাইবিহীন", "সর্বনিম্ন খরচে", "রক্তপাত বিহীন", "ব্যাণ্ডেজ বিহীন", "ইনজেকশন বিহীন"]:
    check(f"unapproved medical claim absent: {phrase}", phrase not in index)
for phrase in ["শাহ আমানত টাওয়ার, মেডিম্যাক্স-এর তৃতীয় তলা, ফাস্ট সিকিউরিটি ইসলামী ব্যাংকের পাশে, কাপ্তাই রাস্তার মাথা, মোহড়া, চাঁদগাঁও, চট্টগ্রাম।",
               "Shah Amanat Tower, Medimax 3rd Floor, Beside First Security Islami Bank, Kaptai Road Matha, Mohora, Chandgaon, Chattogram, Bangladesh."]:
    check(f"approved address present: {phrase[:40]}", phrase in index)
check("config address bn+en confirmed", "মোহড়া, চাঁদগাঁও" in data["hospital"]["address_bn"]
      and "Kaptai Road Matha, Mohora, Chandgaon" in data["hospital"]["address_en"]
      and "Kaptai" in data["hospital"]["addressVerificationNote"])
check("old address spelling absent from index", "মোহরা" not in index and "Kachai" not in index)
check("hospital call numbers + tel links", all(x in index for x in
      ["01978-440607", "01729-440070", "tel:+8801978440607", "tel:+8801729440070", "হাসপাতালে কল করুন"])
      and "সাধারণ কল করার নম্বর নিশ্চিত হওয়ার বাকি" not in index
      and data["hospital"]["phoneNumbers"] == ["01978440607", "01729440070"])
check("no Bengali-digit phone in index", not re.search(r"০১[৩-৯][০-৯]{8}", index))
check("admin doctor workflow structure", "Editable profile fields" in admin
      and "Activate" in admin and "Deactivate" in admin and "5 active doctor profiles" in admin)
check("hero lead sentence updated per MD",
      "বিশেষজ্ঞ ডাক্তারদের তথ্য, চেম্বারের সময় আর যোগাযোগের নম্বরসহ সব তথ্য আমাদের ওয়েবসাইটে পাবেন।" in index
      and "সহজ বাংলায় এখানে পাবেন" not in index)
_about_section = index.split('id="about"', 1)[1].split('id="services"', 1)[0]
check("about intro address only per MD",
      "ঠিকানা: শাহ আমানত টাওয়ার, মেডিম্যাক্স-এর তৃতীয় তলা, ফাস্ট সিকিউরিটি ইসলামী ব্যাংকের পাশে, কাপ্তাই রাস্তার মাথা, মোহড়া, চাঁদগাঁও, চট্টগ্রাম।" in _about_section
      and "চাঁদগাঁওয়ের মোহড়ায় অবস্থিত আমাদের হাসপাতালে" not in index)
_hero_card = index.split('class="hero-hospital-body"', 1)[1].split('id="about"', 1)[0]
check("hero hospital card replaces readiness card",
      "আমাদের হাসপাতাল" in _hero_card and "ওয়েবসাইটের অবস্থা" not in index
      and "গুগল ম্যাপে পথ দেখুন" in _hero_card
      and "01618-834235" in _hero_card and "01978-440607" in _hero_card
      and "01729-440070" in _hero_card)
check("hero card specialist/advisor rows removed per MD, advisor section kept",
      "<span>বিশেষজ্ঞ ডাক্তার</span>" not in _hero_card
      and "<span>হাসপাতালের উপদেষ্টা</span>" not in _hero_card
      and "৫ জন" not in _hero_card
      and "অধ্যাপক ডাঃ মোহাম্মদ শওকত কবির" not in _hero_card
      and index.count("অধ্যাপক ডাঃ মোহাম্মদ শওকত কবির") == 1
      and 'id="advisor-title"' in index)
check("building image real JPEG + Bengali alt",
      (ROOT / "assets/images/hospital-building.jpg").read_bytes()[:3] == b"\xff\xd8\xff"
      and index.count('src="assets/images/hospital-building.jpg"') >= 2
      and "ভবন ও সাইনবোর্ড" in index)
check("why choose us honest points",
      all(x in index for x in ["কেন আমাদের বেছে নেবেন", "বিশেষজ্ঞ ডাক্তারগণ",
          "ফ্যাকো সেন্টার", "পরিষ্কার চেম্বারের সময়সূচি",
          "মোহড়া, চাঁদগাঁওতে অবস্থান"])
      and "সহজ বাংলায় তথ্য" not in index
      and "সাধারণ মানুষ যাতে সহজে বুঝতে পারেন" not in index
      and index.count('href="#why-choose"') >= 2)
check("gallery authentic assets, no consent note public",
      "হাসপাতালের ভবন" in index and "হাসপাতালের লোগো" in index
      and "অনুমতি ছাড়া" not in index)
check("contact appointment CTA", index.count('href="#appointment"') >= 3)
_ld = re.search(r'<script type="application/ld\+json">(.*?)</script>', index, re.S)
_ld_data = json.loads(_ld.group(1)) if _ld else {}
check("JSON-LD Hospital names+address+telephones",
      _ld_data.get("@type") == "Hospital"
      and "মোহড়া, চাঁদগাঁও" in _ld_data.get("address", {}).get("streetAddress", "")
      and _ld_data.get("telephone") == ["+8801978440607", "+8801729440070", "+8801618834235"]
      and "geo" not in _ld_data
      and "openingHours" not in _ld_data and "aggregateRating" not in _ld_data)
check("subtle reveal + reduced motion",
      "reveal" in css and "IntersectionObserver" in js
      and "prefers-reduced-motion" in css)
check("Bengali hospital name in title", "চট্টগ্রাম গ্রামীণ চক্ষু হাসপাতাল এন্ড ফ্যাকো সেন্টার" in index.split("</title>")[0])
check("Bengali hospital name prominent (header/hero/footer)", index.count("চট্টগ্রাম গ্রামীণ চক্ষু হাসপাতাল এন্ড ফ্যাকো সেন্টার") >= 4)
check("Bengali hospital name in admin", "চট্টগ্রাম গ্রামীণ চক্ষু হাসপাতাল এন্ড ফ্যাকো সেন্টার" in admin)
check("config Bengali hospital name", data["hospital"]["name_bn"] == "চট্টগ্রাম গ্রামীণ চক্ষু হাসপাতাল এন্ড ফ্যাকো সেন্টার")

# Bengali-first public copy (ordinary patients; English only for hospital
# English name, developer name/titles, Telegram/Facebook, CGCH in logo alt)
for phrase in ["হোম", "হাসপাতাল সম্পর্কে", "সেবাসমূহ", "বিশেষজ্ঞ ডাক্তারগণ",
               "চেম্বারের সময়", "অ্যাপয়েন্টমেন্ট নিন", "কল করুন — 01978-440607",
               "ফ্যাকো সেন্টার", "গ্যালারি", "যোগাযোগ", "সাধারণ জিজ্ঞাসা",
               "রোগীর নাম", "মোবাইল নম্বর", "ডাক্তার বেছে নিন",
               "হোয়াটসঅ্যাপে অ্যাপয়েন্টমেন্টের অনুরোধ পাঠান", "মেনু",
               "চেম্বারের সময়সূচি", "চেম্বারের সময় জানতে হাসপাতালে কল করুন"]:
    check(f"Bengali public copy: {phrase}", phrase in index)
for phrase in ["Eye care for our community", "Appointment Request", "Explore Services",
               "Website Readiness", "About Hospital", "Medical Services",
               "Eye Specialists", "Doctor Schedules", "Appointment Booking",
               "Hospital Gallery", "Contact &amp; Location", "Frequently asked questions",
               "Pending Verification", "Quick Links",
               "Patient name", "Mobile number", "Check My Request",
               "Phase 01 Foundation Preview"]:
    check(f"old English public heading absent: {phrase}", phrase not in index)
check("JS validation messages in Bengali",
      "লাল চিহ্ন দেওয়া ঘরগুলো" in js and "হোয়াটসঅ্যাপ খুলেছে" in js
      and "Please complete" not in js and "Your entries" not in js)
check("404 page Bengali-first", 'lang="bn"' in read("404.html")
      and "পেজটি পাওয়া যায়নি" in read("404.html"))



check("services neutral 4 categories", all(x in index for x in
      ["চোখ পরীক্ষা", "ফ্যাকো সেন্টার", "অপারেশন থিয়েটার", "চশমা ও ওষুধের অংশ"])
      and index.count('class="card service-card') == 4)
check("SEO OG absolute image/url + locale + canonical",
      'property="og:image" content="https://ibrahim-web-studio.github.io/chittagong-rural-eye-hospital/assets/images/hospital-logo.jpg"' in index
      and 'property="og:url" content="https://ibrahim-web-studio.github.io/chittagong-rural-eye-hospital/"' in index
      and 'property="og:locale" content="bn_BD"' in index
      and 'rel="canonical" href="https://ibrahim-web-studio.github.io/chittagong-rural-eye-hospital/"' in index)
check("accessibility FAQ + form describedby",
      'aria-controls="faq-a-1"' in index and 'aria-describedby="patientNameError"' in index
      and 'id="faq-q-1"' in index)
check("config WhatsApp appointment workflow",
      data["appointment"]["whatsappRequestEnabled"] is True
      and data["appointment"]["onlineBookingEnabled"] is False
      and data["appointment"]["backendConnected"] is False)
check("developer footer unchanged personal Telegram + Facebook",
      "https://t.me/Hunter_1B4H14" in index and "Darkhunterhex" not in index
      and "facebook.com/profile.php?id=61597188071401" in index)

# Hospital WhatsApp confirmed by MD 2026-12-15; manager voice-call separate
check("WhatsApp wa.me link exact + safe rel",
      index.count("https://wa.me/8801618834235") >= 6
      and index.count('href="https://wa.me/8801618834235" target="_blank" rel="noopener noreferrer"') >= 6)
check("WhatsApp display number + Bengali button",
      index.count("01618-834235") >= 6 and "হোয়াটসঅ্যাপে মেসেজ করুন" in index)
check("WhatsApp pending wording absent",
      "মোবাইল নম্বর নিশ্চিত হলে" not in index
      and "যোগাযোগের নম্বর নিশ্চিত হওয়ার বাকি" not in index
      and "হোয়াটসঅ্যাপ নিশ্চিত হলে" not in index)
check("floating WhatsApp button Bengali aria-label",
      'class="whatsapp-float"' in index
      and 'aria-label="হাসপাতালের হোয়াটসঅ্যাপে মেসেজ করুন — 01618-834235"' in index
      and ".whatsapp-float" in css and "prefers-reduced-motion" in css)
check("config WhatsApp confirmed",
      data["hospital"]["whatsapp"] == "01618834235"
      and data["hospital"]["whatsappDisplay"] == "01618-834235"
      and data["hospital"]["whatsappUrl"] == "https://wa.me/8801618834235"
      and data["hospital"]["phone"] == "01978440607")
check("manager Nazim contact card + tel link",
      "ম্যানেজার" in index and "নাজিম" in index
      and index.count("01860-090951") >= 2
      and index.count('href="tel:+8801860090951"') >= 2
      and "কল করুন" in index)
check("manager not labelled WhatsApp",
      "নাজিম</p><p class=\"manager-number\">মোবাইল: 01860-090951" in index
      and "https://wa.me/8801860090951" not in index)
check("config manager confirmed",
      data["hospital"]["manager"]["name"] == "Nazim"
      and data["hospital"]["manager"]["name_bn"] == "নাজিম"
      and data["hospital"]["manager"]["phone"] == "01860090951"
      and data["hospital"]["manager"]["phoneDisplay"] == "01860-090951"
      and data["hospital"]["manager"]["telUrl"] == "tel:+8801860090951")
if preview_path.is_file():
    _preview2 = preview_path.read_text(encoding="utf-8")
    check("preview has WhatsApp + manager contacts",
          "https://wa.me/8801618834235" in _preview2
          and "01618-834235" in _preview2
          and "01860-090951" in _preview2
          and "tel:+8801860090951" in _preview2
          and "নাজিম" in _preview2)


# Gallery photos supplied by MD 2026-12-15 (no staff/patient names in captions)
_gallery_files = [f"assets/images/gallery/operation-theatre-{i}.jpg" for i in range(1,5)] + ["assets/images/gallery/optical-medicine.jpg"]
_interior_files = ["assets/images/gallery/waiting-area.jpg", "assets/images/gallery/examination-equipment.jpg",
                   "assets/images/gallery/doctor-chamber.jpg", "assets/images/gallery/examination-room.jpg",
                   "assets/images/gallery/trial-lens.jpg"]
_new_files = ["assets/images/gallery/examination-room-wide.jpg",
              "assets/images/gallery/operation-theatre-equipment.jpg",
              "assets/images/gallery/office-room.jpg",
              "assets/images/gallery/reception.jpg"]
_latest_files = ["assets/images/gallery/eye-examination-1.jpg",
                 "assets/images/gallery/eye-examination-2.jpg",
                 "assets/images/gallery/reception-waiting.jpg",
                 "assets/images/gallery/waiting-room.jpg",
                 "assets/images/gallery/hospital-introduction.jpg",
                 "assets/images/gallery/hospital-building-exterior.jpg"]
check("20 gallery photo assets exist as JPEG",
      all((ROOT / f).is_file() and (ROOT / f).read_bytes()[:3] == b"\xff\xd8\xff" for f in _gallery_files + _interior_files + _new_files + _latest_files))
check("gallery Bengali captions/alt present",
      index.count("অপারেশন থিয়েটারে চোখের অপারেশন") >= 5
      and "চশমা ও ওষুধের অংশ" in index
      and all(f'src="{f}"' in index for f in _gallery_files + _interior_files + _new_files + _latest_files)
      and all(c in index for c in ["রোগীদের অপেক্ষার জায়গা", "চোখ পরীক্ষার যন্ত্র",
              "ডাক্তারের চেম্বার", "চোখ পরীক্ষার কক্ষ", "লেন্স পরীক্ষার সরঞ্জাম",
              "অপারেশন থিয়েটারের যন্ত্র", "অফিস কক্ষ", "রিসেপশন",
              "চোখ পরীক্ষা", "রিসেপশন ও অপেক্ষার জায়গা", "অপেক্ষার জায়গা",
              "হাসপাতালের পরিচিতি", "হাসপাতাল ভবন"])
      and index.count('src="assets/images/gallery/doctor-chamber.jpg"') == 1
      and index.count('class="gallery-item ') == 22
      and index.count('class="gallery-item ') == len(data["gallery"]))
check("operation equipment privacy crop dimensions + config note",
      'src="assets/images/gallery/operation-theatre-equipment.jpg" alt="অপারেশন থিয়েটারের মাইক্রোস্কোপ ও ফ্যাকো মেশিন" width="900" height="628"' in index
      and any(g["src"] == "assets/images/gallery/operation-theatre-equipment.jpg"
              and "1204x840" in g["note"] and "900x628" in g["note"]
              and "completely out of frame" in g["note"] for g in data["gallery"]))
check("phaco section uses operation theatre photo",
      'class="phaco-photo"' in index
      and index.count('src="assets/images/gallery/operation-theatre-4.jpg"') == 2)
check("gallery captions name no doctor/staff",
      all(name not in index.split('id="gallery"')[1].split('id="contact"')[0]
          for name in ["রাফায়েত", "শফিকুল", "শারমিন", "জান্নাতুল", "ওমর ফারুক", "শওকত", "নাজিম"]))
check("config gallery has 20 supplied photos pending final consent",
      len([g for g in data["gallery"] if g["src"].startswith("assets/images/gallery/")]) == 20
      and all(g["consentDocumented"] is False for g in data["gallery"] if g["src"].startswith("assets/images/gallery/")))
if preview_path.is_file():
    _preview3 = preview_path.read_text(encoding="utf-8")
    check("preview embeds gallery photos + captions",
          "অপারেশন থিয়েটারে চোখের অপারেশন" in _preview3
          and "চশমা ও ওষুধের অংশ" in _preview3
          and all(c in _preview3 for c in ["রোগীদের অপেক্ষার জায়গা", "চোখ পরীক্ষার যন্ত্র",
              "ডাক্তারের চেম্বার", "চোখ পরীক্ষার কক্ষ", "লেন্স পরীক্ষার সরঞ্জাম",
              "অপারেশন থিয়েটারের যন্ত্র", "অফিস কক্ষ", "রিসেপশন"])
          and "assets/images/gallery/" not in _preview3)


# Google Maps link supplied by MD 2026-12-15
check("Google Maps exact URL + Bengali button + safe rel",
      index.count("https://maps.app.goo.gl/Q5wG8CqjWwc3pGCN9?g_st=aw") >= 3
      and index.count("গুগল ম্যাপে পথ দেখুন") >= 3
      and 'href="https://maps.app.goo.gl/Q5wG8CqjWwc3pGCN9?g_st=aw" target="_blank" rel="noopener noreferrer"' in index)
check("map pending wording absent", "মানচিত্র নিশ্চিত" not in index)
check("config Google Maps URL",
      data["hospital"]["googleMapsUrl"] == "https://maps.app.goo.gl/Q5wG8CqjWwc3pGCN9?g_st=aw")
if preview_path.is_file():
    check("preview has Google Maps link",
          "https://maps.app.goo.gl/Q5wG8CqjWwc3pGCN9?g_st=aw" in preview_path.read_text(encoding="utf-8"))

# Phase 03 content cleanup
for phrase in ["reply পাওয়ার", "WhatsApp-এ", "কীভাবে কাজ করবে", "নিচে দেওয়া আছে",
               "সাধারণ কিছু প্রশ্নের উত্তর", "Phase 02", "Structure Prototype",
               "Public Website Preview", "published in preview", "আধুনিক যন্ত্র"]:
    check(f"phase03 removed wording absent: {phrase}",
          phrase not in index and phrase not in admin and phrase not in js)
for phrase in ["হোয়াটসঅ্যাপে অ্যাপয়েন্টমেন্টের অনুরোধ পাঠান",
               "অ্যাপয়েন্টমেন্ট নিশ্চিত হবে হাসপাতালের উত্তর পাওয়ার পর",
               "হাসপাতালের ভেতরের পরিবেশ ও সুবিধাগুলো ছবিতে দেখুন",
               "সাধারণ জিজ্ঞাসা"]:
    check(f"phase03 corrected copy: {phrase}", phrase in index)
check("phase03 no duplicate eyebrow headings",
      index.count('<p class="eyebrow">বিশেষজ্ঞ ডাক্তারগণ</p>') == 0
      and index.count('<p class="eyebrow">ফ্যাকো সেন্টার</p>') == 0
      and index.count('<p class="eyebrow">কেন আমাদের বেছে নেবেন</p>') == 0
      and index.count("হাসপাতালের উপদেষ্টা") == 1)
check("phase03 gallery captions not duplicated",
      "<span>আমাদের অপারেশন থিয়েটার</span>" not in index
      and "<span>হাসপাতালের রিসেপশন</span>" not in index
      and index.count('class="gallery-item ') == 22)
check("phase03 corrections doc exists",
      (ROOT / "docs/PHASE03_CONTENT_CORRECTIONS.md").is_file())


# Dark-background link contrast fix
check("hero call numbers use light link class",
      index.count('class="hero-call-link"') == 2
      and 'class="hero-call-link" href="tel:+8801978440607">01978-440607</a>' in index
      and 'class="hero-call-link" href="tel:+8801729440070">01729-440070</a>' in index)
check("dark-background links light high-contrast with underline/focus",
      ".hero-card a,.hero-note a,.band a:not(.btn),.site-footer a,.admin-side a{color:#8fd8ca}" in css
      and ".hero-card a,.hero-note a,.band a:not(.btn){text-decoration:underline" in css
      and ".hero-card a:focus-visible" in css)


# Hospital Facebook page supplied by MD 2026-12-15; developer Facebook separate
check("hospital Facebook page exact URL + Bengali label + safe rel",
      index.count("https://www.facebook.com/share/1CL6um2mdF/") == 3  # contact + footer links + JSON-LD sameAs
      and index.count("হাসপাতালের ফেসবুক পেজ") >= 2
      and index.count('href="https://www.facebook.com/share/1CL6um2mdF/" target="_blank" rel="noopener noreferrer"') == 2
      and 'class="card contact-facebook"' in index
      and 'class="footer-facebook"' in index
      and ".btn-facebook" in css)
check("config hospital Facebook page",
      data["contact"]["facebookPage"] == "https://www.facebook.com/share/1CL6um2mdF/"
      and data["hospital"]["facebookPage"] == "https://www.facebook.com/share/1CL6um2mdF/")
check("developer Facebook distinct from hospital Facebook page",
      index.count("https://www.facebook.com/profile.php?id=61597188071401") == 1
      and data["developer"]["facebook"] == "https://www.facebook.com/profile.php?id=61597188071401"
      and data["contact"]["facebookPage"] != data["developer"]["facebook"])
if preview_path.is_file():
    check("preview has hospital Facebook page",
          "https://www.facebook.com/share/1CL6um2mdF/" in preview_path.read_text(encoding="utf-8")
          and "হাসপাতালের ফেসবুক পেজ" in preview_path.read_text(encoding="utf-8"))



# Latest gallery photos supplied 2026-12-15 (poster excluded by MD decision)
check("latest gallery captions present",
      index.count("<strong>চোখ পরীক্ষা</strong>") == 2
      and all(c in index for c in ["<strong>রিসেপশন ও অপেক্ষার জায়গা</strong>",
              "<strong>অপেক্ষার জায়গা</strong>", "<strong>হাসপাতালের পরিচিতি</strong>",
              "<strong>হাসপাতাল ভবন</strong>"])
      and all(f'src="{f}"' in index and 'loading="lazy"' in index.split(f'src="{f}"')[1][:200] for f in _latest_files))
check("excluded poster claims absent from public site",
      all(p not in index for p in ["সর্বনিম্ন খরচ", "সেলাইবিহীন", "ব্যান্ডেজ বিহীন",
              "রক্তপাত বিহীন", "ইনজেকশন বিহীন"]))
check("owner doc notes new gallery consent pending",
      "2026-12-15" in read("docs/OWNER_CONFIRMATION_NEEDED.md")
      and "consent" in read("docs/OWNER_CONFIRMATION_NEEDED.md").lower())
if preview_path.is_file():
    _preview4 = preview_path.read_text(encoding="utf-8")
    check("preview embeds latest gallery captions",
          all(c in _preview4 for c in ["চোখ পরীক্ষা", "রিসেপশন ও অপেক্ষার জায়গা",
              "হাসপাতালের পরিচিতি", "হাসপাতাল ভবন"])
          and "assets/images/gallery/" not in _preview4)

# Operation + service list supplied by MD 2026-12-15 (Bengali only public)
_operations = ["ফ্যাকো অপারেশন", "এস আই সি এস অপারেশন", "ডিসিআর অপারেশন",
               "ডিসিটি অপারেশন", "ক্যালাজিয়ন অপারেশন", "বায়োপসি",
               "ঝুলে যাওয়া চোখের পাতার অপারেশন", "পাথরের চোখ লাগানো হয়",
               "চোখের পাওয়ার নির্ণয় করা হয়"]
_services_section = index.split('id="services"', 1)[1].split('id="specialists"', 1)[0]
check("operations heading + all 9 Bengali items in services",
      "সকল প্রকার চক্ষু রোগীদের চিকিৎসা সেবা প্রদান করা হয়" in _services_section
      and "অপারেশন ও সেবাসমূহ" in _services_section
      and all(f"<span>{item}</span>" in _services_section for item in _operations)
      and _services_section.count('class="operation-item"') == 9)
check("operations list Bengali only, no English terms",
      all(term not in _services_section.split("operations-list", 1)[1].split("</ul>", 1)[0]
          for term in ["Phaco", "SICS", "DCR", "DCT", "Chalazion", "Biopsy"]))
check("config operations 8 + eye power service",
      [o["title_bn"] for o in data["operations"]] == _operations[:8]
      and all(o["published"] is True for o in data["operations"])
      and any(s.get("title_bn") == "চোখের পাওয়ার নির্ণয় করা হয়"
              and s["published"] is True for s in data["services"]))
check("docs note operation list supplied 2026-12-15",
      "Operation list supplied by DARK IBRAHIM 2026-12-15"
      in read("docs/DATA_VERIFICATION.md"))
if preview_path.is_file():
    _preview5 = preview_path.read_text(encoding="utf-8")
    check("preview has operations list",
          "অপারেশন ও সেবাসমূহ" in _preview5
          and all(item in _preview5 for item in _operations))


# Diagnostic tests list supplied by MD 2026-12-15 (Bengali only public)
_diagnostics = ["অটোরিফ্র্যাকশন", "এসপিটি", "আইওপি", "এফডিটি", "আরবিএস",
                "এন/এস ওয়াশ", "শিরমার টিয়ার টেস্ট", "ফান্ডোস্কোপি",
                "সাইক্লোরিফ্র্যাকশন", "এফবি রিমুভাল", "বায়োমেট্রি", "সিএফপি",
                "বি-স্ক্যান", "মেমব্রেন রিমুভাল"]
check("diagnostics heading + all 14 Bengali items in services",
      "পরীক্ষা-নিরীক্ষা" in _services_section
      and all(f"<span>{item}</span>" in _services_section for item in _diagnostics)
      and _services_section.count('class="diagnostic-item"') == 14)
check("diagnostics list Bengali only, no English terms",
      all(term not in _services_section.split("diagnostics-list", 1)[1].split("</ul>", 1)[0]
          for term in ["AUTOREFRACTION", "SPT", "IOP", "FDT", "RBS", "SCHIRMER",
                       "FUNDOSCOPY", "CYCLOREFRACTION", "BIOMETRY", "B-SCAN",
                       "MEMBRANE"]))
check("config diagnostics 14 supplied by MD",
      [d["title_bn"] for d in data["diagnostics"]] == _diagnostics
      and all(d["published"] is True for d in data["diagnostics"]))
check("docs note diagnostic tests supplied 2026-12-15",
      "Diagnostic tests list supplied by DARK IBRAHIM 2026-12-15"
      in read("docs/DATA_VERIFICATION.md"))
if preview_path.is_file():
    _preview6 = preview_path.read_text(encoding="utf-8")
    check("preview has diagnostics list",
          "পরীক্ষা-নিরীক্ষা" in _preview6
          and all(item in _preview6 for item in _diagnostics))



# Doctor photos supplied by MD 2026-12-15 (Rafayet Hossain + Shafiqul Islam)
_doctor_photos = [
    ("rafayet-hossain", "ডাঃ মোঃ রাফায়েত হোসেন",
     "assets/images/doctors/dr-md-rafayet-hossain.jpg"),
    ("shafiqul-islam", "ডাঃ মোঃ শফিকুল ইসলাম",
     "assets/images/doctors/dr-md-shafiqul-islam.jpg"),
]
for _doc_id, _name, _path in _doctor_photos:
    _profile = next(d for d in data["doctors"] if d["id"] == _doc_id)
    check(f"doctor photo on card: {_name}",
          f'class="doctor-photo" src="{_path}" alt="{_name}"' in index
          and (ROOT / _path).is_file())
    check(f"config doctor photo path: {_doc_id}",
          _profile["photo"] == _path
          and "supplied-by-md-2026-12-15" in _profile["photoStatus"])
check("exactly 2 doctor photos, others keep eye icon",
      index.count('class="doctor-photo"') == 2
      and index.count('class="doctor-avatar-icon"') == 4)
check("docs note doctor photos supplied 2026-12-15",
      "Doctor photos for ডাঃ মোঃ রাফায়েত হোসেন and ডাঃ মোঃ শফিকুল ইসলাম"
      in read("docs/DATA_VERIFICATION.md"))
if preview_path.is_file():
    _preview7 = preview_path.read_text(encoding="utf-8")
    check("preview embeds both doctor photos",
          _preview7.count('class="doctor-photo"') == 2
          and all(f'alt="{name}"' in _preview7
                  for _id, name, _p in _doctor_photos))


# Shafiqul consultant line supplied/confirmed by MD 2026-12-15
check("Shafiqul consultant line on card",
      '<p class="doctor-role">কনসালট্যান্ট, ফটিকছড়ি চক্ষু হসপিটাল</p>' in index)
check("config Shafiqul consultant role supplied by MD",
      shafiqul_profile["role_bn"] == "কনসালট্যান্ট, ফটিকছড়ি চক্ষু হসপিটাল"
      and "consultant line supplied by MD 2026-12-15" in shafiqul_profile["source"])
check("docs note Shafiqul consultant supplied 2026-12-15",
      "কনসালট্যান্ট, ফটিকছড়ি চক্ষু হসপিটাল" in read("docs/DATA_VERIFICATION.md")
      and "supplied and confirmed by MD" in read("docs/OWNER_CONFIRMATION_NEEDED.md"))
if preview_path.is_file():
    check("preview has Shafiqul consultant line",
          "কনসালট্যান্ট, ফটিকছড়ি চক্ষু হসপিটাল"
          in preview_path.read_text(encoding="utf-8"))



# Glasses/medicine card text supplied by MD 2026-12-15
check("glasses/medicine card exact Bengali text + contact link kept",
      "<h3>চশমা ও ওষুধের অংশ</h3>" in index
      and "<p>ডাক্তারের পরামর্শ অনুযায়ী চশমা ও ঔষধ পাওয়া যায়।</p>" in index
      and "চশমা ও ওষুধের জন্য এখানে খোঁজ নিতে পারেন" not in index
      and '<a class="card-link" href="#contact">যোগাযোগ করুন</a>' in index)
check("config glasses/medicine description supplied by MD",
      next(s for s in data["services"] if s["id"] == "optical-medicine")["description_bn"]
      == "ডাক্তারের পরামর্শ অনুযায়ী চশমা ও ঔষধ পাওয়া যায়।")
check("docs note glasses/medicine card text supplied 2026-12-15",
      "চশমা ও ঔষধ পাওয়া যায়" in read("docs/DATA_VERIFICATION.md"))
if preview_path.is_file():
    check("preview has glasses/medicine card text",
          "ডাক্তারের পরামর্শ অনুযায়ী চশমা ও ঔষধ পাওয়া যায়।"
          in preview_path.read_text(encoding="utf-8"))

# Production audit fixes 2026-12-15
check("meta descriptions have no removed phrase", "সহজ বাংলায়" not in index)
check("JSON-LD production url/logo/sameAs",
      '"url": "https://ibrahim-web-studio.github.io/chittagong-rural-eye-hospital/"' in index and '"sameAs"' in index)
check("404 uses subpath-absolute assets/home",
      'href="/chittagong-rural-eye-hospital/assets/css/main.css"' in read("404.html")
      and 'href="/chittagong-rural-eye-hospital/"' in read("404.html"))
check("anchor scroll-margin under sticky header", "scroll-margin-top" in css)
check("WhatsApp popup detection (no noopener null return)",
      'window.open(url, "_blank")' in js and "opened.opener = null" in js)
check("README production status + live URL",
      "approved for hosting by DARK IBRAHIM" in read("README.md")
      and "https://ibrahim-web-studio.github.io/chittagong-rural-eye-hospital/" in read("README.md")
      and "NOT production" not in read("README.md"))

# Rafayet Hossain updated profile supplied by MD 2026-12-15
_rafayet_card = index.split("ডাঃ মোঃ রাফায়েত হোসেন</h3>")[1].split("</article>")[0]
check("Rafayet updated profile on card",
      all(p in _rafayet_card for p in [
          "সহকারী অধ্যাপক", "এমবিবিএস, এমএস (চক্ষু)",
          "সহকারী অধ্যাপক, লায়ন্স চক্ষু হসপিটাল চট্টগ্রাম",
          "ফেলো অকুলোপ্লাস্টি এবং অকুলার অনকোলজি",
          "জাতীয় চক্ষু বিজ্ঞান ইন্সটিটিউট", "এ-৭৪৭১৯"]))
check("Rafayet old profile lines removed from card",
      all(p not in _rafayet_card for p in [
          "বাংলাদেশ মেডিকেল বিশ্ববিদ্যালয়", "চক্ষু বিশেষজ্ঞ ও ফ্যাকো সার্জন",
          "চট্টগ্রাম গ্রামীণ চক্ষু হাসপাতাল"]))
_rafayet_profile = next(d for d in data["doctors"] if d["id"] == "rafayet-hossain")
check("config Rafayet updated profile supplied by MD",
      _rafayet_profile["role_bn"] == "সহকারী অধ্যাপক"
      and _rafayet_profile["affiliation_bn"] == "সহকারী অধ্যাপক, লায়ন্স চক্ষু হসপিটাল চট্টগ্রাম"
      and _rafayet_profile["fellowship_bn"] == "ফেলো অকুলোপ্লাস্টি এবং অকুলার অনকোলজি"
      and _rafayet_profile["fellowship_institution_bn"] == "জাতীয় চক্ষু বিজ্ঞান ইন্সটিটিউট"
      and "updated profile supplied by MD 2026-12-15" in _rafayet_profile["source"])
check("docs note Rafayet updated profile supplied 2026-12-15",
      "লায়ন্স চক্ষু হসপিটাল চট্টগ্রাম" in read("docs/DATA_VERIFICATION.md"))
if preview_path.is_file():
    _preview8 = preview_path.read_text(encoding="utf-8")
    check("preview has Rafayet updated profile",
          "সহকারী অধ্যাপক, লায়ন্স চক্ষু হসপিটাল চট্টগ্রাম" in _preview8
          and "ফেলো অকুলোপ্লাস্টি এবং অকুলার অনকোলজি" in _preview8)

print(f"\n{passed} passed, {len(failed)} failed")
if failed:
    print("Failed:", ", ".join(failed))
    sys.exit(1)
