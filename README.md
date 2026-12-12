# استوديو الإنتاج الحسيني والإسلامي الشامل — Hussaini Production Studio (`V74.0 OMNI-ARCHITECT`)

منظومة هندسية موحّدة وخالية من التكرار وتضارب الأسماء للإنتاج الصوتي الحسيني والإسلامي الاحترافي عبر **`Google Flow Music / Lyria 3.5` (`flowmusic.app`)** والمحرك المحلي لمعالجة الإشارة الرقمية (**`21` وضع `DSP`** بمعيار **`EBU R128 / -14 / -16 / -18 / -23 LUFS / -1.0 dBTP`**)، مبنية على التحليل الطيفي والميداني لمدونة **`175+` تسجيلاً مرجعياً** عبر **المدارس التسع** و**`15` مقاماً شرقياً (`24-EDO`)** و**`19` بصمة لحنية** والقوانين الميدانية الموحّدة (**`Modules 39–88` / `NC1–NC88`**).

---

## 1. الأركان الأربعة للفنون الصوتية المقدسة (`--build-sacred-package`)

| الركن الصوتي | القيم المعتمدة لـ `--genre` | الخصائص الصوتية والمقامية المعتمدة |
| :--- | :--- | :--- |
| **1. اللطمية الحسينية (المجلسية والحديثة)** | `latmiya` (`--latmiya-style traditional_majlis \| modern_studio`) | **`traditional_majlis`:** رادود باريتون كربلائي + ردّادة متزامنة (`Unison`) + لطم صدري مكتوم عميق (`54–140 BPM`، صفر آلات).<br>**`modern_studio` (`NC82/NC87`):** سيمفونية أصوات بشرية استوديوية كربلائية على `Kurd / Nahawand-Bayati` بنبض صدر استوديوي مكتوم وهارموني كورالي متزامن وطبقات آهات بشرية دافئة (صفر طبول بوب/ريمشوت، صفر لفظ `"string"`، وسيادة صوت الرادود `>= +3.8 dB`). |
| **2. النعي الحسيني المنبري الحر** | `nai` (`0 BPM Rubato`) | أداء فردي شجي حرّ الإيقاع على `Saba / Lami / Bayati / Husseini` يشمل **الأبوذية، الدارمي، الميمر، والزهيري** مع قفل مدة دقيق (`28–110s` — `NC69`) يمنع الهذر الختامي. |
| **3. التواشيح والابتهالات والموشحات** | `tawashih`, `ibtihalat`, `muwashah` | فصحى تراثية خالصة بجدار حماية القاف الفصيحة (`NC66`) وتجاوب المنشد المنفرد مع البطانة (`0–84 BPM`). |
| **4. الإنشاد الإسلامي والمواليد والزفات** | `nasheed`, `mawlid`, `jalwat`, `zafah`, `operetta` | ألحان وقورة (`90–112 BPM`) على `Bayati / Rast / Ajam / Suznak` بهارموني بشري ودف طبيعي مع سيادة الصوت البشري (`NC62`). |

---

## 2. التسلسل التنفيذي الإلزامي ذو المراحل الخمس على `flowmusic.app` (`NC38–NC88`)

1. **الخطوة 0 الإلزامية (`0` رصيد) — برومت التهيئة المسبقة للجلسة (`step_0_preconditioning_prompt_ready` / `--build-session-bootstrap` — `NC38 / NC49 / NC85`):**
   - افتح **`New session`**، واضبط **`Memories = OFF`** (`NC64`) و**`Instrumental = OFF`**، واحفظ الدستور الدائم في **`Customize Producer > Instructions`**، وأرفق مرجعاً صوتياً مجلسياً نظيفاً (`20–30s` عبر `Upload > Audio` — `--check-maqam-ref` `NC40 / NC80`) لتثبيت أرباع التون (`الصبا / السيكاه / اللامي`).
   - الصق **برومت التهيئة المسبقة (`INITIALIZE_AND_LOCK_STATE_ONLY_DO_NOT_GENERATE`)** في **`Producer Chat` أولاً (`0` رصيد)** لقفل الحزم الطيفية الخمس الإيجابية (`NC39`) وقفل الحرفية واللهجة، وانتظر ردّ التأكيد من `3` نقاط قبل التوليد. *(تجاوز هذه الخطوة في مسار `JSON` يسبّب انهيار `12-TET` وهلوسة مقاطع افتتاحية وتكرار الأسطر).*
2. **الخطوة 1 — تدقيق المخارج واللهجة والعروض والتوثيق التاريخي (`--audit-makharij` / `--audit-orthoepy` / `--verify-history` — `NC56 / NC59 / NC70 / NC76 / NC81 / NC86`):**
   - حظر الحركات القصيرة في أواخر الكلمات العامية (`NC56`) وحظر الكسرات والشدّات الوسطية (`NC59 / NC70`)، وتثبيت حركة الحرف الأول عند اللبس (`الظَلام، الدُخان، التُربان، وما ظَل، شِفتك، عالتُربه، والعَبره`).
   - علاج مصائد المخارج الميدانية آلياً: إبقاء `جسمك` بلا كسرة وعلاج `دِما + نـ` و`ما تقبل تنام` (`NC81`)، وعلاج تنوين الأسماء المؤنثة قبل حرف الجر (`رُقيّه بليل -> رُقيّه الليله`)، وسقوط اللام في `مَقطوعه الزنود -> مَگطوع الزنود`، وقفل سكون `المَشْرَعه` (`NC86`).
3. **الخطوة 2 — توليد الجذر `Stage 1` في نفس الجلسة المُهيَّأة (`Compose > Lyrics` الأساسي `NC84` أو `Stage-1 JSON` مع `inherit_master_state: true`):**
   - هندسة `4×4` المتماثلة (`~2:50` دقيقة — `NC68 / NC77`): `[Chorus]` (`4` أسطر بلا أقواس `(...)` `NC63-B / NC78`) ➔ `[Verse 1]` (`4` أسطر) ➔ `[Bridge]` (`4` أسطر انكسار لامي) ➔ `[Chorus]` (`4` أسطر) مع وصف `Sound` رشيق يمنح `Lyria 3.5` مساحة الإبداع اللحني ضمن ثبات طبقة الباريتون (`NC83`).
4. **الخطوة 3 — بوابة التقييم السداسي، الترميم الجراحي العكسي (`Replace`)، القص (`Trim`)، وتقسيم القصائد الطويلة (`Extend`) (`NC17 / NC32 / NC42 / NC51 / NC68 / NC88`):**
   - **توقّف بعد `Part 1`:** افحص المخرج سمعياً من `0:00` للنهاية + `--audit-six-pillars` (ثبات الحنجرة `<= 28c`، كاشف الجدار السيليكوني `LRA < 8.2` `NC79`، وكاشف ريمشوت البالاد البطيء `tot_s >= 24 @ ac >= 0.36` `NC88`).
   - **الترميم الجراحي العكسي (`--plan-chained-replace` — `NC32 / NC42`):** إصلاح أي كلمة منفردة عبر `Remix > Replace` بنافذة `10–14s` بترتيب تنازلي من آخر المقطع إلى أوله (`Back-to-Front`) لمنع زحف التوقيتات، واستخدام **`Remix > Trim`** لقص أي ذيل زائد بصفر هدر للرصيد.
   - **القصائد الطويلة متعددة النزلات (`>16` سطراً — `--build-multipart-package`):** التمديد عبر أجزاء `Parts 2A..N` معزولة (`<= 3` أسطر لكل تمريرة `Remix > Extend`) بعد **مسح صندوق الكلمات بالكامل (`Ctrl+A -> Delete` — `NC17`)** واستخدام وصف `sound_extend_solo` المعزول عن تعليمات المقدمة والخاتمة (`NC68`)، ثم `Part Final` للمستهل الختامي.
5. **الخطوة 4 — فصل المسارات (`Split Stems`) والماسترينغ الاستوديوي متعدد المنصات (`21` وضع `DSP` — `NC41 / NC54 / NC62 / NC74`):**
   - تصدير `WAV` (مع `Split Stems` عند الحاجة) وتشغيل `karbalaei_studio_master` (`--vocal-stacking --tame-lyria-harshness` لتنعيم `2.4–3.8 kHz` وتنظيف `215 Hz` وتعزيز صدر `62 Hz` وسيادة صوت الرادود `>= +3.8 dB`) لأهداف المنصات الأربع: `streaming` (`-14 LUFS`)، `apple_music` (`-16 LUFS`)، `hires_qobuz` (`-18 LUFS`)، `broadcast_tv` (`-23 LUFS`).

---

## 3. دليل الأوامر القياسية الموحّدة (`Unified CLI Reference`)

### أ. التهيئة المسبقة وبناء حزم الإنتاج الكاملة (`Step 0 + Compose + JSON + Multi-Part`)
```bash
# 0. توليد برومت التهيئة المسبقة المستقل للجلسة (0 رصيد — Step 0 MASTER_STATE Lock)
python scripts/hussaini_dsp_montage.py --build-session-bootstrap track_a --dialect iraqi --maqam-drone saba_zamzam --bpm 58
python scripts/hussaini_dsp_montage.py --build-session-bootstrap track_a_modern --dialect iraqi --maqam-drone kurd --bpm 60

# 1. حزمة لطمية حسينية مجلسية كربلائية خالصة (تتضمن تلقائياً step_0_preconditioning_prompt_ready + Compose + JSON)
python scripts/hussaini_dsp_montage.py --build-sacred-package "<نص القصيدة>" --genre latmiya --latmiya-style traditional_majlis --dialect iraqi --maqam-drone saba_zamzam --bpm 58

# 2. حزمة لطمية حسينية حديثة استوديوية (Modern Studio Vocal-Symphony بلا طبول ولا وتريات)
python scripts/hussaini_dsp_montage.py --build-sacred-package "<نص القصيدة>" --genre latmiya --latmiya-style modern_studio --dialect iraqi --maqam-drone kurd --bpm 60

# 3. تقسيم قصيدة طويلة متعددة النزلات (Part 0 + Part 1 + Parts 2A..N <=3 lines + Part Final)
python scripts/hussaini_dsp_montage.py --build-multipart-package "<القصيدة الكاملة>" --dialect iraqi --maqam-drone saba_zamzam --bpm 58

# 4. نعي حسيني منبري حر (0 BPM) / تواشيح فصيحة / إنشاد ومواليد وزفات
python scripts/hussaini_dsp_montage.py --build-sacred-package "<أبيات النعي>" --genre nai --dialect iraqi --maqam-drone lami --bpm 0
python scripts/hussaini_dsp_montage.py --build-sacred-package "<نص التوشيح>" --genre tawashih --dialect fusha --maqam-drone hijaz --bpm 74
python scripts/hussaini_dsp_montage.py --build-sacred-package "<نص النشيد>" --genre nasheed --dialect fusha --maqam-drone bayati --bpm 90
```

### ب. تدقيق المخارج، اللهجة، العروض، خطط الترميم العكسي، والمراجع الصوتية
```bash
python scripts/hussaini_dsp_montage.py --audit-makharij "<نص القصيدة>"
python scripts/hussaini_dsp_montage.py --audit-phonotactics "<نص القصيدة>"
python scripts/hussaini_dsp_montage.py --audit-orthoepy "<نص فصيح مشكّل>"
python scripts/hussaini_dsp_montage.py --verify-history "<نص القصيدة>"
python scripts/hussaini_dsp_montage.py --check-maqam-ref saba
python scripts/hussaini_dsp_montage.py --plan-chained-replace "<clip_uuid>" "64-73:مقطوعه الزنود->مگطوع الزنود;90-99:رقين بليل->رقيه الليله"
```

### ج. التشريح الطيفي والتقييم السداسي والماسترينغ الاستوديوي (`21` وضع `DSP`)
```bash
python scripts/hussaini_dsp_montage.py --audit-six-pillars input.wav --maqam-drone saba_zamzam --bpm 58
python scripts/hussaini_dsp_montage.py --detect-artifacts input.wav
python scripts/hussaini_dsp_montage.py --detect-tail-loop input.wav
python scripts/hussaini_dsp_montage.py --input approved.wav --output mastered.wav --mode karbalaei_studio_master --vocal-stacking --tame-lyria-harshness --bpm 58 --maqam-drone saba_zamzam --platform-target streaming
```

---

## 4. الواجهة البرمجية الموحّدة (`Canonical Python API`)

- **التهيئة المسبقة وبناء الحزم:** `build_session_bootstrap_json`, `build_flowmusic_json_preconditioning`, `build_omni_sacred_vocal_package`, `build_multipart_json_and_compose_package`, `build_dual_style_creative_prompts`, `plan_chained_surgical_replace`, `plan_staged_word_budget`, `load_constitution`
- **تدقيق المخارج والنص:** `audit_iraqi_makharij_and_dialect`, `audit_arabic_singing_phonotactics`, `audit_iraqi_latmiya_preflight`, `audit_fusha_shadda_wasl_and_makharij`, `format_clean_lyrics_for_lyria35`, `verify_historical_narratives`
- **التشريح الصوتي والماسترينغ:** `evaluate_six_pillars_hussaini_work`, `audit_latmiya_audio_ground_truth`, `measure_vocal_stability_and_throat_quality`, `measure_vocal_forward_waqar_balance`, `detect_sustained_synth_pad_and_rush`, `detect_piano_and_pop_snare_transients`, `master_lyria_studio_latmiya`, `process_audio_file`

---

## 5. الهيكل النظيف لمستودع المهارة (`49` ملفاً قياسياً)

```text
hussaini-production-studio/
├── SKILL.md                                         # موجّه المهارة الرشيق (<= 10.5 KB — يشمل الخطوات 0..4 كاملة)
├── VERSION                                          # مصدر الحقيقة الوحيد للإصدار (V74.0 OMNI-ARCHITECT)
├── README.md                                        # الدليل المعماري والتشغيلي الموحّد
├── requirements.txt                                 # الاعتماديات العلمية وأدوات الفحص (numpy, scipy, pylint, pytest)
├── .github/workflows/ci.yml                         # خط الفحص الآلي (Python 3.10 / 3.11 / 3.12)
├── scripts/
│   └── hussaini_dsp_montage.py                      # المحرك الموحّد للصوتيات والمخارج و21 وضع DSP
├── references/
│   ├── hussaini_os_v50_0_constitution.json          # الدستور المهيكل الموحّد والمتناغم مع NC1–NC88
│   ├── atwar_maqamat_and_poetry_guide.md            # موسوعة الأطوار والمقامات الـ 15 والبحور الشعرية
│   ├── radoods_and_khutaba_encyclopedia.md          # موسوعة المدارس التسع للرواديد والخطباء
│   ├── corpus/                                      # فهرس وتقرير المدونة الصوتية المرجعية (175 تسجيلاً)
│   └── modules/                                     # الوحدات المعيارية الموثّقة (Modules 39–88)
└── tests/
    └── test_hussaini_modules.py                     # حزمة اختبارات الوحدات والتكامل الشاملة
```
