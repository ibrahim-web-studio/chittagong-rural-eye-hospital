# Phase 03 Content Corrections — Chittagong Rural Eye Hospital & Phaco Center

Developer: DARK IBRAHIM. Local preview only; nothing published.

## Sections reviewed
Hero, About, Services, Doctors & Specialists, Chamber Schedule, Appointment,
Phaco Center, Why Choose Us, Gallery, Contact, FAQ, Footer, page metadata
(title, description, Open Graph, JSON-LD), aria labels, JavaScript user
messages, 404 page, and the admin dashboard visible text.

## Errors corrected (examples)
- Mixed English inside Bengali sentences replaced with natural Bengali:
  "reply" became "উত্তর"; the submit button now reads
  "হোয়াটসঅ্যাপে অ্যাপয়েন্টমেন্টের অনুরোধ পাঠান" consistently.
- Awkward sentences rewritten in simple Bengali, e.g. the services intro,
  eye-examination card, glasses/medicine card, appointment note label
  ("বিশেষ কিছু জানাতে চাইলে লিখুন (ঐচ্ছিক)") and the form error message
  ("লাল চিহ্ন দেওয়া ঘরগুলো ঠিক করে আবার চেষ্টা করুন").
- Terminology kept consistent: হোয়াটসঅ্যাপ, অ্যাপয়েন্টমেন্ট, চেম্বার, ফ্যাকো.
  Doctor names, qualifications, BMDC numbers and schedules were not touched.
- Admin English cleaned up: "Admin Dashboard" title/bar, "Public Website"
  link, clearer backend/authentication labels, and schedule wording that no
  longer refers to source material.

## Unnecessary text removed
- Duplicate eyebrow headings that repeated the section title (Specialists,
  Phaco Center, Why Choose Us, FAQ) and the triple advisor label.
- Repeated appointment explanation box (the same guidance remains once,
  with the honesty checklist kept).
- Meaningless hero-card row ("চেম্বারের সময় — নিচে দেওয়া আছে").
- Long gallery intro that repeated every caption; shortened to one line.
- Duplicated gallery caption sub-lines that repeated the caption title.
- Repeated contact/FAQ intro sentences and stale Phase 02 / prototype /
  preview wording in admin and code comments.

## Uncertain information needing hospital confirmation
See OWNER_CONFIRMATION_NEEDED.md: opening hours and weekly closing day,
one doctor's chamber schedule, confirmed service details/prices, approved
Phaco Center details, official doctor photos, final gallery consent,
domain and launch approval, backend decision, and a final check that
doctor data is still current. No unsupported claims were added; an
unverified "modern equipment" style claim was avoided.

## Protection checks
- Excluded doctor record remains fully removed (structural checks only;
  the name is not stored in project files).
- All five doctors and the hospital advisor are preserved exactly,
  including qualifications, BMDC numbers and schedules.
- Developer footer, social links, contacts, address, gallery and the
  WhatsApp appointment workflow are unchanged.
