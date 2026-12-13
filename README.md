# Hollywood Buzz | US & UK

US/UK entertainment buzz — film, TV, music, sport, celebrity — newest
first, every story sourced and credited. Brand-neutral working name
(coordinator may rename). Auto-generated static site + Instagram lane
(founder order 13 Dec 2026), mirroring Bollywood Buzz
(`~/workspace/bollywood-buzz/`) and India World News
(`~/workspace/india-world-news/`).

- Site: https://niteshlhsnda-droid.github.io/us-uk-buzz/
- `generate.py` — Google News RSS (US + UK entertainment/sport topics,
  Hollywood, UK celebrity, official trailers, UK TV) + direct outlet RSS
  (Variety, Deadline, Hollywood Reporter, BBC Entertainment & Arts,
  BBC Sport, Sky News Entertainment, Sky Sports, Billboard,
  Rolling Stone, ESPN, Entertainment Tonight) + Google News site:
  routes where direct RSS is dead (People 402, NFL malformed, NBA 404,
  Premier League 404 — all live-tested 13 Dec 2026) + `curated.json`.
  Clustering, genuineness badges (verified 3+ outlets / corroborated 2 /
  single 1 — corroboration heuristic, NOT proof of truth), categories
  film/tv/music/sport/celebrity, region badge US/UK/US+UK per story,
  thumbnails into `images/` via `tools/fetch_story_images.py`.
- `tools/publish_data_json.py` — idempotent publish of `data.json` + new
  `images/*.jpg` to this repo via the legacy-github connector
  (UNCHANGED when bytes match).
- `NEW-FORMAT.md` / `REEL-FORMAT-LOCKED.md` — reel + caption + QC rules:
  English narration, 2s hook, biggest face first, related HD pics AND
  HD video every reel (no HD = hold/drop), trailer-launch must-post,
  target 10 posts/day, slots IST 00:30/02:30/04:30/06:30/08:30/11:30/14:30/17:30/20:30/22:30 (breaking/trailer exempt).
- Poster cron stays DISABLED behind a launch guard until the coordinator
  confirms handle rename/archive. Site sync runs every 30 min (:10/:40).

News, headlines, photos and thumbnails belong to their publishers; every
card links to the original sources and credits the outlet. Nothing here
is invented.
