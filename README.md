# waivy/aesthetic — the Aesthetic Clinic OS landing

**Live: <https://aesthetic.waivy.dev>** — the single-page conversion site for the
aesthetic-clinic vertical of waivy (`software, shipped` — 130+ clients,
websites, MVPs, automation).

## The offer

A 15-minute call, then a **48-hour free MVP**: a working first version of the
clinic's system — real site, real booking flow, real data model — handed over
free, no commitment. If the clinic walks away, the MVP and the scope document
are theirs to keep.

## What the system is

One operating system for the whole clinic — six modules, one database,
zero re-entry:

- **Site + online booking** — live 15-minute slot grid, real availability,
  double bookings impossible by construction, automatic confirmations/reminders.
- **Patient dossiers** — one file per patient linked to every appointment and
  conversation; role-scoped views for doctors and admins.
- **Skin cartography** — visual zone mapping per patient, click-through from
  the dossier.
- **Billing + invoices** — payment states, one-click printable A4 invoices,
  paid/pending/late filters.
- **AI front desk** — one local AI on every platform patients message on
  (WhatsApp, Instagram, Messenger, Telegram, web chat): answers in seconds,
  captures the patient, books the slot, hands off to humans with full context.
- **Synthesis + analytics** — revenue deltas, top treatments, occupancy,
  follow-ups due.

Flagship production build: **Widamine**, a full aesthetic center in Casablanca —
74 treatment motifs in the clinical registry, 51 bookable online, 10 rooms
auto-assigned, 15-minute grid granularity.

**Privacy doctrine:** 100% local AI — the intelligence runs inside the clinic's
walls; no third-party AI cloud, no model training on patient data, encrypted
transport, role-based access, per-action audit trails.

## The site (this repo)

A single self-contained HTML page (~30 KB, inline CSS/JS, no framework, no
build step). Sections: hero + 80-second tour, the fragmentation problem, the
omnichannel AI front desk, six modules, the Widamine production proof, local-AI
privacy, the five-step process, the offer, FAQ, and a live Cal.com booking
section.

| File | What |
| --- | --- |
| `index.html` | The whole site — responsive from 375px up |
| `waivy-aesthetic-explainer.mp4` | 80-second narrated tour |
| `explainer-poster.jpg` | Video poster frame |
| `waivy-aesthetic-playbook.pdf` | The full playbook (modules, process, case study, offer) |
| `skin-map.webp` | Engraved skin-cartography artwork |
| `icon-waivy.svg` | Favicon / logo mark |
| `deploy/deploy-aesthetic.py` | One-command deploy (Vercel + Cloudflare DNS) |

## Design

Waivy's brand, untouched: paper `#f3f3f1`, ink `#0d1c38`, matte red `#b03a30`
accent, Helvetica stack for text, ui-monospace for labels. SEO head: title
"Waivy | Aesthetic Clinic Management Software", meta description, canonical,
Open Graph / Twitter cards, SVG favicon.

## Booking

The booking section embeds `cal.com/eisen0x/15min` as a full-width
(1072px / 900px) iframe — the complete month view fits with nothing cut off;
every CTA also opens the Cal.com popup via the official embed.js loader.
Fallback: `hello@waivy.dev`.

## Run locally

```bash
python3 -m http.server 8080   # from this directory
```

## Deploy

```bash
cd deploy
VERCEL_TOKEN=<token> CF_TOKEN=<cloudflare-token> python3 deploy-aesthetic.py
```

Rebuild the page after edits with
`python3 scripts/aesthetic/build-landing.py` (source of truth for `index.html`).
