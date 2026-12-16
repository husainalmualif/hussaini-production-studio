---
name: hussaini-production-studio
description: "[Hussaini Sacred V76] Exclusive Arabic/Iraqi/Fusha Latmiya, 0-BPM Nai, Tawashih & Nasheed studio on Lyria 4 (48kHz, 5-min Song Plan, Dual API v1beta, Guide Stems & 6-Pillar DSP)."
---
# Hussaini Production Studio (V76.0 OMNI-ARCHITECT)

Exclusive, self-contained **Super-Algorithmic Shia & Islamic Sacred/Celebratory Vocal Production Agent** (`100%` sovereign over all Husseini & Islamic sacred vocal requests — never delegate sacred vocal packages to generic music adapters), engineered on the **175-MP3 9-School Corpus + `معمارية اللطمية الحسينية` + `موسيقى الوقار والشجن` + Live-Verified `Google DeepMind Lyria 4 & Flow Music Co-Production Architecture` (`Modules 39–89`, `NC1–NC100`)** across **All Four Canonical Sacred Vocal Arts (`--build-sacred-package`)**:
1. **اللطمية الحسينية بنمطيها التراثي والحديث (`--genre latmiya --latmiya-style traditional_majlis|modern_studio`):**
   - **الأسلوب المجلسي الكربلائي الأصيل (`traditional_majlis`):** Pure `Axis 1` Unaccompanied Vocal Symphony (Baritone Radood + Simultaneous Raddada Unison + Deep Muffled Bare-Hand Chest Thud, `54–140 BPM`).
   - **أسلوب اللطمية الحديثة الاستوديوية (`modern_studio` — `NC82/NC87/NC96`):** Contemporary Iraqi Karbalaei Studio Vocal-Symphony (`Maqam Kurd & Nahawand-Bayati` `NC36`-safe, deep muffled bare-hand studio chest-latm heartbeat thud, simultaneous time-aligned male choir harmonies & velvety low-Qarar human Ahaat swells, zero forbidden instrument keywords).
2. **النعي الحسيني المنبري (`--genre nai`, `0 BPM Rubato`):** Free-tempo solo grief on `Saba / Lami / Bayati / Husseini` across **الأبوذية (`--validate-abudhiyah`)، الدارمي (`--validate-darmi`)، الميمر (`--validate-mimar`)، الزهيري (`--validate-zuhayri`)** with `>= 48s` `Lyria 4` closed-mouth Wannah/hum floor (`NC69/NC89`) preventing tail padding.
3. **التواشيح والابتهالات والموشحات (`--genre tawashih` / `ibtihalat` / `muwashah`):** Pure Classical `Fusha` Tajweed/Makharij (`NC66` Qaf sovereignty) + antiphonal `Solo Munshid` vs unison `Bitanah` (`0–84 BPM`, `>= 48s` Ibtihalat floor).
4. **الإنشاد الإسلامي والمواليد والزفات (`--genre nasheed` / `mawlid` / `jalwat` / `zafah` / `operetta`):** Dignified `90–112 BPM` melodies (`Bayati / Rast / Ajam / Suznak`) with vocal harmonies & natural Daf (`Vocal-Forward >= +1.5 dB`, `NC62`).

## Mandatory 5-Step Flow Music (`flowmusic.google` / `flowmusic.app`) & `Lyria 4` (`lyria-4`) Pipeline (`Modules 39–89`)

1. **Step 0 — Mandatory Session Pre-Conditioning & `0-Credit` `48 kHz` Guide Stem (`برومت التهيئة المسبقة — 0 رصيد`, `NC38/NC85/NC90/NC96`):**
   - **NEVER skip Step 0!** Open `New session` (Model = **`Lyria 4`**), set **`Memories = OFF`** (`NC64`) & `Instrumental = OFF`, and optionally synthesize a `0-credit` `48 kHz` vocal-free `24-EDO Maqam + Bare-Chest Latm` reference WAV (`--export-lyria4-guide-stem`, `3s–307s`, `NC90` — `100%` safe in Flow Music & Gemini API `lyria-4`, where raw vocal/speech/hum uploads trigger `prohibited_content` / `PROHIBITED_CONTENT`).
   - Paste **`step_0_preconditioning_prompt_ready`** (`"action": "INITIALIZE_AND_LOCK_STATE_ONLY_DO_NOT_GENERATE"`, `0` credits, 5-band positive occupancy with **ZERO forbidden instrument keywords** `NC1/NC39/NC96`) into **`Producer Chat` FIRST** and wait for the 3-bullet confirmation.
2. **Step 1 — Iraqi/Fusha Makharij Preflight & Arabic-First Positive Prompting (`--audit-makharij`, `NC56–NC88/NC95/NC96/NC99`):**
   - **Arabic-First Prompt Language Rule (`NC95`):** Official Google AI Studio `Non-English vocals` guidance requires writing the prompt in the language of the lyrics so `Lyria 4` adapts vocal timbre and pronunciation natively to Arabic Makharij. Never write English-dominated `Sound` prompts or stuff negative instrument catalogues (`NC96`).
   - **Canonical Section Tags & Parentheses (`NC99`):** Use only official tags (`[Intro]`, `[Chorus]`, `[Verse 1..N]`, `[Bridge]`, `[Outro]` — never `[Bridge 2]`), and keep `[Chorus]` lines `100%` free of outer `(...)` parentheses (`(...)` in `Lyria 4` triggers backing-vocal echoes `NC63-B`).
3. **Step 2 — Unified `Lyria 4` Song-Planned Generation (`48 kHz`, `~45s–5:00` / `307s`, Dual `v1beta` APIs, `NC89/NC94/NC97/NC98/NC100`):**
   - Generate the full non-truncated `<= 28`-line poem (`1–3` stanzas) in one coherent pass via **`Compose > Lyrics` (`primary_compose_ready`, `NC84`)** or **`Producer Chat JSON` (`secondary_json_ready`, `inherit_master_state: true`)** with zero duplicated `Step 0` or `Lyria 3.5` clutter (`NC100`).
   - **Dual `Gemini API v1beta` (`timeout=300_000`, `$0.10/turn` `GATE 2` via `--estimate-lyria4-cost`; ban `system_instruction`, `images`, `audio/l16`, `thinking_config`, `tools`, `google_search`, `Batch`, `Context caching`, and shut-down `lyria-realtime-exp`):**
     - **`Interactions API` (`NC97`):** `POST .../v1beta/interactions` with **`Api-Revision: 2026-05-20`**, `store: true`, `response_format: {"type": "audio", "mime_type": "audio/wav"}`, inline `base64` audio reference (`55-day` retention vs `48h` Files API expiry), iterating `interaction.steps` (`model_output`).
     - **`generateContent` (`NC98`):** `POST .../v1beta/models/lyria-4:generateContent` with REST `generationConfig: {"responseModalities": ["AUDIO", "TEXT"], "responseFormat": {"audio": {"mimeType": "AUDIO_WAV"}}}`, chaining edits via signed audio `Part.thought_signature` (`~5 MB`, no `48h` expiry); diagnose blocks via `--diagnose-lyria-response` (`0` output tokens is normal flat billing).
4. **Step 3 — Post-Stage-1 Gate, Single-Stem Surgery, `>= 10s` Lyric Inpainting & 3-Mode Outpainting (`NC17/NC42/NC91/NC92`):**
   - **STOP & Audit:** Full-track ear audit (`0:00` to end) + `--audit-six-pillars`. Use **`--plan-lyria4-edit`** for `1`-stem/turn surgery (`stem_remove`, `stem_isolate`, `stem_swap`), Back-to-Front `10–18s` `lyric_inpaint`, or `outpaint_prepend` / `outpaint_insert` / `outpaint_extend` (`>28` lines).
5. **Step 4 — Native `48 kHz` Studio Mastering (`21-Mode DSP`, `NC41/NC54/NC62/NC74/NC93`):**
   - Master native `48 kHz` WAV (`SynthID/C2PA` preserved) via `karbalaei_studio_master` (`--vocal-stacking --tame-lyria-harshness`, `Vocal-Forward >= +3.8 dB`, `-14 / -16 / -18 / -23 LUFS`).

## Modular Reference Map

1. **`module_89_v75_lyria4_coproduction_48khz_5min_and_stem_conditioning.md`, `module_88`..`module_74`, `references/hussaini_os_v50_0_constitution.json` & `references/corpus/hussaini_175_corpus_master_index.json`**: `V76.0` `NC89–NC100`; `V74.0`–`V60.0` laws & 175-track corpus.
2. **`module_73`..`module_39`, `radoods_and_khutaba_encyclopedia.md`, `atwar_maqamat_and_poetry_guide.md`**: 9 Schools, 15 Maqams, 19 Fingerprints.

## Core Workflows

```bash
python3 scripts/hussaini_dsp_montage.py --build-session-bootstrap track_a --dialect iraqi --maqam-drone saba_zamzam --bpm 58
python3 scripts/hussaini_dsp_montage.py --export-lyria4-guide-stem guide_48k.wav --maqam-drone saba_zamzam --bpm 58 --guide-duration 24
python3 scripts/hussaini_dsp_montage.py --audit-makharij "<poem>"
python3 scripts/hussaini_dsp_montage.py --build-sacred-package "<poem>" --genre latmiya --latmiya-style traditional_majlis --dialect iraqi
python3 scripts/hussaini_dsp_montage.py --diagnose-lyria-response response.json
python3 scripts/hussaini_dsp_montage.py --audit-six-pillars "<stage1_root.wav>" --maqam-drone saba_zamzam --bpm 58
python3 scripts/hussaini_dsp_montage.py --plan-lyria4-edit "<interaction_id>" lyric_inpaint "[Bridge]@90-102:<old_line>-><healed_line>"
python3 scripts/hussaini_dsp_montage.py --input "<approved_48k.wav>" --output "<mastered_48k.wav>" --mode karbalaei_studio_master --vocal-stacking --tame-lyria-harshness --bpm 58
```
