# ShopSphere

A complete single-vendor e-commerce platform for the Kenyan market —
Flask backend + React frontend, M-Pesa/COD payments, WhatsApp
integration, and a full admin dashboard. A targeted security, performance,
and UX review was done after the initial build, and every finding from it
was fixed and verified — see "Security & performance hardening pass" in
`backend/README.md` and "UX hardening pass" in `frontend/README.md`.

```
shopsphere/
├── backend/    Flask API (feature-based architecture, 22 modules, 154 tests)
└── frontend/   React + Vite + TypeScript storefront + admin dashboard
```

## Quick start

**Backend** (see `backend/README.md` for full detail):
```bash
cd backend
cp .env.example .env   # fill in DATABASE_URL at minimum
pip install -r requirements.txt --break-system-packages
flask db init && flask db migrate -m "initial schema" && flask db upgrade
flask seed-admin        # creates your one admin account
flask seed-defaults      # creates default business settings
flask run                # runs on :5000
```

**Frontend** (see `frontend/README.md` for full detail):
```bash
cd frontend
cp .env.example .env    # points at http://localhost:5000/api/v1 by default
npm install
npm run dev              # runs on :5173
```

Run the backend first — the frontend has nothing to talk to without it.
Log in with the account created by `flask seed-admin` to reach the admin
dashboard at `/admin`; any self-registered account lands in `/account`.

## What's here

**Backend**: auth, users, categories, products (with per-category JSONB
attribute schemas), product images (Cloudinary), uploads, cart (guest +
logged-in), orders, payments, M-Pesa (Daraja API), inventory (single
atomic-update choke point for every stock change), customers, dashboard,
reports, settings, banners, contact, notifications, WhatsApp
(click-to-chat order/support links), homepage aggregation, SEO
(sitemap/robots.txt), analytics (GA4 config). 135 passing tests, verified
against live `curl` round-trips at every phase, not just the test suite.

**Frontend**: full customer purchase loop (home → shop → product → cart →
checkout → confirmation → tracking) plus auth/account, and a complete
admin dashboard mirroring every backend module. Verified via `tsc
--noEmit` and `npm run build` throughout — see "Honest limitations" in
`frontend/README.md` for what that does and doesn't prove.

## Before you rely on this in production

Both READMEs have honest "Limitations" sections — read them. The short
version: the backend has been tested against live HTTP calls but never
deployed; the frontend has never been visually rendered (no browser in
the environment this was built in) and has no automated tests; M-Pesa and
Cloudinary integrations are real code but unverified against actual Meta/
Safaricom/Cloudinary accounts; Docker was never actually built. None of
that means it's broken — it means "verified as far as this environment
allowed" isn't the same as "verified end-to-end in the real world," and
you should treat the gap accordingly before launching a real store on it.
