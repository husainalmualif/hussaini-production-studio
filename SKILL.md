---
name: hussaini-production-studio
description: >-
  Produce, audit, master, and refine Husseini Latmiya, free-meter Nai,
  Tawashih, Ibtihalat, and Islamic Nasheed on Google Lyria 4 & Flow Music,
  with Living Majlis Talqeen-to-Jawab arcs, phase-coherent choir split, 2-pass
  SoundCraft 32f, Whisper ASR aligner, LoopCraft, and CineFlow .otio.
---

# Hussaini Production Studio (`V86.0 HUSSEINI-4BUS-SPATIAL-ARCHITECT`)

Sovereign **Husseini & Islamic Sacred Vocal Production Studio** for **Google DeepMind `Lyria 4` (`lyria-4`, `v1beta`, `48 kHz` WAV, `~45s–307s` Song Plan)**, backed by the **175-Track Corpus**, **15 `MaqamWorld` `24-EDO` Maqams**, **19 Fingerprints**, **Living Majlis (`Talqeen -> Jawab`)**, **5 Matrices (`55–145 BPM`)**, **4-Bus EQ & 4-Tier Abbey-Road Reverbs (`180–200 Hz..6 kHz`)**, **6-Pillar QA (`NC115`)**, and **8 Bridges** (`SoundCraft 4-Bus 32f`, `LoopCraft 4-Pattern`, `GPU Demucs`, `Choir Split`, `5-Way Router`, `ASR Auto-Heal`, `0.65x/Parselmouth`, `HarfBuzz/CineFlow .otio`).

## Five Calibrated Sacred Genres (`--build-sacred-package`)

1. **Traditional Majlis Latmiya (`--genre latmiya --latmiya-style traditional_majlis --mustahal-mode talqeen_jawab`):** `100%` unaccompanied human vocals (`Baritone Radood` solo Talqeen -> unison `Raddada` Jawab + 4-layer choir/Ahaat) + bare-palm chest-latm (`55–145 BPM`, `LPF 450 Hz` on Bus 3). Guide stems hold `< 180 Hz` chest-latm (`NC106`); strict `NC96` bans all instruments.
2. **Modern Studio Latmiya (`--genre latmiya --latmiya-style modern_studio --mustahal-mode talqeen_jawab`):** Living Majlis arc across **5 Matrices (`55–145 BPM` — `NC114`)**: Heavy Slow (`55–75`), Faizi (`72–102`), Nasari (`65–95`), Muwashah/Bandari (`85–110`), Shoor (`115–145`), pairing latm (`LPF 1.8 kHz`) with solemn accompaniment (`legato cello`, `breathy ney`, `dark harmonic bed`). Scoped `NC96` blocks `BANNED_POP_LAHWI_TOKENS`.
3. **Pulpit Free-Meter Nai (`--genre nai`):** Solo free-meter rubato (`Saba`, `Lami`, `Bayati`, `Husseini`, `Sikah`) across **5 validated forms**: `Abudhiyah`, `Darmi`, `Mimar`, `Zuhayri`, `Faizi` (`--validate-faizi`), using `bpm: null` (`free_rubato`) and `>= 48s` floor (`6s` Wannah + verse + `10s` closed-lip hum).
4. **Tawashih, Ibtihalat & Muwashah (`--genre tawashih|ibtihalat|muwashah`):** Pure `Fusha` Tajweed/Makharij (`[q]` uvular lock `NC66`), `Solo Munshid` vs unison `Bitanah` (`68–84 BPM`) or solo rubato (`Ibtihalat >= 48s`, `bpm: null`).
5. **Islamic Nasheed (`--genre nasheed --nasheed-style accompanied|acapella`) & Celebratory (`mawlid|jalwat|zafah|operetta`):** `accompanied` pairs Baritone + choir + natural `Daf` & solemn strings (`78–112 BPM`); `acapella` locks `100%` vocal harmonies. Zero latm or grief bleed.

## Quality-Sovereign 5-Way Studio Router (`NC106` / `NC108` / `NC112`–`NC121`)

Every tool choice is governed **exclusively by maximum artistic, vocal, and acoustic fidelity**. Run `--probe-audio-toolchain`, `--audit-sung-asr`, and `--route-surgical-rescue` after `1.0x`/`0.65x` ear inspection:
1. **Sung Words & Arabic Makharij -> `https://www.flowmusic.app/` (`Lyria 4` `Open in editor Beta` / Back-to-Front `lyric_inpaint`):** Fixes mispronounced words, dropped lines, or `[Outro]` hallucinations detected by `--audit-sung-asr` (`faster-whisper`, `NC118`).
2. **Neural Stem Isolation & Lead/Choir Split -> `GPU Demucs (htdemucs_ft)` + `--separate-lead-choir` (`NC120`):** Isolates `vocals`/`drums`/`bass`/`other` on CUDA, then splits `vocals.wav` via complementary STFT Wiener soft-mask (`M_lead + M_choir == 1.0`, `0.00 dB` comb-filtering) into `radood_lead.wav` (`bus_radood_lead`) and `raddada_choir.wav` (`bus_raddada_choir`).
3. **4-Bus `32f` Mixing & 4-Tier Reverbs -> `SoundCraft v0.21.0+` (`--execute-soundcraft`, `NC121`/`NC124`–`NC126`):** True `track.output -> aux_bus_1..4` interlocking EQ (`Lead 100Hz/-2@300/+2.5@3.6k/De-Ess 7.2k`, `Choir 140Hz/-3@3.5k/+1.5@11k`, `Latm 38Hz/+2.5@75/+2@260/LPF 450Hz|1.8kHz`, `Bed 160Hz/-3.5@1-4k/LPF 9k + -3.2dB Sidechain`), 4 Abbey-Road `180–200 Hz..6 kHz` reverb returns (`Plate 42ms/1.6s`, `Hall 20ms/2.5s`, `Room 5ms/0.75s`, `Lush 0ms/3.5s`), and Two-Pass `.scscript` LUFS lock (`-14.0 ± 0.8 LU`, `-1.0 dBTP`, **`LRA 6.0–11.5 LU`**).
4. **Loops & 4-Pattern Transitions -> `LoopCraft` (`--build-loopcraft-rhythm <style> --include-transitions`, `NC117`/`NC127`):** `96 PPQ` sequencer auto-binding `default_48k_32f/` across `Mustahal`, `Verse`, `Fill + 180ms Waqfa`, and `Nazla Drop` (pure latm in `traditional_majlis`; optional `--include-maqam-pad` in `modern_studio`).
5. **Phase-Aligned Chorus Splicing (`--surgical-chorus-transplant`):** Sub-ms NCC beat-phase splicing when a clean unison `[Chorus]` exists in the same take.

## Mandatory 5-Step `Lyria 4` Full-Stack Pipeline

1. **Step 0 — Pre-Conditioning & Safe `48 kHz` Guide Stem (`NC85/NC90`):**
   - Open a **New session** (`flowmusic.google` / `flowmusic.app`, `Lyria 4`), set **`Memories = OFF`** (`NC64`), **`Instrumental = OFF`**, and paste `flow_music_custom_instructions_lock` into `Producer settings -> Instructions`.
   - Export a vocal-free `48 kHz` Guide WAV (`--export-lyria4-guide-stem`, `3s–307s`) or isolate via GPU `Demucs` (`--extract-safe-guide`), deleting `vocals.wav` before `validate_instrumental_audio_reference` (`PCM16/24` & `32f 0xFFFE`).
   - Lock `step_0_preconditioning_prompt_ready` (`"action": "INITIALIZE_AND_LOCK_STATE_ONLY_DO_NOT_GENERATE"`).
2. **Step 1 — Makharij, MaqamWorld Modulation & Preflight (`NC123`):**
   - Run `--maqam-modulation-guide <maqam>`, `--audit-makharij` (preserving native Iraqi `چ`; 21 lexicons via `scripts/lexicon_loader.py` from `references/lexicons/arabic_dialect_lexicons.json`), `--audit-iraqi-preflight`, `--audit-orthoepy`, `--verify-history`, and `--check-orchestration` (`NC36`), healing `0.65x` traps (`NC102`).
3. **Step 2 — Automated `Lyria 4` Execution & Living Majlis Prompts (`NC89/NC95–NC100/NC110/NC111`):**
   - Write `Sound` prompts in **Arabic first** (`NC95`) with `MaqamWorld` Ghammaz modulations, diaphragmatic breathing, *Bihhah* & *Urab*, rhyme holds, breath rests (`Pause >= 3%`), `Talqeen -> Jawab` drop (`+5..+10 dB`), zero outer `(...)` on unison `[Chorus]` (`NC63-B/NC99/NC103`), and closed-lip `[Outro]` hum (`ممم`).
   - Submit via `Compose > Lyrics`, `Producer Song Plan JSON`, or **`--execute-lyria4-pipeline`** (`.env` `GEMINI_API_KEY`, `Api-Revision: 2026-05-20`, `AUDIO_WAV` + `Part.thought_signature`, `scratch/session_state.json`, ASR Auto-Healing Loop, `timeout >= 300_000` ms).
4. **Step 3 — `0.65x` Microscope, `Parselmouth 24-EDO`, Sung ASR & Zero-Flattery QA (`NC91/NC92/NC115/NC118`):**
   - Run `--audit-six-pillars` (`<stem>_microscope_0.65x.wav`, `Parselmouth 24-EDO`, `LRA >= 6.0 LU`, `LUFS`, `1.2–3.8 kHz >= 11.5%`, `40–160 Hz <= 36%`, breath rests, `Talqeen -> Jawab` lift) + `--audit-sung-asr`, listen at `1.0x` + `0.65x`, then run `--route-surgical-rescue`.
5. **Step 4 — Lead/Choir Split, Two-Pass `SoundCraft 32f`, HarfBuzz & `CineFlow .otio` (`NC117–NC122`):**
   - Split vocals via `--separate-lead-choir` -> bounce Two-Pass target-locked `32f` via `--execute-soundcraft --stems-dir` (`-14/-16/-18/-23 LUFS ± 0.8 LU`, `-1.0 dBTP`, **`LRA 6.0–11.5 LU`**) -> export acoustically aligned Tashkeel `SRT`/`JSON`, HarfBuzz `24fps` preview (`--render-lyric-preview`), and **`CineFlow Profile-12` EDL + `Remotion` captions + `6-Track .otio`** (`--export-cineflow-edl`).
   - **Add-Ons:** `--remix-archive-vocal`, `--mashup-atwar` (`±1 semitone` check + drone crossfade), `--restore-outdoor-majlis` (`80 Hz` HPF + `2.2–4.5 kHz` PA taming + Vocal Rider).

## Reference Map (`references/`, `assets/` & `.mcp/`)

- [hussaini_lyria4_constitution.json](./references/hussaini_lyria4_constitution.json) · [arabic_dialect_lexicons.json](./references/lexicons/arabic_dialect_lexicons.json) · [soundcraft_mcp_config.json](./assets/mcp/soundcraft_mcp_config.json) (mirror of `.mcp/soundcraft_mcp_config.json`, `NC116-A`).
- [01_lyria4_api_and_stem_coproduction.md](./references/modules/01_lyria4_api_and_stem_coproduction.md) · [02_five_sacred_genres_and_waqar_laws.md](./references/modules/02_five_sacred_genres_and_waqar_laws.md) · [03_arabic_makharij_dialects_and_065x_locks.md](./references/modules/03_arabic_makharij_dialects_and_065x_locks.md) · [04_atwar_maqamat_and_nai_rubato_forms.md](./references/modules/04_atwar_maqamat_and_nai_rubato_forms.md) · [05_dsp_48khz_mastering_and_6pillar_qa.md](./references/modules/05_dsp_48khz_mastering_and_6pillar_qa.md) · [06_husseini_4layer_ontology_and_8stage_mix.md](./references/modules/06_husseini_4layer_ontology_and_8stage_mix.md).
- [atwar_maqamat_and_poetry_guide.md](./references/atwar_maqamat_and_poetry_guide.md), [radoods_and_khutaba_encyclopedia.md](./references/radoods_and_khutaba_encyclopedia.md), [hussaini_175_corpus_master_index.json](./references/corpus/hussaini_175_corpus_master_index.json).

## Core CLI Workflows (`V86.0`)

```bash
python scripts/hussaini_dsp_montage.py --probe-audio-toolchain
python scripts/hussaini_dsp_montage.py --build-sacred-package "<poem>" --genre latmiya --latmiya-style modern_studio --mustahal-mode talqeen_jawab --dialect iraqi --maqam-drone lami --bpm 62
python scripts/hussaini_dsp_montage.py --separate-lead-choir scratch/stems/vocals.wav --scratch-dir scratch/stems --bit-depth 32f
python scripts/hussaini_dsp_montage.py --build-loopcraft-rhythm modern_studio --bpm 60 --bars 8 --include-transitions --include-maqam-pad --bit-depth 32f
python scripts/hussaini_dsp_montage.py --execute-soundcraft scratch/mix_48k.wav --genre latmiya --latmiya-style modern_studio --stems-dir scratch/stems --bit-depth 32f
python scripts/hussaini_dsp_montage.py --audit-six-pillars scratch/master_32f.wav --genre latmiya --latmiya-style modern_studio --maqam-drone lami --bpm 62
python scripts/hussaini_dsp_montage.py --audit-sung-asr scratch/master_32f.wav --poem-text "<poem>" --dialect iraqi
python scripts/hussaini_dsp_montage.py --export-cineflow-edl scratch/master_32f.wav --poem-text "<poem>" --dialect iraqi --bpm 62 --stems-dir scratch/stems
```
