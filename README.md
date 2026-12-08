# Harborlight Dental Studio

A complete, polished **static website for a fictional neighborhood dental clinic**,
built to be served from an ordinary static web server (EC2) and then migrated to a
**private Amazon S3 bucket served through CloudFront**. The site is intentionally
structured so you can test **cache behavior, content freshness, origin privacy,
HTTPS delivery, and repeatable performance** across both hosting setups.

Everything is fictional. All names, contact details, and content are placeholders.
The site contains **no credentials, no AWS configuration, no secrets, and no
personal data**.

---

## Quick start

The site is pure HTML, CSS, JavaScript, images, and fonts — no build step, backend,
external APIs, or runtime package installation. Serve the folder root with any
static file server:

```bash
# Python (built into macOS/Linux)
cd harborlight-dental-studio
python3 -m http.server 8000
# then open http://localhost:8000

# Node (if available)
npx serve .
```

Use **relative paths** throughout (`index.html`, `assets/css/clinic.v1.css`, …), so
the same files work unchanged on EC2 and on S3/CloudFront with no environment-specific
URLs.

---

## File inventory

### Pages (HTML — kept separate from static assets so they can get different cache policies)

| File | Purpose |
| --- | --- |
| `index.html` | Home — hero, service summary, opening hours, calls to action |
| `services.html` | Six general service descriptions, each with its own image |
| `about.html` | Fictional clinic background + placeholder staff profiles |
| `contact.html` | Placeholder contact info + non-functional demo form |
| `updates.html` | **Freshness-test page** with a "Site update test" block |

### Assets

| File | Size | Tier | Notes |
| --- | --- | --- | --- |
| `assets/css/clinic.v1.css` | ~18 KB | medium | Shared stylesheet (versioned name) |
| `assets/js/site.v1.js` | ~1.7 KB | small | Shared script (versioned name) |
| `assets/images/hero.v1.webp` | ~156 KB | **large** | Home hero, 1920×1080 (versioned name) |
| `assets/images/clinic.v1.webp` | ~96 KB | **large** | About page, 1600×1000 (versioned name) |
| `assets/images/service-*.v1.webp` | ~2.3–2.8 KB each | small | 6 service images, 640×420 |
| `assets/images/team-*.v1.webp` | ~3.9–4.3 KB each | small | 3 placeholder staff avatars, 480×600 |
| `assets/images/logo.svg` | ~0.3 KB | small | Header logo (vector) |
| `assets/images/favicon.svg` | ~0.3 KB | small | SVG favicon |
| `assets/images/favicon.ico` | ~5.9 KB | small | Multi-size favicon |
| `assets/images/apple-touch-icon.png` | ~4.5 KB | small | 180×180 touch icon |
| `assets/fonts/inter-regular.v1.woff2` | ~23 KB | medium | Local font, weight 400 |
| `assets/fonts/inter-bold.v1.woff2` | ~24 KB | medium | Local font, weight 700 |
| `assets/fonts/OFL-Inter.txt` | ~4 KB | — | Font license (SIL OFL 1.1) |

The **mix of small and large assets** is deliberate: the hero (~156 KB) and clinic
(~96 KB) images are the large, latency/size-sensitive requests, while service images
(~2.4 KB), icons, and the JS file are small — so repeated-request and response-size
comparisons are meaningful. The full request list is in
[`test-requests.txt`](test-requests.txt).

> `tools/generate-assets.py` is an optional, offline helper that regenerated the
> placeholder artwork with Pillow. It is not served and not needed to run the site.

---

## Testing cache behavior

### Cold vs. warm runs (first-run vs. repeat-run)

- **Cold (first) run** — the object is not in cache (or the cache was invalidated/
  expired). Expect a **miss**: higher time-to-first-byte, `x-cache: Miss from cloudfront`
  (CloudFront) and `Age: 0`.
- **Warm (repeat) run** — request the same URL again. Expect a **hit**: lower
  time-to-first-byte, `x-cache: Hit from cloudfront` and `Age: > 0`.

Inspect headers for a single URL:

```bash
curl -sS -D - -o /dev/null "https://<your-origin>/index.html"
```

### Which requests to use

- **HTML freshness checks:** `updates.html` (primary) and `index.html`. HTML should be
  cacheable but revalidated, so a change appears quickly. Bypass any local/browser cache
  when checking:
  ```bash
  curl -sS -D - -o /dev/null -H "Cache-Control: no-cache" "https://<origin>/updates.html"
  ```
- **Cache-hit checks:** the versioned, effectively-immutable assets —
  `assets/css/clinic.v1.css`, `assets/js/site.v1.js`, `assets/images/hero.v1.webp`,
  and `assets/fonts/*.woff2`. These should return hits on repeat requests.
- **Response time / size / header comparison:** request the large images
  (`hero.v1.webp` ~156 KB, `clinic.v1.webp` ~96 KB) against the small ones
  (`service-preventive.v1.webp` ~2.4 KB, `favicon.svg` ~0.3 KB) and record
  time-to-first-byte, total time, `content-length`, `content-type`, and cache headers.

A ready-to-run request set is in [`test-requests.txt`](test-requests.txt).

---

## Controlled update test (v1 → v2)

The `updates.html` page has a clearly labeled **"Site update test"** block containing
a visible version label and a short freshness sentence.

To run a controlled freshness test:

1. Open `updates.html`.
2. Change the label from `Update version: v1` to `Update version: v2`.
3. Change the sentence below it (for example, append "Updated.").
4. Optionally add a line to the "Example changelog".
5. Re-upload **only** `updates.html` to the server/origin.
6. Verify delivery, then watch how long the change takes to propagate:
   ```bash
   # repeat this a few times and watch the HTML content / headers
   curl -sS "https://<origin>/updates.html" | grep -i "Update version"
   ```
   On CloudFront, if you don't want to wait out the HTML TTL, create an invalidation
   for `/updates.html` (or use versioned query strings as a test variation) and confirm
   the new version is served. Do the same against EC2 for a baseline comparison.

Because only the HTML text changes (no asset filenames), this isolates **HTML
freshness** from **static-asset caching**.

---

## Asset versioning (cache-busting)

Versioned filenames make it easy to ship new static assets without stale-cache
problems: a changed filename is a *new object* at the origin and at the CDN edge.

To bump a versioned asset:

1. Rename the file, e.g. `assets/css/clinic.v1.css` → `assets/css/clinic.v2.css`
   (similarly `site.v1.js` → `site.v2.js`, `hero.v1.webp` → `hero.v2.webp`).
2. Update every reference to it in the HTML pages:
   - `<link rel="stylesheet" href="assets/css/clinic.v1.css">` → `clinic.v2.css`
   - `<script src="assets/js/site.v1.js" ...>` → `site.v2.js`
   - The hero image is referenced from `assets/css/clinic.v1.css`
     (`background: … url("../images/hero.v1.webp")`), so update that URL in the CSS too.
3. Re-upload the renamed file(s) and the changed references together.

This keeps the same site usable on EC2 and S3/CloudFront without environment-specific
logic.

---

## Fonts & licensing

The site bundles **Inter**, released under the **SIL Open Font License 1.1**, which
permits redistribution and embedding. The license text is included at
`assets/fonts/OFL-Inter.txt`. All other assets (images, icons, SVG) are original,
fictional placeholder artwork generated locally and are free of third-party
licensing constraints.

---

## Security & hosting boundaries

- This folder contains **no AWS keys, access tokens, credentials, secrets, or personal
  data**. Do not add any.
- There is deliberately **no client-side feature that claims to verify an S3 bucket is
  private**. Origin privacy (e.g., S3 bucket policy restricting access to a CloudFront
  origin access control) must be tested against the real AWS origin and distribution,
  never from browser-side code.
- The site makes **no network calls** to third parties: no CDNs, remote images,
  analytics, embedded maps, or web fonts. Everything is served locally from this folder.
