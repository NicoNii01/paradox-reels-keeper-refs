# Paradox Reels: handoff log, 12 Dec 2026

Read this first in a new session or on another AI. Owner: Chris (Nico), Suriname, UTC-3. Free Claude plan at the time of writing.

## Standing rules
- Claude does nearly all production. The narrator is The Keeper.
- HARD LIMIT: do not draw or animate Naruto, Goku or any existing character, or near look-alikes that keep their signature features. Only original characters (the Keeper in costume, the generic "AGE 0" baby avatar). Franchise names only in titles, descriptions and thumbnail text. The user's two ChatGPT steampunk Naruto/Goku images are a quality target only and must not be recreated.
- Propose storylines before building a new series. Fact-check claims. Finance content: "not financial advice".
- GitHub is the primary backup. Public repo NicoNii01/paradox-reels-keeper-refs works. Private repo NicoNii01/paradox-reels-files gives 403: GitHub must be reconnected in claude.ai Settings, Connectors.

## Channel state
- YouTube: 0 subscribers, 0 qualified watch hours, 274 qualified Shorts views in 90 days (Studio, data as of 7 Dec). 55 videos. The Earn tab shows the 500-subscriber tracker (500 subs + 3 uploads in 90 days + 3,000 watch hours or 3M Shorts views = fan funding and shopping only). Ads need 1,000 subs + 4,000 hours or 10M Shorts views in 90 days.
- TikTok @paradoxreels01: numbers not yet collected.
- Series 1 to 21 are built (5 Shorts plus a long-form each). The user has scheduled Shorts up to 18 Dec at 5 a day. December uploads and long-forms to 26 Dec are still to be scheduled by the user.
- vidIQ credits: 3 left, renew 17 Dec. Hugging Face free ZeroGPU quota returns the "chalkboard" image (not working). Credits only work on a PRO account.

## January plan
- Anime month, "What if you were born as...": A Naruto, B Goku, C Luffy, D Kaneki (first option of each). Week 1 (4 to 10 Jan) is Naruto only, as an experiment: 14 Shorts (2 a day at 12:00 and 18:00 Suriname time) plus one long-form on Mon 4 Jan at 17:00. Review on Mon 11 Jan decides Series B to D, the 3-a-day cadence and 20 to 31 Jan.
- Series A twist (new): you are born as Naruto but as the viewer who already knows the story. Scripts: docs/SERIES_A_v2_scripts.md. The first version (mirror night) is kept as a backup doc.
- Reference channel: Born in Lore (faceless, second-person life stories of game protagonists, 10 to 13 minute long-forms). Takeaway: make the long-form (10 to 12 min) the main product and cut Shorts from it. Expand the Series A long-form accordingly.
- Thumbnail format: split "AGE 0" baby avatar on the left, the Keeper in the series costume on the right, title text names the franchise (costumes/THUMB_split_naruto_v1.jpg).

## Art status
- Keeper Naruto-series costume v2 (hat kept) built in code: costumes/. The head-swap attempt (v1) was rejected. Real costume art needs image generation. Two ChatGPT prompts were written (protagonist model sheet, Keeper in ninja-village outfit); the user will generate and attach results.
- User wants the character to resemble the franchise character. That cannot be done. The user was offered: framing through titles/world, or making art themselves in ChatGPT, or switching niche. No decision recorded.

## Intro template (approved)
intro_template/: drop13.py + render_theme.py (themes santa, anime, medieval, horror, scifi, game), pipeline/, intro_audio/ (steampunk sound, intro_audio3.py final), intro_hf_clips/. Render one theme: `python3 render_theme.py THEME "SUBJECT" out` (about 8 minutes).

## Tools written for the user's PC (PowerShell, never run in the cloud)
longform_checker/: check_longform.ps1 (+ .bat), PARADOX_FIX_EVERYTHING.ps1 v2 (+ .bat). Manifests with SHA-256 in manifests/. S6 part05 and S8 part03 were rebuilt and delivered.

## Month 1 investment plan (docs/INVESTMENT_PLAN_month1.md)
About $39: Claude Pro $20, Hugging Face PRO $9, $10 credits. Gates: 17 Dec (HF art test), 19 Dec (Claude in Chrome schedules one upload), 11 Jan (week-1 results). Start Mon 14 Dec if the user agrees.

## Waiting on the user
1. Execution plan for the first series (user said they will lay it out).
2. ChatGPT character art results.
3. Start subscriptions on 14 Dec (or not). Tap "Get notified" in Studio.
4. TikTok numbers; reconnect GitHub for the private repo; schedule December uploads; replace the fix script with v2 and rerun; put the five full-quality Series 1 Shorts in S01 Rewind\Shorts.

## Claude Docs (live copies; text of the scripts and plan is mirrored in docs/)
See docs/INDEX.md.
