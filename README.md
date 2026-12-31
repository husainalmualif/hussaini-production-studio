# استوديو الإنتاج الحسيني والإسلامي الشامل — Hussaini Production Studio (`V83.0 HUSSEINI-MASTERY-ARCHITECTURE`)

منظومة هندسية متكاملة ومُعايرة حصرياً لمحرك **`Google DeepMind Lyria 4` (`lyria-4`, `v1beta`, `Api-Revision: 2026-05-20` — صوت `48 kHz` ستيريو `PCM16 / 32-bit float WAV`، خطة `Song Plan` حتى `5:00` / `307s`، سيادة الجودة المطلقة `NC108`، وبوابة حفظ المدى الديناميكي `LRA 6.0–11.5 LU` `NC109`)**، مرتبطة في إصدار **`V83.0`** بسبعة جسور إنتاجية متكاملة ومعمارية الإتقان الحسيني رباعية الطبقات:
1. **المعمارية المعرفية رباعية الطبقات وخريطة `MaqamWorld` (`references/modules/06_husseini_4layer_ontology_and_8stage_mix.md`):** توزيع صوتي وهندسي صارم للطبقات الأربع (الرادود المنفرد مركزياً، الردّادة المتزامنة، إيقاع اللطم العضوي `< 360 Hz`، والخلفية المقامية/الأوركسترالية الوقورة)، مع خريطة الأجناس والغمّاز والانتقالات المقامية الموثّقة (`--maqam-modulation-guide`) وبوابة `NC96` المُضبوطة حسب الجنس.
2. **موجّه قرار الجودة خماسي المسارات (`scripts/surgical_rescue_router.py` — `NC106/NC108`):** يختار الأداة الأعلى جودة فنياً وهندسياً لكل عيب بلا ترقيعات رخيصة: محرر `flowmusic.app` للكلمات والمخارج، **`GPU Demucs (htdemucs_ft)`** لعزل الآلات المتسربة وحصاد عينات اللطم العضوي، **`SoundCraft v0.21.0+`** لسلسلة الـ 8 مراحل `32-bit float`، **`LoopCraft`** لبرمجة الإيقاعات العضوية، وأداة التطعيم الدقيق للمرساة (`--surgical-chorus-transplant`).
3. **جسر محطة المكساج `SoundCraft (v0.21.0+)` ثماني المراحل (`32-bit float`, `CLAP`/`VST3`/`AU`, `LRA`-آمن)** عبر `soundcraft-cli` (`--execute-soundcraft`) وخادم `artcraft` MCP (`.mcp/soundcraft_mcp_config.json` + `scripts/soundcraft_bridge.py`) مع `mix.trim` للـ Gain Staging وباص صدى الحرم المعزول ومحدّد سقف ذروة شفاف (`-1.0 dBTP`) يمنع سحق المدى الديناميكي.
4. **جسر الإيقاعات العضوية `LoopCraft` (`96 PPQ`, `10` أنماط، `32-bit float`) + حاصد عينات اللطم عبر GPU (`--harvest-organic-percussion-kit`):** استخلاص ضربات لطم صدري ودمام عضوية متعددة الشدة (`Crest 10–13 dB`) من المراجع الصوتية بعزل `Demucs` وربطها مباشرة في `LoopCraft` عبر `--samples-dir` (بما فيها أنماط `faizi_3_4` و`muwashah_4_4`).
5. **أتمتة خط أنابيب `Lyria 4` المباشر وحلقة الإصلاح التلقائي (`Auto-Healing Loop`)** (`--execute-lyria4-pipeline`).
6. **مجهر الفونيمات التلقائي `0.65x` (`FFmpeg atempo=0.65`) + منحنى المقام الشرقي `24-EDO` (`Praat Parselmouth` / `Librosa`) + بوابة `anti_brickwall_lra_gate`** (`--audit-six-pillars`).
7. **جسر الإخراج المرئي السينمائي (`FilmCraft` `24fps` / `180°` شاتر / لقطات `3.5–6.0s` / `FFmpeg`)** (`--export-timed-lyrics` و`--render-lyric-preview`) + **ملحقات الريمكس الأرشيفي والدمج المقامي وضبط العزاء الخارجي** (`--remix-archive-vocal`, `--mashup-atwar`, `--restore-outdoor-majlis`).

---

## 1. مصفوفة قرار الجودة خماسية المسارات (`NC106` & `NC108`)

يختار الاستوديو الأداة الأعلى إتقاناً لكل مرحلة بناءً على فحص `1.0x`/`0.65x` وتقرير `--audit-six-pillars`:

| المسار الاحترافي | نطاق الاختصاص الهندسي والفني | الأداة المعتمدة | الأمر القياسي |
| :--- | :--- | :--- | :--- |
| **1. الكلمات ومخارج الحروف والأداء المغنّى** | خطأ لفظ كلمة، مخرج حرف، سطر محذوف، تداخل كورس بلا مرساة نظيفة | **`https://www.flowmusic.app/`** (`Lyria 4` `Open in editor Beta` / `Back-to-Front lyric_inpaint`) | `--route-surgical-rescue` / `--plan-lyria4-edit` |
| **2. العزل العصبي وحصاد العينات العضوية** | عزل آلة متسربة من مسار `other` فقط دون خنق الرادود أو اللطم، أو استخلاص عينات لطم صدري ودمام حقيقية | **`GPU Demucs (htdemucs_ft)`** (`PyTorch CUDA`) | `--extract-safe-guide` / `--harvest-organic-percussion-kit` |
| **3. المكساج ثماني المراحل و`32-bit float` و`LRA`** | Gain Staging، قص طين `290 Hz`، ترويض حدة `3.1 kHz`، ضغط تسلسلي، De-Esser، باص صدى الحرم، وسقف `-1.0 dBTP` مع حفظ **`LRA 6.0–11.5 LU`** | **`SoundCraft v0.21.0+`** (`soundcraft-cli script` + `artcraft` MCP `soundcraft`) | `--execute-soundcraft` / `--export-soundcraft-session` |
| **4. الإيقاعات والأنماط الحسينية والإنشادية** | 10 أنماط (`traditional_majlis`, `modern_studio`, `faizi_3_4`, `bahrani_thulathi`, `mawkib_fazzaiya`, `zanjeel`, `shoor`, `bandari_6_8`, `muwashah_4_4`, `nasheed_daf`) بعينات عضوية | **`LoopCraft`** (`96 PPQ`, `.loopscript`, `.loopproj`, `48 kHz / 32-bit float WAV`) | `--build-loopcraft-rhythm <style> --samples-dir <kit>` |
| **5. تطعيم مرساة الكورس المتطابقة بالطور** | نسخ مستهل جماعي نظيف 100% فوق تكرار مشوّش بالكانون داخل نفس التسجيل بمحاذاة طور `NCC` | **محرّك التطعيم الدقيق** (`transplant_clean_chorus_anchor`) | `--surgical-chorus-transplant` |

---

## 2. الأجناس الصوتية الخمسة المُعايرة (`--build-sacred-package`)

| الجنس الصوتي | محددات الـ CLI المعتمدة | الهوية الصوتية والمقامية وبوابات المعايرة في `V83.0` (`Lyria 4`) |
| :--- | :--- | :--- |
| **1. اللطمية المجلسية التقليدية** | `--genre latmiya --latmiya-style traditional_majlis` | أكابيلا صوتية بشرية خالصة `100%` + لطم صدري مكتوم باليد `< 360 Hz` (`54–140 BPM`). حظر كامل لجميع الآلات (`NC96` صارم) مع مرجع لطم `< 180 Hz` خالٍ من الدرون. |
| **2. اللطمية الاستوديوية الحديثة** | `--genre latmiya --latmiya-style modern_studio` | لطم صدري عضوي (`56–76 BPM` على `Kurd / Nahawand / Saba Zamzam / Lami`) + مرافقة وقورة (`legato cello`, `mournful breathy ney`, `dark harmonic bed`) مع `NC96` مضبوط يحظر آلات اللهو والبوب (`BANNED_POP_LAHWI_TOKENS`) ويسمح بعائلات الوقار الست. |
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
- يستخدم `--export-soundcraft-session` و`--execute-soundcraft` أوامر محرك `SoundCraft v0.21.0` الحقيقية مع معاملات دقيقة (`mix.trim`, `eq_7band`, `compressor`, `de_esser`, `bus_shrine_reverb` المعزول دون مضاعفة الإشارة الجافة، و`maximizer` شفاف `threshold=0.0, ceiling=-1.0`) لحفظ مشروع `.scraft` وتصدير ماستر حقيقي بدقة **`32-bit float WAV (48 kHz)`** بمدى ديناميكي حي (`LRA 6.0–11.5 LU`).

---

## 4. دليل الأوامر القياسية (`Unified CLI Reference — V83.0`)

```bash
# 0. فحص الأدوات والعتاد (GPU/Demucs/Parselmouth/SoundCraft) + خريطة المقامات + الموجّه خماسي المسارات
python scripts/hussaini_dsp_montage.py --probe-audio-toolchain
python scripts/hussaini_dsp_montage.py --maqam-modulation-guide saba
python scripts/hussaini_dsp_montage.py --route-surgical-rescue --ear-defects-json scratch/defects.json --maqam-drone lami --bpm 58

# 1. التهيئة + مراجع 48 kHz الآمنة (توليد Guide Stem أو عزل Demucs GPU)
python scripts/hussaini_dsp_montage.py --build-session-bootstrap track_a --dialect iraqi --maqam-drone saba_zamzam --bpm 58
python scripts/hussaini_dsp_montage.py --export-lyria4-guide-stem scratch/guide_trad_48k.wav --genre latmiya --latmiya-style traditional_majlis --maqam-drone saba_zamzam --bpm 58 --guide-duration 24
python scripts/hussaini_dsp_montage.py --extract-safe-guide reference_audio.wav --output scratch/safe_guide_48k.wav

# 2. حزم الأجناس الخمسة والتنفيذ الآلي عبر Lyria 4 API v1beta
python scripts/hussaini_dsp_montage.py --build-sacred-package "<نص القصيدة>" --genre latmiya --latmiya-style modern_studio --dialect iraqi --maqam-drone lami
python scripts/hussaini_dsp_montage.py --execute-lyria4-pipeline "<نص القصيدة>" --genre latmiya --latmiya-style traditional_majlis --pipeline-dry-run

# 3. مجهر الفونيمات 0.65x + منحنى Parselmouth 24-EDO + التقييم السداسي وبوابة LRA
python scripts/hussaini_dsp_montage.py --audit-six-pillars scratch/take_48k.wav --genre latmiya --latmiya-style modern_studio --maqam-drone lami --bpm 58 --scratch-dir scratch/microscope
python scripts/hussaini_dsp_montage.py --render-microscope-065x scratch/take_48k.wav --scratch-dir scratch/microscope
python scripts/hussaini_dsp_montage.py --extract-pitch-contour scratch/take_48k.wav --maqam-drone saba

# 4. حصاد عينات اللطم العضوية عبر GPU + LoopCraft 96-PPQ + التنفيذ الرأسي لـ SoundCraft 32-bit float (8 مراحل)
python scripts/hussaini_dsp_montage.py --harvest-organic-percussion-kit reference_majlis.wav --scratch-dir scratch/organic_kit
python scripts/hussaini_dsp_montage.py --build-loopcraft-rhythm faizi_3_4 --bpm 66 --bars 8 --samples-dir scratch/organic_kit --bit-depth 32f --scratch-dir scratch/loopcraft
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

## 5. الهيكل المعماري لمستودع المهارة (`V83.0 HUSSEINI-MASTERY-ARCHITECTURE`)

```text
hussaini-production-studio/
├── SKILL.md                                         # موجّه المهارة (<= 10.5 KB — YAML قياسي + المعمارية + الخطوات 0..4)
├── VERSION                                          # مصدر الحقيقة للإصدار (V83.0 HUSSEINI-MASTERY-ARCHITECTURE)
├── README.md                                        # الدليل التشغيلي الموحّد ومصفوفة الجودة خماسية المسارات وإعداد MCP و.env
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
│   ├── six_pillar_evaluator.py                      # التقييم السداسي، مجهر 0.65x، منحنى Parselmouth 24-EDO، وبوابة anti_brickwall_lra_gate
│   ├── soundcraft_bridge.py                         # جسر SoundCraft v0.21.0+ الحقيقي ثماني المراحل (32-bit float، LRA-آمن، CLAP/VST3/AU)
│   ├── loopcraft_bridge.py                          # جسر LoopCraft (96 PPQ، 10 أنماط لطم ودف، ربط العينات العضوية و32f WAV)
│   ├── surgical_rescue_router.py                    # موجّه قرار الجودة خماسي المسارات وأدوات التطعيم والتدقيق
│   └── hussaini_dsp_montage.py                      # الواجهة الموحدة للـ CLI والـ Python API
├── references/                                      # الدستور الموحّد، الموسوعات، المدونة (175)، والوحدات (01..06)
└── tests/
    └── test_hussaini_modules.py                     # اختبارات الوحدات والتكامل وسيادة الجودة والخصوصية (>= 75% تغطية)
```
