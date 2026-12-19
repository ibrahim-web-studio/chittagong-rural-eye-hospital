# Architecture — Chittagong Rural Eye Hospital & Phaco Center

Developer: **DARK IBRAHIM** · Production website (GitHub Pages)

## Layers

| Layer | Phase 01 state | Technology |
|---|---|---|
| Public website | Built (foundation preview) | Vanilla HTML/CSS/JS, GitHub Pages compatible |
| Admin dashboard | Structure prototype only (`admin/index.html`, noindex) | Static HTML, no auth, no data |
| Backend API | **Not implemented** — see `BACKEND_PLAN.md` | Separate service, decided with hospital |
| Database | **Not implemented** | Decided with backend |

The public frontend never pretends backend features work: the appointment form
validates input only and clearly states booking is not activated. No personal
data is stored (no localStorage, no cookies, no transmission).

## Routing plan

Now (GitHub Pages, static):

- `/` → `index.html` with anchored sections: `#home #about #services
  #specialists #schedules #appointment #phaco #why-choose #gallery #contact #faq`
- `/admin/` → `admin/index.html` (prototype, noindex)
- `/404.html` → not-found page

Future (after backend + verified content): keep the same public URLs; split
sections into pages only if content volume needs it. Admin routes move behind
real authentication on the backend domain.

## Module map

| Module | Public surface | Admin surface | Backend entity |
|---|---|---|---|
| Hospital information | About, Contact | Content Management | `hospital_profile` |
| Doctor management | Eye Specialists | Doctor Management | `doctors` |
| Schedule management | Doctor Schedules | Schedule Management | `schedules` |
| Services management | Medical Services, Phaco Center | Services Management | `services` |
| Appointment management | Appointment form | Appointment Management | `appointments` |
| Gallery management | Hospital Gallery | Gallery Management | `gallery_items` |
| Inquiry management | Contact | Inquiry Management | `inquiries` |
| Authentication & authorization | — | Admin Profile, Security Settings | `users`, `roles`, `audit_log` |

## Data configuration

`data/site-config.example.json` defines the configurable structure (hospital
info, editable `doctors` profiles with `section` doctor/advisor and
`status` active/inactive, `schedules`, gallery with supplied building/logo assets, pending `services`,
verification status fields). Since 2026-12-15 it holds the approved poster
directory: 5 active doctors and 1 advisor (excluded doctor record
removed 2026-12-15). The public page renders only active profiles. Admin add/edit/activate/deactivate is a
backend-pending workflow structure only. It is architecture only in Phase 01: the public page does not
fetch it, so `file://` preview works offline. Values are filled only after
hospital verification (see `DATA_VERIFICATION.md`).

## Design system

Original design, not copied from any previous project. Tokens live in
`assets/css/main.css`: Deep Navy `#071a33`, Royal Blue `#1450b4`, Premium
White, Medical Teal `#0e9b8a`; system font stack with Georgia display serif
(no external font dependency, offline-safe); spacing/radius/shadow tokens;
mobile-first responsive layout; visible focus states; `prefers-reduced-motion`
support; semantic landmarks, skip link and ARIA labels.

## SEO / indexing

Phase 01 ships `noindex` meta and a blanket-disallow `robots.txt` because it
is a preview with unverified content. No canonical or sitemap is included —
there is no confirmed live domain, and inventing one would be wrong. Before
launch: confirm domain, remove noindex, allow public pages in robots.txt
(keep `/admin/` blocked), add a real `sitemap.xml`.

## Location & assets (2026-12-15)
Public address (Bengali prominent, confirmed 2026-12-15): শাহ আমানত টাওয়ার, মেডিম্যাক্স-এর তৃতীয় তলা, ফাস্ট সিকিউরিটি ইসলামী ব্যাংকের পাশে, কাপ্তাই রাস্তার মাথা, মোহড়া, চাঁদগাঁও, চট্টগ্রাম।
English: Shah Amanat Tower, Medimax 3rd Floor, Beside First Security Islami Bank, Kaptai Road Matha, Mohora, Chandgaon, Chattogram, Bangladesh. Road spelling কাপ্তাই / Kaptai confirmed (earlier "Kachai"
superseded). Hospital JSON-LD contains names, confirmed address and
telephone numbers (call 01978-440607, 01729-440070; WhatsApp
01618-834235), no geo/hours/ratings. Building image is cropped from the
supplied poster; no stock/patient images are used.


## Production hosting (2026-12-15)

Approved by DARK IBRAHIM and prepared for GitHub Pages: https://ibrahim-web-studio.github.io/chittagong-rural-eye-hospital/ — indexable public page with canonical/OG/sitemap; admin remains noindex with no backend/auth. Appointment requests are sent by the patient through WhatsApp; the website stores nothing.
