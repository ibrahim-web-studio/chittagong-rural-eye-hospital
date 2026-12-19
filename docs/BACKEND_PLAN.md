# Backend Plan — NOT implemented in Phase 01

Developer: **DARK IBRAHIM**

GitHub Pages serves static files only; it cannot run authentication, a
database, or appointment processing. A separate secure backend is required
before any of the following go live. Nothing in Phase 01 stores or transmits
patient data.

## Authentication & authorization

- Individual staff accounts; no shared accounts, no hardcoded passwords.
- Roles: `super_admin`, `content_editor`, `reception` (least privilege).
- Strong password hashing (Argon2/bcrypt), session expiry, login rate
  limiting, audit log for content and appointment changes.
- Secrets only in server environment variables / secret manager — never in
  frontend code, git, or chat.

## Database entities (outline)

- `users` (id, name, email, password_hash, role, active, created_at)
- `hospital_profile` (verified name, address, phone, whatsapp, hours, map)
- `doctors` (verified name, qualifications, registration, speciality, photo,
  photo_consent, verification_status, published)
- `schedules` (doctor_id, day, start, end, verification_status, published)
- `services` (title, description, verification_status, published)
- `appointments` (patient name, phone, service_id, preferred date, note,
  status: pending/confirmed/cancelled, created_at) — personal data: access
  restricted to authorized staff, retention policy agreed with hospital.
- `inquiries` (name, phone, message, status, created_at)
- `gallery_items` (file, alt text, consent_documented, published)
- `audit_log` (user_id, action, entity, timestamp)

## API outline (future)

- Public read: `GET /api/hospital`, `/api/doctors`, `/api/schedules`,
  `/api/services`, `/api/gallery` (published + verified records only)
- Public write (rate-limited, validated, spam-protected):
  `POST /api/appointments`, `POST /api/inquiries`
- Admin (authenticated, role-checked): CRUD for all entities above,
  appointment status transitions, user management.

## Validation & safety

- Server-side validation of every field; never trust the browser.
- Output encoding / safe DOM rendering to prevent XSS.
- CSRF protection for authenticated actions; HTTPS everywhere.
- Backups, uptime monitoring and an incident contact agreed before launch.

## Decisions needed before building

1. Hosting provider and budget for backend + database.
2. Domain name and who owns/controls it.
3. Hospital staff who will hold admin/reception accounts.
4. Appointment confirmation workflow (call / SMS / WhatsApp) and response time.
5. Personal-data retention period for appointment requests.

## Phase 01 completion note (2026-12-15)
Admin labels map to Overview, Doctors, Appointments, Schedules, Services,
Gallery, Website Content, Inquiries, Settings. This remains a structure
prototype: backend, authentication and appointment processing are NOT
implemented or marked complete.
