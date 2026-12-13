# Hollywood Buzz | US & UK — New Format (full spec, 13 Dec 2026)

Working brand (coordinator may rename). US/UK entertainment buzz lane:
film / tv / music / sport / celebrity. Mirrors Bollywood Buzz + India
World; where they differ, this file governs for this lane.

## 1. Reel structure (one story, ≤45s, 1080×1920)
| Beat | Time | Content |
|---|---|---|
| Hook | 0–2s | Biggest face first, full-bleed; spoken + on-screen hook 5–8 words (question/number); region + category chip visible |
| Lock-in | 2–6s | Why it matters / what changed, one fact with number or date |
| Body | 6–35s | Related HD video clip of the actual content + related HD pictures; 2–3 sourced facts max; English narration throughout |
| Payoff | 35–42s | The forwardable fact restated / what happens next |
| End card | last ~3s | Logo, handle, FOLLOW pill, reason-to-follow, WhatsApp send line (spoken) |

- English narration always; never music-only; original music bed low
  under voice. Verify with ffmpeg `volumedetect` (mean/max volume show
  voice) and ffprobe (1080×1920, H.264 + AAC) before posting.
- Cover: biggest face + headline, full-bleed 9:16, no blurred-fill inset.

## 2. Media rules (hard)
- Every reel: related HD pictures (≥1080px long edge) **AND** related HD
  video (≥720p, prefer 1080p) of the actual content — official trailer,
  studio/network clip, event or match footage. Sourced, credited in the
  caption's final line.
- **No HD related media = hold/drop the story.** Never unrelated stock,
  never AI imagery presented as real, never a composite graphic with
  baked-in text/banners, never watermarked media, never cropped faces.
- **Trailer-launch rule:** every major Bollywood/Hollywood/UK trailer
  launch is a must-post the same day, with the actual HD trailer clip in
  the reel. Never skip it; never post it photos-only.
- File size/dimensions alone do not prove sharpness — look at every
  frame full-size (see QC gate).

## 3. Story gate
- Verified (3+ outlets) or corroborated (2 outlets) only; single-source
  never posts. Genuineness = independent-outlet count, not proof of truth.
- Event date verified against a second wire's dateline; never trust an
  aggregator's crawl date. Denial/retraction check before posting.
- One forwardable fact per reel (a number, a date, a first/record).
- Person accuracy: correct person, correct team/show/film. No wrong-face
  thumbnails ever.
- Self-harm: never lead with it when another strong story exists; no
  method detail; neutral framing.
- Rumour/transfer gossip: only with 2+ named reputable outlets and
  labelled as reported, not confirmed.

## 4. Caption
Searchable hook line → fact lines (number/date) → link-in-bio → ONE
prompt (question) → WhatsApp send line → rotating reason-to-follow →
**max 5 hashtags** (rotating sets per category) → **credit final line**
(photo/video sources). No credit anywhere else in the caption.

## 5. Pacing + slots (IST)
US/UK audiences, **target 10 posts/day** (founder order 13 Dec 2026
23:45 IST, superseding ~4/day): ticks IST **00:30** (UK evening prime),
02:30, 04:30, **06:30** (US evening prime), 08:30, 11:30, 14:30,
**17:30** (UK lunch / US morning), 20:30, 22:30. IST-anchored; London/
New York local equivalents shift ~1h across DST. Ticks ≥2h apart
(≥60–90 min spacing rule). Breaking news and trailer launches are
exempt above 10 and post promptly. Pool <10 = post what passes, never
filler. Rate-limit/block = stop, no retries. Poster crons are created
DISABLED behind a launch guard; coordinator
enables after handle rename/archive confirmation. Site sync every
30 min at :10/:40 IST (staggered vs Patna :05/:35, Bollywood :15/:45,
India World :25/:55).

## 6. Pre-post QC gate (every frame, full size, by eye)
- [ ] Cover, every slide, clip frames, end card inspected full-size
- [ ] Source dimensions recorded; sharp by eye; no blurred-fill inset
- [ ] No watermark/logo/banner/composite; no cropped or wrong faces
- [ ] Related HD pic + related HD video present and actually related
- [ ] Hook ≤2s, biggest face first, one story, ≤45s
- [ ] English narration present (`volumedetect`), music bed under voice
- [ ] ffprobe: 1080×1920 H.264 + AAC
- [ ] Caption: sourced facts, ≤5 hashtags, credit final line only
- [ ] 2+ outlets, second-wire date check done
Any unchecked box = HOLD. Never post a weak slide to keep a slot.

## 7. Dedupe / read-back / failure rules
- Read back recent posts (limit 10, full captions) before choosing and
  after posting; match caption/headline, never judge by first grid item.
- Mark story ids seen only after verified live read-back (temp+mv).
  Clean nothing-live read-back = ids stay eligible. Ambiguous outcome
  (timeout/lock, no clean read-back) = mark seen, fail closed, report.
- rc=0 / media_fbid is never proof. One post attempt per run per reel;
  never retry into a possible duplicate.

## 8. Continuous improvement (weekly)
One pre-registered idea per week (hook/cover/category/caption/slot/
source), one variable at a time, judged at +48h on shares/sends +
follows per reel; keep/kill with numbers in the weekly loop. Feed
health from `data.json` reviewed weekly; dead/stale feeds replaced,
never silently kept. Success = shares + follows, not likes.
