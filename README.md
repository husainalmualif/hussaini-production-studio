# استوديو الإنتاج الحسيني والإسلامي الشامل — Hussaini Production Studio (`V80.0 LYRIA4-UNIFIED`)

منظومة هندسية موحّدة ومُعايرة حصرياً لمحرك **`Google DeepMind Lyria 4` (`lyria-4`, `v1beta` — صوت `48 kHz` ستيريو `PCM16 WAV/MP3`، خطة `Song Plan` متكاملة حتى `5:00` / `307s`، التزام `NC96` بعدم حقن أسماء الآلات في البرومت الابتدائي، معالجات مجهر الفونيمات `0.65x` `NC102`، وعقدا `Interactions API` بترويسة `Api-Revision: 2026-05-20` و`generateContent` عبر `responseFormat.audio.mimeType="AUDIO_WAV"` وتوقيع `Part.thought_signature`)**، متكاملةً مع محرك محلي معياري لمعالجة الإشارة الرقمية (**`21` وضع `DSP`** بدقة **`48 kHz`** ومعايير **`EBU R128 / -14 / -16 / -18 / -23 LUFS / -1.0 dBTP`**)، ومبنية على التحليل الطيفي لمدونة **`175+` تسجيلاً مرجعياً** عبر **المدارس التسع** و**`15` مقاماً شرقياً (`24-EDO`)** و**`19` بصمة لحنية**.

---

## 1. الأجناس الصوتية الخمسة المُعايرة (`--build-sacred-package`)

| الجنس الصوتي | محددات الـ CLI المعتمدة | الهوية الصوتية والمقامية وبوابات المعايرة في `V80.0` (`Lyria 4`) |
| :--- | :--- | :--- |
| **1. اللطمية المجلسية التقليدية** | `--genre latmiya --latmiya-style traditional_majlis` | أكابيلا صوتية بشرية خالصة `100%` (رادود باريتون + ردّادة متزامنة في `[Chorus]` + آهات بشرية خافتة) مع لطم صدري مكتوم باليد `< 360 Hz` (`54–140 BPM`). تقفل `Custom Instructions` الخالصة وتفرض بوابة صفر آلات موسيقية. |
| **2. اللطمية الاستوديوية الحديثة** | `--genre latmiya --latmiya-style modern_studio` | لطم صدري عميق باليد/الاستوديو (`56–76 BPM` على `Kurd / Nahawand / Saba Zamzam / Lami`) مع **مرافقة موسيقية حزينة وقورة وخلفية جوّية دافئة** (`NC96`-آمنة مع نواهي الأسلوب والإيقاع الراقص). لا تُحمّل قفل الأكابيلا الخالصة؛ تحمي الآلات الوترية والنفخية الوقورة من حظر البيانو مع حظر إيقاعات البوب/الدرامز (`periodicity >= 0.54` أو `LRA < 5.27`). |
| **3. النعي الحسيني المنبري الحر** | `--genre nai` | أداء فردي شجي مرسل حرّ الوزن (`tempo_mode: free_rubato`, `bpm: null` بدون أي رمز رقمي صفري) على `Saba / Lami / Bayati / Husseini / Sikah` مع سقف `>= 48s` (`6s` ونّة مغلقة الفم + الأبيات + `10s` همهمة متلاشية `NC89`) وفحص الأشكال الخمسة: **الأبوذية، الدارمي، الميمر، الزهيري، والفائزي (`--validate-faizi`)**. |
| **4. التواشيح والابتهالات والموشحات** | `--genre tawashih \| ibtihalat \| muwashah` | فصحى تراثية خالصة بجدار حماية القاف الفصيحة (`[q]` `NC66`) ومخارج التجويد (`--audit-orthoepy`)، بتجاوب المنشد مع البطانة (`68–84 BPM`) أو الإرسال الحرّ (`Ibtihalat >= 48s`, `bpm: null`). |
| **5. الإنشاد الإسلامي والمواليد والزفات** | `--genre nasheed --nasheed-style accompanied\|acapella` (و`mawlid\|jalwat\|zafah\|operetta`) | فصل صارم بين **النشيد المصحوب بمرافقة وقورة ودف إطاري (`accompanied`)** و**النشيد الأكابيلا الخالص (`acapella`)** (`78–112 BPM`) بصفر تسرب من لطم الصدر أو نبرة الرثاء والبكاء. |

---

## 2. التسلسل التنفيذي الموحّد ذو المراحل الخمس على `Lyria 4` و`Flow Music`

1. **الخطوة 0 الإلزامية (`0` رصيد) — تهيئة الجلسة + التعليمات المخصصة حسب الجنس + مرجع المقام `48 kHz` (`NC85 / NC90`):**
   - افتح **`New session`** (`flowmusic.google` / `flowmusic.app`, النموذج = `Lyria 4`)، اضبط **`Memories = OFF`** (`NC64`) و**`Instrumental = OFF`**، والصق التعليمات المطابقة للجنس في `Producer settings -> Instructions`.
   - ولّد محلياً ملف مرجع `48 kHz` خالياً من الغناء البشري عبر `--export-lyria4-guide-stem` (`3s–307s` — آمن `100%` في `Gemini API` دون خطأ `PROHIBITED_CONTENT`؛ يضخّم قرار `24-EDO` دون لطم صدري في النعي والتوشيح).
   - أرسل `step_0_preconditioning_prompt_ready` (`"action": "INITIALIZE_AND_LOCK_STATE_ONLY_DO_NOT_GENERATE"`) في **`Producer Chat` أولاً** وانتظر تأكيد النقاط الثلاث.
2. **الخطوة 1 — تدقيق المخارج واللهجات والعروض والتاريخ (`0` رصيد):**
   - شغّل `--audit-makharij`، `--audit-iraqi-preflight`، `--audit-phonotactics`، `--audit-orthoepy`، `--verify-history`، و`--check-orchestration` (`NC36`).
   - يُعالج تلقائياً مصائد الفونيمات السبع المكتشفة بمجهر `0.65x` (`NC102`): `<اسم مؤنث> هالليله`، `هالمَكان`، `دُخان`، `مَگطوع`، `وِيّاي`، `يا بو الـ` (مع حفظ `يَبو اليِمّه` و`يَبو السَجّاد`)، و`ما ظَل لي صِيوان`.
3. **الخطوة 2 — التوليد في تمريرة واحدة (`Lyria 4 Song Plan`, `~45s–5:00`, `<= 28` سطراً):**
   - تُكتب برومتات `Sound` بالعربية أولاً (`NC95`) بصياغة خالية تماماً من `BANNED_LYRIA_INSTRUMENT_KEYWORDS` (`NC96`) مع نواهي الأسلوب والإيقاع الراقص للأنماط المصحوبة فقط، وبالوسوم القياسية (`[Intro]`, `[Chorus]`, `[Verse 1..N]`, `[Bridge]`, `[Outro]`) بدون أقواس `(...)` خارجية على سطور `[Chorus]` الجماعية (`NC63-B/NC99/NC103`) وبهمهمة مغلقة الفم (`ممم`) في `[Outro]`.
   - عبر **`Gemini API v1beta` (`timeout >= 300_000` ms, `$0.10/طلب` `GATE 2`)**:
     - **`Interactions API` (`NC97`):** `POST .../v1beta/interactions` بترويسة `Api-Revision: 2026-05-20` و`store: true` و`response_format: {"type": "audio", "mime_type": "audio/wav"}` وبيانات `inline base64` (احتفاظ 55 يوماً)، مع قراءة جميع عناصر `interaction.steps`.
     - **`generateContent` REST (`NC98`):** `POST .../v1beta/models/lyria-4:generateContent` مع `"generationConfig": {"responseFormat": {"audio": {"mimeType": "AUDIO_WAV"}}}` فقط، وتمرير `Part.thought_signature` عبر الجولات.
4. **الخطوة 3 — الفحص السمعي (`1.0x` + `0.65x`) والتقييم السداسي وجراحة المسار الفردي (`NC91 / NC92`):**
   - افحص الملف كاملاً عبر الأذن (`1.0x` + `atempo=0.65`) و`--audit-six-pillars --genre ...`.
   - عند الحاجة للتعديل: استخدم `--plan-lyria4-edit` لجراحة مسار واحد في كل جولة (`stem_remove | stem_isolate | stem_swap | stem_add`) أو ترميم الكلمات (`lyric_inpaint` بمدة `10–18s` بترتيب تنازلي `Back-to-Front`) أو التمديد الثلاثي (`outpaint_prepend | outpaint_insert | outpaint_extend`).
5. **الخطوة 4 — الماسترينغ الاستوديوي الأصلي بدقة `48 kHz` (`21` وضع `DSP`):**
   - شغّل `karbalaei_studio_master` أو `vocal_pure_master` مع حفظ التردد `48 kHz` وبصمة `SynthID / C2PA` وفق أهداف `streaming` (`-14 LUFS`) و`apple_music` (`-16 LUFS`) و`hires_qobuz` (`-18 LUFS`) و`broadcast_tv` (`-23 LUFS`) وسقف `-1.0 dBTP`.

---

## 3. دليل الأوامر القياسية (`Unified CLI Reference`)

```bash
# 0. التهيئة المسبقة (0 رصيد) + مرجع المقام 48 kHz
python scripts/hussaini_dsp_montage.py --build-session-bootstrap track_a --dialect iraqi --maqam-drone saba_zamzam --bpm 58
python scripts/hussaini_dsp_montage.py --export-lyria4-guide-stem guide_modern_48k.wav --genre latmiya --latmiya-style modern_studio --maqam-drone kurd --bpm 60 --guide-duration 24
python scripts/hussaini_dsp_montage.py --export-lyria4-guide-stem guide_nai_48k.wav --genre nai --maqam-drone saba --guide-duration 24

# 1. بناء الحزم عبر الأجناس الخمسة
python scripts/hussaini_dsp_montage.py --build-sacred-package "<نص القصيدة>" --genre latmiya --latmiya-style traditional_majlis --dialect iraqi --maqam-drone saba_zamzam
python scripts/hussaini_dsp_montage.py --build-sacred-package "<نص القصيدة>" --genre latmiya --latmiya-style modern_studio --dialect iraqi --maqam-drone kurd
python scripts/hussaini_dsp_montage.py --build-sacred-package "<أبيات النعي>" --genre nai --dialect iraqi --maqam-drone saba
python scripts/hussaini_dsp_montage.py --build-sacred-package "<نص التوشيح>" --genre tawashih --dialect fusha --maqam-drone hijaz
python scripts/hussaini_dsp_montage.py --build-sacred-package "<نص النشيد>" --genre nasheed --nasheed-style accompanied --dialect fusha --maqam-drone bayati
python scripts/hussaini_dsp_montage.py --build-sacred-package "<نص النشيد>" --genre nasheed --nasheed-style acapella --dialect fusha --maqam-drone rast

# 2. التحقق اللغوي والعروضي (بما فيه الفائزي) والتكلفة والتشخيص
python scripts/hussaini_dsp_montage.py --audit-makharij "<نص القصيدة>"
python scripts/hussaini_dsp_montage.py --audit-orthoepy "<نص فصيح>"
python scripts/hussaini_dsp_montage.py --validate-faizi "<أبيات الفائزي>"
python scripts/hussaini_dsp_montage.py --estimate-lyria4-cost 1 2
python scripts/hussaini_dsp_montage.py --diagnose-lyria-response response.json
python scripts/hussaini_dsp_montage.py --plan-lyria4-edit "<interaction_id>" stem_remove "drum kit, snare, and strings"
python scripts/hussaini_dsp_montage.py --plan-lyria4-edit "<interaction_id>" lyric_inpaint "[Bridge]@90-102:<سطر قديم>-><سطر مصحح>"

# 3. التقييم السداسي المعاير حسب الجنس والماسترينغ بدقة 48 kHz
python scripts/hussaini_dsp_montage.py --audit-six-pillars input_48k.wav --genre latmiya --latmiya-style modern_studio --maqam-drone kurd --bpm 60
python scripts/hussaini_dsp_montage.py --audit-six-pillars nasheed_48k.wav --genre nasheed --nasheed-style accompanied --maqam-drone bayati --bpm 90
python scripts/hussaini_dsp_montage.py --input approved_48k.wav --output mastered_48k.wav --mode karbalaei_studio_master --replace-ai-percussion --vocal-stacking --tame-lyria-harshness --bpm 58 --platform-target streaming
```

---

## 4. الواجهة البرمجية الموحّدة (`Canonical Python API`)

- **عقود `Lyria 4` (`scripts/lyria4_contracts.py`):** `build_lyria4_dual_api_payloads`, `call_lyria4_interactions_api`, `call_lyria4_generate_content_api`, `diagnose_lyria_api_response`, `extract_wav_from_lyria4_response`, `estimate_lyria4_production_cost`, `plan_lyria4_coproduction_edit` (`plan_lyria4_edit`), `validate_lyria4_request_payload`, `validate_instrumental_audio_reference`, `find_banned_lyria_instrument_keywords`.
- **الأجناس الخمسة وخطة الأغنية (`scripts/sacred_genres.py`):** `load_constitution`, `get_flowmusic_custom_instructions`, `build_session_bootstrap_json` (`build_session_bootstrap`), `build_lyria4_arabic_positive_prompts` (`build_lyria4_genre_prompt`), `build_lyria4_5min_full_song_plan` (`build_lyria4_song_plan`), `build_omni_sacred_vocal_package` (`build_sacred_package`), `select_melodic_fingerprint`, `recommend_tor_and_rhythm_for_poem`, `validate_maqam_orchestration_compatibility`, `validate_spectral_occupancy`.
- **المخارج والعروض (`scripts/arabic_makharij.py`):** `format_clean_lyrics_for_lyria4`, `audit_iraqi_makharij_and_dialect`, `audit_arabic_singing_phonotactics`, `audit_iraqi_latmiya_preflight`, `audit_fusha_shadda_wasl_and_makharij`, `verify_historical_narratives`, `validate_abudhiyah_jinas`, `validate_darmi_couplet`, `validate_mimar_stanza`, `validate_zuhayri_mawal`, `validate_faizi_stanza`.
- **الهندسة الصوتية والتقييم (`scripts/dsp_mastering.py` و`scripts/six_pillar_evaluator.py`):** `export_lyria4_instrumental_guide_stem`, `evaluate_six_pillars_hussaini_work`, `resolve_genre_calibration_key`, `audit_latmiya_audio_ground_truth`, `measure_vocal_stability_and_throat_quality`, `measure_vocal_forward_waqar_balance`, `detect_piano_and_pop_snare_transients`, `detect_sustained_synth_pad_and_rush`, `master_lyria_studio_latmiya`, `process_audio_file`, `audit_rendered_audio`.

---

## 5. الهيكل المعماري النظيف لمستودع المهارة

```text
hussaini-production-studio/
├── SKILL.md                                         # موجّه المهارة (<= 10.5 KB — YAML قياسي + الخطوات 0..4)
├── VERSION                                          # مصدر الحقيقة للإصدار (V80.0 LYRIA4-UNIFIED)
├── README.md                                        # الدليل التشغيلي الموحّد
├── requirements.txt                                 # الاعتماديات (numpy, scipy, pylint, pytest, pytest-cov)
├── .github/workflows/ci.yml                         # خط التحقق الآلي (Python 3.10 / 3.11 / 3.12)
├── scripts/
│   ├── __init__.py                                  # قراءة VERSION الموحّدة
│   ├── lyria4_contracts.py                          # عقود v1beta الرسمية (Interactions + generateContent) وجراحة المسارات
│   ├── sacred_genres.py                             # معايرة الأجناس الخمسة وخطة Song Plan والـ 19 بصمة
│   ├── arabic_makharij.py                           # المخارج واللهجات وفحوصات 0.65x ومقاييس النعي الخمسة (incl. Faizi)
│   ├── dsp_mastering.py                             # معالجة 48 kHz، مراجع المقام المجانية، 21 وضع DSP، EBU R128
│   ├── six_pillar_evaluator.py                      # التقييم السداسي المعاير حسب الجنس وكواشف الشوائب و24-EDO
│   └── hussaini_dsp_montage.py                      # الواجهة الموحدة للـ CLI والـ Python API
├── references/
│   ├── hussaini_lyria4_constitution.json            # الدستور الموحّد لـ Lyria 4 (genre_profiles + active/retracted NC)
│   ├── atwar_maqamat_and_poetry_guide.md            # موسوعة الأطوار والمقامات الـ 15 والبحور الشعرية
│   ├── radoods_and_khutaba_encyclopedia.md          # موسوعة المدارس التسع للرواديد والخطباء
│   ├── corpus/                                      # فهرس وتقرير المدونة المرجعية (175 تسجيلاً)
│   └── modules/                                     # 5 وحدات مرجعية مركّزة (01..05)
└── tests/
    └── test_hussaini_modules.py                     # اختبارات الوحدات والتكامل والخصوصية (>= 75% تغطية)
```
