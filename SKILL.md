---
name: hussaini-production-studio
description: >-
  Produce, audit, master, and refine Husseini Latmiya, free-meter Nai,
  Tawashih, Ibtihalat, and Islamic Nasheed on Google Lyria 4 & Flow Music,
  with Living Majlis Talqeen-to-Jawab arcs, phase-coherent choir split, 2-pass
  SoundCraft 32f, Whisper ASR aligner, LoopCraft, and CineFlow .otio.
---

# Hussaini Production Studio (`V87.0 HUSSEINI-AUTHENTIC-MAJLIS-RECONSTRUCTION`)

Sovereign **Husseini & Islamic Sacred Vocal Production Studio** for **Google DeepMind `Lyria 4` (`lyria-4`, `v1beta`, `48 kHz` WAV, `~45s–307s` Song Plan)**, backed by the **175-Track Corpus + 24-Track Majlis Benchmark**, **15 `MaqamWorld` `24-EDO` Maqams**, **19 Fingerprints**, **Living Majlis (`Talqeen -> Jawab`, `NC129`)**, **Stereo Full-Band Ensemble Chest-Latm (`55 Hz–4.2 kHz`, `NC128`)**, **Live-Tonic Breath-Gap Ahaat & Waqfa SFX (`NC130`)**, **Author-Tashkeel Lock (`NC131`)**, **4-Bus EQ (`LPF 4.2/4.8 kHz`) & 4-Tier Abbey-Road Reverbs**, **Honest 6-Pillar QA (`NC132`)**, and **8 Bridges**.

## Five Calibrated Sacred Genres (`--build-sacred-package`)

1. **Traditional Majlis Latmiya (`--genre latmiya --latmiya-style traditional_majlis --mustahal-mode talqeen_jawab`):** `100%` unaccompanied Husseini human vocals (monophonic/heterophonic `Baritone Radood` solo Talqeen -> `18`-voice melody-locked unison+octave `Raddada` Jawab + live-tonic breath-gap Ahaat; zero Western chordal pop choir) + wide stereo ensemble bare-palm chest-latm (`55 Hz–4.2 kHz`, Bus 3 `LPF 4.2 kHz`, `NC128/NC129`); strict `NC96` bans all instruments.
2. **Modern Studio Latmiya (`--genre latmiya --latmiya-style modern_studio --mustahal-mode talqeen_jawab`):** Living Majlis arc across **5 Matrices (`55–145 BPM` — `NC114`)**: Heavy Slow (`55–75`), Faizi (`72–102`), Nasari (`65–95`), Muwashah/Bandari (`85–110`), Shoor (`115–145`), pairing ensemble latm (`LPF 4.8 kHz`) + unison `Raddada` with solemn accompaniment (`legato cello`, `breathy ney`, `static tonic pedal drone`); `NC96` blocks `BANNED_POP_LAHWI_TOKENS`.
3. **Pulpit Free-Meter Nai (`--genre nai`):** Solo free-meter rubato (`Saba`, `Lami`, `Bayati`, `Husseini`, `Sikah`) across **5 validated forms**: `Abudhiyah`, `Darmi`, `Mimar`, `Zuhayri`, `Faizi` (`--validate-faizi`), `bpm: null` (`free_rubato`), `>= 48s` floor (`6s` Wannah + verse + `10s` closed-lip hum).
4. **Tawashih, Ibtihalat & Muwashah (`--genre tawashih|ibtihalat|muwashah`):** Pure `Fusha` Tajweed/Makharij (`[q]` uvular lock `NC66`), `Solo Munshid` vs unison `Bitanah` (`68–84 BPM`) or solo rubato (`Ibtihalat >= 48s`, `bpm: null`).
5. **Islamic Nasheed (`--genre nasheed --nasheed-style accompanied|acapella`) & Celebratory (`mawlid|jalwat|zafah|operetta`):** `accompanied` pairs Baritone + choir + `Daf` & solemn strings (`78–112 BPM`); `acapella` locks `100%` vocal harmonies. Zero latm or grief bleed.

## Quality-Sovereign 5-Way Studio Router (`NC106` / `NC108` / `NC112`–`NC130`)

Every tool choice is governed **exclusively by maximum artistic, vocal, and acoustic fidelity**. Run `--probe-audio-toolchain`, `--audit-sung-asr`, and `--route-surgical-rescue` after `1.0x`/`0.65x` ear inspection:
1. **Sung Words & Makharij -> `https://www.flowmusic.app/` (`Lyria 4` `Open in editor Beta` / Back-to-Front `lyric_inpaint`):** Fixes mispronounced words, dropped lines, or `[Outro]` hallucinations detected by `--audit-sung-asr` (`faster-whisper`, `NC118`).
2. **Neural Isolation, `18-Voice` Raddada & Live-Tonic Ahaat (`NC120/NC129/NC130`):** Isolate stems on CUDA (`GPU Demucs`), strip discordant Western `"Ooooh"` pads and build `14` unison + `4` `-12st` Qarar octave voices locked `100%` to the Radood (`--build-melody-locked-choir`), plus live-tonic breath-gap Maqam Ahaat, stereo ensemble latm & `180 ms` Waqfa drop SFX (`--build-responsive-ahaat-sfx`).
3. **4-Bus `32f` Mixing & 4-Tier Reverbs -> `SoundCraft v0.21.0+` (`--execute-soundcraft`, `NC121`/`NC124`–`NC128`):** True `track.output -> aux_bus_1..4` interlocking EQ (`Lead 100Hz/-2@300/+2.5@3.6k/De-Ess 7.2k`, `Choir 140Hz/-3@3.5k/+1.5@11k`, `Latm 38Hz/+2@78/-2@330/+2.2@1.65k/LPF 4.2|4.8kHz`, `Bed 160Hz/-3.5@1-4k/LPF 9k + -4.5dB Sidechain`), 4 Abbey-Road `180–200 Hz..6 kHz` reverb returns (`Plate`, `Hall`, `Room`, `Lush`), and Two-Pass `.scscript` LUFS lock (`-14.0 ± 0.8 LU`, `-1.0 dBTP`, **`LRA 6.0–11.5 LU`**).
4. **Stereo Ensemble Chest-Latm & Transitions -> `LoopCraft` (`--build-loopcraft-rhythm <style> --include-transitions`, `NC117`/`NC127`/`NC128`):** `96 PPQ` sequencer auto-binding `9`-file stereo `default_48k_32f/` (`38`-palm `palm_thud`, `majlis_breath_sigh`, `husseini_transition_boom`) across `Mustahal`, `Verse`, `Fill + 180ms Waqfa`, and `Nazla Drop`.
5. **Phase-Aligned Chorus Splicing (`--surgical-chorus-transplant`):** Sub-ms NCC beat-phase splicing when a clean unison `[Chorus]` exists in the same take.

## Mandatory 5-Step `Lyria 4` Full-Stack Pipeline

1. **Step 0 — Pre-Conditioning & Safe `48 kHz` Guide Stem (`NC85/NC90/NC128`):**
   - Open a **New session** (`flowmusic.google` / `flowmusic.app`, `Lyria 4`), set **`Memories = OFF`** (`NC64`), **`Instrumental = OFF`**, and paste `flow_music_custom_instructions_lock` into `Producer settings -> Instructions`.
   - Export a vocal-free `48 kHz` Guide WAV (`--export-lyria4-guide-stem --full-band-guide`, `3s–307s`) or isolate via GPU `Demucs` (`--extract-safe-guide`), deleting `vocals.wav` before `validate_instrumental_audio_reference`.
   - Lock `step_0_preconditioning_prompt_ready` (`"action": "INITIALIZE_AND_LOCK_STATE_ONLY_DO_NOT_GENERATE"`).
2. **Step 1 — Author-Tashkeel Lock, Makharij & MaqamWorld Preflight (`NC123`/`NC131`):**
   - Run `--maqam-modulation-guide <maqam>`, `--audit-makharij` (preserving disambiguating internal author vowels/Shaddas `NC131` & native `چ`; 21 lexicons via `scripts/lexicon_loader.py`), `--audit-iraqi-preflight`, `--audit-orthoepy`, `--verify-history`, and `--check-orchestration` (`NC36`).
3. **Step 2 — Automated `Lyria 4` Execution & Unbroken Living Majlis Arc (`NC89/NC95–NC100/NC110/NC129`):**
   - Write `Sound` prompts in **Arabic first** (`NC95`) locking Monophonic/Heterophonic Male Unison & Octave + Static Pedal Tonic Drone + Cyclic Husseini Tawr (zero Western chords/`Ooooh` choir), `Talqeen -> Waqfa -> Jawab` unbroken across long poems (`NC129`), zero outer `(...)` on `[Chorus]` (`NC63-B/NC99`), and closed-lip `[Outro]` hum (`ممم`).
   - Submit via `Compose > Lyrics`, `Producer Song Plan JSON`, or **`--execute-lyria4-pipeline`** (`.env` `GEMINI_API_KEY`, `Api-Revision: 2026-05-20`, `AUDIO_WAV` + `Part.thought_signature`, `scratch/session_state.json`, ASR Auto-Healing Loop, `timeout >= 300_000` ms).
4. **Step 3 — `0.65x` Microscope, `Parselmouth 24-EDO`, Sung ASR & Honest Zero-Flattery QA (`NC115/NC118/NC132`):**
   - Run `--audit-six-pillars --stems-dir` (`<stem>_microscope_0.65x.wav`, stationary-plateau `24-EDO`, warm palm-slap vs metallic snare separation, `700–4.2 kHz` palm-slap & `Side/Mid >= 0.29`, choir chroma `>= 0.72`, live-tonic alignment) + `--audit-sung-asr`, listen at `1.0x` + `0.65x`, then run `--route-surgical-rescue`.
5. **Step 4 — Choir/Ahaat Reconstruction, Two-Pass `SoundCraft 32f`, HarfBuzz & `CineFlow .otio` (`NC117–NC130`):**
   - Run `--build-melody-locked-choir` + `--build-responsive-ahaat-sfx` (or `--separate-lead-choir`) -> bounce Two-Pass target-locked `32f` via `--execute-soundcraft --stems-dir` (`-14/-16/-18/-23 LUFS ± 0.8 LU`, `-1.0 dBTP`, `LRA 6.0–11.5 LU`) -> export aligned Tashkeel `SRT`/`JSON`, HarfBuzz `24fps` preview (`--render-lyric-preview`), and **`CineFlow Profile-12` EDL + `Remotion` + `6-Track .otio`** (`--export-cineflow-edl`).
   - **Add-Ons:** `--remix-archive-vocal`, `--mashup-atwar`, `--restore-outdoor-majlis`.

## Reference Map (`references/`, `assets/` & `.mcp/`)

- [hussaini_lyria4_constitution.json](./references/hussaini_lyria4_constitution.json) · [arabic_dialect_lexicons.json](./references/lexicons/arabic_dialect_lexicons.json) · [soundcraft_mcp_config.json](./assets/mcp/soundcraft_mcp_config.json) (mirror of `.mcp/soundcraft_mcp_config.json`, `NC116-A`).
- [01_lyria4_api_and_stem_coproduction.md](./references/modules/01_lyria4_api_and_stem_coproduction.md) · [02_five_sacred_genres_and_waqar_laws.md](./references/modules/02_five_sacred_genres_and_waqar_laws.md) · [03_arabic_makharij_dialects_and_065x_locks.md](./references/modules/03_arabic_makharij_dialects_and_065x_locks.md) · [04_atwar_maqamat_and_nai_rubato_forms.md](./references/modules/04_atwar_maqamat_and_nai_rubato_forms.md) · [05_dsp_48khz_mastering_and_6pillar_qa.md](./references/modules/05_dsp_48khz_mastering_and_6pillar_qa.md) · [06_husseini_4layer_ontology_and_8stage_mix.md](./references/modules/06_husseini_4layer_ontology_and_8stage_mix.md).
- [atwar_maqamat_and_poetry_guide.md](./references/atwar_maqamat_and_poetry_guide.md), [radoods_and_khutaba_encyclopedia.md](./references/radoods_and_khutaba_encyclopedia.md), [hussaini_175_corpus_master_index.json](./references/corpus/hussaini_175_corpus_master_index.json).

## Core CLI Workflows (`V87.0`)

```bash
python scripts/hussaini_dsp_montage.py --probe-audio-toolchain
python scripts/hussaini_dsp_montage.py --export-lyria4-guide-stem scratch/guide_48k.wav --genre latmiya --latmiya-style traditional_majlis --maqam-drone saba_zamzam --bpm 58 --full-band-guide
python scripts/hussaini_dsp_montage.py --build-sacred-package "<poem>" --genre latmiya --latmiya-style traditional_majlis --mustahal-mode talqeen_jawab --dialect iraqi --maqam-drone saba_zamzam --bpm 58
python scripts/hussaini_dsp_montage.py --build-melody-locked-choir scratch/stems/vocals.wav --scratch-dir scratch/stems --bit-depth 32f
python scripts/hussaini_dsp_montage.py --build-responsive-ahaat-sfx scratch/stems/radood_lead_clean.wav --maqam-drone saba_zamzam --bpm 58 --scratch-dir scratch/stems --bit-depth 32f
python scripts/hussaini_dsp_montage.py --execute-soundcraft scratch/mix_48k.wav --genre latmiya --latmiya-style traditional_majlis --stems-dir scratch/stems --bit-depth 32f
python scripts/hussaini_dsp_montage.py --audit-six-pillars scratch/master_32f.wav --genre latmiya --latmiya-style traditional_majlis --maqam-drone saba_zamzam --bpm 58 --stems-dir scratch/stems
python scripts/hussaini_dsp_montage.py --export-cineflow-edl scratch/master_32f.wav --poem-text "<poem>" --dialect iraqi --bpm 58 --stems-dir scratch/stems
```
