---
name: hussaini-production-studio
description: >-
  Produce, audit, master, and refine Husseini Latmiya, free-meter Nai,
  Tawashih, Ibtihalat, and Islamic Nasheed on Google Lyria 4 & Flow Music,
  with 4-layer ontology, 8-stage LRA-safe SoundCraft 32-bit float DAW,
  GPU Demucs, organic LoopCraft kits, Parselmouth 24-EDO, and FilmCraft sync.
---

# Hussaini Production Studio (`V83.0 HUSSEINI-MASTERY-ARCHITECTURE`)

Sovereign **Husseini & Islamic Sacred Vocal Production Studio** engineered for **Absolute Artistic & Acoustic Mastery** on **Google DeepMind `Lyria 4` (`lyria-4`, `v1beta`, `48 kHz` stereo WAV, `~45s–5:00` / `307s` Song Plan)**, backed by the **175-Track 9-School Corpus**, **15 `MaqamWorld`-Verified `24-EDO` Maqams**, **19 Melodic Fingerprints**, **4-Layer Husseini Ontology**, **8-Stage LRA-Safe Mixing Chain (`6.0–11.5 LU`)**, and **7 Integrated Bridges** (`SoundCraft v0.21.0+` `32-bit float` DAW, `LoopCraft` `96-PPQ` organic kit sequencer, `GPU Demucs htdemucs_ft` neural separation, `Quality-First 5-Way Studio Router`, automated `Lyria 4` pipeline, `0.65x` FFmpeg + `Praat Parselmouth` `24-EDO`, and `FilmCraft` `24fps` Tashkeel visual director).

## Five Calibrated Sacred Genres (`--build-sacred-package`)

1. **Traditional Majlis Latmiya (`--genre latmiya --latmiya-style traditional_majlis`):** `100%` unaccompanied human vocals (`Baritone Radood` + simultaneous unison `Raddada` in `[Chorus]` + low human `Ahaat`) + bare-palm chest-latm `< 360 Hz` (`54–140 BPM`). Guide stems contain strictly `< 180 Hz` chest-latm with zero tonal drone (`NC106`). Strict `NC96` prohibits all instruments.
2. **Modern Studio Latmiya (`--genre latmiya --latmiya-style modern_studio`):** Organic bare-palm/studio chest-latm (`56–76 BPM`: `Kurd`, `Nahawand`, `Saba Zamzam`, `Lami`) + dignified solemn non-lahwi accompaniment (`legato cello and low bowed strings, mournful breathy ney, subtle atmospheric dark harmonic bed`). Scoped `NC96` blocks `BANNED_POP_LAHWI_TOKENS` (pop snares, club beats, rock guitars, synth bass) while authorizing solemn 6-family articulations (`ORCHESTRAL_SIX_FAMILIES_WAQAR`).
3. **Pulpit Free-Meter Nai (`--genre nai`):** Solo free-meter rubato (`Saba`, `Lami`, `Bayati`, `Husseini`, `Sikah`) across **5 validated forms**: `Abudhiyah`, `Darmi`, `Mimar`, `Zuhayri`, and `Faizi` (`--validate-faizi`). Uses `bpm: null` (`tempo_mode: free_rubato`) and `>= 48s` floor (`6s` Wannah + verse + `10s` closed-mouth hum).
4. **Tawashih, Ibtihalat & Muwashah (`--genre tawashih|ibtihalat|muwashah`):** Pure `Fusha` Tajweed/Makharij (`[q]` uvular lock `NC66`), `Solo Munshid` vs unison `Bitanah` (`68–84 BPM`) or solo rubato (`Ibtihalat >= 48s`, `bpm: null`).
5. **Islamic Nasheed (`--genre nasheed --nasheed-style accompanied|acapella`) & Celebratory (`mawlid|jalwat|zafah|operetta`):** `accompanied` pairs Baritone + choir + natural `Daf` pulse & solemn strings (`78–112 BPM`); `acapella` locks `100%` vocal harmonies. Zero chest-latm or grief bleed.

## Quality-Sovereign 5-Way Studio Router (`NC106` / `NC108` / `NC109`)

Every tool choice is governed **exclusively by maximum artistic, vocal, and acoustic fidelity** — never by cheap shortcuts or low-pass/sine band-aids. Run `--probe-audio-toolchain` + `--route-surgical-rescue` after `1.0x`/`0.65x` ear inspection:
1. **Sung Words, Arabic Makharij & Vocal Phrasing -> `https://www.flowmusic.app/` (`Lyria 4` `Open in editor Beta` / Back-to-Front `lyric_inpaint`):** Fixes mispronounced words, Makharij errors, dropped lines, or unanchored vocal overlap natively inside `Lyria 4`.
2. **Neural Stem Isolation -> `GPU Demucs (htdemucs_ft)` (`--extract-safe-guide`, `--harvest-organic-percussion-kit`):** Isolates `vocals`, `drums`, `bass`, and `other` cleanly on CUDA GPU to remove leaked instruments or harvest authentic multi-velocity organic chest-latm/dammam hits (`10–13 dB` crest) without ever muffling vocals or chest-thud.
3. **8-Stage LRA-Safe Mixing, Buses, Automation, `CLAP`/`VST3`/`AU`, `32-bit float` & `LUFS` -> `SoundCraft v0.21.0+` (`--execute-soundcraft`):** Real `soundcraft-cli` / `artcraft` MCP `soundcraft` 8-stage chain (Stage-1 `mix.trim` headroom -> `eq_7band` `290 Hz` mud + `3.1 kHz` glare -> gentle parallel `compressor` -> `6.8 kHz` `de_esser` -> wet-only `bus_shrine_reverb` -> transparent `maximizer` `threshold=0.0, ceiling=-1.0`) preserving **`LRA 6.0–11.5 LU`** (`anti_brickwall_lra_gate`, `NC109`).
4. **Organic Husseini Latm, Faizi `3/4`, Mawkib, Zanjeel, Shoor, Bandari `6/8` & Muwashah/Daf Loops -> `LoopCraft` (`--build-loopcraft-rhythm <style> --samples-dir <kit>`):** `96 PPQ` sequencer bound to GPU-harvested organic one-shots (10 patterns, `48 kHz / 32-bit float` WAV).
5. **Precision Phase-Aligned Chorus Anchor Splicing (`--surgical-chorus-transplant`):** Sub-millisecond NCC beat-phase splicing when an identical clean unison `[Chorus]` exists in the same take.

## Mandatory 5-Step `Lyria 4` Full-Stack Pipeline

1. **Step 0 — Pre-Conditioning, Custom Instructions & Safe `48 kHz` Guide Stem (`NC85/NC90`):**
   - Open a **New session** (`flowmusic.google` / `flowmusic.app`, `Lyria 4`), set **`Memories = OFF`** (`NC64`), **`Instrumental = OFF`**, and paste `flow_music_custom_instructions_lock` into `Producer settings -> Instructions`.
   - Export a clean vocal-free `48 kHz` Guide WAV (`--export-lyria4-guide-stem`, `3s–307s`) or isolate via GPU **`Demucs` (`--extract-safe-guide`)** deleting `vocals.wav` before `validate_instrumental_audio_reference`.
   - Lock `step_0_preconditioning_prompt_ready` (`"action": "INITIALIZE_AND_LOCK_STATE_ONLY_DO_NOT_GENERATE"`).
2. **Step 1 — Arabic Makharij, MaqamWorld Modulation & Historical Preflight:**
   - Run `--maqam-modulation-guide <maqam>`, `--audit-makharij`, `--audit-iraqi-preflight`, `--audit-orthoepy`, `--verify-history`, and `--check-orchestration` (`NC36`), preserving canonical `[Intro]/[Chorus]/[Verse 1..N]/[Bridge]/[Outro]` headers and healing all 7 `0.65x` traps (`NC102`).
3. **Step 2 — Automated `Lyria 4` Execution & Dual `v1beta` APIs (`NC89/NC95–NC100`):**
   - Write `Sound` prompts in **Arabic first** (`NC95`) embedding `MaqamWorld` Ghammaz modulations, `Qarar -> Mixed -> Jawab -> Qafla` vocal register progression, scoped `NC96` purity, zero outer `(...)` on unison `[Chorus]` (`NC63-B/NC99/NC103`), and closed-lip `[Outro]` hum (`ممم`).
   - Submit via `Compose > Lyrics`, `Producer Song Plan JSON`, OR **`--execute-lyria4-pipeline`** (`.env` `GEMINI_API_KEY`, `Api-Revision: 2026-05-20`, `AUDIO_WAV` + `Part.thought_signature`, `scratch/session_state.json`, Auto-Healing Loop, `timeout >= 300_000` ms).
4. **Step 3 — `0.65x` Microscope, `Praat Parselmouth` `24-EDO` & Quality-First Routing (`NC91/NC92/NC109`):**
   - Run `--audit-six-pillars` (writes `<stem>_microscope_0.65x.wav` under active `CWD/scratch/microscope/` or `--scratch-dir`, verifies `Parselmouth` `24-EDO` pitch contour and `anti_brickwall_lra_gate`), listen at `1.0x` + `0.65x`, then execute `--route-surgical-rescue`.
5. **Step 4 — 8-Stage `SoundCraft 32f`, Organic `LoopCraft`, `FilmCraft 24fps` Sync & Restorations:**
   - Master `48 kHz` (`karbalaei_studio_master` / `vocal_pure_master` running `apply_eight_stage_husseini_mix_chain`) -> bounce `32-bit float` via `--execute-soundcraft` (`-14/-16/-18/-23 LUFS`, `-1.0 dBTP`, **`LRA 6.0–11.5 LU`**) -> export full-Tashkeel `SRT`/`JSON` with `stem_synced_visual_director` (`24fps`, `180°` shutter, `3.5–6.0s` shots) via `--export-timed-lyrics` & `--render-lyric-preview`.
   - **Add-Ons:** `--remix-archive-vocal`, `--mashup-atwar` (`±1 semitone` check + drone crossfade), `--restore-outdoor-majlis` (`80 Hz` HPF + `2.2–4.5 kHz` PA taming + Vocal Rider).

## Reference Map (`references/` & `.mcp/`)

- [hussaini_lyria4_constitution.json](./references/hussaini_lyria4_constitution.json) · [soundcraft_mcp_config.json](./.mcp/soundcraft_mcp_config.json) (`SoundCraft` `32f` + `LoopCraft` MCP).
- [01_lyria4_api_and_stem_coproduction.md](./references/modules/01_lyria4_api_and_stem_coproduction.md) · [02_five_sacred_genres_and_waqar_laws.md](./references/modules/02_five_sacred_genres_and_waqar_laws.md) · [03_arabic_makharij_dialects_and_065x_locks.md](./references/modules/03_arabic_makharij_dialects_and_065x_locks.md) · [04_atwar_maqamat_and_nai_rubato_forms.md](./references/modules/04_atwar_maqamat_and_nai_rubato_forms.md) · [05_dsp_48khz_mastering_and_6pillar_qa.md](./references/modules/05_dsp_48khz_mastering_and_6pillar_qa.md) · [06_husseini_4layer_ontology_and_8stage_mix.md](./references/modules/06_husseini_4layer_ontology_and_8stage_mix.md).
- [atwar_maqamat_and_poetry_guide.md](./references/atwar_maqamat_and_poetry_guide.md), [radoods_and_khutaba_encyclopedia.md](./references/radoods_and_khutaba_encyclopedia.md), [hussaini_175_corpus_master_index.json](./references/corpus/hussaini_175_corpus_master_index.json).

## Core CLI Workflows (`V83.0`)

```bash
python scripts/hussaini_dsp_montage.py --probe-audio-toolchain
python scripts/hussaini_dsp_montage.py --maqam-modulation-guide saba
python scripts/hussaini_dsp_montage.py --harvest-organic-percussion-kit reference_majlis.wav --scratch-dir scratch/organic_kit
python scripts/hussaini_dsp_montage.py --build-loopcraft-rhythm faizi_3_4 --bpm 66 --bars 8 --samples-dir scratch/organic_kit --bit-depth 32f
python scripts/hussaini_dsp_montage.py --route-surgical-rescue --ear-defects-json scratch/defects.json --maqam-drone lami --bpm 58
python scripts/hussaini_dsp_montage.py --execute-soundcraft scratch/mix_48k.wav --genre latmiya --latmiya-style modern_studio --bit-depth 32f --platform-target streaming
python scripts/hussaini_dsp_montage.py --audit-six-pillars scratch/master_32f.wav --genre latmiya --latmiya-style modern_studio --maqam-drone lami --bpm 58 --scratch-dir scratch/microscope
python scripts/hussaini_dsp_montage.py --export-timed-lyrics "<poem>" --input scratch/master_32f.wav --dialect iraqi
```
