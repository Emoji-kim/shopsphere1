# ShopSphere Frontend

React + Vite + TypeScript + Tailwind v4 storefront + admin dashboard,
built against the ShopSphere backend (`../backend`). **The full customer
purchase loop and the full admin dashboard are both complete.** A
subsequent **UX hardening pass** (below) fixed 7 concrete issues found in
a targeted review.

## UX hardening pass

Found via a targeted review, not part of the original build:

- **Admin dashboard is now usable on mobile.** The sidebar was previously
  `hidden md:flex` with zero fallback — on a phone there was no way to
  navigate the admin at all. Now an off-canvas drawer with a hamburger
  toggle, focus-trapped, closes on Escape/backdrop click/navigation.
- **Debounced the admin customer search** — it was firing an API request
  per keystroke; now waits 350ms after typing stops (input itself stays
  instantly responsive).
- **Global error boundary** — any unexpected render error previously
  showed a blank white screen; now a friendly "something went wrong,
  reload" page.
- **Toast notification system**, replacing 8 native `alert()` calls used
  for error messages across the admin — `confirm()` is deliberately kept
  for destructive-action confirmations (delete/refund), a reasonable
  pattern for an internal tool, not an oversight.
- **Reusable accessible `Modal` component** with real focus trapping
  (Tab cycles within the modal, not out to the page behind it),
  Escape-to-close, and auto-focus on open — replacing 4 separate ad-hoc
  modal implementations that had none of that.
- **Cloudinary image transforms** — product images were rendering at
  whatever resolution was originally uploaded, even for small thumbnail
  cards. Added a URL-transform helper (resize/format/quality params) that
  safely no-ops on non-Cloudinary URLs (dev-mode stubs, external URLs).
- **Checkout now shows the real delivery fee and total before you place
  the order**, not after. The backend deliberately doesn't expose
  `default_delivery_fee` on the general public settings endpoint (an
  intentional design choice, kept as-is) — instead it's now included in
  the cart response specifically, a narrower exposure scoped to "you're
  actively shopping" rather than a general public settings leak.

## Design system

See design rationale inline in `src/index.css`. Quick reference:

- **Colors**: `harbor` (deep teal-indigo, brand/trust), `marigold` (warm
  amber, the one CTA color), `jade` (confident green, success/paid states
  — deliberately not the exact M-Pesa green), `ink`/`paper` (text/background).
- **Type**: Fraunces (display/headlines), Inter (UI text), IBM Plex Mono
  (prices, order numbers, SKUs).
- **Signature motif**: an abstract "sphere" blob shape (`.sphere-blob` /
  `<SphereSpinner>`), tying the visual identity to the brand name instead
  of a generic icon — used in the hero, empty states, and loading spinners.
- Admin dashboard reuses the same tokens for brand consistency but is
  deliberately more utilitarian (tables, forms) — design effort went into
  the storefront, where it affects conversion; the admin is a work tool.

## Stack

React 19, Vite, TypeScript, Tailwind CSS v4 (via `@tailwindcss/vite`),
React Router (with `AdminRoute`/`ProtectedRoute` guards), TanStack Query,
Axios, React Hook Form, Framer Motion, React Helmet Async, Lucide icons,
Recharts (admin reports charts only — isolated to its own lazy-loaded
chunk, see below).

## Setup

```bash
cp .env.example .env   # set VITE_API_BASE_URL if the backend isn't on localhost:5000
npm install
npm run dev
```

Requires the backend running (see `../backend/README.md`). To see the
admin dashboard, log in with the account created via `flask seed-admin` —
login automatically redirects admins to `/admin` and everyone else to
`/account`.

## What's built

### Foundation
- Tailwind v4 design tokens, path aliases (`@/`), TanStack Query + Axios
  client with JWT attach, guest-cart-token attach, and automatic
  refresh-token retry on 401 (concurrent 401s share one refresh call).
- **Every backend module has a typed API wrapper** in `src/api/` — all 22
  modules. `src/types/models.ts` mirrors every backend `to_dict()` output
  field-for-field.
- Auth context with login/register/logout and guest-cart-merge-on-login.
- **Route-based code splitting** (`React.lazy` per page) throughout —
  customers never download admin code or Recharts; each admin page is its
  own chunk. Main customer bundle: ~93KB gzipped.

### Customer storefront — full purchase loop
Home (homepage aggregation + hero/sphere motif) → Shop (filterable
catalog) → Product detail (dynamic category attributes, gallery, WhatsApp
inquiry link) → Cart → Checkout (M-Pesa/COD picker) → Order confirmation
→ Order tracking (phone-gated, visual status steps) → Contact form.
Plus Login/Register/Forgot-password/Reset-password and an Account area
(profile editing + order history), with route guards.

### Admin dashboard — every module
- **Dashboard** (`/admin`) — all overview KPIs, recent orders/customers/
  activity, best sellers.
- **Products** (`/admin/products[...]`) — full CRUD; **the attribute
  fields shown are driven entirely by the selected category's
  `attribute_schema`** (text/number/checkbox per field, mirroring the
  backend's category-attribute validation exactly); real image upload via
  `ProductImageManager`.
- **Categories** (`/admin/categories`) — CRUD with a dynamic
  `AttributeSchemaEditor` that writes the schema driving the Products form.
- **Orders** (`/admin/orders[...]`) — filterable list, detail page with
  status updates, the backend's per-status **WhatsApp link rendered as a
  real one-click "message customer" button**, and payment actions scoped
  to what's valid for that payment's current state.
- **Payments** (`/admin/payments`) — cross-order list, mark-paid/refund.
- **Inventory** (`/admin/inventory`) — low-stock/out-of-stock views,
  manual stock adjustment with full audit history per product.
- **Customers** (`/admin/customers[...]`) — search, detail with live
  order-count/total-spent stats, suspend/reactivate.
- **Reports** (`/admin/reports`) — sales bar chart (day/week/month/year
  toggle) and payment-method pie chart, via Recharts.
- **Settings** (`/admin/settings`) — full `BusinessSetting` form.
- **Banners** (`/admin/banners`) — CRUD for homepage banners.
- **Notifications** (`/admin/notifications`) — full paginated list +
  mark-all-read, plus a live bell dropdown in the top bar (polls every 60s).
- **Contact Messages** (`/admin/contact-messages`) — inbox, read-on-open,
  delete.

## Honest limitations

- **Never visually rendered.** This environment has no browser — every
  claim of correctness here is from `tsc --noEmit` (clean throughout) and
  `npm run build` (clean, no warnings) passing, not from actually looking
  at the rendered page. Run `npm run dev` and look at it yourself before
  trusting the visual result, especially for a project this size.
- **Invoice view is unstyled** — `AdminOrderDetailPage` shows the raw JSON
  from the invoice endpoint rather than a formatted/printable layout.
- **A `npm audit` flag**: `react-router-dom` currently resolves a version
  with a high-severity advisory in its "RSC Mode" (React Server
  Components) feature. This app is a pure client-side SPA (`BrowserRouter`,
  no server actions/loaders/RSC), so the vulnerable code path almost
  certainly isn't reachable here — but this wasn't verified by actually
  patching and testing, just reasoned about. Worth a proper look
  (`npm audit`) before this goes to production, rather than trusting this
  paragraph.
- **No automated tests.** The backend has 135 passing pytest tests; this
  frontend has none. Type-checking and a successful build catch a lot but
  not logic errors, especially in the more complex pages (checkout,
  product form with dynamic attributes).
- Category reordering has no drag-and-drop — just a plain `display_order`
  number field (the backend's reorder endpoint exists and works, the UI
  for it is just basic).
- Destructive actions (delete product/category/banner, refund) use plain
  `window.confirm()` rather than a custom confirmation dialog — a
  deliberate, pragmatic simplification for an internal admin tool, not an
  oversight.
