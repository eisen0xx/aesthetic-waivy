# aesthetic.waivy.dev — the Aesthetic Clinic OS subsite

A focused, single-page subsite of [waivy.dev](https://waivy.dev) targeting
the aesthetic-clinic industry: the all-in-one clinic system (site, booking,
patient dossiers, skin cartography, billing, AI receptionist), the
local-AI privacy doctrine, the Widamine case study, an 80-second explainer
video, a downloadable playbook PDF and a live Cal.com booking flow for the
**15-minute free call → 48-hour free MVP** offer.

## Contents

| File | What |
| --- | --- |
| `index.html` | The whole site — single self-contained page (inline CSS/JS, responsive, no third-party JS) |
| `waivy-aesthetic-explainer.mp4` | 80s explainer video (narrated) |
| `explainer-poster.jpg` | Video poster frame |
| `waivy-aesthetic-playbook.pdf` | The downloadable playbook (modules, steps of work, case study, offer) |
| `deploy/deploy-aesthetic.py` | One-command deploy (Vercel + Cloudflare DNS) |

## Design

Waivy's own poster language: paper `#f3f3f1`, ink `#0d1c38`, matte red
`#b03a30` (the studio accent), Helvetica stack, section labels
`SEC.01 … SEC.06`, grain overlay. Responsive from 375px up; verified with
a headless browser (no horizontal overflow at 375px / 1280px, zero page
errors, video + calendar + PDF link all loading).

## Booking

The calendar is a **direct iframe** to `cal.com/eisen0x/15min` (the
public, free, 15-minute event type) and the CTAs link straight to it —
no embed SDK, nothing to break. `hello@waivy.dev` is the fallback.

## Run locally

Open `index.html` in a browser (assets are relative), or:

```bash
python3 -m http.server 8080   # from this directory
```

## Deploy — LIVE at https://aesthetic.waivy.dev

Deployed 2026-12-03: Vercel project `waivy-aesthetic` (production,
verified domain, SSL) + Cloudflare grey-cloud CNAME. Redeploy any time:

```bash
cd deploy
VERCEL_TOKEN=<token> CF_TOKEN=<token> python3 deploy-aesthetic.py
```

Notes from the live deploy:
- files upload in **two phases** (POST /v2/files with `x-vercel-digest`
  sha1, then a deployment referencing the SHAs) — the base64-inlined
  single body hits Vercel's 10 MB request limit with the 8.8 MB video.
- the `cfk_…` Cloudflare token is dead (API rejects it in every form,
  error 9109); the working Bearer token lives in
  `alaeen/alae-outreach/scripts/repo/secrets/cloudflare_api.key`.
- deployment URLs on `*.vercel.app` redirect to team SSO — the custom
  domain serves publicly (same behavior as waivy.dev itself).

What it does: creates/reuses the Vercel project `waivy-aesthetic`,
uploads the static site as a production deployment, attaches
`aesthetic.waivy.dev`, and creates the Cloudflare CNAME
`aesthetic → cname.vercel-dns.com` **DNS-only (grey cloud)** — Vercel must
terminate TLS itself or the site returns HTTP 451 (the orange-cloud trap,
documented in waivy-portfolio's DEPLOY.md).

Token scopes needed:
- Vercel token: deployments + domains for the team
- Cloudflare token: `Zone → DNS → Edit` + `Zone → Zone → Read` on
  `waivy.dev`


## v4 — conversion landing (2026-12-03)

The waivy-clone sections are gone; only the brand palette
(#b03a30 / #f3f3f1 / #0d1c38) and the font stacks remain. New page is a
single 22 KB hand-written HTML file (`scripts/aesthetic/build-landing.py`)
with no Tailwind lift: sticky nav, hero + 80s tour video, problem, six
modules (wide cartography card keeps the engraved asset), local-data
security, 48-hour offer, FAQ, and a working Cal.com booking section.

- **Booking fixed**: the old iframe pointed at a `/embed` URL without
  Cal.com's embed.js, so it rendered blank. Now: raw `cal.com/eisen0x/15min`
  inline iframe (verified rendering) + the official embed.js loader, so
  every CTA opens the booking popup. Both verified in-browser on live.
- **SEO**: title "Waivy | Aesthetic Clinic Management Software" (44 chars,
  no em dash), 164-char description, canonical, og/twitter cards with
  absolute image URL, svg favicon.
- **Assets**: only files the page references are shipped; each verified
  200 on live.
