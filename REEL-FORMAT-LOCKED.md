# Hollywood Buzz | US & UK — Locked Reel Format (13 Dec 2026, founder order)

Brand-neutral working name; coordinator may rename. Mirrors Bollywood Buzz /
India World rules, adapted to US/UK entertainment + sport. Same hard gates.

## Locked format (5 lines)
1. One story per reel, 1080×1920, ≤45s hard ceiling, **English narration,
   never music-only**; original music bed low under voice; sound verified
   with `volumedetect` (voice present, not silence/music-only) before posting.
2. Hook in first 2s: **biggest face first** + spoken/on-screen hook (5–8
   words, a question or a number) → lock-in (why it matters) → body fact(s)
   → end card. HOOK → VALUE → exactly one CTA.
3. **Related HD pictures (≥1080px) AND related HD video clip (≥720p, prefer
   1080p) of the actual content in every reel** — trailer/official/event/
   match footage, sourced + credited; sharp by eye at full size; no
   watermark/banner/composite/cropped faces; never AI-as-real, never
   unrelated stock; **no HD media = hold/drop the story**. Navy/red/white
   branding, region badge (🇺🇸 US / 🇬🇧 UK / US+UK) + category chip on
   screen, cover = biggest face + headline, full-bleed 9:16.
4. End card: logo, handle (once coordinator confirms), FOLLOW pill, one
   reason-to-follow, WhatsApp send line — spoken too.
5. Caption: searchable hook → fact lines (number/date) → link-in-bio → ONE
   prompt → WhatsApp send line → rotating reason-to-follow → **max 5
   hashtags** (rotating sets) → **credit final line only**.

## Story gate (convertible only)
Verified/corroborated only (**2+ independent outlets**), **event date
checked against a second wire** (never an aggregator crawl date), denial
check, one forwardable fact. Categories: film / tv / music / sport /
celebrity. **Trailer launch = must-post same day** with the actual HD
trailer clip (official source, credited) — never skip a trailer launch,
never post it with photos only. Breaking (major death, major result,
major trailer) exempt from the daily cap. Person-photo accuracy: never
the wrong person. Self-harm guard: never lead with it when another strong
story exists, no method detail.

## Pacing — US/UK prime slots (IST)
Audience is US + UK, so prime time is inverted vs India lanes:
- **17:30 IST** — UK lunch / US morning
- **00:30 IST** — UK evening prime
- **06:30 IST** — US evening prime
**Target 10 posts/day** (founder order 13 Dec 2026 23:45 IST, superseding
the earlier ~4/day cap; breaking + trailer launches exempt above 10).
Slots IST: 00:30, 02:30, 04:30, 06:30, 08:30, 11:30, 14:30, 17:30, 20:30,
22:30 (UK evening 00:30, US evening 06:30, UK lunch/US morning 17:30;
IST is fixed so London/New York local times shift ~1h across DST — slots
stay IST-anchored). ≥60–90 min spacing (these ticks are ≥2h apart).
Pool <10 convertible stories = post what passes, never filler.
Rate-limit/block = stop, no retries that run. Quality/HD/QC/verified
gates unchanged. Poster crons are created **DISABLED with a launch guard** —
the coordinator enables it only after handle rename/archive is confirmed.
Do not post as any previous persona/handle.

## Pre-post visual QC gate (hard gate, "no mistake")
Every frame inspected **full-size by eye** (cover, slides, clip frames,
end card); source dimensions + sharpness recorded; no blurred-fill
insets; no watermark/logo/banner/composite; no cropped/wrong faces; text
readable, no tofu; narration present (`volumedetect`); ffprobe 1080×1920
H.264 AAC; caption sourced, ≤5 hashtags, credit final line; related HD
pic + HD video present. Any failure = HOLD the reel, never post.
Full checklist: NEW-FORMAT.md.

## Dedupe / read-back
State in goal hidden_files; read back recent posts (limit 10, full
captions) before and after posting; mark story ids seen only after a
verified live read-back (temp+mv writes); clean nothing-live = ids stay
eligible; ambiguous = mark seen, fail closed; rc=0 / media id is never
proof of posting.

## Success metric
Shares/sends + follows per reel, not likes. Story classes with 0 shares
twice leave the feed.

## Continuous improvement (weekly, founder order)
One new idea per week (hook/cover/category/caption/slot/source),
pre-registered, one variable at a time; judged at +48h on shares/sends +
follows per reel; keep/kill recorded with numbers in the weekly loop.
Sources refresh every 30 min via site sync; `feed_health` +
`published_at_ist` in `data.json` drive stale-feed fixes and be-first
(newest-first) selection. Full text: NEW-FORMAT.md.
