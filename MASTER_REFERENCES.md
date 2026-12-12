# Paradox Reels - MASTER REFERENCE INDEX (single source of truth)
Updated 2026-12-03. Everything for new episodes (from January) is built ONLY from these. The old code-drawn Keeper is retired.

| Master reference | Where | Status |
|---|---|---|
| Keeper v3 design (cutouts, master sheet) | keeper_v3/ | locked |
| Keeper pose library v1 (front, back, falling, jumping, running right) + keyed cutouts | poses_greenscreen/, KEEPER_POSE_LIBRARY_v1.png | v1 (running left missing) |
| Movement: rig walk right/left, Walk B (Wan loop), master reference v3.1 | movement/, rig/, walk_ai/ | v3.1 |
| Backgrounds (5 worlds) master reference v1 | backgrounds_ref/ | v1 |
| Vertical 9:16 crops (L/C/R per world) | backgrounds_vertical/ | v1 |
| Effects library (fog, rays, sparks, vignette, glow orb) | effects/ | v1 |
| Layer splits + parallax demos (BG1 in layers_bg1/, BG2-BG5 in layers_bg2_5/) | layers_bg1/, layers_bg2_5/ | v1 hand-traced |
| Test shot "The Drop" v2 (rig walk, jump, falling pose, portal) | shots/the_drop/ | v2 |
| Visual Style Bible | Claude Docs (project doc) | needs update for effects/vertical/layers/poses |

Rules: one look, per-world palettes; scenes in layers; max 2 overlays per shot; Keeper never redesigned without approval.

## Intro template (decided 2026-12-03)
The Drop (shots/the_drop/, v9 = black-hole pull into the portal) is the base intro for ALL videos. Only the background changes per subject (BG1 to BG5 or a new world); the Keeper, walk, crouch and jump, portal pull, fog, sparks and flash stay fixed. Refine the WHOLE intro (walk, crouch, jump, portal pull) with Hugging Face video clips; do not forget.

Scope: the intro and the whole master-reference style apply to FUTURE projects only (from January 2027). Do not retrofit S1-S21 or any published or already-produced video.

## Intro v2 (4 Dec) - approved by Chris ("Looks good")
Walk/crouch/jump = Wan clip 1, portal ink swallow = Wan clip 2 (see intro_hf_clips/), composited in shots/the_drop/drop11.py + intro_full.py. Future videos only. Pending: immersive background pass, contact shadow, sharper upscale, more HF clips if wanted.

## Intro sound (7 Dec)
intro_audio/intro_audio3.py = final steampunk sound (clockwork tick-tock, gears/ratchets, steam, brass clangs, music box, bellows organ), per-theme title sting via argument (santa, scifi, game, medieval, horror, egypt, anime). Mastered with ffmpeg loudnorm I=-16 TP=-1.5. Sample: shots/the_drop/INTRO_v4_final_sound_santa_720p.mp4. Future videos only.

## INTRO TEMPLATE v1 (7 Dec) - base for ALL future videos (from January only)
intro_template/ (README, drop13.py, render_theme.py, samples INTRO_T_santa.mp4, INTRO_T_scifi.mp4). Background and look change per theme; Keeper, clips, portal, sound fixed.

## 12 Dec 2026 additions
- docs/ : handoff log, document index, Series A v2 scripts, month-1 investment plan
- costumes/ : Keeper Naruto-series costume (v1 rejected, v2 hat kept), split "AGE 0" thumbnail mock, baby avatar script
- storyboards/STORYBOARD_anime_v1.jpg + sheet.py ; manifests/ ; intro_template/pipeline/
