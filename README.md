# استوديو الإنتاج الحسيني والإسلامي الشامل — Hussaini Production Studio (`V73.0 OMNI-ARCHITECT`)

منظومة هندسية موحّدة وخالية من التكرار وتضارب الأسماء للإنتاج الصوتي الحسيني والإسلامي الاحترافي عبر **`Google Flow Music / Lyria 3.5` (`flowmusic.app`)** والمحرك المحلي لمعالجة الإشارة الرقمية (**`21` وضع `DSP`** بمعيار **`EBU R128 / -14.0 LUFS / -1.0 dBTP`**)، مبنية على التحليل الطيفي والميداني لمدونة **`175+` تسجيلاً مرجعياً** عبر **المدارس التسع** و**`15` مقاماً شرقياً (`24-EDO`)** و**`19` بصمة لحنية** والقوانين الميدانية الموحّدة (**`Modules 39–87` / `NC1–NC84`**).

---

## 1. الأركان الأربعة للفنون الصوتية المقدسة (`--build-sacred-package`)

| الركن الصوتي | القيم المعتمدة لـ `--genre` | الخصائص الصوتية والمقامية المعتمدة |
| :--- | :--- | :--- |
| **1. اللطمية الحسينية (المجلسية والحديثة)** | `latmiya` (`--latmiya-style traditional_majlis \| modern_studio`) | **`traditional_majlis`:** رادود باريتون كربلائي + ردّادة متزامنة (`Unison`) + لطم صدري مكتوم عميق (`54–140 BPM`، صفر آلات).<br>**`modern_studio` (`NC82/NC83`):** سيمفونية صوتية بشرية استوديوية على `Kurd / Nahawand-Bayati` بنبض `Sub-Bass Chest-Latm` وهارموني كورالي وطبقات آهات بشرية دافئة مع سيادة صوت الرادود (`>= +3.8 dB`). |
| **2. النعي الحسيني المنبري الحر** | `nai` (`0 BPM Rubato`) | أداء فردي شجي حرّ الإيقاع على `Saba / Lami / Bayati / Husseini` يشمل **الأبوذية، الدارمي، الميمر، والزهيري** مع قفل مدة دقيق (`28–110s` — `NC69`) يمنع الهذر الختامي. |
| **3. التواشيح والابتهالات والموشحات** | `tawashih`, `ibtihalat`, `muwashah` | فصحى تراثية خالصة بجدار حماية القاف الفصيحة (`NC66`) وتجاوب المنشد المنفرد مع البطانة (`0–84 BPM`). |
| **4. الإنشاد الإسلامي والمواليد والزفات** | `nasheed`, `mawlid`, `jalwat`, `zafah`, `operetta` | ألحان وقورة (`90–112 BPM`) على `Bayati / Rast / Ajam / Suznak` بهارموني بشري ودف طبيعي مع سيادة الصوت البشري (`NC62`). |

---

## 2. القوانين التنفيذية الموحّدة لمنصة `flowmusic.app` (`Lyria 3.5` — حتى `3` دقائق)

1. **سيادة مسار `Compose > Lyrics` للنص الحرفي (`NC84`):** افتح جلسة جديدة (`New session`) مع إيقاف الذاكرة (**`Memories = OFF`**) وإيقاف الوضع الآلي (`Instrumental = OFF`)؛ أثبت مسار `Compose > Lyrics` التزاماً حرفياً بنسبة `100%` بالأبيات الـ `16` دون إعادة صياغة أو هلوسة مقدمة/خاتمة.
2. **هندسة `4×4` المتماثلة (`~2:50` دقيقة — `NC68 / NC77`):** تقسيم المقطع الكامل إلى `4` مقاطع متساوية (`[Chorus]` 4 أسطر ➔ `[Verse 1]` 4 أسطر ➔ `[Bridge]` 4 أسطر ➔ `[Chorus]` 4 أسطر) مع صفر أقواس `(...)` حول المستهل (`NC63-B / NC78`).
3. **ضبط المخارج واللهجة العراقية (`--audit-makharij` — `NC56 / NC59 / NC70 / NC76 / NC81`):**
   - حظر الحركات القصيرة في أواخر الكلمات العامية (`NC56`) وحظر الكسرات والشدّات الوسطية المربكة (`NC59 / NC70`).
   - تثبيت حركة الحرف الأول أو البادئة فقط عند اللبس (`الظَلام، الدُخان، التُربان، وما ظَل، شِفتك، عالتُربه، والعَبره`) مع إبقاء `جسمك` بدون كسرة منعاً لالتباس `چِسمك`، ومعالجة التقاء `دِما + نـ` و`ما تقبل تنام` آلياً (`NC81`).
4. **مساحة الإبداع اللحني الاحترافي (`NC83`):** إبقاء وصف `Sound` موجزاً (~`125` كلمة بلا طوابع زمنية ميكانيكية) ليبدع `Lyria 3.5` في صياغة هوك المستهل وتصاعد القرار/الجواب وانكسار `[Bridge]` مع الحفاظ على ثبات طبقة `Baritone` (`wobble <= 28.0c`).
5. **بوابة التقييم السداسي وحماية الرصيد (`--audit-six-pillars` — `NC48–NC51 / NC79`):** فحص المخرج سمعياً وطيفياً قبل أي `Remix > Replace` (`10–14s`) أو `Remix > Trim` أو `Remix > Extend`.

---

## 3. دليل الأوامر القياسية الموحّدة (`Unified CLI Reference — Zero Collisions`)

### أ. بناء حزم الإنتاج الكاملة (`Flow Music Compose + JSON`)
```bash
# 1. لطمية حسينية مجلسية كربلائية خالصة (Traditional Majlis)
python scripts/hussaini_dsp_montage.py --build-sacred-package "<نص القصيدة>" --genre latmiya --latmiya-style traditional_majlis --dialect iraqi --maqam-drone saba_zamzam --bpm 60

# 2. لطمية حسينية حديثة استوديوية (Modern Studio Vocal-Symphony)
python scripts/hussaini_dsp_montage.py --build-sacred-package "<نص القصيدة>" --genre latmiya --latmiya-style modern_studio --dialect iraqi --maqam-drone kurd --bpm 62

# 3. نعي حسيني منبري حر (0 BPM Rubato — أبوذية / دارمي / ميمر / زهيري)
python scripts/hussaini_dsp_montage.py --build-sacred-package "<أبيات النعي>" --genre nai --dialect iraqi --maqam-drone lami --bpm 0

# 4. تواشيح وابتهالات وموشحات فصيحة (مع جدار القاف الفصيحة NC66)
python scripts/hussaini_dsp_montage.py --build-sacred-package "<نص التوشيح>" --genre tawashih --dialect fusha --maqam-drone hijaz --bpm 74

# 5. إنشاد إسلامي وقور ومواليد وزفات محافظة
python scripts/hussaini_dsp_montage.py --build-sacred-package "<نص النشيد>" --genre nasheed --dialect fusha --maqam-drone bayati --bpm 90
```

### ب. تدقيق المخارج، اللهجة، العروض، والموثوقية التاريخية
```bash
python scripts/hussaini_dsp_montage.py --audit-makharij "<نص القصيدة>"
python scripts/hussaini_dsp_montage.py --audit-phonotactics "<نص القصيدة>"
python scripts/hussaini_dsp_montage.py --audit-orthoepy "<نص فصيح مشكّل>"
python scripts/hussaini_dsp_montage.py --verify-history "<نص القصيدة>"
python scripts/hussaini_dsp_montage.py --validate-abudhiyah "<أبيات الأبوذية>"
python scripts/hussaini_dsp_montage.py --validate-darmi "<بيت الدارمي>"
python scripts/hussaini_dsp_montage.py --validate-mimar "<مقطع الميمر>"
python scripts/hussaini_dsp_montage.py --validate-zuhayri "<موال زهيري>"
```

### ج. التشريح الطيفي والتقييم السداسي والماسترينغ الاستوديوي (`21` وضع `DSP`)
```bash
# التقييم السداسي الصارم مع فيتو الركيزة المنفردة وكاشف الجدار السيليكوني (NC79)
python scripts/hussaini_dsp_montage.py --audit-six-pillars input.wav --maqam-drone saba_zamzam --bpm 60

# فحص الشوائب الآلية (بيانو / تصفيق حاد) وتكرار نهاية المقطع والجهارة
python scripts/hussaini_dsp_montage.py --detect-artifacts input.wav
python scripts/hussaini_dsp_montage.py --detect-tail-loop input.wav
python scripts/hussaini_dsp_montage.py --audit-vocal-forward input.wav
python scripts/hussaini_dsp_montage.py --audit-audio input.wav

# الماسترينغ الكربلائي الستيريو المعتمد (-14.0 LUFS / -1.0 dBTP)
python scripts/hussaini_dsp_montage.py --input approved.wav --output mastered.wav --mode karbalaei_studio_master --vocal-stacking --tame-lyria-harshness --bpm 62 --maqam-drone kurd
```

---

## 4. الواجهة البرمجية الموحّدة (`Canonical Python API`)

توفّر الوحدة `scripts/hussaini_dsp_montage.py` أسماء دوال وثوابت قياسية نظيفة غير مقترنة بأرقام إصدارات (مع الإبقاء الكامل على الأسماء المؤرخة كمترادفات متوافقة خلفياً دون أي تصادم):

- **بناء الحزم والبرومتات:** `build_omni_sacred_vocal_package`, `build_multipart_json_and_compose_package`, `build_dual_style_creative_prompts`, `build_session_bootstrap_json`, `load_constitution`
- **تدقيق المخارج والنص:** `audit_iraqi_makharij_and_dialect`, `audit_arabic_singing_phonotactics`, `audit_iraqi_latmiya_preflight`, `audit_fusha_shadda_wasl_and_makharij`, `format_clean_lyrics_for_lyria35`, `verify_historical_narratives`
- **التشريح الصوتي والماسترينغ:** `evaluate_six_pillars_hussaini_work`, `audit_latmiya_audio_ground_truth`, `measure_vocal_stability_and_throat_quality`, `measure_vocal_forward_waqar_balance`, `detect_sustained_synth_pad_and_rush`, `detect_piano_and_pop_snare_transients`, `master_lyria_studio_latmiya`, `process_audio_file`

---

## 5. الهيكل النظيف لمستودع المهارة (`48` ملفاً قياسياً بلا ملفات مهجورة)

```text
hussaini-production-studio/
├── SKILL.md                                         # موجّه المهارة الرشيق (<= 10.5 KB)
├── VERSION                                          # مصدر الحقيقة الوحيد للإصدار (V73.0 OMNI-ARCHITECT)
├── README.md                                        # الدليل المعماري والتشغيلي الموحّد
├── requirements.txt                                 # الاعتماديات العلمية وأدوات الفحص (numpy, scipy, pylint, pytest)
├── .github/workflows/ci.yml                         # خط الفحص الآلي (Python 3.10 / 3.11 / 3.12)
├── scripts/
│   └── hussaini_dsp_montage.py                      # المحرك الموحّد للصوتيات والمخارج و21 وضع DSP
├── references/
│   ├── hussaini_os_v50_0_constitution.json          # الدستور المهيكل الموحّد والمتناغم مع NC1–NC84
│   ├── atwar_maqamat_and_poetry_guide.md            # موسوعة الأطوار والمقامات الـ 15 والبحور الشعرية
│   ├── radoods_and_khutaba_encyclopedia.md          # موسوعة المدارس التسع للرواديد والخطباء
│   ├── corpus/
│   │   ├── hussaini_175_corpus_master_index.json    # الفهرس المرجعي للمدونة الصوتية (175 تسجيلاً)
│   │   └── hussaini_175_latmiyat_swarm_report.md    # التقرير التحليلي الطيفي للمدونة الصوتية
│   └── modules/                                     # الوحدات المعيارية الموثّقة (Modules 39–87)
└── tests/
    └── test_hussaini_modules.py                     # حزمة اختبارات الوحدات والتكامل الشاملة
```
