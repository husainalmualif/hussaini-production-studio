---
name: hussaini-production-studio
description: >-
  Use this skill to produce, audit, or master Husseini Latmiya, free-meter Nai,
  Tawashih, Ibtihalat, and Islamic Nasheed on Google Lyria 4 and Flow Music,
  with SoundCraft MCP, Parselmouth 24-EDO, Demucs guides, and FilmCraft sync.
---

# Hussaini Production Studio (`V81.0 LYRIA4-UNIFIED`)

Sovereign **Husseini & Islamic Sacred Vocal Production Studio** on **Google DeepMind `Lyria 4` (`lyria-4`, `v1beta`, `48 kHz` stereo PCM16 WAV, `~45s–5:00` / `307s` Song Plan)**, backed by the **175-MP3 9-School Corpus**, **15 `24-EDO` Maqams**, **19 Melodic Fingerprints**, **`21`-mode `48 kHz` DSP**, and **5 Integrated Bridges** (`SoundCraft v0.21.0+` MCP/CLI, automated `Lyria 4` pipeline + Auto-Healing, `0.65x` FFmpeg + `Parselmouth` `24-EDO`, `Demucs` safe guides, and `FilmCraft`/FFmpeg Tashkeel video).

## Five Calibrated Sacred Genres (`--build-sacred-package`)

1. **Traditional Majlis Latmiya (`--genre latmiya --latmiya-style traditional_majlis`):** `100%` unaccompanied human vocals (`Baritone Radood` + simultaneous unison `Raddada` in `[Chorus]` + low human `Ahaat`) + bare-palm chest-latm `< 360 Hz` (`54–140 BPM`). Pure-vocal `Custom Instructions` lock active.
2. **Modern Studio Latmiya (`--genre latmiya --latmiya-style modern_studio`):** Bare-palm/studio chest-latm (`56–76 BPM`: `Kurd`, `Nahawand`, `Saba Zamzam`, `Lami`) + dignified solemn instrumentation & dark harmonic bed (`NC96`-safe descriptors + style/groove negatives forbidding dance/pop). Sustained bowed/reed beds preserved; pop snare backbeats vetoed.
3. **Pulpit Free-Meter Nai (`--genre nai`):** Solo free-meter rubato (`Saba`, `Lami`, `Bayati`, `Husseini`, `Sikah`) across **5 validated forms**: `Abudhiyah`, `Darmi`, `Mimar`, `Zuhayri`, and `Faizi` (`--validate-faizi`). Uses `bpm: null` (`tempo_mode: free_rubato`, zero numeric zero-tempo tokens) and `>= 48s` floor (`6s` Wannah + verse + `10s` closed-mouth hum).
4. **Tawashih, Ibtihalat & Muwashah (`--genre tawashih|ibtihalat|muwashah`):** Pure `Fusha` Tajweed/Makharij (`[q]` uvular lock `NC66`), `Solo Munshid` vs unison `Bitanah` (`68–84 BPM`) or solo rubato (`Ibtihalat >= 48s`, `bpm: null`).
5. **Islamic Nasheed (`--genre nasheed --nasheed-style accompanied|acapella`) & Celebratory (`mawlid|jalwat|zafah|operetta`):** `accompanied` pairs Baritone + choir + natural `Daf` pulse (`78–112 BPM`); `acapella` locks `100%` vocal harmonies. Zero chest-latm or grief bleed.

## Mandatory 5-Step `Lyria 4` Full-Stack Pipeline

1. **Step 0 — Pre-Conditioning, Custom Instructions & Safe `48 kHz` Guide Stem (`0` Credits, `NC85/NC90`):**
   - Open a **New session** (`flowmusic.google` / `flowmusic.app`, Model = `Lyria 4`), set **`Memories = OFF`** (`NC64`), **`Instrumental = OFF`**, and paste the genre-matched `flow_music_custom_instructions_lock` into `Producer settings -> Instructions`.
   - Synthesize a `0-credit` `48 kHz` vocal-free `24-EDO` Guide WAV (`--export-lyria4-guide-stem`, `3s–307s`), OR isolate vocals from a read-only reference via **`Demucs` GPU/CPU (`--extract-safe-guide`)** which deletes `vocals.wav`, merges accompaniment into `scratch/safe_guides/`, and passes `validate_instrumental_audio_reference` (preventing `PROHIBITED_CONTENT`).
   - Lock `step_0_preconditioning_prompt_ready` (`"action": "INITIALIZE_AND_LOCK_STATE_ONLY_DO_NOT_GENERATE"`) first.
2. **Step 1 — Arabic Makharij, Phonotactics & Historical Preflight (`0` Credits):**
   - Run `--audit-makharij`, `--audit-iraqi-preflight`, `--audit-orthoepy`, `--verify-history`, and `--check-orchestration` (`NC36`), auto-healing all 7 `0.65x` traps (`NC102`).
3. **Step 2 — Automated `Lyria 4` Execution & Dual `v1beta` APIs (`NC89/NC95–NC100`):**
   - Write `Sound` prompts in **Arabic first** (`NC95`) with **zero `BANNED_LYRIA_INSTRUMENT_KEYWORDS`** (`NC96`), canonical tags (`[Intro]`, `[Chorus]`, `[Verse 1..N]`, `[Bridge]`, `[Outro]`), zero outer `(...)` on unison `[Chorus]` (`NC63-B/NC99/NC103`), and closed-lip `[Outro]` hum (`ممم`).
   - Submit via `Compose > Lyrics`, `Producer Song Plan JSON`, OR run **`--execute-lyria4-pipeline`** (reads `.env` `GEMINI_API_KEY`, locks Step-0 in `scratch/session_state.json`, calls `Interactions API` `Api-Revision: 2026-05-20` `store: true` or `generateContent` `responseFormat.audio.mimeType="AUDIO_WAV"` + `Part.thought_signature`, extracts `48 kHz` WAV to `scratch/`, and triggers the **Auto-Healing Loop** on 6-Pillar failure: `stem_remove` + Back-to-Front `>=10s` `lyric_inpaint`). Flat `$0.10/turn` (`timeout >= 300_000` ms).
4. **Step 3 — Automated `0.65x` Microscope, `Parselmouth` `24-EDO` Contour & Single-Stem Surgery (`NC91/NC92`):**
   - Run `--audit-six-pillars` (auto-renders `<stem>_microscope_0.65x.wav` via `FFmpeg` `atempo=0.65` in `scratch/microscope/` and runs `Parselmouth`/`librosa` `24-EDO` pitch-contour analysis vs Western `12-TET` collapse), or call `--render-microscope-065x` / `--extract-pitch-contour` directly.
   - Rescue via `Download -> As stems` or `--plan-lyria4-edit`: `1`-stem/turn (`stem_remove|isolate|swap|add`), Back-to-Front `10–18s` `lyric_inpaint`, or `outpaint_prepend|insert|extend` (`<= 307s`).
5. **Step 4 — `48 kHz` Mastering, `SoundCraft v0.21.0+` MCP/CLI & `FilmCraft` Visual Sync (`NC41/NC54/NC105`):**
   - Master `48 kHz` WAV (`karbalaei_studio_master` / `vocal_pure_master`, `-14/-16/-18/-23 LUFS`, `-1.0 dBTP`).
   - Export a **SoundCraft `v0.21.0+`** 4-Bus session (`bus_radood_lead`, `bus_raddada_choir`, `bus_latm_percussion`, `bus_solemn_bed`), Nai-to-Nazla Pan/Mute automation, Master Limiter, and `artcraft` MCP `batch` payload via `--export-soundcraft-session` (config template: `.mcp/soundcraft_mcp_config.json`).
   - Export full-Tashkeel timed `SRT` + `FilmCraft` `JSON` (`[pause: 0.4s]`, section tags) via `--export-timed-lyrics` and render a dark solemn sync preview via `--render-lyric-preview`.
   - **Remix, Mashup & Outdoor Restoration (`V81.0 Extension`):** Modernize archive Radood vocals via `--remix-archive-vocal` (`Demucs` + `24-EDO`/BPM lock + `Lyria 4` instrumental payload + reverb match + `SoundCraft`), splice two Atwar seamlessly via `--mashup-atwar` (`±1 semitone` check + `Maqam Drone` crossfade bridge + `SoundCraft` automation), and restore outdoor processions via `--restore-outdoor-majlis` (`80 Hz` wind HPF + `2.2–4.5 kHz` PA horn taming + Dynamic Vocal Rider + `-14 LUFS`).

## Reference Map (`references/` & `.mcp/`)

- [hussaini_lyria4_constitution.json](./references/hussaini_lyria4_constitution.json) — `V81.0` constitution, `genre_profiles`, `active_nc_laws`, `qc_matrix`.
- [soundcraft_mcp_config.json](./.mcp/soundcraft_mcp_config.json) — Portable `SoundCraft v0.21.0+` MCP & `soundcraft-cli` config template.
- [01_lyria4_api_and_stem_coproduction.md](./references/modules/01_lyria4_api_and_stem_coproduction.md) · [02_five_sacred_genres_and_waqar_laws.md](./references/modules/02_five_sacred_genres_and_waqar_laws.md) · [03_arabic_makharij_dialects_and_065x_locks.md](./references/modules/03_arabic_makharij_dialects_and_065x_locks.md) · [04_atwar_maqamat_and_nai_rubato_forms.md](./references/modules/04_atwar_maqamat_and_nai_rubato_forms.md) · [05_dsp_48khz_mastering_and_6pillar_qa.md](./references/modules/05_dsp_48khz_mastering_and_6pillar_qa.md).
- [atwar_maqamat_and_poetry_guide.md](./references/atwar_maqamat_and_poetry_guide.md), [radoods_and_khutaba_encyclopedia.md](./references/radoods_and_khutaba_encyclopedia.md), [hussaini_175_corpus_master_index.json](./references/corpus/hussaini_175_corpus_master_index.json).

## Core CLI Workflows (`V81.0`)

```bash
python scripts/hussaini_dsp_montage.py --build-session-bootstrap track_a --dialect iraqi --maqam-drone saba_zamzam --bpm 58
python scripts/hussaini_dsp_montage.py --export-lyria4-guide-stem scratch/guide_48k.wav --genre latmiya --latmiya-style modern_studio --maqam-drone kurd --bpm 60
python scripts/hussaini_dsp_montage.py --extract-safe-guide reference_audio.wav --output scratch/safe_guide_48k.wav
python scripts/hussaini_dsp_montage.py --execute-lyria4-pipeline "<poem>" --genre latmiya --latmiya-style traditional_majlis --lyria4-api-mode interactions --pipeline-dry-run
python scripts/hussaini_dsp_montage.py --audit-six-pillars scratch/take_48k.wav --genre latmiya --latmiya-style modern_studio --maqam-drone kurd --bpm 60
python scripts/hussaini_dsp_montage.py --render-microscope-065x scratch/take_48k.wav
python scripts/hussaini_dsp_montage.py --extract-pitch-contour scratch/take_48k.wav --maqam-drone saba
python scripts/hussaini_dsp_montage.py --input scratch/take_48k.wav --output scratch/master_48k.wav --mode karbalaei_studio_master --vocal-stacking --tame-lyria-harshness --bpm 58
python scripts/hussaini_dsp_montage.py --export-soundcraft-session scratch/master_48k.wav --genre latmiya --latmiya-style modern_studio --platform-target streaming
python scripts/hussaini_dsp_montage.py --export-timed-lyrics "<poem>" --input scratch/master_48k.wav --dialect iraqi
python scripts/hussaini_dsp_montage.py --render-lyric-preview scratch/master_48k.wav --poem-text "<poem>" --dialect iraqi
python scripts/hussaini_dsp_montage.py --remix-archive-vocal archive_input.wav --maqam-drone saba --style modern_studio --output scratch/remixed_48k.wav
python scripts/hussaini_dsp_montage.py --mashup-atwar part1_nai.wav part2_nazla.wav --bridge-duration 4.0 --output scratch/mashup_48k.wav
python scripts/hussaini_dsp_montage.py --restore-outdoor-majlis outdoor_raw.wav --procession-type latmiya --output scratch/restored_48k.wav
```
