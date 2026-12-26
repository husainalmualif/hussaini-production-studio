---
name: hussaini-production-studio
description: >-
  Use this skill to produce, audit, or master Husseini Latmiya, free-meter Nai,
  Tawashih, Ibtihalat, and Islamic Nasheed on Google Lyria 4 and Flow Music,
  enforcing Arabic Makharij, 24-EDO Maqam calibration, single-stem rescue, and
  48 kHz six-pillar DSP mastering.
---

# Hussaini Production Studio (`V80.0 LYRIA4-UNIFIED`)

Sovereign **Husseini & Islamic Sacred Vocal Production Studio** built natively on **Google DeepMind `Lyria 4` (`lyria-4`, `v1beta`, `48 kHz` stereo PCM16 WAV, `~45s–5:00` / `307s` Song Plan)**, the **175-MP3 9-School Corpus**, **15 `24-EDO` Maqams**, **19 Melodic Fingerprints**, and a **`21`-mode `48 kHz` DSP & 6-Pillar Evaluator** (`scripts/hussaini_dsp_montage.py`).

## Five Calibrated Sacred Genres (`--build-sacred-package`)

1. **Traditional Majlis Latmiya (`--genre latmiya --latmiya-style traditional_majlis`):** `100%` unaccompanied human vocals (`Baritone Radood` + simultaneous unison `Raddada` in `[Chorus]` + low human `Ahaat`) + bare-palm chest-latm `< 360 Hz` (`54–140 BPM`). Pure-vocal `Custom Instructions` lock active.
2. **Modern Studio Latmiya (`--genre latmiya --latmiya-style modern_studio`):** Bare-palm/studio chest-latm (`56–76 BPM`: `Kurd`, `Nahawand`, `Saba Zamzam`, `Lami`) + dignified, solemn, mournful instrumentation & dark harmonic bed (`NC96`-safe descriptors + style/groove negatives forbidding dance/pop). Never loads Pure A Cappella `Custom Instructions`; sustained bowed/reed beds are preserved while pop snare/clap backbeats are vetoed.
3. **Pulpit Free-Meter Nai (`--genre nai`):** Solo free-meter rubato recitative (`Saba`, `Lami`, `Bayati`, `Husseini`, `Sikah`) across **5 validated forms**: `Abudhiyah` (`--validate-abudhiyah`), `Darmi` (`--validate-darmi`), `Mimar` (`--validate-mimar`), `Zuhayri` (`--validate-zuhayri`), and `Faizi` (`--validate-faizi`). Uses `bpm: null` (`tempo_mode: free_rubato`, zero numeric zero-tempo tokens) and a `>= 48s` floor (`6s` closed-mouth Wannah + verse + `10s` closed-mouth hum).
4. **Tawashih, Ibtihalat & Muwashah (`--genre tawashih|ibtihalat|muwashah`):** Pure `Fusha` Tajweed/Makharij (`[q]` uvular lock `NC66`, never `[g]`), `Solo Munshid` vs unison `Bitanah` (`68–84 BPM` on `Hijaz`/`Rast`/`Suznak`) or solo rubato (`Ibtihalat >= 48s`, `bpm: null`).
5. **Islamic Nasheed (`--genre nasheed --nasheed-style accompanied|acapella`) & Celebratory (`mawlid|jalwat|zafah|operetta`):** `accompanied` pairs Baritone + choir + natural `Daf` frame pulse & solemn accompaniment (`78–112 BPM`); `acapella` locks `100%` vocal harmonies. Zero chest-latm or grief bleed; style negatives block club/pop walls.

## Mandatory 5-Step `Lyria 4` & `Flow Music` Pipeline

1. **Step 0 — Pre-Conditioning, Custom Instructions & `48 kHz` Guide Stem (`0` Credits, `NC85`):**
   - Open a **New session** (`flowmusic.google` / `flowmusic.app`, Model = `Lyria 4`), set **`Memories = OFF`** (`NC64`), verify **`Instrumental = OFF`**, and paste the genre-matched `flow_music_custom_instructions_lock` into `Producer settings -> Instructions`.
   - Optionally synthesize a `0-credit` `48 kHz` vocal-free `24-EDO Maqam` Guide WAV (`--export-lyria4-guide-stem`, `3s–307s`, `NC90` — safe on Gemini API without `PROHIBITED_CONTENT`).
   - Send `step_0_preconditioning_prompt_ready` (`"action": "INITIALIZE_AND_LOCK_STATE_ONLY_DO_NOT_GENERATE"`) in **`Producer Chat` FIRST** and wait for the 3-bullet confirmation.
2. **Step 1 — Arabic Makharij, Phonotactics & Historical Preflight (`0` Credits):**
   - Run `--audit-makharij`, `--audit-iraqi-preflight`, `--audit-orthoepy`, `--verify-history`, and `--check-orchestration` (`NC36` `24-EDO` vs `12-TET`).
   - Auto-heal all 7 `0.65x` Wave-1 traps (`NC102`): `<name> هالليله`, `هالمَكان`, `دُخان`, `مَگطوع`, `وِيّاي`, lunar `يا بو الـ` (keeping `يَبو اليِمّه`/`يَبو السَجّاد`), and `ما ظَل لي صِيوان`.
3. **Step 2 — Single-Pass `Lyria 4` Song Plan & Dual `v1beta` APIs (`NC89/NC95–NC100`):**
   - Write `Sound` prompts in **Arabic first** (`NC95`) with **zero `BANNED_LYRIA_INSTRUMENT_KEYWORDS`** (`NC96`); use style/groove negatives for accompanied genres. Use canonical tags (`[Intro]`, `[Chorus]`, `[Verse 1..N]`, `[Bridge]`, `[Outro]`), **zero outer `(...)`** on unison `[Chorus]` (`(...)` = backing echoes `NC63-B/NC99`), simultaneous unison in all `[Chorus]` blocks (`NC103`), and closed-lip `[Outro]` hum (`ممم`).
   - Submit the `<= 28`-line poem (`~45s–5:00`) via **`Compose > Lyrics` (`primary_compose_ready`, `NC84`)** or **`Producer Song Plan JSON` (`secondary_json_ready`, `inherit_master_state: true`)**.
   - **Gemini API `v1beta` (`timeout >= 300_000` ms, `$0.10/turn` `GATE 2` via `--estimate-lyria4-cost`; ban `system_instruction`, `image`, `audio/l16`, `thinking_config`, `tools`, `google_search`, `Batch`, `Flex/Priority`, `Context caching`):**
     - **Interactions (`NC97`):** `POST .../v1beta/interactions` (`Api-Revision: 2026-05-20`, `store: true`, `response_format: {"type": "audio", "mime_type": "audio/wav"}`, inline `base64` `55-day` retention vs `48h` Files expiry), iterating `interaction.steps`.
     - **`generateContent` (`NC98`):** `POST .../v1beta/models/lyria-4:generateContent` with `"generationConfig": {"responseFormat": {"audio": {"mimeType": "AUDIO_WAV"}}}` ONLY (no deprecated modality arrays), chaining via `Part.thought_signature`; diagnose blocks via `--diagnose-lyria-response`.
4. **Step 3 — `1.0x` + `0.65x` Phoneme Microscope, Single-Stem Rescue & `>= 10s` Inpaint (`NC91/NC92`):**
   - Audit full output at `1.0x`, `10s` vocal-isolated slices, `0.65x` (`atempo=0.65`), and `--audit-six-pillars`.
   - Rescue via `Download -> As stems` or `--plan-lyria4-edit`: `1`-stem/turn (`stem_remove`, `stem_isolate`, `stem_swap`, `stem_add` — explicit instrument nouns allowed here only), Back-to-Front `10–18s` `lyric_inpaint`, or `outpaint_prepend|insert|extend` (`<= 307s`).
5. **Step 4 — Native `48 kHz` Mastering (`21` DSP Modes, `NC41/NC54/NC105`):**
   - Master `48 kHz` WAV (`SynthID`/`C2PA` preserved) via `karbalaei_studio_master` or `vocal_pure_master` (`--replace-ai-percussion --vocal-stacking --tame-lyria-harshness`, EBU R128 `-14 / -16 / -18 / -23 LUFS`, `-1.0 dBTP`).

## Reference Map (`references/`)

- [hussaini_lyria4_constitution.json](./references/hussaini_lyria4_constitution.json) — `Lyria 4` constitution, `genre_profiles`, `active_nc_laws`, `retracted_nc_laws`, `qc_matrix`.
- [01_lyria4_api_and_stem_coproduction.md](./references/modules/01_lyria4_api_and_stem_coproduction.md) — `v1beta` REST contracts, `NC96`, `Step 0`, stem/inpaint/outpaint surgery.
- [02_five_sacred_genres_and_waqar_laws.md](./references/modules/02_five_sacred_genres_and_waqar_laws.md) — 5 genres, Waqar laws, 6 orchestral families, 9 Schools, 19 fingerprints.
- [03_arabic_makharij_dialects_and_065x_locks.md](./references/modules/03_arabic_makharij_dialects_and_065x_locks.md) — Iraqi/Bahrani/Qatifi/Fusha Makharij, `0.65x` locks (`NC102`), orthography.
- [04_atwar_maqamat_and_nai_rubato_forms.md](./references/modules/04_atwar_maqamat_and_nai_rubato_forms.md) — 15 `24-EDO` Maqams, Muharram calendar, Gireez, Hosa, 5 Rubato Nai forms (incl. `Faizi`).
- [05_dsp_48khz_mastering_and_6pillar_qa.md](./references/modules/05_dsp_48khz_mastering_and_6pillar_qa.md) — `48 kHz` `21`-mode DSP, Guide Stems, genre-calibrated 6-pillar QA, `NC` ledger.
- [atwar_maqamat_and_poetry_guide.md](./references/atwar_maqamat_and_poetry_guide.md), [radoods_and_khutaba_encyclopedia.md](./references/radoods_and_khutaba_encyclopedia.md), [hussaini_175_corpus_master_index.json](./references/corpus/hussaini_175_corpus_master_index.json).

## Core CLI Workflows

```bash
python scripts/hussaini_dsp_montage.py --build-session-bootstrap track_a --dialect iraqi --maqam-drone saba_zamzam --bpm 58
python scripts/hussaini_dsp_montage.py --export-lyria4-guide-stem guide_48k.wav --genre latmiya --latmiya-style modern_studio --maqam-drone kurd --bpm 60 --guide-duration 24
python scripts/hussaini_dsp_montage.py --audit-makharij "<poem>"
python scripts/hussaini_dsp_montage.py --validate-faizi "<stanza>"
python scripts/hussaini_dsp_montage.py --build-sacred-package "<poem>" --genre latmiya --latmiya-style modern_studio --dialect iraqi
python scripts/hussaini_dsp_montage.py --build-sacred-package "<poem>" --genre nasheed --nasheed-style accompanied --dialect fusha
python scripts/hussaini_dsp_montage.py --diagnose-lyria-response response.json
python scripts/hussaini_dsp_montage.py --audit-six-pillars "<stage1_48k.wav>" --genre latmiya --latmiya-style modern_studio --maqam-drone kurd --bpm 60
python scripts/hussaini_dsp_montage.py --plan-lyria4-edit "<interaction_id>" lyric_inpaint "[Bridge]@90-102:<old_line>-><healed_line>"
python scripts/hussaini_dsp_montage.py --input "<approved_48k.wav>" --output "<mastered_48k.wav>" --mode karbalaei_studio_master --vocal-stacking --tame-lyria-harshness --bpm 58
```
