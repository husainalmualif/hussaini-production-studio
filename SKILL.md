---
name: hussaini-production-studio
description: >-
  Produce, audit, master, and refine Husseini Latmiya, free-meter Nai,
  Tawashih, Ibtihalat, and Islamic Nasheed on Google Lyria 4 & Flow Music,
  with Living Majlis Talqeen-to-Jawab arcs, dual-band latm, 32-bit float
  SoundCraft DAW, GPU Demucs, LoopCraft, Parselmouth 24-EDO, and FilmCraft.
---

# Hussaini Production Studio (`V84.0 HUSSEINI-LIVING-MAJLIS-ARCHITECTURE`)

Sovereign **Husseini & Islamic Sacred Vocal Production Studio** engineered for **Absolute Artistic & Acoustic Mastery** on **Google DeepMind `Lyria 4` (`lyria-4`, `v1beta`, `48 kHz` stereo WAV, `~45s–5:00` / `307s` Song Plan)**, backed by the **175-Track 9-School Corpus**, **15 `MaqamWorld` `24-EDO` Maqams**, **19 Melodic Fingerprints**, **Living Majlis 5-Part Arc (`Talqeen -> Jawab`)**, **5 Prosodic Matrices (`55–145 BPM`)**, **Dual-Band Chest-Latm (`38–2,400 Hz`)**, **Target-Locked `32f` `SoundCraft v0.21.0+`**, **Zero-Flattery 6-Pillar QA (`NC115`)**, and **7 Bridges** (`SoundCraft`, `LoopCraft`, `GPU Demucs htdemucs_ft`, `5-Way Router`, `Lyria 4` pipeline, `0.65x` FFmpeg + `Parselmouth`, `FilmCraft 24fps`).

## Five Calibrated Sacred Genres (`--build-sacred-package`)

1. **Traditional Majlis Latmiya (`--genre latmiya --latmiya-style traditional_majlis --mustahal-mode talqeen_jawab`):** `100%` unaccompanied human vocals (`Baritone Radood` solo Talqeen in `[Verse 1]` -> unison `Raddada` Jawab in `[Chorus]` + 4-layer choir/Ahaat) + dual-band bare-palm chest-latm (`55–160 Hz` thud + `450–1,650 Hz` palm impact, `55–145 BPM`). Guide stems hold `< 180 Hz` chest-latm with zero drone (`NC106`); strict `NC96` bans all instruments.
2. **Modern Studio Latmiya (`--genre latmiya --latmiya-style modern_studio --mustahal-mode talqeen_jawab`):** Living Majlis 5-part arc across **5 Prosodic Matrices (`55–145 BPM` — `NC114`)**: Heavy Slow (`55–75`), Faizi (`72–102`), Nasari (`65–95`), Muwashah/Bandariyah (`85–110`), and Disciplined Shoor (`115–145`), pairing bare-palm latm with solemn accompaniment (`legato cello`, `mournful breathy ney`, `dark harmonic bed`). Scoped `NC96` blocks `BANNED_POP_LAHWI_TOKENS` and allows `ORCHESTRAL_SIX_FAMILIES_WAQAR`.
3. **Pulpit Free-Meter Nai (`--genre nai`):** Solo free-meter rubato (`Saba`, `Lami`, `Bayati`, `Husseini`, `Sikah`) across **5 validated forms**: `Abudhiyah`, `Darmi`, `Mimar`, `Zuhayri`, and `Faizi` (`--validate-faizi`), using `bpm: null` (`free_rubato`) and `>= 48s` floor (`6s` Wannah + verse + `10s` closed-lip hum).
4. **Tawashih, Ibtihalat & Muwashah (`--genre tawashih|ibtihalat|muwashah`):** Pure `Fusha` Tajweed/Makharij (`[q]` uvular lock `NC66`), `Solo Munshid` vs unison `Bitanah` (`68–84 BPM`) or solo rubato (`Ibtihalat >= 48s`, `bpm: null`).
5. **Islamic Nasheed (`--genre nasheed --nasheed-style accompanied|acapella`) & Celebratory (`mawlid|jalwat|zafah|operetta`):** `accompanied` pairs Baritone + choir + natural `Daf` & solemn strings (`78–112 BPM`); `acapella` locks `100%` vocal harmonies. Zero latm or grief bleed.

## Quality-Sovereign 5-Way Studio Router (`NC106` / `NC108` / `NC109` / `NC112`–`NC115`)

Every tool choice is governed **exclusively by maximum artistic, vocal, and acoustic fidelity**. Run `--probe-audio-toolchain` + `--route-surgical-rescue` after `1.0x`/`0.65x` ear inspection:
1. **Sung Words, Arabic Makharij & Phrasing -> `https://www.flowmusic.app/` (`Lyria 4` `Open in editor Beta` / Back-to-Front `lyric_inpaint`):** Fixes mispronounced words, Makharij errors, dropped lines, or unanchored vocal overlap natively inside `Lyria 4`.
2. **Neural Stem Isolation -> `GPU Demucs (htdemucs_ft)` (`--extract-safe-guide`, `--harvest-organic-percussion-kit`):** Isolates `vocals`/`drums`/`bass`/`other` on CUDA GPU to remove leaked instruments or harvest dual-band bare-palm chest-latm/dammam hits (`38–2,400 Hz`, `10–13 dB` crest).
3. **8-Stage Target-Locked `32f` Mixing -> `SoundCraft v0.21.0+` (`--execute-soundcraft`, `NC112`/`NC113`):** Real `soundcraft-cli` / `artcraft` MCP chain protecting **`1.2–3.8 kHz` pharyngeal cry (`18%–32%`)**, dual-band chest-latm (`2,400 Hz` LPF, `-2.5 dB @ 260 Hz`), `260 Hz` HPF wet-only `bus_shrine_reverb`, and target-calibrated `32f` LUFS (`-14.0 ± 0.8 LU`, `-1.0 dBTP`, **`LRA 6.0–11.5 LU`**).
4. **Organic Latm, Faizi `3/4`, Mawkib, Zanjeel, Shoor, Bandari `6/8` & Daf Loops -> `LoopCraft` (`--build-loopcraft-rhythm <style> --samples-dir <kit>`):** `96 PPQ` sequencer bound to GPU-harvested organic hits (10 patterns, `48 kHz / 32f` WAV).
5. **Phase-Aligned Chorus Anchor Splicing (`--surgical-chorus-transplant`):** Sub-millisecond NCC beat-phase splicing when a clean unison `[Chorus]` exists in the same take.

## Mandatory 5-Step `Lyria 4` Full-Stack Pipeline

1. **Step 0 — Pre-Conditioning, Custom Instructions & Safe `48 kHz` Guide Stem (`NC85/NC90`):**
   - Open a **New session** (`flowmusic.google` / `flowmusic.app`, `Lyria 4`), set **`Memories = OFF`** (`NC64`), **`Instrumental = OFF`**, and paste `flow_music_custom_instructions_lock` (5-part Living Majlis arc & diaphragmatic vocal rules) into `Producer settings -> Instructions`.
   - Export a vocal-free `48 kHz` Guide WAV (`--export-lyria4-guide-stem`, `3s–307s`) or isolate via GPU `Demucs` (`--extract-safe-guide`), deleting `vocals.wav` before `validate_instrumental_audio_reference` (`PCM16/24` & `32f 0xFFFE`).
   - Lock `step_0_preconditioning_prompt_ready` (`"action": "INITIALIZE_AND_LOCK_STATE_ONLY_DO_NOT_GENERATE"`).
2. **Step 1 — Arabic Makharij, MaqamWorld Modulation & Historical Preflight:**
   - Run `--maqam-modulation-guide <maqam>`, `--audit-makharij` (preserving Iraqi `چ` without `تش` corruption), `--audit-iraqi-preflight`, `--audit-orthoepy`, `--verify-history`, and `--check-orchestration` (`NC36`), preserving `[Intro]/[Verse 1] (Talqeen)/[Chorus] (Jawab)/[Verse 2..N]/[Bridge]/[Chorus]/[Outro]` headers and healing all `0.65x` traps (`NC102`).
3. **Step 2 — Automated `Lyria 4` Execution & Living Majlis Prompts (`NC89/NC95–NC100/NC110/NC111`):**
   - Write `Sound` prompts in **Arabic first** (`NC95`) embedding `MaqamWorld` Ghammaz modulations, diaphragmatic breathing, *Bihhah* & *Urab*, rhyme vowel holds, breath rests (`Pause >= 3%`), `Qarar -> Mixed -> Jawab -> Qafla` arc, `Talqeen -> Jawab` drop (`+5..+10 dB` lift), zero outer `(...)` on unison `[Chorus]` (`NC63-B/NC99/NC103`), and closed-lip `[Outro]` hum (`ممم`).
   - Submit via `Compose > Lyrics`, `Producer Song Plan JSON`, or **`--execute-lyria4-pipeline`** (`.env` `GEMINI_API_KEY`, `Api-Revision: 2026-05-20`, `AUDIO_WAV` + `Part.thought_signature`, `scratch/session_state.json`, Auto-Healing Loop, `timeout >= 300_000` ms).
4. **Step 3 — `0.65x` Microscope, `Parselmouth 24-EDO` & Zero-Flattery QA (`NC91/NC92/NC109/NC115`):**
   - Run `--audit-six-pillars` (writes `<stem>_microscope_0.65x.wav`, checks `Parselmouth 24-EDO`, `LRA >= 6.0 LU`, `LUFS` window, `1.2–3.8 kHz >= 11.5%` presence, `40–160 Hz <= 36%` sub-swamp, breath rests, and `Talqeen -> Jawab` lift), listen at `1.0x` + `0.65x`, then run `--route-surgical-rescue`.
5. **Step 4 — 8-Stage `SoundCraft 32f`, Organic `LoopCraft`, `FilmCraft 24fps` Sync & Restorations:**
   - Master `48 kHz` (`karbalaei_studio_master` / `vocal_pure_master`) -> bounce target-locked `32f` via `--execute-soundcraft` (`-14/-16/-18/-23 LUFS ± 0.8 LU`, `-1.0 dBTP`, **`LRA 6.0–11.5 LU`**) -> export full-Tashkeel `SRT`/`JSON` (`32f`-safe) + `FilmCraft 24fps` preview via `--export-timed-lyrics` & `--render-lyric-preview`.
   - **Add-Ons:** `--remix-archive-vocal`, `--mashup-atwar` (`±1 semitone` check + drone crossfade), `--restore-outdoor-majlis` (`80 Hz` HPF + `2.2–4.5 kHz` PA taming + Vocal Rider).

## Reference Map (`references/` & `.mcp/`)

- [hussaini_lyria4_constitution.json](./references/hussaini_lyria4_constitution.json) · [soundcraft_mcp_config.json](./.mcp/soundcraft_mcp_config.json) (`SoundCraft 32f` + `LoopCraft` MCP).
- [01_lyria4_api_and_stem_coproduction.md](./references/modules/01_lyria4_api_and_stem_coproduction.md) · [02_five_sacred_genres_and_waqar_laws.md](./references/modules/02_five_sacred_genres_and_waqar_laws.md) · [03_arabic_makharij_dialects_and_065x_locks.md](./references/modules/03_arabic_makharij_dialects_and_065x_locks.md) · [04_atwar_maqamat_and_nai_rubato_forms.md](./references/modules/04_atwar_maqamat_and_nai_rubato_forms.md) · [05_dsp_48khz_mastering_and_6pillar_qa.md](./references/modules/05_dsp_48khz_mastering_and_6pillar_qa.md) · [06_husseini_4layer_ontology_and_8stage_mix.md](./references/modules/06_husseini_4layer_ontology_and_8stage_mix.md).
- [atwar_maqamat_and_poetry_guide.md](./references/atwar_maqamat_and_poetry_guide.md), [radoods_and_khutaba_encyclopedia.md](./references/radoods_and_khutaba_encyclopedia.md), [hussaini_175_corpus_master_index.json](./references/corpus/hussaini_175_corpus_master_index.json).

## Core CLI Workflows (`V84.0`)

```bash
python scripts/hussaini_dsp_montage.py --probe-audio-toolchain
python scripts/hussaini_dsp_montage.py --build-sacred-package "<poem>" --genre latmiya --latmiya-style modern_studio --mustahal-mode talqeen_jawab --dialect iraqi --maqam-drone lami --bpm 62
python scripts/hussaini_dsp_montage.py --harvest-organic-percussion-kit reference_majlis.wav --scratch-dir scratch/organic_kit
python scripts/hussaini_dsp_montage.py --build-loopcraft-rhythm faizi_3_4 --bpm 86 --bars 8 --samples-dir scratch/organic_kit --bit-depth 32f
python scripts/hussaini_dsp_montage.py --route-surgical-rescue --ear-defects-json scratch/defects.json --maqam-drone lami --bpm 62
python scripts/hussaini_dsp_montage.py --execute-soundcraft scratch/mix_48k.wav --genre latmiya --latmiya-style modern_studio --bit-depth 32f --platform-target streaming
python scripts/hussaini_dsp_montage.py --audit-six-pillars scratch/master_32f.wav --genre latmiya --latmiya-style modern_studio --maqam-drone lami --bpm 62 --scratch-dir scratch/microscope
python scripts/hussaini_dsp_montage.py --export-timed-lyrics "<poem>" --input scratch/master_32f.wav --dialect iraqi
```
