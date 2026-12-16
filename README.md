# استوديو الإنتاج الحسيني والإسلامي الشامل — Hussaini Production Studio (`V77.0 OMNI-ARCHITECT`)

منظومة هندسية موحّدة وخالية من التكرار وتضارب الأسماء للإنتاج الصوتي الحسيني والإسلامي الاحترافي عبر **`Google DeepMind Lyria 4` (`lyria-4` — `48 kHz` ستيريو `WAV/MP3`، تخطيط `Song Plan` حتى `5:00` دقائق، قفل الأكابيلا البشرية الصافية المانع لتسرب الآلات في مقدمة البرومت `NC101`، معالجات مجهر الفونيمات `0.65x` `NC102`، وعقدَي `Gemini API v1beta`: `Interactions API` بترويسة `Api-Revision: 2026-05-20` و`generateContent` بصيغة `AUDIO_WAV` وتوقيع `Part.thought_signature`)** مع التوافق العكسي النظيف مع `Lyria 3.5`، والمحرك المحلي لمعالجة الإشارة الرقمية (**`21` وضع `DSP`** بدقة **`48 kHz`** ومعيار **`EBU R128 / -14 / -16 / -18 / -23 LUFS / -1.0 dBTP`**)، مبنية على التحليل الطيفي والميداني لمدونة **`175+` تسجيلاً مرجعياً** عبر **المدارس التسع** و**`15` مقاماً شرقياً (`24-EDO`)** و**`19` بصمة لحنية** والقوانين الميدانية الموحّدة (**`Modules 39–90` / `NC1–NC105`**).

---

## 1. الأركان الأربعة للفنون الصوتية المقدسة (`--build-sacred-package`)

| الركن الصوتي | القيم المعتمدة لـ `--genre` | الخصائص الصوتية والمقامية المعتمدة في `V77.0` (`Lyria 4`) |
| :--- | :--- | :--- |
| **1. اللطمية الحسينية (المجلسية والحديثة)** | `latmiya` (`--latmiya-style traditional_majlis \| modern_studio`) | **`traditional_majlis`:** رادود باريتون كربلائي + ردّادة متزامنة (`Unison`) + لطم صدري مكتوم عميق (`54–140 BPM`، صفر آلات).<br>**`modern_studio` (`NC82/NC87`):** سيمفونية أصوات بشرية استوديوية كربلائية على `Kurd / Nahawand-Bayati` بنبض صدر استوديوي مكتوم وهارموني كورالي متزامن وطبقات آهات بشرية دافئة (صفر طبول بوب/ريمشوت، صفر لفظ `"string"`، وسيادة صوت الرادود `>= +3.8 dB`). |
| **2. النعي الحسيني المنبري الحر** | `nai` (`0 BPM Rubato`) | أداء فردي شجي حرّ الإيقاع على `Saba / Lami / Bayati / Husseini` يشمل **الأبوذية، الدارمي، الميمر، والزهيري** مع حاجز الحد الأدنى لـ `Lyria 4` (`48–115s` بتمهيد ونّة مغلقة الفم وتلاشٍ صامت — `NC69/NC89`) يمنع الهذر الختامي. |
| **3. التواشيح والابتهالات والموشحات** | `tawashih`, `ibtihalat`, `muwashah` | فصحى تراثية خالصة بجدار حماية القاف الفصيحة (`NC66`) وتجاوب المنشد المنفرد مع البطانة (`0–84 BPM`، سقف أدنى `>= 48s` للابتهال المرسل على `Lyria 4`). |
| **4. الإنشاد الإسلامي والمواليد والزفات** | `nasheed`, `mawlid`, `jalwat`, `zafah`, `operetta` | ألحان وقورة (`90–112 BPM`) على `Bayati / Rast / Ajam / Suznak` بهارموني بشري ودف طبيعي مع سيادة الصوت البشري (`NC62`). |

---

## 2. التسلسل التنفيذي الإلزامي ذو المراحل الخمس على `Flow Music` و`Lyria 4` (`NC38–NC94`)

1. **الخطوة 0 الإلزامية (`0` رصيد) — برومت التهيئة المسبقة + مرجع المقام والإيقاع المجاني `48 kHz` (`NC38 / NC49 / NC85 / NC90`):**
   - افتح **`New session`** على `flowmusic.google` / `flowmusic.app` (النموذج = **`Lyria 4`**)، واضبط **`Memories = OFF`** (`NC64`) و**`Instrumental = OFF`**، واحفظ الدستور الدائم في **`Customize Producer > Instructions`**.
   - **مرجع تثبيت أرباع التون واللطم (`0` رصيد — `--export-lyria4-guide-stem` `NC90`):** ولّد محلياً ملف `48 kHz WAV` خالياً تماماً من الغناء البشري يجمع نبض لطم الصدر البشري المكتوم مع قرار المقام الدقيق (`24-EDO`) لإرفاقه في وضع `Style Conditioning (~30s)` أو `Timeline-Locked Arrangement (<=307s)`؛ وهو آمن `100%` في كلٍّ من `Flow Music` و`Gemini API` (حيث ترفض واجهة `API` أي ملف يتضمن غناءً بشرياً بخطأ `400 prohibited_content`).
   - الصق **برومت التهيئة المسبقة (`INITIALIZE_AND_LOCK_STATE_ONLY_DO_NOT_GENERATE`)** في **`Producer Chat` أولاً (`0` رصيد)** لقفل الحزم الطيفية الخمس الإيجابية (`NC39`) وقفل الحرفية واللهجة، وانتظر ردّ التأكيد من `3` نقاط قبل التوليد.
2. **الخطوة 1 — تدقيق المخارج واللهجة والعروض والتوثيق التاريخي (`--audit-makharij` / `--audit-orthoepy` / `--verify-history` — `NC56–NC86 / NC94`):**
   - أكدت DeepMind رسمياً أن دقة النطق في بعض اللغات لا تزال قيد التطوير في `Lyria 4` (`NC94`)؛ لذا تبقى جميع ضوابط المخارج إلزامية `100%`: حظر الحركات القصيرة في أواخر الكلمات العامية (`NC56`)، وحظر الكسرات والشدّات الوسطية (`NC59 / NC70`)، وتثبيت حركة الحرف الأول عند اللبس، وعلاج مصائد `جسمك` و`دِما + نـ` (`NC81`)، وعلاج تنوين الأسماء المؤنثة قبل حرف الجر و`مَگطوع الزنود` وسكون `المَشْرَعه` (`NC86`).
3. **الخطوة 2 — التوليد المخطّط الموحّد عبر `Lyria 4 Song Plan` (`48 kHz`، من `~45s` حتى `5:00` / `307s` — `NC84 / NC89 / NC95–NC100`):**
   - تُكتب برومتات `Sound` باللغة العربية أولاً (`NC95`) لتكييف مخرج النطق العربي في `Lyria 4`، وبصياغة إيجابية خالصة (`0` ذكر لأسماء الآلات المحظورة `NC96`) وبالوسوم القياسية المعتمدة فقط (`[Intro]`, `[Chorus]`, `[Verse 1..N]`, `[Bridge]`, `[Outro]` — بدون `[Bridge 2]` `NC99`).
   - في نفس الجلسة المُهيَّأة، ولّد القصيدة الكاملة (`حتى 28 سطراً` في تمريرة واحدة غير مبتورة وبصفر تكرار `NC100`) عبر **`Compose > Lyrics` (`primary_compose_ready`)** أو **`Producer Chat JSON` (`secondary_json_ready` مع `inherit_master_state: true`)**.
   - عبر **`Gemini API v1beta` (`timeout=300_000`، `$0.10` لكل طلب/تعديل `NC94`)**: تتوفر الحمولتان الرسميتان في `gemini_api_v1beta_ready`: **`interactions_api`** (`Api-Revision: 2026-05-20` + `audio/wav` + `steps` `NC97`) و**`generate_content_api`** (`AUDIO_WAV` + `Part.thought_signature` `NC98`) بالوضع النصي وبمرفق المرجع `48 kHz` (`inline base64`).
4. **الخطوة 3 — بوابة التقييم السداسي، جراحة المسار الفردي (`Single-Stem Surgery`)، ترميم الكلمات (`>= 10s Inpaint`)، والتمديد الثلاثي (`Outpaint`) (`NC17 / NC42 / NC91 / NC92`):**
   - **افحص المخرج كاملاً:** سمعياً من `0:00` للنهاية + `--audit-six-pillars` (`NC79 / NC88`).
   - **جراحة المسارات الفردية (`--plan-lyria4-edit <id> stem_remove|stem_isolate|stem_swap` — `NC91`):** مسار واحد في كل تمريرة لحذف طبول/وتريات متسربة مع بقاء صوت الرادود واللحن مقفولَين، أو عزل مسار الأكابيلا الصافي (`48 kHz`).
   - **ترميم الكلمات مع حفظ اللحن (`lyric_inpaint` — `NC42 / NC92`):** استهداف مقطع مسمّى (`[Bridge]`) أو نافذة **`10–18s` (`>= 10s` وفق دليل DeepMind الرسمي)** بترتيب تنازلي من الآخر للأول (`Back-to-Front`).
   - **التمديد الثلاثي (`outpaint_prepend | outpaint_insert | outpaint_extend` — `NC92`):** إضافة مقدمة قبل `0:00` (`Prepend`)، أو إدراج كسرة بين مقطعين (`Insert`)، أو تمديد القصائد فوق `28` سطراً (`Extend` مع `Ctrl+A -> Delete` `NC17` ووصف `sound_extend_solo` `NC68`).
5. **الخطوة 4 — الماسترينغ الاستوديوي الأصلي بدقة `48 kHz` متعدد المنصات (`21` وضع `DSP` — `NC41 / NC54 / NC62 / NC93`):**
   - تشغيل `karbalaei_studio_master` مع الحفاظ على التردد الأصلي **`48 kHz`** وبصمة `SynthID / C2PA` من البداية للنهاية لأهداف المنصات الأربع: `streaming` (`-14 LUFS`)، `apple_music` (`-16 LUFS`)، `hires_qobuz` (`-18 LUFS`)، `broadcast_tv` (`-23 LUFS`).

---

## 3. دليل الأوامر القياسية الموحّدة (`Unified CLI Reference`)

### أ. التهيئة المسبقة، مرجع المقام المجاني `48 kHz`، وحزم `Lyria 4` الكاملة
```bash
# 0. برومت التهيئة المسبقة (0 رصيد) + توليد مرجع لطم الصدر وقرار المقام 24-EDO بدقة 48kHz (0 رصيد — NC90)
python scripts/hussaini_dsp_montage.py --build-session-bootstrap track_a --dialect iraqi --maqam-drone saba_zamzam --bpm 58
python scripts/hussaini_dsp_montage.py --export-lyria4-guide-stem guide_saba_58bpm_48k.wav --maqam-drone saba_zamzam --bpm 58 --guide-duration 24 --guide-mode style_ref

# 1. حزمة لطمية حسينية مجلسية أو حديثة على Lyria 4 (تشمل Step 0 + Compose 4x4 + خطة 5 دقائق الكاملة + عقد API v1beta)
python scripts/hussaini_dsp_montage.py --build-sacred-package "<نص القصيدة>" --genre latmiya --latmiya-style traditional_majlis --dialect iraqi --maqam-drone saba_zamzam --bpm 58
python scripts/hussaini_dsp_montage.py --build-sacred-package "<نص القصيدة>" --genre latmiya --latmiya-style modern_studio --dialect iraqi --maqam-drone kurd --bpm 60

# 2. نعي حسيني منبري حر (0 BPM مع سقف >=48s على Lyria 4) / تواشيح فصيحة / إنشاد ومواليد
python scripts/hussaini_dsp_montage.py --build-sacred-package "<أبيات النعي>" --genre nai --dialect iraqi --maqam-drone lami --bpm 0
python scripts/hussaini_dsp_montage.py --build-sacred-package "<نص التوشيح>" --genre tawashih --dialect fusha --maqam-drone hijaz --bpm 74
python scripts/hussaini_dsp_montage.py --build-sacred-package "<نص النشيد>" --genre nasheed --dialect fusha --maqam-drone bayati --bpm 90

# 3. تقدير التكلفة المسبقة لبوابة الاعتماد (GATE 2) وتشخيص استجابات API وأكواد الحظر
python scripts/hussaini_dsp_montage.py --estimate-lyria4-cost 1 2
python scripts/hussaini_dsp_montage.py --diagnose-lyria-response '{"steps":[{"type":"model_output","content":[{"type":"text","text":"[Chorus]"}]}]}'
```

### ب. تدقيق المخارج، جراحة المسارات الفردية، والترميم الموضعي في `Lyria 4`
```bash
python scripts/hussaini_dsp_montage.py --audit-makharij "<نص القصيدة>"
python scripts/hussaini_dsp_montage.py --audit-orthoepy "<نص فصيح مشكّل>"
python scripts/hussaini_dsp_montage.py --plan-lyria4-edit "<interaction_id>" stem_remove "drum kit, snare, and strings"
python scripts/hussaini_dsp_montage.py --plan-lyria4-edit "<interaction_id>" stem_isolate "lead and backing vocals"
python scripts/hussaini_dsp_montage.py --plan-lyria4-edit "<interaction_id>" lyric_inpaint "[Bridge]@90-102:<السطر القديم>-><السطر المصحح>"
python scripts/hussaini_dsp_montage.py --plan-lyria4-edit "<interaction_id>" outpaint_prepend "12"
```

### ج. التشريح الطيفي والتقييم السداسي والماسترينغ الاستوديوي (`48 kHz` — `21` وضع `DSP`)
```bash
python scripts/hussaini_dsp_montage.py --audit-six-pillars input_48k.wav --maqam-drone saba_zamzam --bpm 58
python scripts/hussaini_dsp_montage.py --detect-artifacts input_48k.wav
python scripts/hussaini_dsp_montage.py --input approved_48k.wav --output mastered_48k.wav --mode karbalaei_studio_master --vocal-stacking --tame-lyria-harshness --bpm 58 --maqam-drone saba_zamzam --platform-target streaming
```

---

## 4. الواجهة البرمجية الموحّدة (`Canonical Python API`)

- **التهيئة وبناء الحزم و`Lyria 4`:** `build_session_bootstrap_json`, `build_omni_sacred_vocal_package`, `build_lyria4_5min_full_song_plan`, `build_lyria4_arabic_positive_prompts`, `build_lyria4_dual_api_payloads`, `diagnose_lyria_api_response`, `export_lyria4_instrumental_guide_stem`, `plan_lyria4_coproduction_edit`, `estimate_lyria4_production_cost`, `build_multipart_json_and_compose_package`, `plan_chained_surgical_replace`, `load_constitution`
- **تدقيق المخارج والنص:** `audit_iraqi_makharij_and_dialect`, `audit_arabic_singing_phonotactics`, `audit_iraqi_latmiya_preflight`, `audit_fusha_shadda_wasl_and_makharij`, `format_clean_lyrics_for_lyria35`, `verify_historical_narratives`
- **التشريح الصوتي والماسترينغ (`48 kHz`):** `evaluate_six_pillars_hussaini_work`, `audit_latmiya_audio_ground_truth`, `measure_vocal_stability_and_throat_quality`, `measure_vocal_forward_waqar_balance`, `detect_sustained_synth_pad_and_rush`, `detect_piano_and_pop_snare_transients`, `master_lyria_studio_latmiya`, `process_audio_file`

---

## 5. الهيكل النظيف لمستودع المهارة (`53` ملفاً قياسياً)

```text
hussaini-production-studio/
├── SKILL.md                                         # موجّه المهارة الرشيق (<= 10.5 KB — الخطوات 0..4 على Lyria 4)
├── VERSION                                          # مصدر الحقيقة الوحيد للإصدار (V77.0 OMNI-ARCHITECT)
├── README.md                                        # الدليل المعماري والتشغيلي الموحّد
├── requirements.txt                                 # الاعتماديات العلمية وأدوات الفحص (numpy, scipy, pylint, pytest)
├── .github/workflows/ci.yml                         # خط الفحص الآلي (Python 3.10 / 3.11 / 3.12)
├── scripts/
│   └── hussaini_dsp_montage.py                      # المحرك الموحّد للصوتيات والمخارج وLyria 4 و21 وضع DSP
├── references/
│   ├── hussaini_os_v50_0_constitution.json          # الدستور المهيكل الموحّد والمتناغم مع NC1–NC105
│   ├── atwar_maqamat_and_poetry_guide.md            # موسوعة الأطوار والمقامات الـ 15 والبحور الشعرية
│   ├── radoods_and_khutaba_encyclopedia.md          # موسوعة المدارس التسع للرواديد والخطباء
│   ├── corpus/                                      # فهرس وتقرير المدونة الصوتية المرجعية (175 تسجيلاً)
│   └── modules/                                     # الوحدات المعيارية الموثّقة (Modules 39–90)
└── tests/
    └── test_hussaini_modules.py                     # حزمة اختبارات الوحدات والتكامل وفحص الخصوصية
```
