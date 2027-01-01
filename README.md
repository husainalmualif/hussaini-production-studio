<div align="center">

<img src="./assets/hero_banner.png" alt="Hussaini Production Studio V84.0 — Living Majlis Architecture" width="100%" />

# استوديو الإنتاج الحسيني والإسلامي الشامل — Hussaini Production Studio (`V84.0 HUSSEINI-LIVING-MAJLIS-ARCHITECTURE`)

**Sovereign Husseini & Islamic Sacred Vocal Production Studio for `Google DeepMind Lyria 4 (v1beta)` — `48 kHz / 32-bit Float` · Living Majlis `Talqeen → Jawab` Arc · `15 MaqamWorld 24-EDO` Maqams · `SoundCraft v0.21.0+` · `GPU Demucs` · `LoopCraft 96-PPQ` · `Praat Parselmouth` · `FilmCraft 24fps`.**

<p>
  <img src="https://img.shields.io/badge/Version-V84.0%20LIVING%20MAJLIS-8B1E24?style=for-the-badge" alt="Version V84.0" />
  <img src="https://img.shields.io/badge/Engine-Google%20Lyria%204%20(v1beta)-D8C5A0?style=for-the-badge&labelColor=0B0D12" alt="Google Lyria 4 v1beta" />
  <img src="https://img.shields.io/badge/Audio-48%20kHz%20%2F%2032--bit%20Float-D8C5A0?style=for-the-badge&labelColor=0B0D12" alt="48 kHz 32-bit Float" />
  <img src="https://img.shields.io/badge/DAW-SoundCraft%20v0.21.0%2B-8B1E24?style=for-the-badge" alt="SoundCraft v0.21.0+" />
  <img src="https://img.shields.io/badge/Maqamat-15%20MaqamWorld%2024--EDO-D8C5A0?style=for-the-badge&labelColor=0B0D12" alt="15 MaqamWorld 24-EDO" />
  <img src="https://img.shields.io/badge/Pylint-10.00%2F10-2E7D32?style=for-the-badge" alt="Pylint 10.00/10" />
  <img src="https://img.shields.io/badge/Pytest-24%2F24%20(87.6%25)-2E7D32?style=for-the-badge" alt="Pytest 24/24" />
</p>

</div>

---

## البدء السريع في 60 ثانية (`Quickstart`)

```bash
# 1. تثبيت الاعتماديات والتحقق من العتاد والأدوات الصوتية المحلية (GPU / Demucs / Parselmouth / SoundCraft)
pip install -r requirements.txt
python scripts/hussaini_dsp_montage.py --probe-audio-toolchain

# 2. توليد حزمة لطمية متكاملة بقوس المجلس الحيّ (التلقين الفردي ← جواب الجمهور) على Lyria 4 (48 kHz)
python scripts/hussaini_dsp_montage.py --build-sacred-package "<نص القصيدة>" \
  --genre latmiya --latmiya-style modern_studio --mustahal-mode talqeen_jawab \
  --dialect iraqi --maqam-drone lami --bpm 62

# 3. مكساج 8 مراحل بعمق 32-bit Float عبر SoundCraft v0.21.0+ ثم التدقيق المرجعي صفر-مجاملة (NC115)
python scripts/hussaini_dsp_montage.py --execute-soundcraft scratch/mix_48k.wav \
  --genre latmiya --latmiya-style modern_studio --bit-depth 32f --platform-target streaming
python scripts/hussaini_dsp_montage.py --audit-six-pillars scratch/master_32f.wav \
  --genre latmiya --latmiya-style modern_studio --maqam-drone lami --bpm 62
```

---

## قوس المجلس الحيّ الخماسي (`NC110 / NC111 / NC114`)

<div align="center">
  <img src="./assets/living_majlis_arc.png" alt="Living Majlis 5-Part Dramatic Arc — Talqeen to Jawab" width="100%" />
</div>

منظومة هندسية متكاملة ومُعايرة حصرياً لمحرك **`Google DeepMind Lyria 4` (`lyria-4`, `v1beta`, `Api-Revision: 2026-05-20` — صوت `48 kHz` ستيريو `PCM16 / 32-bit float WAV`، خطة `Song Plan` حتى `5:00` / `307s`، سيادة الجودة المطلقة `NC108`، وبنية المجلس الحي التفاعلي `NC110`–`NC115`)**، مرتبطة في إصدار **`V84.0`** بسبعة جسور إنتاجية متكاملة ومعمارية الإتقان الحسيني رباعية الطبقات:

1. **معمارية المجلس الحي الخماسية وخريطة `MaqamWorld` (`references/modules/06_husseini_4layer_ontology_and_8stage_mix.md` — `NC110`/`NC111`/`NC114`):** قوس درامي حي من 5 أجزاء بدورة **«التلقين الفردي للرادود ← جواب الجمهور ونزول اللطم»** (`--mustahal-mode talqeen_jawab`)، تنفس حجابي وبحة وعُرب ومدود قوافٍ، المصفوفات الإيقاعية الخمس (`55–145 BPM`)، وتوزيع الطبقات الأربع مع خريطة الأجناس والغمّاز (`--maqam-modulation-guide`) وبوابة `NC96` المُضبوطة حسب الجنس.
2. **موجّه قرار الجودة خماسي المسارات (`scripts/surgical_rescue_router.py` — `NC106/NC108`):** يختار الأداة الأعلى جودة فنياً وهندسياً لكل عيب بلا ترقيعات رخيصة: محرر `flowmusic.app` للكلمات والمخارج، **`GPU Demucs (htdemucs_ft)`** لعزل الآلات المتسربة وحصاد عينات اللطم العضوي، **`SoundCraft v0.21.0+`** لسلسلة الـ 8 مراحل `32-bit float`، **`LoopCraft`** لبرمجة الإيقاعات العضوية، وأداة التطعيم الدقيق للمرساة (`--surgical-chorus-transplant`).
3. **جسر محطة المكساج `SoundCraft (v0.21.0+)` ثماني المراحل (`32-bit float`, `CLAP`/`VST3`/`AU`, `NC112`/`NC113`)** عبر `soundcraft-cli` (`--execute-soundcraft`) وخادم `artcraft` MCP (`.mcp/soundcraft_mcp_config.json` + `scripts/soundcraft_bridge.py`) مع لطم صدري حيّ ثنائي النطاق (`38–2,400 Hz`: دكّة `55–160 Hz` + نقرة الكف العاري `450–1,650 Hz`)، حماية حضور الحنجرة (`1.2–3.8 kHz`)، مسار عودة حقيقي `aux_shrine_reverb` (`260 Hz HPF` + `room_reverb`)، ومعايرة جهارة مقفولة بالهدف (`-14.0 LUFS ± 0.8 LU`, `-1.0 dBTP`, `LRA 6.0–11.5 LU`).
4. **جسر الإيقاعات العضوية `LoopCraft` (`96 PPQ`, `10` أنماط، `32-bit float`) + حاصد عينات اللطم عبر GPU (`--harvest-organic-percussion-kit`):** استخلاص ضربات لطم صدري ودمام عضوية متعددة الشدة (`38–2,400 Hz`, `Crest 10–13 dB`) من المراجع الصوتية بعزل `Demucs` وربطها مباشرة في `LoopCraft` عبر `--samples-dir` (بما فيها أنماط `faizi_3_4` و`muwashah_4_4`).
5. **أتمتة خط أنابيب `Lyria 4` المباشر وحلقة الإصلاح التلقائي (`Auto-Healing Loop`)** (`--execute-lyria4-pipeline`).
6. **مجهر الفونيمات التلقائي `0.65x` (`FFmpeg atempo=0.65`) + منحنى المقام الشرقي `24-EDO` (`Praat Parselmouth` / `Librosa`) + المقيّم المرجعي صفر-مجاملة (`NC115`)** (`--audit-six-pillars`): يرفض المزيج الخافت (`LUFS`) أو المكتوم (`1.2–3.8 kHz < 11.5%`) أو الغارق بالصب (`40–160 Hz > 36%`) أو الرتيب بلا وقفات تنفس وتصاعد مجلسي.
7. **جسر الإخراج المرئي السينمائي (`FilmCraft` `24fps` / `180°` شاتر / لقطات `3.5–6.0s` / `FFmpeg`)** (`--export-timed-lyrics` و`--render-lyric-preview` مع دعم كامل لملفات `32-bit float 0xFFFE`) + **ملحقات الريمكس الأرشيفي والدمج المقامي وضبط العزاء الخارجي** (`--remix-archive-vocal`, `--mashup-atwar`, `--restore-outdoor-majlis`).

---

## معمارية الجسور السبعة (`7 Integrated Bridges`)

<div align="center">
  <img src="./assets/seven_bridges_architecture.png" alt="Hussaini Production Studio Seven Bridges Architecture" width="100%" />
</div>

---

## لوحة الإثبات الطيفي والديناميكي (`NC115 Zero-Flattery QA`)

<div align="center">
  <img src="./assets/v84_acoustic_proof.png" alt="V84.0 Empirical Acoustic Proof Dashboard" width="100%" />
</div>

> **ملاحظة هندسية:** يُطبِّق مقيّم `V84.0` (`NC115`) بوابات رفض تلقائية (`REJECTED_DO_NOT_REPLACE_OR_EXTEND`) على أي ماستر يخرج عن نافذة الجهارة (`-14.0 LUFS`) أو يفقد حضور الحنجرة (`1.2–3.8 kHz < 11.5%`) أو يتكدّس في الترددات السفلية (`40–160 Hz > 36%`)، بينما يُمرِّر الماستر المعاير بدقة **`-14.66 LUFS` · `LRA 7.10 LU` · حضور حنجري `22.63%` · صب مضبوط `14.66%` · ذروة حقيقية `-1.04 dBTP` · `0` عينات مقتطعة**.

---

## 1. مصفوفة قرار الجودة خماسية المسارات (`NC106` & `NC108`)

يختار الاستوديو الأداة الأعلى إتقاناً لكل مرحلة بناءً على فحص `1.0x`/`0.65x` وتقرير `--audit-six-pillars`:

| المسار الاحترافي | نطاق الاختصاص الهندسي والفني | الأداة المعتمدة | الأمر القياسي |
| :--- | :--- | :--- | :--- |
| **1. الكلمات ومخارج الحروف والأداء المغنّى** | خطأ لفظ كلمة، مخرج حرف، سطر محذوف، تداخل كورس بلا مرساة نظيفة | **`https://www.flowmusic.app/`** (`Lyria 4` `Open in editor Beta` / `Back-to-Front lyric_inpaint`) | `--route-surgical-rescue` / `--plan-lyria4-edit` |
| **2. العزل العصبي وحصاد العينات العضوية** | عزل آلة متسربة من مسار `other` فقط دون خنق الرادود أو اللطم، أو استخلاص عينات لطم صدري ودمام حقيقية | **`GPU Demucs (htdemucs_ft)`** (`PyTorch CUDA`) | `--extract-safe-guide` / `--harvest-organic-percussion-kit` |
| **3. المكساج ثماني المراحل و`32-bit float` و`LUFS/LRA`** | Gain Staging، قص طين `280 Hz`، حفظ حضور الحنجرة `1.2–3.8 kHz`، لطم ثنائي النطاق `38–2,400 Hz`، ضغط تسلسلي، De-Esser، مسار عودة `aux_shrine_reverb` (`260 Hz HPF` + `room_reverb`)، ومعايرة `-14.0 LUFS ± 0.8 LU` / `-1.0 dBTP` مع **`LRA 6.0–11.5 LU`** | **`SoundCraft v0.21.0+`** (`soundcraft-cli script` + `artcraft` MCP `soundcraft`) | `--execute-soundcraft` / `--export-soundcraft-session` |
| **4. الإيقاعات والأنماط الحسينية والإنشادية** | 10 أنماط (`traditional_majlis`, `modern_studio`, `faizi_3_4`, `bahrani_thulathi`, `mawkib_fazzaiya`, `zanjeel`, `shoor`, `bandari_6_8`, `muwashah_4_4`, `nasheed_daf`) بعينات عضوية | **`LoopCraft`** (`96 PPQ`, `.loopscript`, `.loopproj`, `48 kHz / 32-bit float WAV`) | `--build-loopcraft-rhythm <style> --samples-dir <kit>` |
| **5. تطعيم مرساة الكورس المتطابقة بالطور** | نسخ مستهل جماعي نظيف 100% فوق تكرار مشوّش بالكانون داخل نفس التسجيل بمحاذاة طور `NCC` | **محرّك التطعيم الدقيق** (`transplant_clean_chorus_anchor`) | `--surgical-chorus-transplant` |

---

## 2. الأجناس الصوتية الخمسة المُعايرة (`--build-sacred-package`)

| الجنس الصوتي | محددات الـ CLI المعتمدة | الهوية الصوتية والمقامية وبوابات المعايرة في `V84.0` (`Lyria 4`) |
| :--- | :--- | :--- |
| **1. اللطمية المجلسية التقليدية** | `--genre latmiya --latmiya-style traditional_majlis --mustahal-mode talqeen_jawab` | أكابيلا صوتية بشرية خالصة `100%` بقوس **تلقين فردي ← جواب جماعي** + لطم صدري عضوي ثنائي النطاق (`55–160 Hz` + نقرة الكف العاري `450–1,650 Hz`, `55–145 BPM`). حظر كامل للآلات (`NC96`). |
| **2. اللطمية الاستوديوية الحديثة** | `--genre latmiya --latmiya-style modern_studio --mustahal-mode talqeen_jawab` | لطم صدري عضوي عبر المصفوفات الخمس (`55–145 BPM`: الثقيل، الفائزي، النصاري، الموشح/البندرية، الشور المنضبط) + مرافقة وقورة (`legato cello`, `mournful breathy ney`, `dark harmonic bed`) مع `NC96` مضبوط يحظر آلات اللهو والبوب (`BANNED_POP_LAHWI_TOKENS`). |
| **3. النعي الحسيني المنبري الحر** | `--genre nai` | أداء فردي مرسل حرّ الوزن (`tempo_mode: free_rubato`, `bpm: null`) على `Saba / Lami / Bayati / Husseini / Sikah` مع سقف `>= 48s` وفحص الأشكال الخمسة: **الأبوذية، الدارمي، الميمر، الزهيري، والفائزي (`--validate-faizi`)**. |
| **4. التواشيح والابتهالات والموشحات** | `--genre tawashih \| ibtihalat \| muwashah` | فصحى تراثية خالصة بجدار حماية القاف الفصيحة (`[q]` `NC66`) ومخارج التجويد (`--audit-orthoepy`) مع البطانة (`68–84 BPM`) أو الإرسال الحرّ (`Ibtihalat >= 48s`, `bpm: null`). |
| **5. الإنشاد الإسلامي والمواليد والزفات** | `--genre nasheed --nasheed-style accompanied\|acapella` (و`mawlid\|jalwat\|zafah\|operetta`) | فصل صارم بين **المصحوب بوقار ودف إطاري (`accompanied`)** و**الأكابيلا الخالص (`acapella`)** (`78–112 BPM`) بصفر تسرب لطم أو رثاء. |

---

## 3. إعداد خوادم `SoundCraft` و`LoopCraft` MCP ومتغيرات البيئة (`.env`)

### أ) متغيرات البيئة المحلية (`.env` — مضاف إلى `.gitignore` ولا يُرفع أبداً إلى GitHub)
```dotenv
GEMINI_API_KEY=your_gemini_api_key_here
SOUNDCRAFT_WORKSPACE_DIR=./scratch/soundcraft
SOUNDCRAFT_TARGET_LUFS=-14.0
SOUNDCRAFT_BIT_DEPTH=32f
LOOPCRAFT_WORKSPACE_DIR=./scratch/loopcraft
```

### ب) ربط خوادم MCP (`SoundCraft v0.21.0+` و`LoopCraft`)
يحتوي ملف [`.mcp/soundcraft_mcp_config.json`](./.mcp/soundcraft_mcp_config.json) على القالب المحمول لربط `soundcraft` (`32-bit float` عبر `@craft-ai/mcp-server` أو `soundcraft-cli`) وخادم `loopcraft` (`loopcraft-cli mcp`) بدقة `48000 Hz`.
- يستخدم `--export-soundcraft-session` و`--execute-soundcraft` أوامر محرك `SoundCraft v0.21.0` الحقيقية مع معاملات دقيقة (`mix.trim`, `eq_7band` حافظ لحضور الحنجرة `1.2–3.8 kHz` ولطم ثنائي النطاق `38–2,400 Hz`, `compressor`, `de_esser`, مسار عودة حقيقي `aux_shrine_reverb` المعزول مع `260 Hz HPF` و`room_reverb`, و`maximizer` معاير للهدف مع ضبط خطي `32-bit float`) لحفظ مشروع `.scraft` وتصدير ماستر حقيقي بدقة **`32-bit float WAV (48 kHz)`** بجهارة **`-14.0 LUFS ± 0.8 LU`** ومدى ديناميكي حي (`LRA 6.0–11.5 LU`).

---

## 4. دليل الأوامر القياسية (`Unified CLI Reference — V84.0`)

```bash
# 0. فحص الأدوات والعتاد (GPU/Demucs/Parselmouth/SoundCraft) + خريطة المقامات + الموجّه خماسي المسارات
python scripts/hussaini_dsp_montage.py --probe-audio-toolchain
python scripts/hussaini_dsp_montage.py --maqam-modulation-guide saba
python scripts/hussaini_dsp_montage.py --route-surgical-rescue --ear-defects-json scratch/defects.json --maqam-drone lami --bpm 58

# 1. التهيئة + مراجع 48 kHz الآمنة (توليد Guide Stem أو عزل Demucs GPU)
python scripts/hussaini_dsp_montage.py --build-session-bootstrap track_a --dialect iraqi --maqam-drone saba_zamzam --bpm 58
python scripts/hussaini_dsp_montage.py --export-lyria4-guide-stem scratch/guide_trad_48k.wav --genre latmiya --latmiya-style traditional_majlis --maqam-drone saba_zamzam --bpm 58 --guide-duration 24
python scripts/hussaini_dsp_montage.py --extract-safe-guide reference_audio.wav --output scratch/safe_guide_48k.wav

# 2. حزم الأجناس الخمسة بقوس التلقين->الجواب والتنفيذ الآلي عبر Lyria 4 API v1beta
python scripts/hussaini_dsp_montage.py --build-sacred-package "<نص القصيدة>" --genre latmiya --latmiya-style modern_studio --mustahal-mode talqeen_jawab --dialect iraqi --maqam-drone lami --bpm 62
python scripts/hussaini_dsp_montage.py --execute-lyria4-pipeline "<نص القصيدة>" --genre latmiya --latmiya-style traditional_majlis --mustahal-mode talqeen_jawab --pipeline-dry-run

# 3. مجهر الفونيمات 0.65x + منحنى Parselmouth 24-EDO + التقييم السداسي وبوابة LRA
python scripts/hussaini_dsp_montage.py --audit-six-pillars scratch/take_48k.wav --genre latmiya --latmiya-style modern_studio --maqam-drone lami --bpm 58 --scratch-dir scratch/microscope
python scripts/hussaini_dsp_montage.py --render-microscope-065x scratch/take_48k.wav --scratch-dir scratch/microscope
python scripts/hussaini_dsp_montage.py --extract-pitch-contour scratch/take_48k.wav --maqam-drone saba

# 4. حصاد عينات اللطم العضوية عبر GPU + LoopCraft 96-PPQ + التنفيذ الرأسي لـ SoundCraft 32-bit float (8 مراحل)
python scripts/hussaini_dsp_montage.py --harvest-organic-percussion-kit reference_majlis.wav --scratch-dir scratch/organic_kit
python scripts/hussaini_dsp_montage.py --build-loopcraft-rhythm faizi_3_4 --bpm 86 --bars 8 --samples-dir scratch/organic_kit --bit-depth 32f --scratch-dir scratch/loopcraft
python scripts/hussaini_dsp_montage.py --surgical-chorus-transplant scratch/master_48k.wav --anchor-window 18.0 51.5 --target-windows 85.5:119.5,191.5:228.0 --output scratch/rescued_32f.wav --bit-depth 32f
python scripts/hussaini_dsp_montage.py --execute-soundcraft scratch/rescued_32f.wav --genre latmiya --latmiya-style modern_studio --bit-depth 32f --platform-target streaming --scratch-dir scratch/soundcraft

# 5. الماسترينغ 48 kHz + مخرج الفيديو السينمائي FilmCraft 24fps + ملحقات الريمكس والدمج والعزاء الخارجي
python scripts/hussaini_dsp_montage.py --input scratch/take_48k.wav --output scratch/master_48k.wav --mode karbalaei_studio_master --vocal-stacking --tame-lyria-harshness --bpm 58
python scripts/hussaini_dsp_montage.py --export-timed-lyrics "<نص القصيدة>" --input scratch/master_48k.wav --dialect iraqi
python scripts/hussaini_dsp_montage.py --render-lyric-preview scratch/master_48k.wav --poem-text "<نص القصيدة>" --dialect iraqi
python scripts/hussaini_dsp_montage.py --remix-archive-vocal archive_input.wav --maqam-drone saba --style modern_studio --output scratch/remixed_48k.wav
python scripts/hussaini_dsp_montage.py --mashup-atwar part1_nai.wav part2_nazla.wav --bridge-duration 4.0 --output scratch/mashup_48k.wav
python scripts/hussaini_dsp_montage.py --restore-outdoor-majlis outdoor_raw.wav --procession-type zanjeel --output scratch/restored_48k.wav
```

---

## 5. الهيكل المعماري لمستودع المهارة (`V84.0 HUSSEINI-LIVING-MAJLIS-ARCHITECTURE`)

```text
hussaini-production-studio/
├── assets/                                          # الهوية البصرية والمخططات الهندسية عالية الدقة لصفحة GitHub
│   ├── hero_banner.png                              # اللوحة الرئيسية وبطاقة المعاينة الاجتماعية (1600x800)
│   ├── living_majlis_arc.png                        # قوس المجلس الحي الخماسي (التلقين ← جواب الجمهور)
│   ├── seven_bridges_architecture.png               # مخطط معمارية الجسور السبعة الكامل (5 طبقات)
│   └── v84_acoustic_proof.png                       # لوحة الإثبات الطيفي والديناميكي (NC115)
├── SKILL.md                                         # موجّه المهارة (<= 10.5 KB — YAML قياسي + المعمارية + الخطوات 0..4)
├── VERSION                                          # مصدر الحقيقة للإصدار (V84.0 HUSSEINI-LIVING-MAJLIS-ARCHITECTURE)
├── README.md                                        # الواجهة البصرية والدليل التشغيلي ومصفوفة الجودة وإعداد MCP و.env
├── requirements.txt                                 # الاعتماديات (numpy, scipy, praat-parselmouth, librosa, pylint, pytest)
├── .mcp/
│   └── soundcraft_mcp_config.json                   # إعداد خوادم SoundCraft v0.21.0+ (32f) وLoopCraft MCP
├── .github/workflows/ci.yml                         # خط التحقق الآلي (Python 3.10 / 3.11 / 3.12 + فحص سيادة الجودة والخصوصية)
├── scripts/
│   ├── __init__.py                                  # قراءة VERSION الموحّدة
│   ├── lyria4_contracts.py                          # عقود v1beta، NC96 المضبوط حسب الجنس، منفّذ خط الأنابيب، وحلقة Auto-Healing
│   ├── sacred_genres.py                             # معايرة الأجناس الخمسة، خريطة MaqamWorld، المعمارية رباعية الطبقات، والـ 19 بصمة
│   ├── arabic_makharij.py                           # المخارج، مقاييس النعي الخمسة، وتصدير SRT/JSON + مخرج FilmCraft 24fps
│   ├── dsp_mastering.py                             # معالجة 48 kHz، سلسلة الـ 8 مراحل، قراءة 32f القابلة للتمدد، حاصد اللطم GPU Demucs، و21 وضع DSP
│   ├── six_pillar_evaluator.py                      # التقييم السداسي، مجهر 0.65x، منحنى Parselmouth 24-EDO، ومقيّم NC115 المرجعي
│   ├── soundcraft_bridge.py                         # جسر SoundCraft v0.21.0+ الحقيقي ثماني المراحل (32-bit float، aux_shrine_reverb)
│   ├── loopcraft_bridge.py                          # جسر LoopCraft (96 PPQ، 10 أنماط لطم ودف، ربط العينات العضوية و32f WAV)
│   ├── surgical_rescue_router.py                    # موجّه قرار الجودة خماسي المسارات وأدوات التطعيم والتدقيق
│   └── hussaini_dsp_montage.py                      # الواجهة الموحدة للـ CLI والـ Python API
├── references/                                      # الدستور الموحّد، الموسوعات، المدونة (175)، والوحدات (01..06)
└── tests/
    └── test_hussaini_modules.py                     # اختبارات الوحدات والتكامل وسيادة الجودة والخصوصية (24/24 · 87.62% تغطية)
```
