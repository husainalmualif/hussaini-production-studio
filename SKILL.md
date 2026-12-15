---
name: hussaini-production-studio
description: "[Hussaini Sacred V75] Lyria 4 & Flow Music 48kHz/5-min Iraqi/Fusha Latmiya (Step-0 Lock, Guide Stems & Stem Surgery), 0-BPM Nai, Tawashih & 6-Pillar DSP."
---
# Hussaini Production Studio (V75.0 OMNI-ARCHITECT)

End-to-end **Super-Algorithmic Shia & Islamic Sacred/Celebratory Vocal Production Agent** engineered on the **175-MP3 9-School Corpus + `معمارية اللطمية الحسينية` + `موسيقى الوقار والشجن` + Official `Google DeepMind Lyria 4 & Flow Music Co-Production Architecture` (`Modules 39–89`, `NC1–NC94`)**, covering **All Four Canonical Sacred Vocal Arts (`--build-sacred-package`)**:
1. **اللطمية الحسينية بنمطيها التراثي والحديث (`--genre latmiya --latmiya-style traditional_majlis|modern_studio`):**
   - **الأسلوب المجلسي الكربلائي الأصيل (`traditional_majlis`):** Pure `Axis 1` Unaccompanied Vocal Symphony (Baritone Radood + Simultaneous Raddada Unison + Deep Muffled Bare-Hand Chest Thud, `54–140 BPM`, zero instruments).
   - **أسلوب اللطمية الحديثة الاستوديوية (`modern_studio` — `NC82/NC87`):** Contemporary Iraqi Karbalaei Studio Vocal-Symphony (`Maqam Kurd & Nahawand-Bayati` `NC36`-safe, deep muffled bare-hand studio chest-latm heartbeat thud, simultaneous time-aligned male choir harmonies & velvety human Ahaat swells with zero `"string"` tokens, zero drum kits/rimshots, zero pop-ballad `گ->ج` drift).
2. **النعي الحسيني المنبري (`--genre nai`, `0 BPM Rubato`):** Free-tempo solo grief on `Saba / Lami / Bayati / Husseini` across **الأبوذية (`--validate-abudhiyah`)، الدارمي (`--validate-darmi`)، الميمر (`--validate-mimar`)، الزهيري (`--validate-zuhayri`)** with `>= 48s` `Lyria 4` non-lyrical Wannah/hum floor (`NC69/NC89`) preventing tail padding.
3. **التواشيح والابتهالات والموشحات (`--genre tawashih` / `ibtihalat` / `muwashah`):** Pure Classical `Fusha` Tajweed/Makharij (`NC66` Qaf sovereignty) + antiphonal `Solo Munshid` vs unison `Bitanah` (`0–84 BPM`, zero melodic instruments).
4. **الإنشاد الإسلامي والمواليد والزفات (`--genre nasheed` / `mawlid` / `jalwat` / `zafah` / `operetta`):** Dignified `90–112 BPM` melodies (`Bayati / Rast / Ajam / Suznak`) with vocal harmonies & natural Daf (`Vocal-Forward >= +1.5 dB`, `NC62`).

## Mandatory 5-Step Flow Music (`flowmusic.google` / `flowmusic.app`) & `Lyria 4` (`lyria-4`) Pipeline (`Modules 39–89`)

1. **Step 0 — Mandatory Session Pre-Conditioning & `0-Credit` `48 kHz` Guide Stem (`برومت التهيئة المسبقة — 0 رصيد`, `NC38/NC49/NC85/NC90`):**
   - **NEVER skip Step 0 in any Production Package!** Open `New session` (Model = **`Lyria 4`**), set **`Memories = OFF`** (`NC64`) & `Instrumental = OFF`, save permanent laws in `Customize Producer > Instructions`, and optionally synthesize a `0-credit` `48 kHz` vocal-free `24-EDO Maqam + Bare-Chest Latm` reference WAV (`--export-lyria4-guide-stem`, `NC90` — `100%` safe in both Flow Music & Gemini API `lyria-4`, where raw vocal uploads trigger `400 prohibited_content`; vocal references are Flow-Music-UI only).
   - Paste **`step_0_preconditioning_prompt_ready`** (`"action": "INITIALIZE_AND_LOCK_STATE_ONLY_DO_NOT_GENERATE"`, `0` credits, 5-band positive spectral occupancy `NC39`) into **`Producer Chat` FIRST** and wait for the 3-bullet `MASTER_STATE` confirmation before generating.
2. **Step 1 — Iraqi/Fusha Makharij Preflight (`--audit-makharij`, `--audit-orthoepy`, `NC56/NC66/NC76/NC81/NC86/NC94`):**
   - Subtle multilingual pronunciation remains active research on `Lyria 4` (`NC94`): enforce `100%` of `NC56–NC88` locks (zero word-final short vowels `NC56`, zero medial `C2` kasra/shadda `NC59/NC70`, `C1` vowel anchors, un-kasra'd `جسمك` `NC81`, feminine `-ه/ة` Tanween heal, `مَگطوع الزنود`, `المَشْرَعه` Sukun `NC86`, and `NC66` Fusha Qaf sovereignty).
3. **Step 2 — `Lyria 4` Song-Planned Generation (`48 kHz`, `~45s–5:00` / `307s` Ceiling, `NC83/NC84/NC89/NC94`):**
   - In the **same pre-conditioned session**, generate via **`Compose > Lyrics` (Primary `NC84`)** or **`Stage-1 JSON` (`inherit_master_state: true`)**. `Lyria 4` maps a timestamped Song Plan up to **`5:00` (`307s`, `lyria4_5min_full_song_plan_ready` for `<= 28` lines / 2–3 stanzas in one pass; `<= 16` lines on `--lyria-model lyria-3.5`)**. On Gemini Interactions API (`v1beta`, `timeout=300_000`, `$0.10/turn` `GATE 2` via `--estimate-lyria4-cost`), request uncompressed `48 kHz` WAV (`mime_type: "audio/wav"`) and never pass `system_instruction`, `thinking`, or images (`400 INVALID_ARGUMENT`).
4. **Step 3 — Post-Stage-1 Gate, Single-Stem Surgery, `>= 10s` Lyric Inpainting & 3-Mode Outpainting (`NC17/NC32/NC42/NC91/NC92`):**
   - **STOP & Audit:** Full-track ear audit (`0:00` to end) + `--audit-six-pillars` (`wobble <= 28c`, `NC88` slow-ballad rimshot gate, `NC79` synth-wall gate).
   - Use **`--plan-lyria4-edit`** (`NC91/NC92`, chaining `previous_interaction_id` with inline base64 audio for 55-day retention): (a) **Single-Stem Surgery** (`1` stem/turn: `stem_remove` leaked drums/strings, `stem_isolate` pure `48 kHz` vocals, or `stem_swap` percussion to chest-latm), (b) **Melody-Preserving Lyric Inpaint** (Back-to-Front `10–18s` windows or named sections `[Bridge]`, `NC42`), and (c) **Outpainting** (`outpaint_prepend` intro before `0:00`, `outpaint_insert` breakdown, or `outpaint_extend` poems `>28` lines with `Ctrl+A -> Delete` `NC17` + clean `sound_extend_solo` `NC68`).
5. **Step 4 — Native `48 kHz` Studio Mastering (`21-Mode DSP`, `NC41/NC54/NC62/NC74/NC93`):**
   - Master native `48 kHz` WAV end-to-end (preserving `48 kHz` sample rate + `SynthID/C2PA` provenance) via `karbalaei_studio_master` (`--vocal-stacking --tame-lyria-harshness`, `Vocal-Forward >= +3.8 dB`, `--platform-target streaming|apple_music|hires_qobuz|broadcast_tv` = `-14 / -16 / -18 / -23 LUFS`).

## Modular Reference Map

1. **`module_89_v75_lyria4_coproduction_48khz_5min_and_stem_conditioning.md`, `module_88`..`module_74`, `references/hussaini_os_v50_0_constitution.json` & `references/corpus/hussaini_175_corpus_master_index.json`**: `V75.0` `NC89–NC94`; `V74.0`–`V60.0` laws & 175-track corpus.
2. **`module_73`..`module_39`, `radoods_and_khutaba_encyclopedia.md`, `atwar_maqamat_and_poetry_guide.md`**: 9 Schools, 15 Maqams, 19 Fingerprints.

## Core Workflows

```bash
python3 scripts/hussaini_dsp_montage.py --build-session-bootstrap track_a --dialect iraqi --maqam-drone saba_zamzam --bpm 58
python3 scripts/hussaini_dsp_montage.py --export-lyria4-guide-stem guide_48k.wav --maqam-drone saba_zamzam --bpm 58 --guide-duration 24
python3 scripts/hussaini_dsp_montage.py --audit-makharij "<poem>"
python3 scripts/hussaini_dsp_montage.py --build-sacred-package "<poem>" --genre latmiya --latmiya-style traditional_majlis --dialect iraqi
python3 scripts/hussaini_dsp_montage.py --audit-six-pillars "<stage1_root.wav>" --maqam-drone saba_zamzam --bpm 58
python3 scripts/hussaini_dsp_montage.py --plan-lyria4-edit "<interaction_id>" lyric_inpaint "[Bridge]@90-102:<old_line>-><healed_line>"
python3 scripts/hussaini_dsp_montage.py --input "<approved_48k.wav>" --output "<mastered_48k.wav>" --mode karbalaei_studio_master --vocal-stacking --tame-lyria-harshness --bpm 58
```
