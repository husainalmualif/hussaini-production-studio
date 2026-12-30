# استوديو الإنتاج الحسيني والإسلامي الشامل — Hussaini Production Studio (`V81.0 LYRIA4-UNIFIED`)

منظومة هندسية متكاملة ومُعايرة حصرياً لمحرك **`Google DeepMind Lyria 4` (`lyria-4`, `v1beta`, `Api-Revision: 2026-05-20` — صوت `48 kHz` ستيريو `PCM16 WAV/MP3`، خطة `Song Plan` حتى `5:00` / `307s`، التزام `NC96` بعدم حقن أسماء الآلات في البرومت الابتدائي، معالجات مجهر الفونيمات `0.65x` `NC102`، وتوقيع `Part.thought_signature`)**، مرتبطة في إصدار **`V81.0`** بخمسة جسور إنتاجية كاملة:
1. **جسر المكساج `SoundCraft (v0.21.0+)` عبر MCP وCLI** (`.mcp/soundcraft_mcp_config.json` + `scripts/soundcraft_bridge.py`).
2. **أتمتة خط أنابيب `Lyria 4` المباشر وحلقة الإصلاح التلقائي (`Auto-Healing Loop`)** (`--execute-lyria4-pipeline`).
3. **مجهر الفونيمات التلقائي `0.65x` (`FFmpeg atempo=0.65`) وتحليل منحنى المقام الشرقي `24-EDO` (`Parselmouth` / `Librosa`)**.
4. **عزل المراجع الصوتية الآمن عبر `Demucs` (GPU CUDA / CPU)** لإنتاج `Guide Stem` خالٍ `100%` من الغناء البشري قبل الرفع (`--extract-safe-guide`).
5. **جسر الإخراج المرئي والتشكيل الزمني (`FilmCraft` / `FFmpeg`)** لتصدير ملفات `SRT` و`JSON` المشكّلة مع وقفات النطق ومعاينة الفيديو (`--export-timed-lyrics` و`--render-lyric-preview`).
6. **ملحق الريمكس الوقور، الدمج المقامي، وضبط العزاء الخارجي (`V81.0 Extension`):**
   - **تحديث التسجيل الأرشيفي (`--remix-archive-vocal`):** عزل صوت الرادود (`Demucs`)، استخراج قرار المقام `24-EDO` والـ `BPM` تلقائياً (`Parselmouth`/`Librosa`)، توليد حمولة خلفية `Lyria 4` آلية وقورة (`Instrumental only, no vocals`, `periodicity < 0.54`)، مطابقة الصدى (`Reverb Matching`)، وتصدير جلسة `SoundCraft` على `-14 LUFS`.
   - **دمج طورين بسلاسة (`--mashup-atwar`):** فحص التوافق المقامي عبر `six_pillar_evaluator.py` مع تحذير واقتراح `Pitch Shift` بحد أقصى `±1 semitone`، وبناء جسر قرار مقامي (`Maqam Drone` + تلاشي صدى المقطع الأول) بمدة `--bridge-duration` مع أتمتة دخول اللطم والكورس في `SoundCraft`.
   - **ضبط العزاء والمواكب الخارجية (`--restore-outdoor-majlis`):** مرشح رياح وضجيج (`HPF 80 Hz`)، فصل الموكب (`latmiya | zanjeel | shor`)، ترويض رنين السماعات الخارجية (`2.2–4.5 kHz`)، موازن ديناميكي (`Vocal Rider`)، وموازنة `Vocal-to-Crowd` بصدى استوديوي نظيف على `-14 LUFS` و`-1.0 dBTP`.

---

## 1. الأجناس الصوتية الخمسة المُعايرة (`--build-sacred-package`)

| الجنس الصوتي | محددات الـ CLI المعتمدة | الهوية الصوتية والمقامية وبوابات المعايرة في `V81.0` (`Lyria 4`) |
| :--- | :--- | :--- |
| **1. اللطمية المجلسية التقليدية** | `--genre latmiya --latmiya-style traditional_majlis` | أكابيلا صوتية بشرية خالصة `100%` (رادود باريتون + ردّادة متزامنة في `[Chorus]` + آهات بشرية خافتة) مع لطم صدري مكتوم باليد `< 360 Hz` (`54–140 BPM`). تقفل `Custom Instructions` الخالصة وتفرض بوابة صفر آلات موسيقية. |
| **2. اللطمية الاستوديوية الحديثة** | `--genre latmiya --latmiya-style modern_studio` | لطم صدري عميق باليد/الاستوديو (`56–76 BPM` على `Kurd / Nahawand / Saba Zamzam / Lami`) مع مرافقة موسيقية حزينة وقورة وخلفية جوّية دافئة (`NC96`-آمنة مع نواهي الأسلوب والإيقاع الراقص). تحمي الآلات الوترية والنفخية الوقورة مع حظر إيقاعات البوب/السنيير (`periodicity >= 0.54` أو `LRA < 5.27`). |
| **3. النعي الحسيني المنبري الحر** | `--genre nai` | أداء فردي شجي مرسل حرّ الوزن (`tempo_mode: free_rubato`, `bpm: null` بدون أي رمز رقمي صفري) على `Saba / Lami / Bayati / Husseini / Sikah` مع سقف `>= 48s` (`6s` ونّة مغلقة + الأبيات + `10s` همهمة متلاشية `NC89`) وفحص الأشكال الخمسة: **الأبوذية، الدارمي، الميمر، الزهيري، والفائزي (`--validate-faizi`)**. |
| **4. التواشيح والابتهالات والموشحات** | `--genre tawashih \| ibtihalat \| muwashah` | فصحى تراثية خالصة بجدار حماية القاف الفصيحة (`[q]` `NC66`) ومخارج التجويد (`--audit-orthoepy`)، بتجاوب المنشد مع البطانة (`68–84 BPM`) أو الإرسال الحرّ (`Ibtihalat >= 48s`, `bpm: null`). |
| **5. الإنشاد الإسلامي والمواليد والزفات** | `--genre nasheed --nasheed-style accompanied\|acapella` (و`mawlid\|jalwat\|zafah\|operetta`) | فصل صارم بين **النشيد المصحوب بمرافقة وقورة ودف إطاري (`accompanied`)** و**النشيد الأكابيلا الخالص (`acapella`)** (`78–112 BPM`) بصفر تسرب من لطم الصدر أو نبرة الرثاء. |

---

## 2. إعداد خادم `SoundCraft MCP (v0.21.0+)` ومتغيرات البيئة (`.env`)

### أ) متغيرات البيئة المحلية (`.env` — مضاف إلى `.gitignore` ولا يُرفع أبداً إلى GitHub)
أنشئ ملف `.env` محلياً في جذر المستودع دون كتابة أي مفاتيح أو مسارات شخصية في الملفات المتعقّبة:

```dotenv
GEMINI_API_KEY=your_gemini_api_key_here
SOUNDCRAFT_WORKSPACE_DIR=./scratch/soundcraft
SOUNDCRAFT_TARGET_LUFS=-14.0
```

### ب) ربط خادم `SoundCraft MCP` مع Antigravity
يحتوي ملف [`.mcp/soundcraft_mcp_config.json`](./.mcp/soundcraft_mcp_config.json) على القالب الجاهز لربط كل من خادم `@craft-ai/mcp-server` (`--app soundcraft`) وأداة `soundcraft-cli` مع Antigravity عبر النقل المحلي (`Stdio`) بدقة `48000 Hz`:
- انسخ الكتلة المطلوبة من `mcpServers` داخل ملف إعداد MCP المحلي لديك مع إبقاء المسارات نسبية (`./scratch/soundcraft`) أو عبر متغيرات البيئة.
- يُصدّر الأمر `--export-soundcraft-session` ملف جلسة JSON كاملة تحتوي على القنوات التجميعية الأربع (`bus_radood_lead`, `bus_raddada_choir`, `bus_latm_percussion`, `bus_solemn_bed`)، وأتمتة `Bus-send Pan & Mute` للانتقال من النعي/الموال إلى النزلة، وإعداد `Master Limiter` (`-14 / -16 / -18 / -23 LUFS` و`-1.0 dBTP`)، وحزمة أوامر `artcraft` MCP `batch` الجاهزة للتنفيذ.

### ج) الاعتماديات والأدوات الخارجية
- **الاعتماديات الأساسية في `requirements.txt`:** `numpy`, `scipy`, `praat-parselmouth`, `librosa`, `pylint`, `pytest`, `pytest-cov` (استيراد `parselmouth` و`librosa` مرن عبر `try/except` حتى لا تنكسر البيئة إن لم تُثبتا بعد).
- **أدوات النظام والـ GPU الاختيارية:**
  - `ffmpeg` و`ffprobe`: لتشغيل مجهر الفونيمات `0.65x` ومعاينة الفيديو `--render-lyric-preview` وفحص الصوت المضغوط.
  - `demucs` (+ `torch` مع CUDA لتسريع البطاقة الرسومية): لتشغيل العزل الآمن `--extract-safe-guide` وحذف مسار `vocals` كلياً.
  - `soundcraft-cli` أو `@craft-ai/mcp-server`: لتنفيذ جلسات `SoundCraft v0.21.0+` محلياً.

---

## 3. التسلسل التنفيذي الموحّد ذو المراحل الخمس (`V81.0`)

1. **الخطوة 0 (`0` رصيد) — التهيئة + مرجع المقام الآمن `48 kHz`:**
   - تهيئة الجلسة (`--build-session-bootstrap`) وقفل التعليمات المخصصة مع `Memories = OFF`.
   - توليد مرجع مقامي `48 kHz` بلا صوت بشري (`--export-lyria4-guide-stem`) أو عزل مرجع صوتي عبر `Demucs` (`--extract-safe-guide`) مع حذف `vocals.wav` وفحص `validate_instrumental_audio_reference` (`3s–307s`).
2. **الخطوة 1 — تدقيق المخارج والعروض والتاريخ (`0` رصيد):**
   - تشغيل `--audit-makharij`، `--audit-iraqi-preflight`، `--audit-phonotactics`، `--audit-orthoepy`، `--verify-history`، و`--check-orchestration`.
3. **الخطوة 2 — التنفيذ الآلي لـ `Lyria 4` وحلقة الإصلاح (`--execute-lyria4-pipeline`):**
   - يقفل الخطوة 0 في `scratch/session_state.json`، ويرسل الطلب إلى `Interactions API` (`Api-Revision: 2026-05-20`, `store: true`) أو `generateContent` (`AUDIO_WAV` + `Part.thought_signature`)، ويستخرج ملف `48 kHz` في `scratch/`، وعند فشل الركائز الست يطلق حلقة `Auto-Healing` تلقائياً (`stem_remove` للآلات الدخيلة أو `lyric_inpaint` بترتيب تنازلي `Back-to-Front` بنوافذ `>= 10s`).
4. **الخطوة 3 — مجهر الفونيمات `0.65x` ومنحنى `Parselmouth 24-EDO` والتقييم السداسي:**
   - يولّد `--audit-six-pillars` تلقائياً نسخة `_microscope_0.65x.wav` في `scratch/microscope/` ويستخرج منحنى `F0` عبر `Parselmouth` (أو `librosa` / البديل الطيفي) للتحقق من أرباع التون (`24-EDO`) ضد انزلاق `12-TET`.
5. **الخطوة 4 — الماسترينغ `48 kHz` وجسرا `SoundCraft` و`FilmCraft`:**
   - تشغيل `karbalaei_studio_master` / `vocal_pure_master` (`48 kHz`، `EBU R128`)، ثم تصدير جلسة `SoundCraft` (`--export-soundcraft-session`) وتصدير ملفات `SRT` و`JSON` بالتشكيل الكامل ووسوم الوقفات (`--export-timed-lyrics`) وفيديو المعاينة (`--render-lyric-preview`).

---

## 4. دليل الأوامر القياسية (`Unified CLI Reference — V81.0`)

```bash
# 0. التهيئة + مراجع 48 kHz الآمنة (توليد أو عزل Demucs)
python scripts/hussaini_dsp_montage.py --build-session-bootstrap track_a --dialect iraqi --maqam-drone saba_zamzam --bpm 58
python scripts/hussaini_dsp_montage.py --export-lyria4-guide-stem scratch/guide_modern_48k.wav --genre latmiya --latmiya-style modern_studio --maqam-drone kurd --bpm 60 --guide-duration 24
python scripts/hussaini_dsp_montage.py --extract-safe-guide reference_audio.wav --output scratch/safe_guide_48k.wav

# 1. حزم الأجناس الخمسة والتنفيذ الآلي عبر Lyria 4 API v1beta
python scripts/hussaini_dsp_montage.py --build-sacred-package "<نص القصيدة>" --genre latmiya --latmiya-style modern_studio --dialect iraqi --maqam-drone kurd
python scripts/hussaini_dsp_montage.py --execute-lyria4-pipeline "<نص القصيدة>" --genre latmiya --latmiya-style traditional_majlis --lyria4-api-mode interactions --pipeline-dry-run

# 2. مجهر الفونيمات 0.65x + منحنى Parselmouth 24-EDO + التقييم السداسي
python scripts/hussaini_dsp_montage.py --render-microscope-065x scratch/take_48k.wav
python scripts/hussaini_dsp_montage.py --extract-pitch-contour scratch/take_48k.wav --maqam-drone saba
python scripts/hussaini_dsp_montage.py --audit-six-pillars scratch/take_48k.wav --genre latmiya --latmiya-style modern_studio --maqam-drone kurd --bpm 60

# 3. الماسترينغ 48 kHz + جلسة SoundCraft MCP + التشكيل الزمني وفيديو المعاينة
python scripts/hussaini_dsp_montage.py --input scratch/take_48k.wav --output scratch/master_48k.wav --mode karbalaei_studio_master --replace-ai-percussion --vocal-stacking --tame-lyria-harshness --bpm 58 --platform-target streaming
python scripts/hussaini_dsp_montage.py --export-soundcraft-session scratch/master_48k.wav --genre latmiya --latmiya-style modern_studio --platform-target streaming
python scripts/hussaini_dsp_montage.py --export-timed-lyrics "<نص القصيدة>" --input scratch/master_48k.wav --dialect iraqi
python scripts/hussaini_dsp_montage.py --render-lyric-preview scratch/master_48k.wav --poem-text "<نص القصيدة>" --dialect iraqi

# 4. ملحق الريمكس الوقور والدمج المقامي وضبط العزاء الخارجي (V81.0 Extension)
python scripts/hussaini_dsp_montage.py --remix-archive-vocal archive_input.wav --maqam-drone saba --style modern_studio --output scratch/remixed_48k.wav
python scripts/hussaini_dsp_montage.py --mashup-atwar part1_nai.wav part2_nazla.wav --bridge-duration 4.0 --output scratch/mashup_48k.wav
python scripts/hussaini_dsp_montage.py --restore-outdoor-majlis outdoor_raw.wav --procession-type zanjeel --output scratch/restored_48k.wav
```

---

## 5. الهيكل المعماري لمستودع المهارة (`V81.0 LYRIA4-UNIFIED`)

```text
hussaini-production-studio/
├── SKILL.md                                         # موجّه المهارة (<= 10.5 KB — YAML قياسي + الخطوات 0..4)
├── VERSION                                          # مصدر الحقيقة للإصدار (V81.0 LYRIA4-UNIFIED)
├── README.md                                        # الدليل التشغيلي الموحّد وإعداد MCP و.env
├── requirements.txt                                 # الاعتماديات (numpy, scipy, praat-parselmouth, librosa, pylint, pytest)
├── .mcp/
│   └── soundcraft_mcp_config.json                   # إعداد خادم SoundCraft v0.21.0+ MCP وsoundcraft-cli
├── .github/workflows/ci.yml                         # خط التحقق الآلي (Python 3.10 / 3.11 / 3.12)
├── scripts/
│   ├── __init__.py                                  # قراءة VERSION الموحّدة
│   ├── lyria4_contracts.py                          # عقود v1beta، منفّذ خط الأنابيب الآلي، وحلقة Auto-Healing
│   ├── sacred_genres.py                             # معايرة الأجناس الخمسة وخطة Song Plan والـ 19 بصمة
│   ├── arabic_makharij.py                           # المخارج، مقاييس النعي الخمسة، وتصدير SRT/JSON ومعاينة FFmpeg
│   ├── dsp_mastering.py                             # معالجة 48 kHz، جسر عزل Demucs الآمن، 21 وضع DSP، EBU R128
│   ├── six_pillar_evaluator.py                      # التقييم السداسي، مجهر 0.65x التلقائي، ومنحنى Parselmouth 24-EDO
│   ├── soundcraft_bridge.py                         # جسر SoundCraft v0.21.0+ (4 Buses، Pan/Mute Automation، Limiter)
│   └── hussaini_dsp_montage.py                      # الواجهة الموحدة للـ CLI والـ Python API
├── references/                                      # الدستور الموحّد، الموسوعات، المدونة (175)، والوحدات (01..05)
└── tests/
    └── test_hussaini_modules.py                     # اختبارات الوحدات والتكامل والخصوصية (>= 75% تغطية)
```
