---
name: hussaini-production-studio
description: >-
  Produce, audit, master, and surgically rescue Husseini Latmiya, free-meter
  Nai, Tawashih, Ibtihalat, and Islamic Nasheed on Google Lyria 4 & Flow Music,
  with SoundCraft 32-bit float DAW, LoopCraft rhythms, Parselmouth 24-EDO,
  Demucs guides, and FilmCraft sync.
---

# Hussaini Production Studio (`V82.0 LYRIA4-SURGICAL-CRAFT`)

Sovereign **Husseini & Islamic Sacred Vocal Production Studio** on **Google DeepMind `Lyria 4` (`lyria-4`, `v1beta`, `48 kHz` stereo WAV, `~45s–5:00` / `307s` Song Plan)**, backed by the **175-Track 9-School Corpus**, **15 `24-EDO` Maqams**, **19 Melodic Fingerprints**, **`21`-mode `48 kHz` DSP**, **7 Integrated Bridges** (`SoundCraft v0.21.0+` `485`-command `32-bit float` DAW, `LoopCraft` `96-PPQ` rhythm sequencer, `4-Way Surgical Rescue Router` + Out-of-the-Box micro-tools, automated `Lyria 4` pipeline, `0.65x` FFmpeg + `Parselmouth` `24-EDO`, `Demucs` guides, and `FilmCraft`/FFmpeg Tashkeel video).

## Five Calibrated Sacred Genres (`--build-sacred-package`)

1. **Traditional Majlis Latmiya (`--genre latmiya --latmiya-style traditional_majlis`):** `100%` unaccompanied human vocals (`Baritone Radood` + simultaneous unison `Raddada` in `[Chorus]` + low human `Ahaat`) + bare-palm chest-latm `< 360 Hz` (`54–140 BPM`). Guide stems contain strictly `< 180 Hz` chest-latm with zero tonal drone (`NC106`).
2. **Modern Studio Latmiya (`--genre latmiya --latmiya-style modern_studio`):** Bare-palm/studio chest-latm (`56–76 BPM`: `Kurd`, `Nahawand`, `Saba Zamzam`, `Lami`) + dignified solemn harmonic bed (`NC96`-safe descriptors; pop snare backbeats vetoed without `2x`-BPM false vetoes).
3. **Pulpit Free-Meter Nai (`--genre nai`):** Solo free-meter rubato (`Saba`, `Lami`, `Bayati`, `Husseini`, `Sikah`) across **5 validated forms**: `Abudhiyah`, `Darmi`, `Mimar`, `Zuhayri`, and `Faizi` (`--validate-faizi`). Uses `bpm: null` (`tempo_mode: free_rubato`) and `>= 48s` floor (`6s` Wannah + verse + `10s` closed-mouth hum).
4. **Tawashih, Ibtihalat & Muwashah (`--genre tawashih|ibtihalat|muwashah`):** Pure `Fusha` Tajweed/Makharij (`[q]` uvular lock `NC66`), `Solo Munshid` vs unison `Bitanah` (`68–84 BPM`) or solo rubato (`Ibtihalat >= 48s`, `bpm: null`).
5. **Islamic Nasheed (`--genre nasheed --nasheed-style accompanied|acapella`) & Celebratory (`mawlid|jalwat|zafah|operetta`):** `accompanied` pairs Baritone + choir + natural `Daf` pulse (`78–112 BPM`); `acapella` locks `100%` vocal harmonies. Zero chest-latm or grief bleed.

## Mandatory 4-Way Surgical Rescue Router & Out-of-the-Box Law (`NC106` / `NC107`)

Always run `--probe-audio-toolchain` + `--route-surgical-rescue` BEFORE spending credits on any rescue:
1. **Sung Words & Arabic Makharij ONLY -> `https://www.flowmusic.app/` (`Lyria 4` `Open in editor Beta` / `Add comment` / Back-to-Front `lyric_inpaint`):** Reserve paid turns (`\$0.10/turn`) strictly for mispronounced words, Makharij errors, dropped lines, or unanchored vocal overlap.
2. **Stems, Snare/Instrument Isolation, Buses, Automation, `CLAP`/`VST3`/`AU`, `32-bit float` & `LUFS` -> `SoundCraft v0.21.0+` (`0` Credits):** Run `--export-soundcraft-session` or headless `--execute-soundcraft` (`soundcraft-cli script <file.scscript> --inspect --compact` or `artcraft` MCP `soundcraft`: `session.new`, `setup.session {"bit_depth":"32f"}`, `mix.new_bus`, `mix.insert`, `mix.send`, `automation.set_point`, `session.save`, `file.bounce_mix`).
3. **Husseini Latm, Mawkib, Bahrani `3/4`, Zanjeel, Shoor, Bandari `6/8` & Nasheed Daf Loops -> `LoopCraft` (`0` Credits):** Run `--build-loopcraft-rhythm <style>` (`96 PPQ`, `24-tick` step, `.loopscript` + `.loopproj` + `48 kHz / 32-bit float` WAV ready for `SoundCraft` `bus_latm_percussion`).
4. **Out-of-the-Box Engineering (`الخروج من الصندوق`, `0` Credits):** When no off-the-shelf tool solves a defect cleanly, synthesize reusable micro-tools first: `--surgical-chorus-transplant` (Back-to-Front NCC beat-phase splicing of a clean unison `[Chorus]` over messy canon repeats + `.scscript`) and `--surgical-interlude-attenuator` (suppressing leaked melodic solos while preserving `< 210 Hz` chest-latm).

## Mandatory 5-Step `Lyria 4` Full-Stack Pipeline

1. **Step 0 — Pre-Conditioning, Custom Instructions & Safe `48 kHz` Guide Stem (`0` Credits, `NC85/NC90`):**
   - Open a **New session** (`flowmusic.google` / `flowmusic.app`, `Lyria 4`), set **`Memories = OFF`** (`NC64`), **`Instrumental = OFF`**, and paste `flow_music_custom_instructions_lock` into `Producer settings -> Instructions`.
   - Synthesize a vocal-free `48 kHz` Guide WAV (`--export-lyria4-guide-stem`, `3s–307s`), OR isolate accompaniment via **`Demucs` (`--extract-safe-guide`)** deleting `vocals.wav` before `validate_instrumental_audio_reference`.
   - Lock `step_0_preconditioning_prompt_ready` (`"action": "INITIALIZE_AND_LOCK_STATE_ONLY_DO_NOT_GENERATE"`).
2. **Step 1 — Arabic Makharij, Phonotactics & Historical Preflight (`0` Credits):**
   - Run `--audit-makharij`, `--audit-iraqi-preflight`, `--audit-orthoepy`, `--verify-history`, and `--check-orchestration` (`NC36`), preserving canonical `[Intro]/[Chorus]/[Verse 1..N]/[Bridge]/[Outro]` headers and healing all 7 `0.65x` traps (`NC102`).
3. **Step 2 — Automated `Lyria 4` Execution & Dual `v1beta` APIs (`NC89/NC95–NC100`):**
   - Write `Sound` prompts in **Arabic first** (`NC95`) with zero `BANNED_LYRIA_INSTRUMENT_KEYWORDS` (`NC96`), zero outer `(...)` on unison `[Chorus]` (`NC63-B/NC99/NC103`), and closed-lip `[Outro]` hum (`ممم`).
   - Submit via `Compose > Lyrics`, `Producer Song Plan JSON`, OR **`--execute-lyria4-pipeline`** (`.env` `GEMINI_API_KEY`, `Api-Revision: 2026-05-20`, `AUDIO_WAV` + `Part.thought_signature`, `scratch/session_state.json`, Auto-Healing Loop, `timeout >= 300_000` ms).
4. **Step 3 — `0.65x` Microscope, `Parselmouth` `24-EDO` & 4-Way Surgical Rescue (`NC91/NC92/NC106`):**
   - Run `--audit-six-pillars` (writes `<stem>_microscope_0.65x.wav` strictly under active `CWD/scratch/microscope/` or `--scratch-dir`, never inside the skill directory, plus `Parselmouth`/`librosa` `24-EDO` pitch contour), then execute `--route-surgical-rescue`.
5. **Step 4 — `SoundCraft 32f`, `LoopCraft`, `FilmCraft` Sync & Add-On Restorations (`NC41/NC54/NC107`):**
   - Master `48 kHz` (`karbalaei_studio_master` / `vocal_pure_master`) -> bounce `32-bit float` via `--execute-soundcraft` (`-14/-16/-18/-23 LUFS`, `-1.0 dBTP`) -> export full-Tashkeel `SRT`/`JSON` (`--export-timed-lyrics`) & dark preview (`--render-lyric-preview`).
   - **Add-Ons:** `--remix-archive-vocal` (`Demucs` + `24-EDO`/BPM + `Lyria 4` instrumental + `SoundCraft`), `--mashup-atwar` (`±1 semitone` check + drone crossfade), `--restore-outdoor-majlis` (`80 Hz` HPF + `2.2–4.5 kHz` PA taming + Vocal Rider).

## Reference Map (`references/` & `.mcp/`)

- [hussaini_lyria4_constitution.json](./references/hussaini_lyria4_constitution.json) · [soundcraft_mcp_config.json](./.mcp/soundcraft_mcp_config.json) (`SoundCraft` `32f` + `LoopCraft` MCP).
- [01_lyria4_api_and_stem_coproduction.md](./references/modules/01_lyria4_api_and_stem_coproduction.md) · [02_five_sacred_genres_and_waqar_laws.md](./references/modules/02_five_sacred_genres_and_waqar_laws.md) · [03_arabic_makharij_dialects_and_065x_locks.md](./references/modules/03_arabic_makharij_dialects_and_065x_locks.md) · [04_atwar_maqamat_and_nai_rubato_forms.md](./references/modules/04_atwar_maqamat_and_nai_rubato_forms.md) · [05_dsp_48khz_mastering_and_6pillar_qa.md](./references/modules/05_dsp_48khz_mastering_and_6pillar_qa.md).
- [atwar_maqamat_and_poetry_guide.md](./references/atwar_maqamat_and_poetry_guide.md), [radoods_and_khutaba_encyclopedia.md](./references/radoods_and_khutaba_encyclopedia.md), [hussaini_175_corpus_master_index.json](./references/corpus/hussaini_175_corpus_master_index.json).

## Core CLI Workflows (`V82.0`)

```bash
python scripts/hussaini_dsp_montage.py --probe-audio-toolchain
python scripts/hussaini_dsp_montage.py --route-surgical-rescue --ear-defects-json scratch/defects.json --maqam-drone lami --bpm 58
python scripts/hussaini_dsp_montage.py --build-loopcraft-rhythm modern_studio --bpm 58 --bars 8 --bit-depth 32f
python scripts/hussaini_dsp_montage.py --surgical-chorus-transplant scratch/master_48k.wav --anchor-window 18.0 51.5 --target-windows 85.5:119.5,191.5:228.0 --output scratch/rescued_32f.wav
python scripts/hussaini_dsp_montage.py --surgical-interlude-attenuator scratch/master_48k.wav --interlude-windows 113.0:129.0 --attenuation-db -18.0 --output scratch/clean_interlude_32f.wav
python scripts/hussaini_dsp_montage.py --execute-soundcraft scratch/rescued_32f.wav --genre latmiya --latmiya-style modern_studio --bit-depth 32f --platform-target streaming
python scripts/hussaini_dsp_montage.py --export-lyria4-guide-stem scratch/guide_48k.wav --genre latmiya --latmiya-style traditional_majlis --maqam-drone saba_zamzam --bpm 58
python scripts/hussaini_dsp_montage.py --execute-lyria4-pipeline "<poem>" --genre latmiya --latmiya-style traditional_majlis --pipeline-dry-run
python scripts/hussaini_dsp_montage.py --audit-six-pillars scratch/rescued_32f.wav --genre latmiya --latmiya-style modern_studio --maqam-drone lami --bpm 58 --scratch-dir scratch/microscope
python scripts/hussaini_dsp_montage.py --export-timed-lyrics "<poem>" --input scratch/rescued_32f.wav --dialect iraqi
python scripts/hussaini_dsp_montage.py --remix-archive-vocal archive_input.wav --maqam-drone saba --style modern_studio --output scratch/remixed_48k.wav
python scripts/hussaini_dsp_montage.py --mashup-atwar part1_nai.wav part2_nazla.wav --bridge-duration 4.0 --output scratch/mashup_48k.wav
python scripts/hussaini_dsp_montage.py --restore-outdoor-majlis outdoor_raw.wav --procession-type latmiya --output scratch/restored_48k.wav
```
