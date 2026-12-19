# Chittagong Rural Eye Hospital & Phaco Center

Bengali name (as on the hospital poster): **চট্টগ্রাম গ্রামীণ চক্ষু হাসপাতাল এন্ড ফ্যাকো সেন্টার** — shown prominently
alongside the English name in the header, hero and footer.

Premium website foundation. Developer: **DARK IBRAHIM** (Website Developer,
Cyber Security Expert & Bug Hunter, Cyber Security Tools Developer).

**Status: production website, approved for hosting by DARK IBRAHIM on 2026-12-15.**
Live URL: https://ibrahim-web-studio.github.io/chittagong-rural-eye-hospital/
The approved doctor directory from the hospital poster supplied by
DARK IBRAHIM on 2026-12-15 is included: 5 active doctors plus the hospital
advisor shown separately. Excluded doctor record removed 2026-12-15. Public copy is client-ready Bengali with neutral contact messages for
unconfirmed details; remaining owner-confirmation items are listed in
`docs/OWNER_CONFIRMATION_NEEDED.md`. Confirmed address
(Bengali prominent, English secondary): শাহ আমানত টাওয়ার, মেডিম্যাক্স-এর তৃতীয় তলা, ফাস্ট সিকিউরিটি ইসলামী ব্যাংকের পাশে, কাপ্তাই রাস্তার মাথা, মোহড়া, চাঁদগাঁও, চট্টগ্রাম। / Shah Amanat Tower, Medimax 3rd Floor, Beside First Security Islami Bank, Kaptai Road Matha, Mohora, Chandgaon, Chattogram, Bangladesh.
Hospital call numbers 01978-440607 and 01729-440070, WhatsApp
01618-834235 and manager নাজিম voice-call 01860-090951 were confirmed by
DARK IBRAHIM on 2026-12-15 and are published on the website (manager
number is not labelled WhatsApp). Service claims visible on the poster are
NOT published — they need separate approval/confirmation. The admin dashboard is a structure prototype with no
backend and no authentication (noindex).

## Preview locally

Open `index.html` directly in a browser (works offline), or serve the folder:

```bash
python3 -m http.server 8000
# then open http://localhost:8000/  and  http://localhost:8000/admin/
```

## Structure

- `index.html` — public website (Bengali-first, mobile-first, accessible;
  hero hospital card, Why Choose Us, gallery, contact with address)
- `admin/index.html` — dashboard structure prototype (noindex, no auth)
- `assets/css/main.css` — original design system (Deep Navy / Royal Blue /
  Premium White / Medical Teal)
- `assets/js/main.js` — nav, FAQ, active section, WhatsApp appointment
  request builder (website stores nothing; patient sends via WhatsApp)
- `assets/images/developer-dark-ibrahim-logo.png` — DARK IBRAHIM developer
  logo (pencil-sketch portrait supplied by him 2026-12-15) in the footer credit
- `assets/images/hospital-building.jpg` — building/signboard crop from the
  supplied hospital poster (star/QR/contact strip excluded)
- `assets/images/hospital-logo.jpg` / `hospital-logo-mark.jpg` — CGCH hospital
  logo supplied by DARK IBRAHIM 2026-12-15 (white margins trimmed, eye-mark
  cropped for header/favicon; not redrawn or recolored)
- `assets/images/gallery/` — 20 gallery photos plus building and logo
  (22 gallery items) supplied by DARK IBRAHIM 2026-12-15
  (optimized, EXIF stripped; one near-duplicate chamber copy skipped;
  operation theatre equipment copy privacy-cropped to microscope/phaco
  machine only, patient face completely out of frame;
  final patient/staff consent confirmation still to be recorded)
- `data/site-config.example.json` — configurable data structure with editable
  doctor profiles (5 active + 1 advisor;
  architecture only, page does not fetch it)
- `docs/ARCHITECTURE.md`, `docs/BACKEND_PLAN.md`, `docs/DATA_VERIFICATION.md`,
  `docs/OWNER_CONFIRMATION_NEEDED.md`
- `404.html`, `robots.txt`, `sitemap.xml` (production SEO for the GitHub Pages URL)
- `tests.py` — stdlib checks: `python3 tests.py`


## Deployment

Hosted on GitHub Pages at https://ibrahim-web-studio.github.io/chittagong-rural-eye-hospital/
(indexable; admin stays noindex). Appointment requests go through WhatsApp;
a secure backend for appointments/admin remains future work
(`docs/BACKEND_PLAN.md`).
