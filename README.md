# استوديو الإنتاج الحسيني والإسلامي الشامل — Hussaini Production Studio (`V82.0 LYRIA4-SURGICAL-CRAFT`)

منظومة هندسية متكاملة ومُعايرة حصرياً لمحرك **`Google DeepMind Lyria 4` (`lyria-4`, `v1beta`, `Api-Revision: 2026-05-20` — صوت `48 kHz` ستيريو `PCM16/32-bit float WAV`، خطة `Song Plan` حتى `5:00` / `307s`، التزام `NC96`، معالجات مجهر الفونيمات `0.65x` `NC102`، وقانون الإنقاذ الجراحي رباعي المسارات `NC106/NC107`)**، مرتبطة في إصدار **`V82.0`** بسبعة جسور إنتاجية متكاملة:
1. **الموجّه الجراحي الذكي رباعي المسارات + أدوات «الخروج من الصندوق» (`scripts/surgical_rescue_router.py` — `NC106/NC107`):** يفصل بصرامة بين عيوب الكلمات والمخارج (حصراً لـ `flowmusic.app`) وبين العيوب الصوتية والإيقاعية والمكساج (صفر رصيد محلياً)، مع ابتكار أدوات قابلة لإعادة الاستخدام (`--surgical-chorus-transplant` و`--surgical-interlude-attenuator`).
2. **جسر محطة المكساج `SoundCraft (v0.21.0+)` الحقيقي (`485` أمراً، `32-bit float`, `CLAP`/`VST3`/`AU`, `LUFS`)** عبر `soundcraft-cli` (التنفيذ الرأسي الآلي `--execute-soundcraft`) وخادم `artcraft` MCP (`.mcp/soundcraft_mcp_config.json` + `scripts/soundcraft_bridge.py`).
3. **جسر صناعة الإيقاعات والحلقات `LoopCraft` (`storytold/loopcraft`, `96 PPQ`, `.loopscript`/`.loopproj`, `32-bit float`)** (`scripts/loopcraft_bridge.py` + `--build-loopcraft-rhythm`) لبرمجة أنماط اللطم الصدري والمواكب والزنجيل والبحراني `3/4` والبندري `6/8` والشور ودف النشيد الإسلامي الوقور.
4. **أتمتة خط أنابيب `Lyria 4` المباشر وحلقة الإصلاح التلقائي (`Auto-Healing Loop`)** (`--execute-lyria4-pipeline`).
5. **مجهر الفونيمات التلقائي `0.65x` (`FFmpeg atempo=0.65`) وتحليل منحنى المقام الشرقي `24-EDO` (`Parselmouth` / `Librosa`)** مع عزل مخرجات `scratch/` داخل دليل العمل الجاري (دون تلويث مجلد المهارة).
6. **عزل المراجع الصوتية الآمن عبر `Demucs` (GPU CUDA / CPU)** لإنتاج `Guide Stem` خالٍ `100%` من الغناء البشري قبل الرفع (`--extract-safe-guide`).
7. **جسر الإخراج المرئي والتشكيل الزمني (`FilmCraft` / `FFmpeg`)** (`--export-timed-lyrics` و`--render-lyric-preview`) + **ملحق الريمكس الأرشيفي والدمج المقامي وضبط العزاء الخارجي** (`--remix-archive-vocal`, `--mashup-atwar`, `--restore-outdoor-majlis`).

---

## 1. مصفوفة قرار الإنقاذ الجراحي رباعي المسارات (`NC106` & `NC107`)

قبل صرف أي رصيد على التعديل، يشغّل الاستوديو `--probe-audio-toolchain` ثم `--route-surgical-rescue` لتحديد الأداة المثلى منطقياً:

| المسار الجراحي | نوع العيب المكتشف | الأداة الحصرية المعتمدة | الكلفة / الرصيد | الأمر القياسي |
| :--- | :--- | :--- | :--- | :--- |
| **1. الكلمات ومخارج الحروف والأداء المغنّى** | خطأ لفظ كلمة، مخرج حرف، سطر محذوف، تداخل كورس بلا مرساة نظيفة | **`https://www.flowmusic.app/`** (`Lyria 4` `Open in editor Beta` / `Add comment` / `Back-to-Front lyric_inpaint`) | `\$0.10` / جولة | `--route-surgical-rescue` / `--plan-lyria4-edit` |
| **2. عزل السنيير/الآلات والمكساج والباصات والأتمتة** | سنيير دخيل، آلة متسربة، حدّة `2.4–3.8 kHz`، موازنة `4-Bus`، استضافة `CLAP`/`VST3`/`AU`، تصدير `32-bit float` و`LUFS` | **`SoundCraft v0.21.0+`** (`soundcraft-cli script` + `artcraft` MCP `soundcraft` — `485` أمراً حقيقياً) | **صفر رصيد (`\$0.00`)** | `--execute-soundcraft` / `--export-soundcraft-session` |
| **3. صناعة أو استبدال الإيقاعات والحلقات** | لطم ضعيف، إعادة توزيع إيقاع موكب/زنجيل/بحراني/شور/بندري، أو دف نشيد وقور | **`LoopCraft`** (`96 PPQ`, `24-tick` step, `.loopscript`, `.loopproj`, `48 kHz / 32-bit float WAV`) | **صفر رصيد (`\$0.00`)** | `--build-loopcraft-rhythm <style>` |
| **4. الخروج من الصندوق (`Out-of-the-Box`)** | تداخل كانون متأخر في `[Chorus]` مع وجود `[Chorus]` نظيف، أو فاصل عزفي متسرب بلا غناء | **أدوات جراحية مبتكرة قابلة لإعادة الاستخدام** (`transplant_clean_chorus_anchor` و`attenuate_unwanted_melodic_interlude`) | **صفر رصيد (`\$0.00`)** | `--surgical-chorus-transplant` / `--surgical-interlude-attenuator` |

---

## 2. الأجناس الصوتية الخمسة المُعايرة (`--build-sacred-package`)

| الجنس الصوتي | محددات الـ CLI المعتمدة | الهوية الصوتية والمقامية وبوابات المعايرة في `V82.0` (`Lyria 4`) |
| :--- | :--- | :--- |
| **1. اللطمية المجلسية التقليدية** | `--genre latmiya --latmiya-style traditional_majlis` | أكابيلا صوتية بشرية خالصة `100%` + لطم صدري مكتوم باليد `< 360 Hz` (`54–140 BPM`). يضبط مرجع الدليل الصوتي `--export-lyria4-guide-stem` بصفر درون لحني (لطم `< 180 Hz` فقط) لمنع استدراج آلات نفخ/عزف متسربة. |
| **2. اللطمية الاستوديوية الحديثة** | `--genre latmiya --latmiya-style modern_studio` | لطم صدري عميق (`56–76 BPM` على `Kurd / Nahawand / Saba Zamzam / Lami`) + مرافقة حزينة وقورة (`NC96`-آمنة) مع حماية ضد الفيتو الكاذب عند رصد ضعف الإيقاع (`2x BPM`) عندما يكون سنيير البوب منعدماً (`periodicity < 0.36`). |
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
- يستخدم `--export-soundcraft-session` و`--execute-soundcraft` أوامر محرك `SoundCraft v0.21.0` الحقيقية (`session.new`, `setup.session {"bit_depth":"32f"}`, `mix.new_bus`, `track.new`, `file.import_audio`, `mix.insert` بأسماء الإضافات الفعلية `eq_7band`, `de_esser`, `compressor`, `maximizer`, `channel_strip`, `room_reverb` أو أي إضافة `CLAP`/`VST3`/`AU`, `mix.send`, `automation.set_point`, `session.save`, `file.bounce_mix`).
- عند وجود `soundcraft-cli` مثبّتاً محلياً، يُنفّذ `--execute-soundcraft` ملف `.scscript` رأسياً بلا واجهة (`soundcraft-cli script <file.scscript> --inspect --compact`) ليحفظ مشروع `.scraft` ويصدر ملف ماستر حقيقي بدقة **`32-bit float WAV (48 kHz)`**.

---

## 4. دليل الأوامر القياسية (`Unified CLI Reference — V82.0`)

```bash
# 0. فحص الأدوات المثبّتة والتوجيه الجراحي الذكي رباعي المسارات (NC106/NC107)
python scripts/hussaini_dsp_montage.py --probe-audio-toolchain
python scripts/hussaini_dsp_montage.py --route-surgical-rescue --ear-defects-json scratch/defects.json --maqam-drone lami --bpm 58

# 1. التهيئة + مراجع 48 kHz الآمنة (توليد Guide Stem أو عزل Demucs)
python scripts/hussaini_dsp_montage.py --build-session-bootstrap track_a --dialect iraqi --maqam-drone saba_zamzam --bpm 58
python scripts/hussaini_dsp_montage.py --export-lyria4-guide-stem scratch/guide_trad_48k.wav --genre latmiya --latmiya-style traditional_majlis --maqam-drone saba_zamzam --bpm 58 --guide-duration 24
python scripts/hussaini_dsp_montage.py --extract-safe-guide reference_audio.wav --output scratch/safe_guide_48k.wav

# 2. حزم الأجناس الخمسة والتنفيذ الآلي عبر Lyria 4 API v1beta
python scripts/hussaini_dsp_montage.py --build-sacred-package "<نص القصيدة>" --genre latmiya --latmiya-style modern_studio --dialect iraqi --maqam-drone lami
python scripts/hussaini_dsp_montage.py --execute-lyria4-pipeline "<نص القصيدة>" --genre latmiya --latmiya-style traditional_majlis --pipeline-dry-run

# 3. مجهر الفونيمات 0.65x + منحنى Parselmouth 24-EDO + التقييم السداسي
python scripts/hussaini_dsp_montage.py --audit-six-pillars scratch/take_48k.wav --genre latmiya --latmiya-style modern_studio --maqam-drone lami --bpm 58 --scratch-dir scratch/microscope
python scripts/hussaini_dsp_montage.py --render-microscope-065x scratch/take_48k.wav --scratch-dir scratch/microscope
python scripts/hussaini_dsp_montage.py --extract-pitch-contour scratch/take_48k.wav --maqam-drone saba

# 4. أدوات الخروج من الصندوق (0 رصيد) + LoopCraft 96-PPQ + التنفيذ الرأسي لـ SoundCraft 32-bit float
python scripts/hussaini_dsp_montage.py --surgical-chorus-transplant scratch/master_48k.wav --anchor-window 18.0 51.5 --target-windows 85.5:119.5,191.5:228.0 --output scratch/rescued_32f.wav --bit-depth 32f
python scripts/hussaini_dsp_montage.py --surgical-interlude-attenuator scratch/master_48k.wav --interlude-windows 113.0:129.0 --attenuation-db -18.0 --output scratch/clean_interlude_32f.wav
python scripts/hussaini_dsp_montage.py --build-loopcraft-rhythm modern_studio --bpm 58 --bars 8 --bit-depth 32f --scratch-dir scratch/loopcraft
python scripts/hussaini_dsp_montage.py --execute-soundcraft scratch/rescued_32f.wav --genre latmiya --latmiya-style modern_studio --bit-depth 32f --platform-target streaming --scratch-dir scratch/soundcraft

# 5. الماسترينغ 48 kHz + التشكيل الزمني لـ FilmCraft + ملحقات الريمكس والدمج والعزاء الخارجي
python scripts/hussaini_dsp_montage.py --input scratch/take_48k.wav --output scratch/master_48k.wav --mode karbalaei_studio_master --vocal-stacking --tame-lyria-harshness --bpm 58
python scripts/hussaini_dsp_montage.py --export-timed-lyrics "<نص القصيدة>" --input scratch/master_48k.wav --dialect iraqi
python scripts/hussaini_dsp_montage.py --render-lyric-preview scratch/master_48k.wav --poem-text "<نص القصيدة>" --dialect iraqi
python scripts/hussaini_dsp_montage.py --remix-archive-vocal archive_input.wav --maqam-drone saba --style modern_studio --output scratch/remixed_48k.wav
python scripts/hussaini_dsp_montage.py --mashup-atwar part1_nai.wav part2_nazla.wav --bridge-duration 4.0 --output scratch/mashup_48k.wav
python scripts/hussaini_dsp_montage.py --restore-outdoor-majlis outdoor_raw.wav --procession-type zanjeel --output scratch/restored_48k.wav
```

---

## 5. الهيكل المعماري لمستودع المهارة (`V82.0 LYRIA4-SURGICAL-CRAFT`)

```text
hussaini-production-studio/
├── SKILL.md                                         # موجّه المهارة (<= 10.5 KB — YAML قياسي + الموجّه الجراحي + الخطوات 0..4)
├── VERSION                                          # مصدر الحقيقة للإصدار (V82.0 LYRIA4-SURGICAL-CRAFT)
├── README.md                                        # الدليل التشغيلي الموحّد ومصفوفة الإنقاذ الجراحي وإعداد MCP و.env
├── requirements.txt                                 # الاعتماديات (numpy, scipy, praat-parselmouth, librosa, pylint, pytest)
├── .mcp/
│   └── soundcraft_mcp_config.json                   # إعداد خوادم SoundCraft v0.21.0+ (32f) وLoopCraft MCP
├── .github/workflows/ci.yml                         # خط التحقق الآلي (Python 3.10 / 3.11 / 3.12)
├── scripts/
│   ├── __init__.py                                  # قراءة VERSION الموحّدة
│   ├── lyria4_contracts.py                          # عقود v1beta، منفّذ خط الأنابيب الآلي، وحلقة Auto-Healing
│   ├── sacred_genres.py                             # معايرة الأجناس الخمسة وخطة Song Plan والـ 19 بصمة
│   ├── arabic_makharij.py                           # المخارج، حفظ الوسوم القياسية، مقاييس النعي الخمسة، وتصدير SRT/JSON
│   ├── dsp_mastering.py                             # معالجة 48 kHz، جسر عزل Demucs الآمن، 21 وضع DSP، والريمكس/الدمج/المواكب
│   ├── six_pillar_evaluator.py                      # التقييم السداسي، مجهر 0.65x التلقائي، ومنحنى Parselmouth 24-EDO
│   ├── soundcraft_bridge.py                         # جسر SoundCraft v0.21.0+ الحقيقي (485 أمراً، 32-bit float، CLAP/VST3/AU)
│   ├── loopcraft_bridge.py                          # جسر LoopCraft (96 PPQ، 8 أنماط لطم ودف، .loopscript/.loopproj و32f WAV)
│   ├── surgical_rescue_router.py                    # الموجّه الجراحي رباعي المسارات + أدوات الخروج من الصندوق (0 رصيد)
│   └── hussaini_dsp_montage.py                      # الواجهة الموحدة للـ CLI والـ Python API
├── references/                                      # الدستور الموحّد، الموسوعات، المدونة (175)، والوحدات (01..05)
└── tests/
    └── test_hussaini_modules.py                     # اختبارات الوحدات والتكامل والخصوصية (>= 75% تغطية)
```
