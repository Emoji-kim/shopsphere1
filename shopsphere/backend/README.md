# ShopSphere Backend

Feature-based, layered Flask backend for a single-vendor e-commerce platform.
Built against `shopsphere-build-prompt.md` — see that file for the full
module list and build order. **All 6 phases are complete**: Foundation,
Catalog, Commerce, Admin operations, Content & marketing, Platform. A
subsequent **security and performance hardening pass** (below) fixed 8
concrete backend issues found in a targeted review, each verified with a
dedicated test that would fail without the fix — not just "nothing broke."

This covers the full backend API surface for launching and running a real
single-vendor store. It has NOT been deployed or load-tested — see
"Honest limitations" below before treating it as production-ready as-is.

## Security & performance hardening pass

Found via a targeted review, not part of the original 6 phases:

**Security:**
- **Logout now revokes the refresh token, not just the access token.**
  Previously `POST /auth/logout` only blocklisted the access token's jti —
  the refresh token stayed valid for its full 30-day life, so a "logged
  out" session could still mint new access tokens. Fixed by accepting an
  optional `refresh_token` in the logout body and revoking both.
- **M-Pesa callback authenticity.** Safaricom doesn't sign Daraja
  callbacks, so the endpoint previously trusted any POST with a matching
  `CheckoutRequestID` outright. Added an optional `MPESA_CALLBACK_SECRET`
  (`?key=` query param) — configure it before going live; the endpoint
  logs a warning and stays open if you don't, so this doesn't silently
  break local dev.
- **Rate limiting extended** to checkout (STK-push-spam/stock-lock abuse
  vector), order tracking (brute-force guard on the order_number+phone
  lookup), registration, and the contact form — previously only
  login/forgot-password were limited.
- **Order number suffix now uses `secrets`, not `random`** — it's a lookup
  key (tracking is gated on order_number+phone), so it needs to be
  genuinely unguessable, not just look random.

**Performance:**
- **Fixed the N+1 queries on every product listing.** `Product.category`
  and `Product.images` were lazy-loaded with no eager-loading strategy —
  listing 20 products ran ~41 queries instead of 1-3. Worst hit: the
  homepage endpoint (highest-traffic page, two product lists + a
  recursive category tree). Fixed with `joinedload`/`selectinload` in
  `ProductRepository`. Verified with a query-counting regression test
  that was confirmed to actually fail without the fix.
- **Added 3 missing indexes** (`Order.customer_id`, `Payment.order_id`,
  `OrderItem.product_id`) — filtered/grouped on directly, previously
  unindexed.
- **Flask-Caching was installed and initialized but used nowhere** — now
  wired up on the category tree, homepage, and public settings endpoints
  (the three highest-traffic, lowest-write-frequency reads), with
  invalidation on every relevant write (categories, products, banners,
  settings). Verified with a test that changes data directly in the DB,
  bypassing the service layer, and confirms the API still returns the
  stale cached value — proving the cache is genuinely active, not a no-op.

154 passing tests (up from 135), all new tests specifically written to
prove the fix rather than just exercise the code path.

## Architecture

```
Client → Route → Controller → Service → Repository → Database
```

- **routes.py** — URL + HTTP method registration only.
- **controller.py** — parses/validates the request (via schema.py), calls the
  service, shapes the HTTP response. No business logic, no direct DB access.
- **service.py** — all business rules. Never imports Flask's `request`.
- **repository.py** — the only layer that talks to SQLAlchemy.
- **schema.py** — Marshmallow request validation.
- **validators.py** — business-rule validation beyond field types/shapes.

Each `app/api/<module>/` folder is self-contained. Shared code (models,
base repository, response envelope, RBAC decorators) lives at the top level
under `app/`. Models multiple modules need get a shared repository in
`app/repositories/`, re-exported by the module's own `repository.py`.

**Leaf services** (`notifications`, `inventory`) are called INTO by other
modules but never call back out, keeping the dependency graph acyclic.
`homepage` composes `banners` + `products` + `categories` + `settings`.

## What's built, by phase

**Phase 1 — Foundation**: config/extensions, `{success, message, data,
errors}` envelope, request/audit logging, JWT blocklist, RBAC, all 17
models, `auth`, `users`, `health`.

**Phase 2 — Catalog**: `categories` (JSONB `attribute_schema`), `products`
(full CRUD/search/filter), `product_images` (Cloudinary), `uploads`.

**Phase 3 — Commerce**: `cart` (guest + logged-in, merge-on-login),
`inventory` (`apply_change()` — single choke point for every stock
mutation), `orders` (checkout from cart, atomic multi-item stock decrement,
invoice), `payments` (COD/refund), `mpesa` (real Daraja wiring, idempotent
callback).

**Phase 4 — Admin operations**: `customers`, `dashboard` (one overview
endpoint), `reports` (Python-side date bucketing for cross-DB portability),
`settings` (public/admin views of the `BusinessSetting` singleton).

**Phase 5 — Content & marketing**: `banners`, `contact` (fires a
notification + owner email), `notifications` (the leaf service `orders`/
`payments`/`contact` all call into), `homepage` (aggregation), `seo`
(sitemap.xml/robots.txt — deliberately raw XML/text, not the JSON envelope),
`whatsapp` (stateless `wa.me` link generation).

**Phase 6 — Platform**:
- `analytics`: exposes a GA4 measurement ID for the frontend to initialize
  client-side tracking. Deliberately does NOT implement self-hosted
  visitor/page-view tracking or "most-viewed products" — that would need a
  new event/page-view model, and the agreed model list for this build never
  included one. Rather than fake that signal from unrelated tables, it's
  left as a real, documented gap. ("Best-selling products" — a different
  signal, based on purchases — already exists in `dashboard`.)
- Security headers middleware (`X-Content-Type-Options`, `X-Frame-Options`,
  `Referrer-Policy`, `Permissions-Policy`, HSTS outside debug mode) applied
  to every response, including error responses — tested.
- Docker/Compose hardening: non-root user, `HEALTHCHECK` hitting
  `/api/v1/health`, `.dockerignore`, Postgres healthcheck + `depends_on:
  condition: service_healthy` in Compose, secrets pulled from environment
  variables instead of hardcoded.
- `tasks/`/`events/` remain intentionally empty (only docstrings) — Celery/
  Redis wiring was explicitly out of scope for this phase per the build
  prompt ("structure only — no Celery/Redis wiring yet").

127 passing tests total (4 added in Phase 6), verified against a live
`flask run` boot with real `curl` round-trips — including confirming
security headers appear on both success AND 404 error responses.

### Post-Phase-6 addition — WhatsApp order-lifecycle links

Extended beyond the original 6 phases: the `whatsapp` module's click-to-chat
links now cover the full order lifecycle, not just general support/product
sharing. Deliberately kept as the **lightweight** approach (wa.me links the
admin/customer click to send manually) rather than the WhatsApp Business
Cloud API (which needs a Meta Business Account, approved message templates,
and per-message costs) — that was an explicit choice between the two, not
a default.

- Checkout response includes a `support_whatsapp_link` (null if no business
  WhatsApp number is configured yet — never breaks the endpoint).
- Public order tracking includes an `assistance_whatsapp_link`, plus a
  dedicated phone-gated endpoint (`/whatsapp/order/<order_number>/assistance`)
  for the same thing.
- Every admin-facing order response (list, detail, and the response from
  updating order status) includes a `whatsapp_link` pre-filled with a
  status-appropriate message ("Your order X has been confirmed...", "...is
  out for delivery", etc.) addressed to the customer — one click from the
  admin dashboard to notify them, no typing required.
- `product_share_link` now frames its message differently depending on
  context: a sales inquiry ("I'm interested in X, is it in stock?") when a
  business WhatsApp number is configured, or a generic share-with-a-friend
  message when it isn't.

135 passing tests total (12 added for this), including a live smoke test
confirming the actual generated link text is correct (e.g. checking the
"confirmed" status message appears, URL-encoded, in the link).

## Honest limitations

- **The Docker build itself was never actually run.** No Docker daemon was
  available in the environment this was built in, so `Dockerfile`/
  `docker-compose.yml` are written carefully but unverified — build them
  yourself and check before relying on them for deployment.
- **No load testing.** Nothing here has been exercised under concurrent
  traffic beyond the atomic-stock-decrement unit test; `RATELIMIT_DEFAULT`
  and gunicorn worker counts are reasonable defaults, not tuned numbers.
- **M-Pesa and Cloudinary are unverified against real accounts.** Both fall
  back to a log-only stub when unconfigured (by design, so the test suite
  and local dev don't need real credentials) — but that means the actual
  Daraja/Cloudinary API calls have only been code-reviewed, not exercised
  against Safaricom's or Cloudinary's real servers.
- **`analytics` is intentionally thin** — see above.
- **Refunds are bookkeeping, not automation** — `payments.refund()` records
  that a refund happened; it does not call an M-Pesa reversal API.
- One real bug was caught and fixed along the way (Phase 4): `Decimal`
  values from Marshmallow broke JSON serialization into `ActivityLog`'s
  JSONB column, fixed once in `app/logging/audit.py`. Worth knowing in case
  a similar pattern shows up in code added after this build.

## Setup

```bash
cp .env.example .env   # fill in DATABASE_URL at minimum for real use
pip install -r requirements.txt --break-system-packages

flask db init && flask db migrate -m "initial schema" && flask db upgrade
flask seed-admin       # creates the one admin account (no public registration endpoint for admins)
flask seed-defaults    # creates the default BusinessSetting row

flask run
```

Run tests (SQLite in-memory, no Postgres needed):

```bash
FLASK_ENV=testing python -m pytest tests/ -v
```

Docker (Postgres + backend) — **unverified, see Honest limitations above**:

```bash
docker compose up --build
```

## Full endpoint list

| Method | Path                                              | Auth   | Purpose |
|--------|----------------------------------------------------|--------|---------|
| POST   | /api/v1/auth/register, /login, /logout, /refresh   | varies | Auth flow |
| POST   | /api/v1/auth/forgot-password, /reset-password      | none   | Password reset |
| GET/PUT/POST | /api/v1/users/me[...]                        | any    | Profile management |
| GET    | /api/v1/categories[...]                            | none   | Public category tree/detail |
| GET/POST/PUT/DELETE/PATCH | /api/v1/admin/categories[...]   | admin  | Category management |
| GET    | /api/v1/products[...]                              | none   | Public catalog, featured/latest/related |
| GET/POST/PUT/DELETE | /api/v1/admin/products[...]           | admin  | Product CRUD, archive/publish |
| GET/POST/PATCH/DELETE | /api/v1/admin/products/<id>/images[...] / /admin/product-images/<id> | admin | Gallery management |
| POST/DELETE | /api/v1/admin/uploads/image                   | admin  | Generic image upload |
| GET/POST/PUT/DELETE | /api/v1/cart[...], /cart/merge         | optional/customer | Cart |
| POST/GET | /api/v1/orders[...], /orders/my                  | optional/customer | Checkout, tracking, history |
| GET/PATCH | /api/v1/admin/orders[...]                       | admin  | Order management, invoice |
| GET/POST | /api/v1/admin/payments[...]                      | admin  | Payments, COD mark-paid, refund |
| POST   | /api/v1/payments/mpesa/callback                    | none (webhook) | STK push result |
| GET/POST | /api/v1/admin/inventory[...]                     | admin  | Stock health, manual adjustment |
| GET/PATCH | /api/v1/admin/customers[...]                    | admin  | Customer accounts |
| GET    | /api/v1/admin/dashboard                            | admin  | Overview KPIs |
| GET    | /api/v1/admin/reports/sales, /payment-methods      | admin  | Reporting |
| GET/PUT | /api/v1/settings, /api/v1/admin/settings          | varies | Business settings |
| GET/POST/PUT/DELETE/PATCH | /api/v1/banners, /admin/banners[...] | varies | Homepage banners |
| POST   | /api/v1/contact                                    | none   | Contact form |
| GET/DELETE | /api/v1/admin/contact-messages[...]             | admin  | Inbox |
| GET/PATCH/POST | /api/v1/admin/notifications[...]             | admin  | Admin alerts |
| GET    | /api/v1/homepage                                   | none   | Storefront landing-page payload |
| GET    | /api/v1/seo/sitemap.xml, /robots.txt               | none   | Crawler-facing (raw XML/text, no envelope) |
| GET    | /api/v1/whatsapp/support, /product/<slug>, /order/<order_number>/assistance | none (last is phone-gated) | wa.me link generation |
| GET    | /api/v1/analytics/config                           | none   | GA4 measurement ID for frontend init |
| GET    | /api/v1/health                                     | none   | Liveness check |

## Suggested next steps (beyond this build)

- Build the frontend against this API (React/Vite per the original tech stack).
- Actually run the Docker build and a real deploy (Render/Fly/etc.) to
  validate the Dockerfile/Compose setup for real.
- Get real Safaricom Daraja and Cloudinary credentials into `.env` and test
  a live STK push / image upload end-to-end.
- If self-hosted visitor analytics matter, design a PageView model first.
