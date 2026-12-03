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

## The site (this repo) — v7, the premium funnel

A single self-contained HTML page (inline CSS/JS, no framework, no build
step). Serif display typography, mark-only brand (the real waivy W-wave
mark, no wordmark), zero em/en dashes, and the 70-second real-platform film
(`waivy-aesthetic-explainer.mp4`, ElevenLabs v3 narration with feeling
tags) in the hero.

Funnel order — each section is a funnel stage with one takeaway:

1. **Hook** — "The AI front desk that books patients while you sleep" + the 70s film cut from real production screens
2. **The profit ladder** — what the clinic profits from, ranked biggest first: DM revenue recovery (AI that books, not chats) → no-show killer (60/30/15/7d + 24h reminders) → repeat-visit engine → cash speed (A4 invoices, collection states) → consultation depth (cartography) → owner's cockpit
3. **Proof** — real admin-portal screenshots from the live Widamine platform (synthesis cockpit featured, inbox/calendar/cartography/billing gallery, patient names protected) + 74/51/10/15-min stats
4. **The machine** — six modules, one database, zero re-entry
5. **Privacy** — 100% local AI, audit trails
6. **Risk reversal** — 48-hour free MVP, yours to keep either way + 3-step strip
7. **Close** — full-width Cal.com booking (900px embed, nothing cut off)

`waivy-aesthetic-playbook.pdf` is the matching 10-page playbook (Template 01
cover, ReportLab body, profit ladder section, same screenshots, ink back
cover). `shot-*.jpg` and `wid-booking.jpg` are the production screenshots.

## Deploy

```bash
cd deploy
VERCEL_TOKEN=<token> CF_TOKEN=<cloudflare-token> python3 deploy-aesthetic.py
```

Rebuild the page after edits with
`python3 scripts/aesthetic/build-landing.py` (source of truth for `index.html`).
