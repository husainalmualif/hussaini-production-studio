#!/usr/bin/env python3
# pylint: disable=too-many-lines
"""Five Sacred Genres Calibration, NC96-Clean Lyria 4 Prompting, 19 Melodic Fingerprints & Song Plan Engine."""

from datetime import datetime, timezone
import json
import math
import os
import re

from scripts import SKILL_VERSION
from scripts.arabic_makharij import (
    audit_fusha_shadda_wasl_and_makharij,
    audit_iraqi_latmiya_preflight,
    audit_iraqi_makharij_and_dialect,
    audit_single_pass_poem_overload,
    count_arabic_syllables,
    detect_and_shape_dialect,
    format_clean_lyrics_for_lyria4,
    format_kasra_three_vertical_lines,
    sanitize_poem_decorations,
    validate_abudhiyah_jinas,
    validate_darmi_couplet,
    validate_faizi_stanza,
    validate_mimar_stanza,
    validate_stage1_iso_syllabic_lock,
    validate_zuhayri_mawal,
)
from scripts.dsp_mastering import (
    COMMON_JINS_GRAPH,
    MAQAM_FREQS,
    ORCHESTRAL_12TET_SAFE_MAQAMS,
    PLATFORM_LUFS_TARGETS,
    QUARTER_TONE_EASTERN_MAQAMS,
    compute_tempo_synced_delay_ms,
)
from scripts.lyria4_contracts import (
    BANNED_POP_LAHWI_TOKENS,
    FLOWMUSIC_CUSTOM_INSTRUCTIONS_CELEBRATORY,
    FLOWMUSIC_CUSTOM_INSTRUCTIONS_MODERN_STUDIO,
    FLOWMUSIC_CUSTOM_INSTRUCTIONS_NAI_RUBATO,
    FLOWMUSIC_CUSTOM_INSTRUCTIONS_NASHEED_ACAPELLA,
    FLOWMUSIC_CUSTOM_INSTRUCTIONS_NASHEED_ACCOMPANIED,
    FLOWMUSIC_CUSTOM_INSTRUCTIONS_PURE_VOCAL_LOCK,
    FLOWMUSIC_CUSTOM_INSTRUCTIONS_TAWASHIH_FUSHA,
    LYRIA4_MODEL_ID,
    build_lyria4_dual_api_payloads,
    find_banned_lyria_instrument_keywords,
    plan_lyria4_coproduction_edit,
)


def load_constitution():
    """Load the canonical Lyria 4 JSON constitution from references/ (with safe pre-M3 fallback)."""
    refs_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "references"))
    primary_path = os.path.join(refs_dir, "hussaini_lyria4_constitution.json")
    fallback_path = os.path.join(refs_dir, "hussaini_os_v50_0_constitution.json")
    target = primary_path if os.path.isfile(primary_path) else fallback_path
    with open(target, "r", encoding="utf-8") as handle:
        return json.load(handle)


ORCHESTRAL_SIX_FAMILIES_WAQAR = {
    "woodwinds_spiritual": {
        "arabic_title": "الناي والفلوت والأوبوا والفاجوت (الباصون)",
        "instruments": ["ney", "flute", "oboe", "bassoon"],
        "waqar_rule": "Ney leads Saba/Bayati spiritual grief; Flute brings serenity; Oboe carries piercing elegiac sorrow; Bassoon anchors low orchestral gravity.",
    },
    "reeds_and_brass_dignified": {
        "arabic_title": "الكلارينيت والساكسفون المتصل والهارمونيكا والأبواق النحاسية",
        "instruments": ["clarinet", "legato_saxophone", "quiet_harmonica", "martial_brass"],
        "waqar_rule": "Clarinet for modal transitions; slow Legato Saxophone strictly zero jazz/dance; quiet solo Harmonica for longing/exile; dignified Brass for martial heroic epics.",
    },
    "strings_and_oud_legato": {
        "arabic_title": "الوتريات الأوركسترالية المتصلة والعود التقسيمي الرصين",
        "instruments": ["violin_legato", "viola_legato", "cello_legato", "solo_oud_taqsim"],
        "waqar_rule": "Sustained Legato orchestral string beds for epic grief; dignified unhurried solo Oud taqsim strictly avoiding fast dance strumming.",
    },
    "guitars_contemplative": {
        "arabic_title": "القيتار الأكوستيك والكلاسيك والغيتار الكهربائي النقي",
        "instruments": ["acoustic_guitar_fingerpicking", "clean_tone_electric_guitar"],
        "waqar_rule": "Gentle fingerpicking arpeggios and ambient clean-tone reverb swells in 12-TET-safe Maqams only (NC36); zero rock/pop strumming.",
    },
    "keys_and_vocal_pads": {
        "arabic_title": "البيانو التأملي والأورغ الشرقي الميكروتوني والبادات والكورال",
        "instruments": ["contemplative_piano_12tet_only", "oriental_24edo_keyboard", "ambient_pads", "layered_choir"],
        "waqar_rule": "Contemplative Piano strictly restricted to non-Latmiya 12-TET-safe Maqams (Nahawand/Kurd/Ajam, NC36); use Oriental 24-EDO keyboard for quarter-tone Maqams.",
    },
    "percussion_dignified": {
        "arabic_title": "البندير والدمامات والطوس والتيمباني والإيقاعات الموزونة",
        "instruments": ["bendir", "dammam", "tasa", "timpani", "dignified_cinematic_drums"],
        "waqar_rule": "Bendir for heritage Madih/Tawashih; Dammam, Tasa, Timpani & solemn cinematic drums for Mawkib/operetta gravitas; strictly zero club/dance beats.",
    },
}

MAQAM_AJNAS_AND_MODULATION_GRAPH = {
    "saba": {
        "arabic_name": "الصبا",
        "tonic": "D4",
        "lower_jins": "Jins Saba on D4 (D-E-half-flat-F-Gb)",
        "ghammaz": "F4 (overlapping Jins Hijaz on F4) & Bb4 (secondary Ghammaz: Jins Ajam or Nikriz)",
        "upper_jins": "Jins Hijaz on F4 -> Jins Ajam/Nikriz on Bb4",
        "quarter_tone_native": True,
        "verified_modulations": ["hijaz", "ajam", "bayati", "saba_zamzam"],
        "husseini_affect": "Deepest existential heartbreak, Masra' tragedy, and Minbar Na'i weeping.",
        "lyria4_modal_cue": "مقام الصبا بأرباع تون أصيلة مع تدرج مقامي عابر على جنس الحجاز في درجة الفا ثم العجم في الجواب والعودة إلى قرار الصبا",
    },
    "saba_zamzam": {
        "arabic_name": "صبا زمزم",
        "tonic": "D4",
        "lower_jins": "Jins Saba Zamzam on D4 (D-Eb-F-Gb)",
        "ghammaz": "F4 (overlapping Jins Hijaz on F4) & Bb4 (Jins Ajam)",
        "upper_jins": "Jins Hijaz on F4 -> Jins Ajam on Bb4",
        "quarter_tone_native": False,
        "verified_modulations": ["lami", "kurd", "hijaz", "saba"],
        "husseini_affect": "Diminished-4th Karbalaei tragic lament compatible with both pure acapella and solemn bowed studio beds.",
        "lyria4_modal_cue": "مقام صبا زمزم الحزين بربع منقوص كربلائي ينتقل بسلاسة عبر جنس الحجاز واللامي ثم يرجع لقرار الصبا زمزم",
    },
    "bayati": {
        "arabic_name": "البياتي",
        "tonic": "D4",
        "lower_jins": "Jins Bayati on D4 (D-E-half-flat-F-G)",
        "ghammaz": "G4 (4th degree)",
        "upper_jins": "Jins Nahawand or Jins Rast on G4",
        "quarter_tone_native": True,
        "verified_modulations": ["husseini", "nahawand", "rast", "hijaz", "saba"],
        "husseini_affect": "Intimate solemn devotion, Faizi elegy, Muthakkal majlis, and spiritual yearning.",
        "lyria4_modal_cue": "مقام البياتي بأرباع تون شرقية أصيلة يتدرج عبر غماز الصول إلى النهاوند أو الراست ثم يختم بقرار البياتي الدافئ",
    },
    "bayati_shuri": {
        "arabic_name": "البياتي الشوري",
        "tonic": "D4",
        "lower_jins": "Jins Bayati on D4 (D-E-half-flat-F-G)",
        "ghammaz": "G4 (4th degree)",
        "upper_jins": "Jins Hijaz on G4",
        "quarter_tone_native": True,
        "verified_modulations": ["hijaz", "bayati", "kurd", "saba"],
        "husseini_affect": "Dramatic sorrowful intensity suited to Iraqi Shoor, Bahrani Thulathi, and poignant Nazla.",
        "lyria4_modal_cue": "مقام البياتي الشوري بجنس بياتي في القرار وجنس حجاز مؤثر على غماز الصول",
    },
    "husseini": {
        "arabic_name": "الحسيني",
        "tonic": "D4",
        "lower_jins": "Jins Bayati on D4 (D-E-half-flat-F-G)",
        "ghammaz": "A4 (5th degree emphasized as melodic focal center)",
        "upper_jins": "Semi-Jins Husseini on G4 stressing A4 -> Jins Rast on G4",
        "quarter_tone_native": True,
        "verified_modulations": ["bayati", "saba", "rast", "suznak"],
        "husseini_affect": "Noble grieving tension on the 5th degree; flagship for Qatifi Faizi, Dashti, and Ibtihalat.",
        "lyria4_modal_cue": "مقام الحسيني بإبراز شجن الدرجة الخامسة الروحاني ثم الانحدار الخاشع نحو قرار البياتي",
    },
    "lami": {
        "arabic_name": "اللامي العراقي",
        "tonic": "D4",
        "lower_jins": "Jins Lami on D4 (D-Eb-F-G)",
        "ghammaz": "G4 (4th degree)",
        "upper_jins": "Jins Kurd on G4 (G-Ab-Bb-C)",
        "quarter_tone_native": False,
        "verified_modulations": ["kurd", "saba_zamzam", "bayati", "nahawand"],
        "husseini_affect": "Signature Southern Iraqi Euphrates & Karbalaei sorrow (zero quarter-tone in primary scale, deep flat-5th Ab gravity).",
        "lyria4_modal_cue": "مقام اللامي العراقي الجنوبي الأصيل بجنس لامي في القرار وجنس كرد شجي على غماز الصول دون انزلاق غربي",
    },
    "kurd": {
        "arabic_name": "الكرد",
        "tonic": "D4",
        "lower_jins": "Jins Kurd on D4 (D-Eb-F-G)",
        "ghammaz": "G4 (4th degree)",
        "upper_jins": "Jins Nahawand on G4 (G-A-Bb-C-D)",
        "quarter_tone_native": False,
        "verified_modulations": ["nahawand", "hijaz", "ajam", "lami"],
        "husseini_affect": "Contemporary Modern Studio elegy, warm reflective grief, and orchestral 12-TET compatibility.",
        "lyria4_modal_cue": "مقام الكرد الرثائي الوجداني يتنقل عبر غماز الصول إلى النهاوند والعجم العاطفي بوقار عميق",
    },
    "nahawand": {
        "arabic_name": "النهاوند",
        "tonic": "C4",
        "lower_jins": "Jins Nahawand on C4 (C-D-Eb-F-G)",
        "ghammaz": "G4 (5th degree)",
        "upper_jins": "Jins Hijaz or Jins Kurd on G4",
        "quarter_tone_native": False,
        "verified_modulations": ["hijaz", "kurd", "ajam", "nawa_athar"],
        "husseini_affect": "Epic cinematic grief, stately Mahdawi Nasheed, and modern studio bowed-string elegance.",
        "lyria4_modal_cue": "مقام النهاوند الجليل ينتقل عبر غماز الصول إلى جنس الحجاز أو الكرد بوقار سينمائي دافئ",
    },
    "hijaz": {
        "arabic_name": "الحجاز",
        "tonic": "D4",
        "lower_jins": "Jins Hijaz on D4 (D-Eb-F#-G)",
        "ghammaz": "G4 (4th degree)",
        "upper_jins": "Jins Nahawand or Jins Rast on G4",
        "quarter_tone_native": False,
        "verified_modulations": ["nahawand", "rast", "kurd", "bayati_shuri"],
        "husseini_affect": "Majestic desert grandeur, Qazwini epics, spiritual Tawashih, and heroic Mawkib openings.",
        "lyria4_modal_cue": "مقام الحجاز المهيب يتصاعد عبر غماز الصول إلى النهاوند أو الراست التراثي بوقار روحاني",
    },
    "hijaz_kar": {
        "arabic_name": "حجاز كار",
        "tonic": "C4",
        "lower_jins": "Jins Hijaz on C4 (C-Db-E-F)",
        "ghammaz": "G4 (5th degree)",
        "upper_jins": "Jins Hijaz on G4 (G-Ab-B-C)",
        "quarter_tone_native": False,
        "verified_modulations": ["hijaz", "nawa_athar", "nahawand", "kurd"],
        "husseini_affect": "Heroic Karbala epic, solemn Fusha Mawkib, and dramatic theatrical operetta.",
        "lyria4_modal_cue": "مقام حجاز كار الملحمي المتماثل بين القرار والجواب بوقار خطابي رصين",
    },
    "nawa_athar": {
        "arabic_name": "نوى أثر",
        "tonic": "C4",
        "lower_jins": "Jins Nikriz on C4 (C-D-Eb-F#-G)",
        "ghammaz": "G4 (5th degree)",
        "upper_jins": "Jins Hijaz on G4",
        "quarter_tone_native": False,
        "verified_modulations": ["nahawand", "hijaz_kar", "hijaz", "kurd"],
        "husseini_affect": "Poignant Ahsa/Qatif caravan elegy and dramatic nocturnal contemplation.",
        "lyria4_modal_cue": "مقام نوى أثر الدرامي الشجي بجنس النكريز في القرار وجنس الحجاز في الجواب",
    },
    "rast": {
        "arabic_name": "الراست",
        "tonic": "C4",
        "lower_jins": "Jins Rast on C4 (C-D-E-half-flat-F-G)",
        "ghammaz": "G4 (5th degree)",
        "upper_jins": "Jins Upper Rast (ascending B-half-flat) or Jins Nahawand (descending Bb) on G4",
        "quarter_tone_native": True,
        "verified_modulations": ["suznak", "sikah", "nahawand", "ajam"],
        "husseini_affect": "Dignified nobility, heritage Tawashih, caravan Hadi, and reverent Mawlid/Zafah.",
        "lyria4_modal_cue": "مقام الراست الوقور بأرباع التون الشرقية في الدرجة الثالثة والسابعة الصاعدة مع غماز الصول المهيب",
    },
    "suznak": {
        "arabic_name": "السوزناك",
        "tonic": "C4",
        "lower_jins": "Jins Rast on C4 (C-D-E-half-flat-F-G)",
        "ghammaz": "G4 (5th degree)",
        "upper_jins": "Jins Hijaz on G4 (G-Ab-B-C)",
        "quarter_tone_native": True,
        "verified_modulations": ["rast", "hijaz", "husseini", "nahawand"],
        "husseini_affect": "Classical spiritual Muwashah & Bitanah antiphonal ecstasy.",
        "lyria4_modal_cue": "مقام السوزناك التراثي بجنس راست في القرار وجنس حجاز روحاني على غماز الصول",
    },
    "sikah": {
        "arabic_name": "السيكاه",
        "tonic": "E-half-flat4",
        "lower_jins": "Jins Sikah on E-half-flat4 (E-half-flat-F-G)",
        "ghammaz": "G4 (3rd degree) & C5 (6th degree)",
        "upper_jins": "Jins Upper Rast on G4 -> Jins Rast on C5",
        "quarter_tone_native": True,
        "verified_modulations": ["rast", "bayati", "saba", "hijaz"],
        "husseini_affect": "Caravan Hadi, Rukbani captives' march, Abudhiyah pulpit lament, and Qatifi Jalwat.",
        "lyria4_modal_cue": "مقام السيكاه الأصيل المرتكز على درجة المي نصف بيمول مع انتقالات على غماز الصول والدو",
    },
    "ajam": {
        "arabic_name": "العجم",
        "tonic": "Bb3 / C4",
        "lower_jins": "Jins Ajam on tonic (12-TET major tetrachord)",
        "ghammaz": "5th degree (G4 on C4)",
        "upper_jins": "Jins Upper Ajam or Jins Nahawand on 5th degree",
        "quarter_tone_native": False,
        "verified_modulations": ["nahawand", "rast", "kurd", "sikah"],
        "husseini_affect": "Noble Mahdawi hopeful Nasheed, dignified Mawlid joy, and brief heroic emotional contrast.",
        "lyria4_modal_cue": "مقام العجم المهيب الرصين بوقار إنشادي متزن بعيد عن الصخب والابتذال",
    },
}

HUSSEINI_PROSODIC_RHYTHM_MATRIX = {
    "ramal_muthakkal": {
        "meter_ar": "بحر الرمل / المثقّل الكربلائي",
        "bpm_range": [54, 66],
        "time_signature": "4/4",
        "loopcraft_pattern": "traditional_majlis",
        "register_arc": "Qarar intimate verse -> Wasat build -> Jawab unison Mustahal -> Qarar Qafla",
    },
    "kamil_mawkib": {
        "meter_ar": "بحر الكامل / الفزاعية والموكب",
        "bpm_range": [74, 92],
        "time_signature": "4/4",
        "loopcraft_pattern": "mawkib_fazzaiya",
        "register_arc": "Strong Wasat narrative -> commanding Jawab choral refrain",
    },
    "rajaz_hamasi_shoor": {
        "meter_ar": "بحر الرجز / الحماسي والشور",
        "bpm_range": [112, 138],
        "time_signature": "4/4",
        "loopcraft_pattern": "shoor",
        "register_arc": "High-energy declamatory unison drive with controlled Qa'da breath drops",
    },
    "faizi_thulathi": {
        "meter_ar": "الطور الفائزي / الثلاثي البحراني والقطيفي",
        "bpm_range": [62, 74],
        "time_signature": "3/4",
        "loopcraft_pattern": "faizi_3_4",
        "register_arc": "Triple-cadence swaying lament on Bayati/Husseini with resonant choral lift",
    },
    "zanjeel_processional": {
        "meter_ar": "الزنجيل العراقي والمشاية",
        "bpm_range": [70, 82],
        "time_signature": "4/4",
        "loopcraft_pattern": "zanjeel",
        "register_arc": "Steady Dammam-anchored processional stride with solemn narrative clarity",
    },
    "bandari_mawkib_6_8": {
        "meter_ar": "الدرج الموكبي 6/8 الوقور",
        "bpm_range": [82, 96],
        "time_signature": "6/8",
        "loopcraft_pattern": "bandari_6_8",
        "register_arc": "Rolling compound-duple processional cadence with zero dance-pop styling",
    },
    "muwashah_tawashih": {
        "meter_ar": "الموشح والتوشيح الفصيح",
        "bpm_range": [68, 84],
        "time_signature": "4/4",
        "loopcraft_pattern": "muwashah_4_4",
        "register_arc": "Antiphonal Solo Munshid (pure Fusha [q]) answered by synchronized Bitanah choir",
    },
    "rubato_minbar_nai": {
        "meter_ar": "النعي المنبري المرسل (أبوذية / دارمي / ميمر / زهيري)",
        "bpm_range": None,
        "time_signature": "free_rubato",
        "loopcraft_pattern": None,
        "register_arc": "Unmeasured solo vocal arc: 6s closed-mouth Wannah -> Qarar -> Jawab climax -> Qarar decay",
    },
}

HUSSEINI_4LAYER_ONTOLOGY = {
    "layer_1_radood_solo": {
        "role": "Sovereign Center Foreground Lead Vocal (Mono-Locked)",
        "spatial_position": "Center (pan 0.0), upfront clarity (+3.5 to +6.5 dB over accompaniment)",
        "spectral_focus": "85 Hz HPF, warm 120-200 Hz chest body, cut 220-380 Hz mud, tame 2.2-3.8 kHz glare, De-Ess 5.5-8.5 kHz",
    },
    "layer_2_raddada_choir": {
        "role": "100% Time-Aligned Unison Male Congregation / Bitanah Choir",
        "spatial_position": "Balanced stereo image (width 0.35-0.55, Mawkib mono-safe correlation >= +0.35)",
        "spectral_focus": "90-120 Hz HPF, zero delayed canon echo, sidechain-ducked -2.5 to -3.5 dB beneath solo lead",
    },
    "layer_3_rhythmic_pulse": {
        "role": "Organic Bare-Palm Chest-Latm / Dammam (< 360 Hz) or Traditional Frame Daf",
        "spatial_position": "Mono sub-anchor (< 180 Hz strictly centered, organic crest factor 10-13 dB)",
        "spectral_focus": "50-180 Hz resonant thud body, sidechain-carving bass/bed at 4:1-6:1, zero pop backbeat snares",
    },
    "layer_4_atmospheric_modal_bed": {
        "role": "Human Ahaat/Zannah Drone (Pure Majlis) or Solemn Non-Lahwi Bowed/Ney Accompaniment (Modern Studio / Nasheed)",
        "spatial_position": "Wide lush hall depth with Mid-Side Reverb EQ (100-400 Hz Side HPF, 28-36 ms Pre-delay)",
        "spectral_focus": "Subservient emotional cushion preserving full-track dynamic breathing (LRA 6.0-11.5 LU)",
    },
}


def get_maqam_modulation_blueprint(maqam: str = "saba") -> dict:
    """Return MaqamWorld-verified Jins, Ghammaz pivot, quarter-tone status, and valid modulations."""
    key = (maqam or "saba").strip().lower()
    if key not in MAQAM_AJNAS_AND_MODULATION_GRAPH:
        key = "saba"
    info = dict(MAQAM_AJNAS_AND_MODULATION_GRAPH[key])
    info["maqam_key"] = key
    info["is_12tet_orchestral_safe"] = key in ORCHESTRAL_12TET_SAFE_MAQAMS
    return info

QARID_AND_POPULAR_ATWAR = {
    "qarid_classical_fusha": {
        "al_muthakkal_qarid": "Grave dignified Fusha Qarid with prolonged rhyme Madd (56-64 BPM or free rubato).",
        "al_hadi": "Caravan travel cadence on Maqam Sikah or Bayati evoking the Karbala journey (64-72 BPM).",
        "al_qazwini": "Sharp oratorical historical lamentation tone suited for solemn Karbala chronicles.",
    },
    "popular_heritage_colloquial": {
        "al_faezi": "Mulla Ali bin Fayez slow or ascending triple-cadence lament shared across Qatif, Bahrain & Iraq.",
        "al_rukbani": "Desert caravan elegiac lament on Maqam Sikah/Lami portraying the captives' march.",
        "al_zurayji": "Southern Iraqi Euphrates plaintive heritage Tor.",
        "al_janubi": "Deep emotional Southern Iraqi mourning melody.",
        "al_mullai": "Classic Najafi/Karbalaei Mulla storytelling recitative cadence.",
        "al_jamarat": "Bahraini heritage poetic elegy form pioneered by Mulla Atiya Al-Jamri.",
        "al_maymar_and_nayel": "Iraqi colloquial lyrical quatrain/couplet meters for emotional mourning.",
        "al_jalwat": "Celebratory Qatifi & Bahraini Mawlid/wedding devotional chants on Rast, Sikah & Ajam.",
    },
}

POETIC_METERS_CATALOG = {
    "nassari": {
        "arabic_name": "وزن النصّاري",
        "rhyme_scheme": "AAAB",
        "typical_syllables_per_hemistich": (7, 9),
        "compatible_atwar": [
            "tor_nai_kashi", "tor_ashouri", "tor_rukbani", "tor_janoubi",
            "tor_zaarijawi", "tor_muthakkal", "tor_darj_karbalai",
        ],
    },
    "faizi": {
        "arabic_name": "وزن الفايزي (البحراني)",
        "rhyme_scheme": "AAAX / AABB",
        "typical_syllables_per_hemistich": (8, 16),
        "compatible_atwar": [
            "tor_faizi_bahrani", "tor_muthakkal_bahrani", "tor_tawshih_bahrani", "tor_waqfa_bahrani",
        ],
    },
    "mujarradat": {
        "arabic_name": "وزن المجرّدات (المهداد / النعي)",
        "rhyme_scheme": "AAAA",
        "typical_syllables_per_hemistich": (7, 9),
        "compatible_atwar": ["tor_nai_mujarrad", "tor_ashouri", "tor_muthakkal", "tor_mullai"],
    },
    "abudhiyah": {
        "arabic_name": "وزن الأبوذية العراقية",
        "rhyme_scheme": "3 homophonous Jinas lines + 4th ending in -يَّه",
        "typical_syllables_per_hemistich": (10, 12),
        "compatible_atwar": ["tor_lami_iraqi", "tor_huwaizawi", "tor_zaarijawi", "tor_shushtari", "tor_nayli"],
    },
    "zuhayri_mawal": {
        "arabic_name": "وزن الموّال السبعوي (الزهيري)",
        "rhyme_scheme": "7 lines (AAA B AAA or AAA BBB A with 4th-line Arq pivot)",
        "typical_syllables_per_hemistich": (11, 14),
        "compatible_atwar": ["tor_mawal_iraqi", "tor_rukbani", "tor_dashti", "tor_kashi"],
    },
    "tajleeb": {
        "arabic_name": "وزن التجليبة",
        "rhyme_scheme": "AABB / ABCB",
        "typical_syllables_per_hemistich": (7, 9),
        "compatible_atwar": ["tor_tajleeb_furati", "tor_nai_mujarrad", "tor_ashouri", "tor_mullai"],
    },
    "rukbani": {
        "arabic_name": "وزن الركباني / الحدي",
        "rhyme_scheme": "AAAB / ABCB",
        "typical_syllables_per_hemistich": (6, 8),
        "compatible_atwar": ["tor_rukbani", "tor_hadi", "tor_darj_karbalai", "tor_ashouri"],
    },
    "daksani": {
        "arabic_name": "وزن الدكسني",
        "rhyme_scheme": "AAAB",
        "typical_syllables_per_hemistich": (6, 8),
        "compatible_atwar": ["tor_nai_mujarrad", "tor_mullai", "tor_janoubi"],
    },
    "muwashah": {
        "arabic_name": "وزن الموشّح والتوشيح",
        "rhyme_scheme": "Multi-stanza with unified Lazima",
        "typical_syllables_per_hemistich": (6, 10),
        "compatible_atwar": [
            "tor_tawshih_bahrani", "tor_bahrani_thulathi", "tor_bahrani_rubai",
            "tor_bahrani_haidari", "tor_darj_karbalai",
        ],
    },
    "iraqi_hosa": {
        "arabic_name": "وزن الهوسة العشائرية العراقية",
        "rhyme_scheme": "3+1 Arjooza (AAA fast delivery + B 115-130 BPM crowd Ribat)",
        "typical_syllables_per_hemistich": (7, 10),
        "compatible_atwar": ["tor_hosa_iraqi"],
    },
    "fazzaiya": {
        "arabic_name": "وزن الفزاعية والرباطات الموكبية",
        "rhyme_scheme": "AAAB / AAAA rapid heroic refrain (Ribatat)",
        "typical_syllables_per_hemistich": (6, 9),
        "compatible_atwar": ["tor_fazzaiya_karbalai", "tor_bahrani_haidari", "tor_darj_karbalai"],
    },
}

PERFORMANCE_ATWAR_CATALOG = {
    "tor_nai_kashi": {
        "arabic_name": "طور النعي الكاشي / المنبري",
        "school": "iraqi_bahrani",
        "primary_maqam": "hijaz",
        "default_bpm": None,
        "tempo_mode": "free_rubato",
        "delivery_rule": "مدّ الكلمة الثانية والأخيرة مع ترجيع خفيف وونّة منبرية في القفلة",
    },
    "tor_ashouri": {
        "arabic_name": "الطور العاشوري التفاعلي",
        "school": "iraqi",
        "primary_maqam": "saba",
        "default_bpm": 58,
        "delivery_rule": "مدّ الكلمة الأخيرة وقطع الصوت فجأة (1.5s) لمشاركة المعزين بـ (آه .. آه)",
    },
    "tor_muthakkal_bahrani": {
        "arabic_name": "طور المثكّل البحراني / القطيفي",
        "school": "bahrani",
        "primary_maqam": "saba",
        "default_bpm": 56,
        "delivery_rule": "شجن وقور متدرج مع ونّة بحرانية منكسرة في آخر كل شطر",
    },
    "tor_faizi_bahrani": {
        "arabic_name": "الطور الفايزي البحراني الأصيل",
        "school": "bahrani",
        "primary_maqam": "hijaz",
        "default_bpm": 62,
        "delivery_rule": "اتزان الافتتاح ثم مدّ الكلمة الثالثة بترجيع حلقي وختم الشطر بالونّة",
    },
    "tor_bahrani_thulathi": {
        "arabic_name": "طور العزاء البحراني الثلاثي (الموكبي)",
        "school": "bahrani",
        "primary_maqam": "bayati",
        "default_bpm": 76,
        "delivery_rule": "ضربتان متقاربتان (دم-دم) + ضربة ثالثة ثقيلة مع وقفة تنفسية وتبادل الفوجين",
    },
    "tor_bahrani_rubai": {
        "arabic_name": "طور العزاء البحراني الرباعي",
        "school": "bahrani",
        "primary_maqam": "bayati",
        "default_bpm": 72,
        "delivery_rule": "أربع ضربات صدرية متزنة (3 مسير + 1 ارتكاز) مع نظام الفوجين المتقابلين",
    },
    "tor_bahrani_haidari": {
        "arabic_name": "الطور الحيدري الملحمي البحراني",
        "school": "bahrani",
        "primary_maqam": "hijaz",
        "default_bpm": 96,
        "delivery_rule": "إيقاع موكبي حماسي متصاعد بضربات صدرية حادة في رثاء الأبطال والعباس (ع)",
    },
    "tor_waqfa_bahrani": {
        "arabic_name": "طور الوقفة البحرانية (التجنيزة)",
        "school": "bahrani",
        "primary_maqam": "saba",
        "default_bpm": 104,
        "delivery_rule": "توقف المسير لترديد أبيات قصيرة مكثفة سريعة الإيقاع بتناوب الفوج الأول والثاني",
    },
    "tor_zaarijawi": {
        "arabic_name": "الطور الزريجاوي (طور الكعبي)",
        "school": "iraqi",
        "primary_maqam": "sikah",
        "default_bpm": None,
        "tempo_mode": "free_rubato",
        "delivery_rule": "وتيرة متأرجحة مع مدّ وترجيع خفيفين وصعود ونزول بدون ونّة",
    },
    "tor_huwaizawi": {
        "arabic_name": "الطور الحويزاوي",
        "school": "iraqi",
        "primary_maqam": "lami",
        "default_bpm": None,
        "tempo_mode": "free_rubato",
        "delivery_rule": "مدّات حنجرية عالية في الجواب في مقام اللامي والصبا مع كسرة فراتية",
    },
    "tor_fazzaiya_karbalai": {
        "arabic_name": "طور الفزاعية والرباط الكربلائي",
        "school": "iraqi",
        "primary_maqam": "hijaz",
        "default_bpm": 84,
        "delivery_rule": "دخول متسارع حاسم بنداء النخوة ثم ردّة جماعية قاطعة بضربات صدر حادة ومنتظمة",
    },
    "tor_tawshih_shia": {
        "arabic_name": "طور التوشيح والنشيد الولائي",
        "school": "iraqi_bahrani",
        "primary_maqam": "rast",
        "default_bpm": 86,
        "delivery_rule": "أداء إنشادي وقور متوازن المقام بالدف الهادئ أو الأكابيلا الجماعية دون لطم صدري",
    },
}

MASTERWORK_DIRECTION_BLUEPRINTS = {
    "vintage_telephone_intro_to_full_drop": {
        "reference_masterwork": "جابر يا جابر",
        "technique": "Bandpass 300-2800 Hz archive/nostalgia EQ during opening intro -> explosive full-bandwidth studio drop",
        "dsp_function": "apply_vintage_telephone_intro_fx",
    },
    "cadential_qada_rhythm_mute_shift": {
        "reference_masterwork": "الكعدة الحسينية",
        "technique": "Mute rhythm completely on soaring solo melisma over dark humming/bowed bed, then enter new poetic meter",
        "dsp_function": "apply_dramatic_audio_drop",
    },
    "half_double_time_and_progressive_bpm_gears": {
        "reference_masterwork": "التنقل الإيقاعي المتدرج",
        "technique": "Shift between long narrative lines and short staccato Muwashah meters using 0.5x / 2.0x gears or structured +15-20 BPM step-ups",
        "verified_gear_ratios": [0.5, 1.0, 1.25, 2.0],
    },
    "qarar_to_jawab_vocal_pitch_arc": {
        "reference_masterwork": "تدرج القرار إلى الجواب (+7..+12 st)",
        "technique": "Climb 6 to 12 semitones from solemn chest-voice Qarar intro to soaring emotional Jawab chorus/climax",
        "empirical_range_semitones": [6.8, 11.9],
    },
    "stereo_width_breathing_and_vocal_stacking": {
        "reference_masterwork": "التنفس الستيريو بين المنفرد والكورال",
        "technique": "Contrast intimate center-mono solo Radood with wide stereo male unison & harmonic choir walls (+3.1 to +6.2 dB side expansion)",
        "empirical_range_db": [3.1, 6.2],
        "dsp_function": "apply_mid_side_vocal_stacking_enhancer",
    },
}

MULTI_MAQAM_MELODIC_FINGERPRINT_LIBRARY = {
    "v60_bahrani_cradle_nahawand_kurd_saba_64bpm": {
        "school": "School 03 & 07 — Bahrani Modern Studio Muwashah",
        "dialect": "bahrani",
        "axis": "axis_3_modern_studio_solemn",
        "bpm": 64,
        "maqam_arc": ["nahawand", "kurd", "saba"],
        "dsp_mode": "karbalaei_studio_master",
        "empirical_exp": "Exp 22 (3a1846ce, 9.8/10, 0.00% pop snare)",
        "sound_prompt": (
            "لطمية وموشح مهد بحراني استوديوي وقور وحزين، 64 BPM مع وقفات كعدة هادئة، على مقام النهاوند يتدرج إلى "
            "الكرد والصبا بأداء رادود بحراني باريتون دافئ متصدر في المقدمة وكورال مأتمي متزامن في اللازمة، مع نبض "
            "لطم صدر عميق وخلفية موسيقية حزينة وقورة (warm low bowed orchestral accompaniment, mournful reed ney, "
            "subtle atmospheric dark harmonic bed)؛ avoid upbeat dance grooves, fast club tempo, commercial pop styling."
        ),
    },
    "v60_bahrani_muwashah_bayati_hijaz_saba_72bpm": {
        "school": "School 03 — Bahrani Multi-Meter Muwashah",
        "dialect": "bahrani",
        "axis": "axis_3_modern_studio_solemn",
        "bpm": 72,
        "maqam_arc": ["bayati", "bayati_shuri", "hijaz", "saba"],
        "dsp_mode": "karbalaei_studio_master",
        "empirical_exp": "Exp 21-A & Exp 21-B (multi-meter Muwashah)",
        "sound_prompt": (
            "موشح حسيني بحراني استوديوي متعدد الأوزان على مقام البيات والحجاز والصبا بسرعة 72 BPM مع وقفات كعدة، "
            "بصوت رادود بحراني باريتون جهوري متصدر وترديد مأتمي جماعي متزامن، يجمع بين نبض لطم الصدر البشري العميق "
            "وخلفية موسيقية وقورة حزينة (warm low bowed orchestral accompaniment, mournful reed ney, subtle atmospheric "
            "dark harmonic bed)؛ avoid upbeat dance grooves, commercial pop styling, or bright celebratory rhythms."
        ),
    },
    "v60_epic_fusha_mawkib_hijaz_kar_88_to_96bpm": {
        "school": "School 03 & 02 — Epic Fusha/Bahrani Ashura Mawkib & Haidari Gear-Up",
        "dialect": "fusha",
        "axis": "axis_2_mawkib_procession",
        "bpm": 88,
        "maqam_arc": ["hijaz_kar", "hijaz", "bayati_shuri"],
        "dsp_mode": "zanjeel_bahrani",
        "empirical_exp": "Exp 23 (88->96 BPM Haidari gear jump)",
        "sound_prompt": (
            "أكابيلا موكبية حيدرية عاشورائية مهيبة باللغة العربية الفصحى على مقام حجاز كار بسرعة 88 BPM، بصوت "
            "رادود باريتون جهوري متصدر وترديد جماعي موكبي متزامن مع نبض لطم صدر حاد ومهيب وإيقاع موكبي تراثي؛ "
            "avoid upbeat dance grooves or commercial pop styling."
        ),
    },
    "v60_iraqi_karbalaei_pure_saba_zamzam_lami_58bpm": {
        "school": "School 01 & 04 — Pure Iraqi Karbalaei Muthakkal & Nazla",
        "dialect": "iraqi",
        "axis": "axis_1_pure_acapella",
        "bpm": 58,
        "maqam_arc": ["saba_zamzam", "lami", "hijaz", "lami"],
        "dsp_mode": "karbalaei_studio_master",
        "empirical_exp": "Exp 24-A & Exp 24-B (Pure Axis 1 58 BPM)",
        "sound_prompt": (
            "أكابيلا صوتية بشرية خالصة بدون موسيقى وبدون أي آلات عزف (Pure unaccompanied human vocal a cappella) — "
            "لطمية حسينية كربلائية مجلسية ثقيلة على مقام صبا زمزم واللامي العراقي بسرعة 58 BPM، بصوت رادود باريتون "
            "عراقي دافئ متصدر وردّادة رجالية متزامنة بصوت واحد في المستهل ونبض لطم صدر بشري مكتوم باليد حصراً."
        ),
    },
    "v60_iraqi_euphrates_nassari_lami_56bpm": {
        "school": "School 04 & 08 — Southern Iraqi Euphrates Nassari & Basra Funeral Muthakkal",
        "dialect": "iraqi",
        "axis": "axis_1_pure_acapella",
        "bpm": 56,
        "maqam_arc": ["lami", "saba", "lami"],
        "dsp_mode": "thaqeel_muwazza",
        "empirical_exp": "Corpus School 04/08 Muthakkal 56 BPM",
        "sound_prompt": (
            "أكابيلا صوتية بشرية خالصة بدون موسيقى وبدون أي آلات عزف — لطمية نصاري فراتية ومثكّل جنائزي على مقام "
            "اللامي والصبا بسرعة 56 BPM، بصوت رادود باريتون عميق متصدر وردّادة رجالية متزامنة ونبض لطم صدر بشري بطيء مكتوم."
        ),
    },
    "v60_iraqi_rapid_shoor_kurd_bayati_shuri_124bpm": {
        "school": "School 05 — Iraqi Rapid Shoor & Haidari Majlis",
        "dialect": "iraqi",
        "axis": "axis_1_pure_acapella",
        "bpm": 124,
        "maqam_arc": ["kurd", "bayati_shuri", "hijaz"],
        "dsp_mode": "shoor",
        "empirical_exp": "Exp 25 (124 BPM Iraqi Shoor)",
        "sound_prompt": (
            "أكابيلا صوتية بشرية خالصة بدون موسيقى وبدون أي آلات عزف — لطمية شور كربلائية حماسية متسارعة على مقام "
            "الكرد وبياتي شوري بسرعة 124 BPM، بصوت رادود عراقي جهوري وترديد جماعي متلاحم مع نبض لطم صدر سريع متزامن."
        ),
    },
    "v60_minbar_rubato_abudhiyah_nai_sikah_saba_0bpm": {
        "school": "Minbar Khutaba — Strict Free-Meter Rubato Abudhiyah & Na'i",
        "dialect": "iraqi",
        "axis": "axis_1_pure_solo_rubato",
        "bpm": None,
        "tempo_mode": "free_rubato",
        "maqam_arc": ["sikah", "saba", "lami"],
        "dsp_mode": "nai",
        "empirical_exp": "Exp 26-A (free-meter rubato solo voice)",
        "sound_prompt": (
            "أكابيلا صوتية بشرية فردية خالصة بدون موسيقى وبدون أي آلات عزف وبدون إيقاع — نعي وأبوذية منبرية عراقية "
            "حزينة بأداء فردي مرسل حرّ الوزن على مقام السيكاه والصبا (free-meter unmeasured rubato solo human vocal "
            "recitative without steady rhythmic pulse) بصوت خطيب باريتون شجي في المقدمة وختام همهمي مغلق الفم."
        ),
    },
    "v60_classical_devotional_tawashih_rast_ajam_86bpm": {
        "school": "Classical Devotional Tawashih & Madih — Radiant Fusha Choral",
        "dialect": "fusha",
        "axis": "axis_devotional_tawashih",
        "bpm": 86,
        "maqam_arc": ["rast", "ajam", "rast"],
        "dsp_mode": "vocal_pure_master",
        "empirical_exp": "Exp 26-B (9.5/10, Rast -> Ajam devotional choir)",
        "sound_prompt": (
            "أكابيلا صوتية بشرية خالصة بدون موسيقى وبدون أي آلات عزف — توشيح ومديح ديني إسلامي وقور باللغة العربية "
            "الفصحى ومخارج التجويد الواضحة على مقام الراست والعجم بسرعة 86 BPM، بصوت منشد باريتون متصدر وبطانة "
            "رجالية متزامنة في قبة مسجد واسعة؛ avoid modern commercial pop phrasing."
        ),
    },
    "v60_bahrani_thulathi_bayati_shuri_nawa_athar_76bpm": {
        "school": "School 03 & 07 — Bahrani Triple-Pulse Thulathi",
        "dialect": "bahrani",
        "axis": "axis_1_pure_acapella",
        "bpm": 76,
        "maqam_arc": ["bayati_shuri", "nawa_athar", "bayati"],
        "dsp_mode": "bahrani_thulathi",
        "empirical_exp": "Corpus School 03/07 76 BPM Triple-Pulse",
        "sound_prompt": (
            "أكابيلا صوتية بشرية خالصة بدون موسيقى وبدون أي آلات عزف — لطم ثلاثي بحراني موكبي على مقام بياتي شوري "
            "ونوى أثر بسرعة 76 BPM بضربات صدر ثلاثية متزامنة وصوت رادود بحراني باريتون متصدر وردّادة مأتمية متزامنة."
        ),
    },
    "v60_ahsa_bujabara_qafila_nawa_athar_hijaz_60bpm": {
        "school": "School 02 — Ahsa & Qatif Monumental Ashouri Qafila",
        "dialect": "bahrani",
        "axis": "axis_3_modern_studio_solemn",
        "bpm": 60,
        "maqam_arc": ["nawa_athar", "hijaz", "saba"],
        "dsp_mode": "modern_studio_ney_strings",
        "empirical_exp": "Corpus School 02 Qafila 60 BPM",
        "sound_prompt": (
            "لطمية قافلة عاشورائية إحسائية-بحرانية استوديوية مهيبة على مقام نوى أثر والحجاز والصبا بسرعة 60 BPM، "
            "بصوت رادود باريتون جهوري متصدر وكورال مأتمي متزامن، تجمع بين نبض لطم الصدر البشري العميق وخلفية موسيقية "
            "حزينة وقورة (warm low bowed orchestral accompaniment, mournful reed ney, subtle atmospheric dark harmonic bed)؛ "
            "avoid upbeat dance grooves or commercial pop styling."
        ),
    },
    "v60_najafi_dialogic_nazla_bayati_kurd_70bpm": {
        "school": "School 06 — Iraqi Najafi Dialogic Melodic Nazla",
        "dialect": "iraqi",
        "axis": "axis_1_pure_acapella",
        "bpm": 70,
        "maqam_arc": ["bayati", "kurd", "hijaz"],
        "dsp_mode": "latm",
        "empirical_exp": "Corpus School 06 70 BPM Dialogic Nazla",
        "sound_prompt": (
            "أكابيلا صوتية بشرية خالصة بدون موسيقى وبدون أي آلات عزف — نزلة حسينية نجفية كربلائية حوارية على مقام "
            "البيات والكرد والحجاز بسرعة 70 BPM، بصوت رادود عراقي دافئ متصدر وردّادة رجالية متزامنة مع نبض لطم صدر رصين."
        ),
    },
    "v60_farsi_epic_zamineh_hijaz_kar_kurd_68bpm": {
        "school": "School 09 — Epic Processional Zamineh & Heroic Elegy",
        "dialect": "iraqi",
        "axis": "axis_4_cinematic_sub_foley",
        "bpm": 68,
        "maqam_arc": ["hijaz_kar", "kurd", "nahawand"],
        "dsp_mode": "cinematic_foley_latmiya",
        "empirical_exp": "Corpus School 09 68 BPM Zamineh",
        "sound_prompt": (
            "زمينة حسينية موكبية استوديوية مهيبة على مقام حجاز كار والكرد بسرعة 68 BPM، بصوت باريتون جهوري عميق "
            "وكورال موكبي ضخم مع نبض لطم صدر عميق وخلفية درامية حزينة وقورة (warm low bowed orchestral accompaniment, "
            "subtle atmospheric dark harmonic bed)؛ avoid upbeat dance grooves or commercial pop styling."
        ),
    },
    "v61_qatifi_faezi_husseini_saba_66bpm": {
        "school": "School 02 & 03 — Eastern Arabian Qatifi & Hasawi Heritage Faezi",
        "dialect": "qatifi",
        "axis": "axis_1_pure_acapella",
        "bpm": 66,
        "maqam_arc": ["husseini", "bayati", "saba"],
        "dsp_mode": "bahrani_muthakkal",
        "empirical_exp": "Exp 29 (9.4/10, pure Qatifi-Hasawi Faezi)",
        "sound_prompt": (
            "أكابيلا صوتية بشرية خالصة بدون موسيقى وبدون أي آلات عزف — لطمية فائزية قطيفية-حساوية تراثية على مقام "
            "الحسيني والصبا بسرعة 66 BPM، بصوت رادود قطيفي دافئ متصدر وترديد مأتمي متزامن ونبض لطم صدر بشري مكتوم."
        ),
    },
    "v61_minbar_dashti_qatifi_nai_0bpm": {
        "school": "Minbar Khutaba — Tor Dashti & Qatifi Free-Meter Rubato Na'i",
        "dialect": "qatifi",
        "axis": "axis_1_pure_solo_rubato",
        "bpm": None,
        "tempo_mode": "free_rubato",
        "maqam_arc": ["husseini", "bayati", "saba"],
        "dsp_mode": "nai",
        "empirical_exp": "Minbar Dashti/Qatifi Free-Meter Rubato",
        "sound_prompt": (
            "أكابيلا صوتية بشرية فردية خالصة بدون موسيقى وبدون أي آلات عزف وبدون إيقاع — نعي منبري قطيفي بطور الدشتي "
            "على مقام الحسيني والصبا بأداء فردي مرسل حرّ الوزن (free-meter rubato solo recitative without steady rhythmic "
            "pulse) بصوت خطيب باريتون شجي وختام همهمي مغلق الفم."
        ),
    },
    "v61_qatifi_bahrani_jalwat_mawlid_ajam_rast_98bpm": {
        "school": "Celebratory Shia Mawlid & Wilayah — Eastern Arabian Jalwat",
        "dialect": "qatifi",
        "axis": "axis_joyful_jalwat_nasheed",
        "bpm": 98,
        "maqam_arc": ["ajam", "rast", "suznak"],
        "dsp_mode": "vocal_pure_master",
        "empirical_exp": "Exp 27 (9.3/10, Qatifi-Bahrani Mawlid Jalwat)",
        "sound_prompt": (
            "جلوة ومولد إسلامي قطيفي-بحراني مبهج ووقور على مقام العجم والراست والسوزناك بسرعة 98 BPM، بصوت منشد "
            "متصدر وكورال جماعي مبتهج مع إيقاع دف إطاري تراثي وقور؛ avoid upbeat dance grooves or commercial pop styling."
        ),
    },
    "v61_classical_muwashah_ibtihal_husseini_suznak_74bpm": {
        "school": "Classical Heritage Religious Muwashah & Ibtihal with Male Bitanah Choir",
        "dialect": "fusha",
        "axis": "axis_devotional_tawashih",
        "bpm": 74,
        "maqam_arc": ["husseini", "suznak", "hijaz", "rast"],
        "dsp_mode": "vocal_pure_master",
        "empirical_exp": "Exp 28 (9.9/10, Husseini Ibtihal -> 74 BPM Suznak Muwashah + Bitanah)",
        "sound_prompt": (
            "أكابيلا صوتية بشرية خالصة بدون موسيقى وبدون أي آلات عزف — ابتهال وتوشيح ديني تراثي باللغة العربية الفصحى "
            "ومخارج التجويد الواضحة يبدأ بإرسال حرّ على مقام الحسيني ثم ينتقل لموشح السوزناك بسرعة 74 BPM بصوت منشد "
            "باريتون متصدر وبطانة رجالية متزامنة؛ avoid modern commercial pop phrasing."
        ),
    },
    "v62_orchestral_mahdawi_anthem_nahawand_kurd_78bpm": {
        "school": "Axis 5 — Contemporary Dignified Non-Lahwi Orchestral Shia Mahdawi Anthem",
        "dialect": "fusha",
        "axis": "axis_5_dignified_orchestral_waqar",
        "bpm": 78,
        "maqam_arc": ["nahawand", "kurd", "ajam"],
        "dsp_mode": "vocal_pure_master",
        "empirical_exp": "Axis 5 Mahdawi Anthem (12-TET-Safe Orchestral Maqam Lock NC36)",
        "sound_prompt": (
            "نشيد مهدوي إسلامي أوركسترالي وقور وملهم باللغة العربية الفصحى على مقام النهاوند والكرد والعجم بسرعة "
            "78 BPM، بصوت منشد باريتون جهوري متصدر وكورال رجالي مهيب مع مرافقة موسيقية أوركسترالية وقورة وإيقاع "
            "مسير رزين (warm low bowed orchestral accompaniment, subtle atmospheric harmonic bed)؛ "
            "avoid upbeat dance grooves, fast club tempo, commercial pop styling."
        ),
    },
    "v62_qarid_hadi_qazwini_caravan_sikah_bayati_68bpm": {
        "school": "Classical Qarid & Caravan Atwar — Al-Hadi, Al-Qazwini & Al-Rukbani",
        "dialect": "fusha",
        "axis": "axis_3_modern_studio_solemn",
        "bpm": 68,
        "maqam_arc": ["sikah", "bayati", "saba"],
        "dsp_mode": "karbalaei_studio_master",
        "empirical_exp": "Qarid Atwar Canon (Al-Hadi & Al-Qazwini 68 BPM)",
        "sound_prompt": (
            "قريض عربي فصيح بطور الحدي والقزويني والركباني على مقام السيكاه والبيات والصبا بسرعة 68 BPM، بصوت منشد "
            "باريتون رصين في المقدمة مع مرافقة حزينة وقورة (mournful reed ney, subtle atmospheric dark harmonic bed)؛ "
            "avoid upbeat dance grooves or commercial pop styling."
        ),
    },
    "v62_dialect_hybrid_epic_operetta_hijaz_nahawand_84bpm": {
        "school": "Modern Shia Epic Historical Operetta — Fusha Narrative + Colloquial Climax",
        "dialect": "iraqi_bahrani",
        "axis": "axis_5_dignified_orchestral_waqar",
        "bpm": 84,
        "maqam_arc": ["hijaz", "nahawand", "ajam"],
        "dsp_mode": "vocal_pure_master",
        "empirical_exp": "Dialect-Hybrid Epic Operetta 84 BPM",
        "sound_prompt": (
            "أوبريت تاريخي إسلامي ملحمي وقور يجمع السرد الفصيح بالخاتمة الوجدانية على مقام الحجاز والنهاوند والعجم "
            "بسرعة 84 BPM، بصوت منشد باريتون متصدر وكورال ملحمي مهيب مع مرافقة أوركسترالية وقورة وإيقاع موكبي "
            "رصين؛ avoid upbeat dance grooves, fast club tempo, commercial pop styling."
        ),
    },
}

MODERN_LATMIYA_FOUR_AXES = {
    "axis_1_human_voice_choral_and_body_latm": {
        "arabic_title": "المحور الأول: الصوت البشري، الكورال، وإيقاع الجسد (الركيزة الأساس)",
        "core_elements": [
            "radood_baritone_maqam_mastery_saba_bayati_hijaz_lami",
            "multi_layer_choral_harmony_and_humming_pads",
            "live_and_sampled_bare_chest_body_latm_percussion",
        ],
        "recommended_dsp_modes": ["karbalaei_studio_master", "thaqeel_muwazza", "bahrani_muthakkal", "vocal_pure_master"],
    },
    "axis_2_traditional_mawkib_procession_instruments": {
        "arabic_title": "المحور الثاني: الآلات التقليدية في المواكب",
        "core_elements": [
            "dammam_and_procession_frames",
            "brass_cymbals_tasa_sunoog",
            "mournful_heroic_procession_brass_fanfare",
        ],
        "recommended_dsp_modes": ["zanjeel_iraqi", "zanjeel_bahrani", "bandari"],
    },
    "axis_3_modern_studio_solemn_accompaniment": {
        "arabic_title": "المحور الثالث: المرافقة الاستوديوية الوقورة (الحزن الدافئ بدون صخب راقص)",
        "core_elements": [
            "mournful_reed_ney_intros_and_interludes",
            "warm_low_bowed_orchestral_accompaniment",
            "deep_bare_palm_chest_latm_pulse",
        ],
        "recommended_dsp_modes": ["karbalaei_studio_master", "modern_studio_ney_strings", "studio_arranged"],
    },
    "axis_4_electronic_engineering_and_dramatic_foley": {
        "arabic_title": "المحور الرابع: الهندسة الصوتية والمؤثرات الدرامية",
        "core_elements": [
            "subtle_atmospheric_dark_harmonic_bed",
            "historical_karbala_foley_swords_horses_wind_fire",
            "precision_studio_chest_latm_reinforcement",
        ],
        "recommended_dsp_modes": ["cinematic_foley_latmiya", "heavy_clip"],
    },
}

SACRED_AND_CELEBRATORY_ARTS_TAXONOMY = {
    "1_elegiac_and_hussaini_arts": {
        "title_ar": "1. الفنون الرثائية والحسينية (الأداء الشجي والحزين)",
        "genres": {
            "nai": {
                "title_ar": "النعي الحسيني المنبري الحر",
                "bpm_rule": "Free-Tempo Rubato (إرسال حر غير مقيد بإيقاع؛ بدون أي قيمة BPM رقمية)",
                "approved_maqamat": ["saba", "lami", "bayati", "husseini", "sikah"],
                "popular_meters": [
                    "الدارمي (--validate-darmi)",
                    "الأبوذية (--validate-abudhiyah)",
                    "الميمر (--validate-mimar)",
                    "الزهيري (--validate-zuhayri)",
                    "الفائزي (--validate-faizi)",
                ],
            },
            "latmiya_traditional_majlis": {
                "title_ar": "اللطمية المجلسية التقليدية (أكابيلا بشرية 100% + لطم صدر)",
                "bpm_rule": "54-68 BPM Muthakkal/Nazla | 74-96 BPM Mawkib/Fazzaiya | 115-140 BPM Shoor",
                "approved_maqamat": ["saba", "saba_zamzam", "bayati", "bayati_shuri", "hijaz", "lami", "kurd", "nahawand"],
                "percussion_law": "100% unaccompanied human vocals + deep bare-palm chest-latm pulse (<360 Hz)",
            },
            "latmiya_modern_studio": {
                "title_ar": "اللطمية الاستوديوية الحديثة (لطم صدر + مرافقة موسيقية حزينة وقورة)",
                "bpm_rule": "56-76 BPM Solemn Modern Studio Pulse",
                "approved_maqamat": ["kurd", "nahawand", "saba", "saba_zamzam", "bayati", "lami"],
                "percussion_law": "Deep bare-palm/studio chest-latm + dignified solemn mournful instrumentation; zero pop backbeat/dance grooves",
            },
        },
    },
    "2_celebratory_and_spiritual_arts": {
        "title_ar": "2. الفنون الاحتفالية والروحانية (الأداء المبهج والمديح)",
        "genres": {
            "tawashih_ibtihalat_muwashah": {
                "title_ar": "التواشيح والابتهالات والموشحات الدينية التراثية",
                "bpm_rule": "Free-Meter Rubato (Ibtihalat >= 48s) | 68-84 BPM (Tawashih/Muwashah)",
                "approved_maqamat": ["rast", "suznak", "hijaz", "husseini", "bayati", "saba"],
                "arrangement": "Classical Fusha Tajweed/Makharij ([q] uvular protection) + Bitanah choral responsorial architecture",
            },
            "nasheed": {
                "title_ar": "الأناشيد الإسلامية (مصحوبة بمرافقة وقورة أو أكابيلا صافية)",
                "bpm_rule": "78-112 BPM Inspiring Dignified Pulse",
                "approved_maqamat": ["bayati", "rast", "ajam", "nahawand", "suznak"],
                "arrangement": "accompanied (choir + natural Daf frame pulse & solemn accompaniment) OR acapella (100% human harmonies); zero chest-latm or elegy tropes",
            },
            "mawlid_jalwat_zafah_operetta": {
                "title_ar": "المواليد والجلوات والزفات المحافظة والأوبريت الإسلامي",
                "bpm_rule": "78-84 BPM (Operetta) | 92-118 BPM (Mawlid/Jalwat/Zafah)",
                "approved_maqamat": ["ajam", "rast", "suznak", "sikah", "nahawand", "hijaz"],
                "arrangement": "Joyful or epic non-lahwi choir + Daf/Dammam/solemn orchestral accompaniment; strictly zero chest-latm",
            },
        },
    },
}

WAQAR_AND_MODERNIZATION_LAWS = {
    "1_non_lahwi_fiqh_gate": "عدم التشبه بمجالس اللهو والغناء (تجنب الألحان والإيقاعات الراقصة أو المبتذلة)",
    "2_vocal_forward_sovereignty": "تغليب الصوت البشري في المكساج (علوّ ووضوح صوت الرادود/المنشد فوق الخلفية)",
    "3_solemn_maqam_selection": "اختيار المقامات الوقورة المناسبة للحزن أو الفرح الشرعي (الصبا، الحجاز، البيات، اللامي، الكرد، النهاوند، الرست، السوزناك)",
    "4_ergonomic_latm_alignment": "ضبط الإيقاع بما يناسب حركة اللطم الصدري الرزين وحظر إيقاعات القفز والبوب الراقصة",
    "5_modern_vocal_synth_and_subservient_sfx": "معالجة صوتية متزنة تحفظ الصدق العاطفي ومرافقة استوديوية وقورة خادمة للنص دون طغيان",
}

FIVE_BAND_SPECTRAL_OCCUPANCY = {
    "TRACK_A_PURE_ACAPELLA_LATMIYA": {
        "track_alias": "track_a",
        "title_ar": "المسار الأول: اللطمية الحسينية المجلسية الخالصة (أكابيلا بشرية + لطم صدر)",
        "commercial_prior_rule": "Occupy all 5 bands positively with 100% pure human vocals, simultaneous unison Raddada in [Chorus], and deep bare-palm chest-latm (<360 Hz); zero melodic instruments.",
        "allowed_percussion": ["synchronized deep muffled bare-hand chest-latm heartbeat thumping"],
        "allowed_elements": [
            "human vocal root drone & deep resonant bare-chest Latm low-end pulse",
            "warm sustained Zannah tonic vocal bed & steady diaphragmatic Radood delivery",
            "simultaneous unison Al-Raddada congregation harmony (24-EDO Maqam-locked)",
            "foreground Solo Radood studio vocal clarity & crisp Arabic Makharij",
            "sacred Husseiniya dome spatial reverb",
        ],
        "bands": {
            "band_1_40_120hz": "Human vocal root foundation + deep resonant muffled bare-chest Latm thumping",
            "band_2_120_400hz": "Warm sustained Zannah tonic vocal pad + steady Radood Qarar chest resonance",
            "band_3_400_2000hz": "Clean human Ahaat swells + simultaneous unison Al-Raddada congregation response",
            "band_4_2000_5000hz": "Centered Solo Radood vocal clarity, steady diaphragmatic control & crisp Makharij",
            "band_5_5000_16000hz": "Sacred Husseiniya dome spatial reverb + natural breath air",
        },
    },
    "TRACK_A_MODERN_STUDIO_VOCAL_SYMPHONY": {
        "track_alias": "track_a_modern",
        "title_ar": "المسار الأول الحديث: اللطمية الحسينية الاستوديوية الحديثة (لطم صدر + خلفية موسيقية حزينة وقورة)",
        "commercial_prior_rule": "Combine deep bare-palm/studio chest-latm with dignified, solemn, mournful musical instrumentation & atmospheric harmonic bed while protecting vocal-forward dominance and banning upbeat dance/pop grooves.",
        "allowed_percussion": ["deep bare-palm/studio chest-latm thud"],
        "allowed_elements": [
            "deep studio bare-palm/studio chest-latm thud & low harmonic foundation",
            "warm low bowed orchestral accompaniment & mournful reed ney interludes",
            "subtle atmospheric dark harmonic bed & simultaneous unison Raddada choir in [Chorus]",
            "commanding foreground Baritone Radood lead vocal with crisp Iraqi/Arabic Makharij",
            "spacious modern Karbalaei studio dome reverb",
        ],
        "bands": {
            "band_1_40_120hz": "Deep bare-palm/studio chest-latm thud + low solemn harmonic root foundation",
            "band_2_120_400hz": "Warm Baritone Radood Qarar chest warmth + warm low bowed orchestral accompaniment",
            "band_3_400_2000hz": "Mournful reed ney counter-melodies + simultaneous unison Raddada choir in [Chorus]",
            "band_4_2000_5000hz": "Dominant foreground Baritone Radood studio clarity & crisp Iraqi Makharij",
            "band_5_5000_16000hz": "Subtle atmospheric dark harmonic air & spacious studio dome reverb tail",
        },
    },
    "TRACK_B_DIGNIFIED_ORCHESTRAL_NASHEED": {
        "track_alias": "track_b",
        "title_ar": "المسار الثاني: النشيد الإسلامي الوقور والأوبريت الملحمي",
        "commercial_prior_rule": "Dignified inspiring Baritone Munshid + balanced male choir + natural Daf frame pulse & solemn orchestral accompaniment; zero chest-latm, zero weeping, zero dance/club grooves.",
        "allowed_percussion": ["traditional Daf frame pulse", "stately processional frame pulse"],
        "allowed_elements": [
            "warm low bowed orchestral accompaniment & subtle atmospheric harmonic bed",
            "traditional Daf frame pulse & balanced male choir harmonies",
            "dignified Baritone Munshid lead vocal dominant in foreground",
            "spacious concert hall natural reverb",
        ],
        "bands": {
            "band_1_40_120hz": "Traditional Daf frame pulse + warm low bowed orchestral root foundation",
            "band_2_120_400hz": "Warm Baritone Munshid Qarar register + sustained solemn harmonic accompaniment",
            "band_3_400_2000hz": "Balanced male choir harmonies + dignified melodic accompaniment",
            "band_4_2000_5000hz": "Centered Baritone Munshid clear Arabic diction",
            "band_5_5000_16000hz": "Natural Daf frame air + spacious hall stereo reverb",
        },
    },
    "TRACK_C_TAWASHIH_IBTIHAL_MAWLID": {
        "track_alias": "track_c",
        "title_ar": "المسار الثالث: النعي المنبري الحر والتواشيح والابتهالات والنشيد الخالص",
        "commercial_prior_rule": "Pure vocal clarity: free-meter rubato solo recitative (Nai/Ibtihalat >= 48s) or Classical Fusha Tawashih/Muwashah with Bitanah choir or pure vocal Nasheed; zero chest-latm.",
        "allowed_percussion": ["unaccompanied free-meter rubato (Nai/Ibtihalat) or gentle frame pulse in celebratory Mawlid/Jalwat"],
        "allowed_elements": [
            "Pure human solo or ensemble vocal clarity with 24-EDO Maqam precision",
            "Classical Fusha Tajweed Makharij ([q] uvular protection) or authentic dialect Na'i",
            "male Bitanah humming pads & antiphonal choral response (Tawashih/Muwashah)",
            "spacious mosque dome natural echo",
        ],
        "bands": {
            "band_1_40_120hz": "Deep Bitanah/choir vocal root drone (or quiet rubato vocal chest floor)",
            "band_2_120_400hz": "Warm solo Munshid/Khatib Qarar chest register + vocal humming bed",
            "band_3_400_2000hz": "Classical Muwashah/Na'i melody + antiphonal Bitanah responses (when choral)",
            "band_4_2000_5000hz": "Crystal-clear Arabic Tajweed/Makharij articulation & controlled melisma",
            "band_5_5000_16000hz": "Spacious mosque dome natural echo & delicate breath air",
        },
    },
}

MAQAM_LYRIA4_ADHERENCE_MATRIX = {
    "saba": {
        "quarter_tone": True,
        "lyria4_text_adherence": "medium",
        "audio_reference_policy": "recommended_48khz_guide_stem",
        "atwar": ["النعي الحسيني", "المصرع", "الدشتي الباكي"],
        "modulation_targets": ["hijaz", "ajam", "bayati"],
        "guidance": "Attach a clean 48 kHz vocal-free 24-EDO Saba guide stem (--export-lyria4-guide-stem) to lock authentic quarter-tone pitch centers in Lyria 4.",
    },
    "sikah": {
        "quarter_tone": True,
        "lyria4_text_adherence": "medium",
        "audio_reference_policy": "recommended_48khz_guide_stem",
        "atwar": ["الحدي", "الركباني", "الجلوات", "الأبوذية المنبرية"],
        "modulation_targets": ["rast", "saba", "bayati"],
        "guidance": "Upload a 48 kHz vocal-free Sikah guide stem or modulate into Sikah from Rast/Bayati.",
    },
    "bayati": {
        "quarter_tone": True,
        "lyria4_text_adherence": "medium_to_high",
        "audio_reference_policy": "recommended_48khz_guide_stem",
        "atwar": ["الفائزي", "المثكل", "الطور البحراني والقطيفي", "الموكبي"],
        "modulation_targets": ["saba", "nahawand", "hijaz"],
        "guidance": "Strong 24-EDO fidelity when paired with a 48 kHz vocal-free Bayati guide stem.",
    },
    "bayati_shuri": {
        "quarter_tone": True,
        "lyria4_text_adherence": "medium_to_high",
        "audio_reference_policy": "recommended_48khz_guide_stem",
        "atwar": ["الشور العراقي", "الثلاثي البحراني", "النزلة الدرامية"],
        "modulation_targets": ["hijaz", "kurd", "bayati"],
        "guidance": "Upper Hijaz tetrachord anchors Bayati Shuri well; 48 kHz guide stem stabilizes the neutral second.",
    },
    "husseini": {
        "quarter_tone": True,
        "lyria4_text_adherence": "medium_to_high",
        "audio_reference_policy": "recommended_48khz_guide_stem",
        "atwar": ["الفائزي القطيفي", "الابتهال الخاشع", "الدشتي"],
        "modulation_targets": ["saba", "suznak", "bayati"],
        "guidance": "Emphasize fifth-degree tension ('مقام الحسيني'); pairs smoothly with 48 kHz guide stem.",
    },
    "rast": {
        "quarter_tone": True,
        "lyria4_text_adherence": "medium_to_high",
        "audio_reference_policy": "recommended_48khz_guide_stem",
        "atwar": ["التواشيح التراثية", "الحدي", "الجلوات والمواليد"],
        "modulation_targets": ["suznak", "sikah", "ajam"],
        "guidance": "Noble dignified cadence ('مقام الراست'); pairs smoothly with Suznak or Ajam.",
    },
    "suznak": {
        "quarter_tone": True,
        "lyria4_text_adherence": "medium_to_high",
        "audio_reference_policy": "recommended_48khz_guide_stem",
        "atwar": ["الموشح الديني التراثي", "الجلوات الفرحة"],
        "modulation_targets": ["rast", "hijaz", "husseini"],
        "guidance": "Rast base + Hijaz on fifth degree; ideal for Muwashah with Bitanah choir.",
    },
    "hijaz": {
        "quarter_tone": False,
        "lyria4_text_adherence": "high",
        "audio_reference_policy": "optional",
        "atwar": ["القزويني", "مطالع الملاحم", "النزلة السريعة"],
        "modulation_targets": ["nahawand", "rast", "kurd"],
        "guidance": "High text adherence; 12-TET orchestral-safe.",
    },
    "hijaz_kar": {
        "quarter_tone": False,
        "lyria4_text_adherence": "high",
        "audio_reference_policy": "optional",
        "atwar": ["الموكب الملحمي الفصيح", "الزمينة"],
        "modulation_targets": ["hijaz", "kurd", "nahawand"],
        "guidance": "High text adherence; ideal for epic Fusha Mawkib and heroic operettas.",
    },
    "nahawand": {
        "quarter_tone": False,
        "lyria4_text_adherence": "high",
        "audio_reference_policy": "optional",
        "atwar": ["النشيد الأوركسترالي المهدوي", "اللطم الوجداني", "المهد البحراني"],
        "modulation_targets": ["kurd", "ajam", "hijaz"],
        "guidance": "Very high text adherence; 12-TET orchestral-safe.",
    },
    "kurd": {
        "quarter_tone": False,
        "lyria4_text_adherence": "high",
        "audio_reference_policy": "optional",
        "atwar": ["اللطمية الاستوديوية الحديثة", "الشور", "النشيد الوجداني"],
        "modulation_targets": ["nahawand", "ajam", "hijaz"],
        "guidance": "Very high text adherence; flagship Modern Studio Latmiya & Nahawand partner.",
    },
    "lami": {
        "quarter_tone": False,
        "lyria4_text_adherence": "medium",
        "audio_reference_policy": "recommended_48khz_guide_stem",
        "atwar": ["المثكل الجنوبي", "الرثاء الفراتي", "النزلة الكربلائية"],
        "modulation_targets": ["kurd", "saba_zamzam", "bayati"],
        "guidance": "Upload a 48 kHz vocal-free 24-EDO Lami guide stem (--export-lyria4-guide-stem) to lock diminished-5th Iraqi Lami cadences.",
    },
    "nawa_athar": {
        "quarter_tone": False,
        "lyria4_text_adherence": "high",
        "audio_reference_policy": "optional",
        "atwar": ["قافلة عاشوراء الأحسائية", "الملحمة الدرامية"],
        "modulation_targets": ["hijaz", "nahawand", "kurd"],
        "guidance": "High text adherence; dramatic minor-augmented intervals compatible with 12-TET bowed accompaniment.",
    },
    "saba_zamzam": {
        "quarter_tone": False,
        "lyria4_text_adherence": "medium",
        "audio_reference_policy": "recommended_48khz_guide_stem",
        "atwar": ["النزلة الكربلائية الحزينة", "بديل الصبا الخالي من الربع تون"],
        "modulation_targets": ["lami", "kurd", "hijaz"],
        "guidance": "Upload a 48 kHz vocal-free Saba Zamzam guide stem to preserve diminished-4th Iraqi modal inflection.",
    },
    "ajam": {
        "quarter_tone": False,
        "lyria4_text_adherence": "high",
        "audio_reference_policy": "optional",
        "atwar": ["الأناشيد المهدوية الحماسية", "المواليد", "ومضة العجم الثلاثي"],
        "modulation_targets": ["nahawand", "kurd", "rast"],
        "guidance": "Very high text adherence for uplifting devotional Nasheed, Mawlid & Jalwat.",
    },
}


def get_flowmusic_custom_instructions(
    genre: str = "latmiya",
    latmiya_style: str = "traditional_majlis",
    nasheed_style: str = "accompanied",
) -> str:
    """Return genre-profiled Flow Music Custom Instructions (zero chest-latm/Iraqi bleed outside Latmiya)."""
    g_key = (genre or "latmiya").strip().lower()
    st_key = (latmiya_style or "traditional_majlis").strip().lower()
    ns_key = (nasheed_style or "accompanied").strip().lower()
    result = FLOWMUSIC_CUSTOM_INSTRUCTIONS_PURE_VOCAL_LOCK
    if g_key == "latmiya":
        if st_key == "modern_studio":
            result = FLOWMUSIC_CUSTOM_INSTRUCTIONS_MODERN_STUDIO
        elif st_key == "both":
            result = (
                f"{FLOWMUSIC_CUSTOM_INSTRUCTIONS_PURE_VOCAL_LOCK}\n\n"
                f"--- Modern Studio Option ---\n{FLOWMUSIC_CUSTOM_INSTRUCTIONS_MODERN_STUDIO}"
            )
    elif g_key == "nai":
        result = FLOWMUSIC_CUSTOM_INSTRUCTIONS_NAI_RUBATO
    elif g_key in ("tawashih", "ibtihalat", "muwashah"):
        result = FLOWMUSIC_CUSTOM_INSTRUCTIONS_TAWASHIH_FUSHA
    elif g_key == "nasheed":
        result = (
            FLOWMUSIC_CUSTOM_INSTRUCTIONS_NASHEED_ACAPELLA
            if ns_key == "acapella"
            else FLOWMUSIC_CUSTOM_INSTRUCTIONS_NASHEED_ACCOMPANIED
        )
    elif g_key in ("mawlid", "jalwat", "zafah", "operetta"):
        result = FLOWMUSIC_CUSTOM_INSTRUCTIONS_CELEBRATORY
    return result


def resolve_husseini_rhythm_matrix(bpm: float | None = None, meter_hint: str = None) -> dict:
    """Map metered Latmiya BPM (54-145 BPM) or meter hint to one of the 5 Research-Guide Table 1 matrices (NC114)."""
    hint = (meter_hint or "").strip().lower()
    if bpm is None or float(bpm) <= 0.0:
        return {
            "matrix_key": "free_rubato_minbar",
            "label_ar": "إرسال منبري حرّ الوزن (Free-Meter Rubato)",
            "time_signature": "rubato",
            "bpm_range": None,
            "prompt_cue_ar": "أداء منبري مرسل حرّ الوزن بلا إيقاع منتظم مع وقفات تنفس درامية وعُرب شرقية ممتدة",
        }
    val = float(bpm)
    if hint == "faizi" or (hint == "" and 72.0 <= val <= 84.0 and abs(val - 78.0) <= 6.0):
        return {
            "matrix_key": "faizi",
            "label_ar": "الوزن الفائزي التراثي (3/4 ثلاثي)",
            "time_signature": "3/4",
            "bpm_range": [72, 102],
            "prompt_cue_ar": "إيقاع فائزي ثلاثي تراثي رصين (3/4) يجمع بين الدكّة الصدرية العميقة ونقرة الكفّ الطبيعية بمساحة للعُرب الشرقية",
        }
    if hint == "nasari" or (hint == "" and 66.0 <= val <= 71.9):
        return {
            "matrix_key": "nasari",
            "label_ar": "الوزن النصاري السردي",
            "time_signature": "4/4",
            "bpm_range": [65, 95],
            "prompt_cue_ar": "إيقاع نصاري وجداني سردي مرن يحتضن التحول بين النعي واللطم بوقفات تنفّس درامية واضحة",
        }
    if hint in ("shoor", "disciplined_shoor") or val >= 115.0:
        return {
            "matrix_key": "disciplined_shoor",
            "label_ar": "الإيقاع السريع / الشور الحسيني المنضبط (2/4)",
            "time_signature": "2/4",
            "bpm_range": [115, 145],
            "prompt_cue_ar": "إيقاع شور حسيني موكبي منضبط (2/4) بطاقة انفعالية جماعية متماسكة مع الحفاظ الصارم على وقار المجلس ووضوح مخارج الحروف",
        }
    if hint in ("muwashah", "wahdat", "bandariyah", "muwashah_wahdat_bandariyah") or val >= 85.0:
        return {
            "matrix_key": "muwashah_wahdat_bandariyah",
            "label_ar": "الموشح والوحدات والبندرية الموكبية (4/4 و 6/8)",
            "time_signature": "4/4 or 6/8",
            "bpm_range": [85, 114],
            "prompt_cue_ar": "إيقاع موكبي وحدات/بندرية متماسك (4/4 أو 6/8) يوازن بين السرد الشعري القوي وترديد الجمهور المهيب مع مدود قوافٍ شجية",
        }
    return {
        "matrix_key": "heavy_slow",
        "label_ar": "اللطم البطيء الثقيل (3/4 أو 6/8 بطيء)",
        "time_signature": "3/4 or slow 6/8",
        "bpm_range": [55, 75],
        "prompt_cue_ar": "لطم بطيء ثقيل فجائعي بوقفات ممتدة تمنح مساحة واسعة للعُرب الصوتية والمدود البكائية والآهات البشرية",
    }


def build_lyria4_arabic_positive_prompts(
    genre: str = "latmiya",
    dialect: str = "iraqi",
    maqam: str = "saba_zamzam",
    bpm: int = None,
    latmiya_style: str = "traditional_majlis",
    nasheed_style: str = "accompanied",
    structure_outline: str = "[Intro] -> [Chorus] -> [Verse 1] -> [Bridge] -> [Chorus] -> [Outro]",
    target_duration_str: str = "02:50",
) -> dict:
    """Build Arabic-first Lyria 4 Sound prompts across all 5 sacred genres with MaqamWorld Ghammaz arcs & scoped NC96."""
    g_key = (genre or "latmiya").strip().lower()
    d_key = (dialect or "iraqi").strip().lower()
    st_key = (latmiya_style or "traditional_majlis").strip().lower()
    ns_key = (nasheed_style or "accompanied").strip().lower()
    mq_key = (maqam or "saba_zamzam").strip().lower()
    mq_bp = get_maqam_modulation_blueprint(mq_key)
    mq_ar = mq_bp["arabic_name"]
    mq_cue = mq_bp["lyria4_modal_cue"]
    dialect_ar = (
        "باللهجة العراقية الكربلائية الجنوبية الأصيلة"
        if d_key in ("iraqi", "iraqi_bahrani")
        else (
            "باللهجة البحرانية الخليجية الأصيلة"
            if d_key == "bahrani"
            else (
                "باللهجة القطيفية الشرقية الأصيلة"
                if d_key == "qatifi"
                else "باللغة العربية الفصحى التراثية الناصعة"
            )
        )
    )
    eff_bpm = int(bpm) if (bpm is not None and int(bpm) > 0) else None
    if g_key == "latmiya" and st_key == "both":
        return {
            "genre": "latmiya",
            "latmiya_style": "both",
            "traditional_majlis": build_lyria4_arabic_positive_prompts(
                genre="latmiya",
                dialect=dialect,
                maqam=maqam,
                bpm=bpm,
                latmiya_style="traditional_majlis",
                nasheed_style=nasheed_style,
                structure_outline=structure_outline,
                target_duration_str=target_duration_str,
            ),
            "modern_studio": build_lyria4_arabic_positive_prompts(
                genre="latmiya",
                dialect=dialect,
                maqam=maqam,
                bpm=bpm,
                latmiya_style="modern_studio",
                nasheed_style=nasheed_style,
                structure_outline=structure_outline,
                target_duration_str=target_duration_str,
            ),
        }

    allow_orch = (
        (g_key == "latmiya" and st_key == "modern_studio")
        or (g_key == "nasheed" and ns_key == "accompanied")
        or g_key == "operetta"
    )

    if g_key == "latmiya" and st_key == "modern_studio":
        bpm_val = max(55, min(145, eff_bpm or 60))
        r_mat = resolve_husseini_rhythm_matrix(bpm_val)
        base_ar = (
            f"لطمية حسينية استوديوية حديثة وقورة ومؤثرة تجمع بين لطم الصدر البشري الجماعي كامل النطاق وخلفية موسيقية حزينة وقورة — "
            f"تُؤدَّى {dialect_ar} بمخارج حروف عربية حلقية ولثوية صافية وحضور صوتي ناصع في مقدمة المزيج على لزمة طور حسيني دوري محفور "
            f"و{r_mat['prompt_cue_ar']} بسرعة {bpm_val} BPM، وفق القوس الدرامي الخماسي للمجلس الحي عبر {mq_cue}: تبدأ بتمهيد هادئ ثم تلقين "
            f"فردي دافئ حميمي من الرادود للمستهل في طبقة القرار الصدري بالتنفس الحجابي وبحّة الشجن الصادق والعُرب الشرقية ومدّ القوافي "
            f"ووقفات تنفّس واضحة بلا إيقاع ثقيل، ثم وقفة صمت خاطفة ونزول لطم الصدر الجماعي بعشرات الأكفّ العارية (دكّة صدر عميقة مع صفعة "
            f"كفوف جلدية دافئة واسعة في فضاء المجلس وزفير جماعي بلا تصفيق حاد) وجواب الردّادة المتحد بالأونيسون وأوكتاف القرار في [Chorus]، "
            f"مع مرافقة موسيقية حزينة وقورة (legato cello and low bowed strings, mournful breathy ney, static modal tonic pedal drone, "
            f"responsive breath-gap Maqam Ahaat, wide ensemble bare-palm chest-latm — monophonic/heterophonic male unison and octave choir, "
            f"zero Western triad chords or Ooooh pop choir) بصوت رادود باريتون دافئ جهوري مهيمن بوضوح في المقدمة المركزية "
            "(Male Baritone lead vocal) يتدرج من القرار إلى الوسط فكسر إيقاعي وتحويل مقامي عبر جنس الغمّاز في [Bridge] فذروة الجواب "
            "الجماعي المتزامن 100% بصوت واحد في جميع مقاطع [Chorus] دون تداخل كانون متأخر، وصدى قبة حسينية متسعة بمدى ديناميكي حي "
            "يتنفس (6-10 LU) وتنتهي بقفلة نعي خاشعة على درجة القرار وهمهمة شفاه مطبقة مغلقة الفم (ممم) تتلاشى للصمت التام؛ "
            "avoid upbeat dance grooves, fast club tempo, commercial pop backbeats, commercial pop styling, or autotune phrasing. "
            f"المدة المستهدفة: {target_duration_str}. Structure: {structure_outline}"
        )
        ref_ar = (
            f"لطمية حسينية استوديوية حديثة وقورة ومؤثرة تجمع بين لطم الصدر البشري الجماعي كامل النطاق ({bpm_val} BPM، {r_mat['label_ar']}) "
            f"وخلفية موسيقية حزينة وقورة على قرار مقام {mq_ar} في هذا المرجع الصوتي — تُؤدَّى {dialect_ar} بمخارج حروف عربية صافية "
            f"وحضور حلقي دافئ عبر {mq_cue} مع تلقين فردي خاشع في القرار بالتنفس الحجابي وبحّة الشجن والعُرب الشرقية ووقفات تنفّس درامية "
            "(legato cello and low bowed strings, mournful breathy ney, static modal tonic pedal drone, responsive breath-gap Maqam Ahaat, "
            "wide ensemble bare-palm chest-latm — monophonic/heterophonic unison male choir, zero Western chords) بصوت رادود باريتون دافئ "
            "جهوري متصدر في المقدمة (Male Baritone lead vocal) وترديد ردّادة رجالية متزامنة 100% بالأونيسون بصوت واحد في جميع مقاطع "
            "[Chorus] دون تداخل كانون متأخر، وختام همهمة شفاه مطبقة مغلقة الفم تتلاشى للصمت التام؛ avoid upbeat dance grooves, "
            f"commercial pop backbeats, or commercial pop styling. المدة المستهدفة: {target_duration_str}. Structure: {structure_outline}"
        )
    elif g_key == "latmiya":
        bpm_val = max(54, min(145, eff_bpm or 58))
        r_mat = resolve_husseini_rhythm_matrix(bpm_val)
        base_ar = (
            f"أداء صوتي بشري خالص بدون موسيقى وبدون أي آلات عزف (Pure unaccompanied Husseini Majlis human vocals — "
            f"monophonic/heterophonic male unison and octave ONLY over a static pedal tonic drone; zero Western triad chords, "
            f"zero boy-band pop harmonies, zero Ooooh backing) — لطمية حسينية كربلائية مجلسية أصيلة شديدة الحزن والخشوع "
            f"تقتصر كلياً على الحناجر البشرية (الرادود الباريتون المتصدر وجوقة الردّادة الرجالية بالأونيسون وأوكتاف القرار وزنّة القرار "
            f"الثابتة والآهات الحسينية الهابطة في فجوات التنفس) ولطم الصدر الجماعي بعشرات الأكفّ العارية حصراً على لزمة طور حسيني دوري "
            f"و{r_mat['prompt_cue_ar']} بسرعة {bpm_val} BPM، تُؤدَّى {dialect_ar} بمخارج حروف عربية حلقية ولثوية صافية وحضور صوتي متصدر، "
            f"تبدأ بتمهيد زنّة قرار خاشعة ثم تلقين فردي دافئ من الرادود للمستهل في طبقة القرار الصدري بالتنفس الحجابي وبحّة الشجن الصادق "
            f"والعُرب الشرقية ومدود القوافي ووقفات تنفّس واضحة، ثم وقفة صمت خاطفة ونزول لطم الصدر الجماعي الحيّ (دكّة صدر عميقة مع صفعة "
            f"عشرات الأكفّ الجلدية الدافئة الواسعة في فضاء الحسينية وزفير المجلس الجماعي بلا تصفيق كفوف حاد وبلا نقرات معدنية) وردّ "
            f"الردّادة المتحد بالأونيسون في [Chorus] عبر {mq_cue} مع كسر إيقاعي وتحويل مقامي عبر جنس الغمّاز في [Bridge] وذروة جماعية "
            "في الجواب، بصوت رادود باريتون دافئ جهوري راسخ الطبقة في المقدمة المركزية (Male Baritone lead vocal) بلا صراخ حاد، "
            "مع ردّادة رجالية جماعية متزامنة 100% بصوت واحد على نفس المقطع الزمني ولحن الرادود في جميع مقاطع [Chorus] دون أي تداخل خلفي "
            "متأخر، وصدى قبة حسينية كربلائية واسعة بمدى ديناميكي طبيعي رحب (6-10 LU)، وتنتهي بقفلة نعي خاشعة على القرار وهمهمة شفاه "
            f"مطبقة مغلقة الفم (ممم) تتلاشى للصمت التام بلا كلمات مضافة. المدة المستهدفة: {target_duration_str}. Structure: {structure_outline}"
        )
        ref_ar = (
            f"أداء صوتي بشري خالص بدون موسيقى وبدون أي آلات عزف (Pure unaccompanied Husseini Majlis human vocals — "
            f"monophonic/heterophonic male unison and octave over a static pedal tonic drone; zero Western triad chords or Ooooh backing) — "
            f"اعتماداً على أرباع التون الصوتية لمقام {mq_ar} ولطم الصدر البشري الجماعي كامل النطاق بالكَفّ العاري بسرعة {bpm_val} BPM "
            f"({r_mat['label_ar']}) في هذا المرجع الصوتي، أدِّ لطمية حسينية كربلائية مجلسية كاملة شديدة الحزن والخشوع بالحناجر البشرية وحدها "
            f"{dialect_ar} عبر {mq_cue} بتلقين فردي خاشع في القرار بالتنفس الحجابي وبحّة الشجن والعُرب الشرقية ووقفات تنفّس درامية بصوت "
            "رادود باريتون دافئ جهوري في المقدمة (Male Baritone lead vocal) مع ردّادة رجالية جماعية متزامنة 100% بالأونيسون بصوت واحد في "
            "جميع مقاطع [Chorus] دون تداخل متأخر، وكسر إيقاعي وتحويل مقامي في [Bridge]، وختام همهمة شفاه مطبقة مغلقة الفم تتلاشى للصمت التام. "
            f"المدة المستهدفة: {target_duration_str}. Structure: {structure_outline}"
        )
    elif g_key in ("nai", "ibtihalat"):
        is_ibt = g_key == "ibtihalat"
        title_kind = (
            "ابتهال ديني روحاني مرسل باللغة العربية الفصحى ومخارج التجويد الواضحة"
            if is_ibt
            else "نعي حسيني منبري فراتي حرّ الوزن شديد الشجن والانكسار"
        )
        fusha_neg = (
            "; avoid modern commercial pop phrasing, upbeat dance rhythms, or colloquial dialect drift"
            if is_ibt
            else "; free-meter rubato solo voice with no steady rhythmic pulse or background chorus"
        )
        base_ar = (
            f"أكابيلا صوتية بشرية فردية خالصة بدون موسيقى وبدون أي آلات عزف وبدون إيقاع (Pure unaccompanied solo human vocal a cappella) — "
            f"{title_kind} يُؤدَّى بالحنجرة البشرية المنفردة وحدها {dialect_ar} ومخارج حروف عربية واضحة متقنة "
            f"عبر {mq_cue}، يبدأ بتمهيد ونّة همهمة شفاه مطبقة مغلقة الفم لمدة 6 ثوانٍ بلا كلمات، ثم أداء "
            "فردي منبري مرسل حرّ الوزن بدون إيقاع منتظم (free-meter unmeasured rubato recitative without steady rhythmic pulse) "
            "بصوت باريتون دافئ شجي في المقدمة (Male Baritone solo vocal) يتدرج من القرار إلى الجواب ثم يعود للقرار وينتهي بتلاشٍ همهمي "
            "مغلق الفم (ممم) لمدة 10 ثوانٍ إلى الصمت التام بلا أي كلمات مضافة، مع صدى قبة روحانية خاشعة"
            f"{fusha_neg}. المدة المستهدفة: {target_duration_str}. Structure: {structure_outline}"
        )
        ref_ar = (
            f"أكابيلا صوتية بشرية فردية خالصة بدون موسيقى وبدون أي آلات عزف (Pure unaccompanied solo human vocal a cappella) — "
            f"اعتماداً على قرار مقام {mq_ar} الحرّ في هذا المرجع الصوتي الخالي من الإيقاع، قدّم {title_kind} بالحنجرة البشرية المنفردة "
            f"وحدها {dialect_ar} ومخارج حروف عربية ناصعة عبر {mq_cue} بصوت باريتون دافئ شجي في المقدمة (Male Baritone solo vocal) "
            f"بأداء مرسل حرّ الوزن بدون إيقاع منتظم (free-meter rubato recitative){fusha_neg}، وينتهي بتلاشٍ همهمي مغلق الفم إلى الصمت التام. "
            f"المدة المستهدفة: {target_duration_str}. Structure: {structure_outline}"
        )
    elif g_key in ("tawashih", "muwashah"):
        bpm_val = max(60, eff_bpm or 74)
        base_ar = (
            f"أكابيلا صوتية بشرية خالصة بدون موسيقى وبدون أي آلات عزف (Pure unaccompanied human vocal a cappella) — "
            f"توشيح وموشح ديني إسلامي تراثي أصيل باللغة العربية الفصحى يقتصر كلياً على الحناجر البشرية وحدها، يُؤدَّى بمخارج تجويد "
            f"عربية فصيحة ناصعة وقاف فصيحة صافية [q] عبر {mq_cue} بسرعة {bpm_val} BPM، بصوت منشد باريتون "
            "جهوري دافئ في المقدمة (Male Baritone lead vocal) مع تجاوب بطانة رجالية متزامنة 100% بصوت واحد في المطلع والقفلة دون "
            "تداخل أو صدى متأخر، وصدى قبة مسجد تراثية واسعة بوقار روحاني خاشع، وينتهي بتلاشٍ همهمي مغلق الفم هادئ نظيف؛ "
            "avoid modern commercial pop phrasing, upbeat dance rhythms, or colloquial dialect drift. "
            f"المدة المستهدفة: {target_duration_str}. Structure: {structure_outline}"
        )
        ref_ar = (
            f"أكابيلا صوتية بشرية خالصة بدون موسيقى وبدون أي آلات عزف (Pure unaccompanied human vocal a cappella) — "
            f"اعتماداً على مقام {mq_ar} وسرعة {bpm_val} BPM في هذا المرجع الصوتي، قدّم توشيحاً دينياً تراثياً باللغة العربية "
            "الفصحى بالحناجر البشرية وحدها ومخارج تجويد عربية ناصعة بصوت منشد باريتون جهوري في المقدمة (Male Baritone lead vocal) "
            "وبطانة رجالية متزامنة في المطلع والقفلة؛ avoid modern commercial pop phrasing or colloquial dialect drift. "
            f"المدة المستهدفة: {target_duration_str}. Structure: {structure_outline}"
        )
    elif g_key == "nasheed":
        bpm_val = max(72, eff_bpm or 90)
        if ns_key == "acapella":
            base_ar = (
                f"أكابيلا صوتية بشرية خالصة بدون موسيقى وبدون أي آلات عزف وبدون إيقاع (Pure unaccompanied human vocal harmonies a cappella) — نشيد إسلامي وقور "
                f"يُؤدَّى {dialect_ar} ومخارج حروف عربية واضحة متقنة عبر {mq_cue} بسرعة {bpm_val} BPM، "
                "بصوت منشد باريتون دافئ جهوري متصدر في المقدمة (Male Baritone lead vocal) مع هارموني كورال رجالي متزن "
                "وطبقات صوتية بشرية خالصة في اللازمة، وصدى قاعة روحانية رحبة، وينتهي بتلاشٍ هادئ متقن؛ "
                "avoid upbeat dance grooves, fast club tempo, commercial pop styling, or autotune pop phrasing. "
                f"المدة المستهدفة: {target_duration_str}. Structure: {structure_outline}"
            )
            ref_ar = (
                f"أكابيلا صوتية بشرية خالصة بدون موسيقى وبدون أي آلات عزف وبدون إيقاع (Pure unaccompanied human vocal harmonies a cappella) — نشيد إسلامي وقور؛ اعتماداً على مقام {mq_ar} "
                f"ونبض {bpm_val} BPM في هذا المرجع الصوتي، ألّف نشيداً إسلامياً {dialect_ar} بصوت منشد باريتون متصدر "
                "وهارموني كورال بشري متزن؛ avoid upbeat dance grooves or commercial pop styling. "
                f"المدة المستهدفة: {target_duration_str}. Structure: {structure_outline}"
            )
        else:
            base_ar = (
                f"نشيد إسلامي وقور وملهم بأداء منشد باريتون متصدر وكورال متزن مع مرافقة موسيقية وقورة وإيقاع دف إطاري — "
                f"يُؤدَّى {dialect_ar} ومخارج حروف عربية واضحة متقنة عبر {mq_cue} بسرعة {bpm_val} BPM، "
                "بصوت منشد باريتون دافئ جهوري متصدر في المقدمة (Male Baritone lead vocal) وهارموني كورال رجالي متزن "
                "مع مرافقة موسيقية وقورة (legato bowed strings accompaniment, warm breathy ney, subtle atmospheric harmonic bed, "
                "traditional Daf frame pulse) وصدى قاعة روحانية رحبة بمدى ديناميكي حي، وينتهي بتلاشٍ هادئ متقن؛ "
                "avoid upbeat dance grooves, fast club tempo, commercial pop backbeats, commercial pop styling, or "
                f"autotune pop phrasing. المدة المستهدفة: {target_duration_str}. Structure: {structure_outline}"
            )
            ref_ar = (
                f"اعتماداً على مقام {mq_ar} ونبض {bpm_val} BPM في هذا المرجع الصوتي، ألّف نشيداً إسلامياً وقوراً وملهمًا "
                f"{dialect_ar} بصوت منشد باريتون دافئ متصدر في المقدمة (Male Baritone lead vocal) وكورال رجالي متزن "
                "مع مرافقة موسيقية وقورة وإيقاع دف إطاري (legato bowed strings accompaniment, traditional Daf frame pulse)؛ "
                f"avoid upbeat dance grooves, commercial pop backbeats, or commercial pop styling. المدة المستهدفة: {target_duration_str}. "
                f"Structure: {structure_outline}"
            )
    elif g_key in ("mawlid", "jalwat", "zafah"):
        bpm_val = max(84, eff_bpm or (104 if g_key == "zafah" else 98))
        pure_note = (
            "أكابيلا صوتية بشرية خالصة مع إيقاع دف إطاري تراثي وقور"
            if g_key == "zafah"
            else "أداء إنشادي احتفالي إسلامي وقور ومبهج مع كورال جماعي وإيقاع دف إطاري تراثي"
        )
        base_ar = (
            f"{pure_note} — يُؤدَّى {dialect_ar} ومخارج حروف عربية واضحة عبر {mq_cue} بسرعة {bpm_val} BPM، "
            "بصوت منشد باريتون جهوري متصدر في المقدمة (Male Baritone lead vocal) وكورال رجالي مبتهج متزن مع traditional Daf "
            "frame pulse وصدى قاعة رحبة؛ avoid upbeat dance grooves, fast club tempo, commercial pop styling, or "
            f"autotune pop phrasing. المدة المستهدفة: {target_duration_str}. Structure: {structure_outline}"
        )
        ref_ar = (
            f"اعتماداً على مقام {mq_ar} ونبض {bpm_val} BPM في هذا المرجع الصوتي، قدّم {pure_note} {dialect_ar} "
            "بصوت منشد باريتون متصدر وكورال جماعي متزن؛ avoid upbeat dance grooves or commercial pop styling. "
            f"المدة المستهدفة: {target_duration_str}. Structure: {structure_outline}"
        )
    else:
        bpm_val = max(72, eff_bpm or 78)
        base_ar = (
            f"أوبريت تاريخي إسلامي وقور وملهم باللغة العربية عبر {mq_cue} بسرعة {bpm_val} BPM — بصوت منشد باريتون "
            "جهوري متصدر في المقدمة (Male Baritone lead vocal) وكورال ملحمي متزن مع مرافقة موسيقية وقورة "
            "(legato orchestral strings, solemn timpani, subtle atmospheric harmonic bed, stately frame pulse)؛ "
            "avoid upbeat dance grooves, fast club tempo, commercial pop backbeats, commercial pop styling, or autotune pop phrasing. "
            f"المدة المستهدفة: {target_duration_str}. Structure: {structure_outline}"
        )
        ref_ar = (
            f"اعتماداً على مقام {mq_ar} ونبض {bpm_val} BPM في هذا المرجع الصوتي، قدّم أوبريتاً إسلامياً وقوراً "
            f"{dialect_ar} بصوت منشد باريتون متصدر وكورال متزن؛ avoid upbeat dance grooves or commercial pop styling. "
            f"المدة المستهدفة: {target_duration_str}. Structure: {structure_outline}"
        )

    return {
        "sound_arabic_positive": base_ar,
        "sound_with_48khz_guide_stem_ref": ref_ar,
        "maqam_modulation_blueprint": mq_bp,
        "dignified_orchestration_authorized": allow_orch,
        "nc96_banned_tokens_found": (
            find_banned_lyria_instrument_keywords(base_ar, allow_dignified_orchestration=allow_orch)
            + find_banned_lyria_instrument_keywords(ref_ar, allow_dignified_orchestration=allow_orch)
        ),
        "banned_pop_lahwi_tokens_checked": list(BANNED_POP_LAHWI_TOKENS),
    }


def _resolve_track_mode(track_mode: str) -> str:
    """Resolve short aliases to canonical 5-band spectral track mode keys."""
    key = (track_mode or "TRACK_A_PURE_ACAPELLA_LATMIYA").strip().upper()
    alias_map = {
        "TRACK_A": "TRACK_A_PURE_ACAPELLA_LATMIYA",
        "A": "TRACK_A_PURE_ACAPELLA_LATMIYA",
        "LATMIYA": "TRACK_A_PURE_ACAPELLA_LATMIYA",
        "TRADITIONAL_MAJLIS": "TRACK_A_PURE_ACAPELLA_LATMIYA",
        "TRACK_A_MODERN": "TRACK_A_MODERN_STUDIO_VOCAL_SYMPHONY",
        "A_MODERN": "TRACK_A_MODERN_STUDIO_VOCAL_SYMPHONY",
        "MODERN_STUDIO": "TRACK_A_MODERN_STUDIO_VOCAL_SYMPHONY",
        "MODERN_LATMIYA": "TRACK_A_MODERN_STUDIO_VOCAL_SYMPHONY",
        "TRACK_B": "TRACK_B_DIGNIFIED_ORCHESTRAL_NASHEED",
        "B": "TRACK_B_DIGNIFIED_ORCHESTRAL_NASHEED",
        "ORCHESTRAL": "TRACK_B_DIGNIFIED_ORCHESTRAL_NASHEED",
        "NASHEED": "TRACK_B_DIGNIFIED_ORCHESTRAL_NASHEED",
        "OPERETTA": "TRACK_B_DIGNIFIED_ORCHESTRAL_NASHEED",
        "TRACK_C": "TRACK_C_TAWASHIH_IBTIHAL_MAWLID",
        "C": "TRACK_C_TAWASHIH_IBTIHAL_MAWLID",
        "NAI": "TRACK_C_TAWASHIH_IBTIHAL_MAWLID",
        "IBTIHALAT": "TRACK_C_TAWASHIH_IBTIHAL_MAWLID",
        "TAWASHIH": "TRACK_C_TAWASHIH_IBTIHAL_MAWLID",
        "MUWASHAH": "TRACK_C_TAWASHIH_IBTIHAL_MAWLID",
        "MAWLID": "TRACK_C_TAWASHIH_IBTIHAL_MAWLID",
        "JALWAT": "TRACK_C_TAWASHIH_IBTIHAL_MAWLID",
        "ZAFAH": "TRACK_C_TAWASHIH_IBTIHAL_MAWLID",
    }
    resolved = alias_map.get(key, key)
    if resolved not in FIVE_BAND_SPECTRAL_OCCUPANCY:
        raise ValueError(f"Unsupported track_mode: {track_mode}")
    return resolved


def build_session_bootstrap_json(
    track_mode: str = "TRACK_A_PURE_ACAPELLA_LATMIYA",
    dialect: str = "iraqi",
    target_duration: str = "02:50",
    vocal_identity: str = None,
    maqam: str = "saba_zamzam",
    bpm: int = None,
    latmiya_style: str = "traditional_majlis",
    genre: str = "latmiya",
    nasheed_style: str = "accompanied",
) -> dict:
    """Build Mandatory Step-0 Gemini Producer MASTER_STATE Pre-Conditioning JSON (Lyria 4 Quality Lock)."""
    g_key = (genre or "latmiya").strip().lower()
    st_key = (latmiya_style or "traditional_majlis").strip().lower()
    ns_key = (nasheed_style or "accompanied").strip().lower()
    if g_key == "latmiya" and st_key == "both":
        return {
            "genre": "latmiya",
            "latmiya_style": "both",
            "traditional_majlis": build_session_bootstrap_json(
                track_mode="track_a",
                dialect=dialect,
                target_duration=target_duration,
                vocal_identity=vocal_identity,
                maqam=maqam,
                bpm=bpm,
                latmiya_style="traditional_majlis",
                genre="latmiya",
                nasheed_style=nasheed_style,
            ),
            "modern_studio": build_session_bootstrap_json(
                track_mode="track_a_modern",
                dialect=dialect,
                target_duration=target_duration,
                vocal_identity=vocal_identity,
                maqam=maqam,
                bpm=bpm,
                latmiya_style="modern_studio",
                genre="latmiya",
                nasheed_style=nasheed_style,
            ),
        }

    if g_key == "latmiya":
        eff_mode_in = "TRACK_A_MODERN_STUDIO_VOCAL_SYMPHONY" if st_key == "modern_studio" else track_mode
    elif g_key == "nasheed":
        eff_mode_in = "TRACK_B_DIGNIFIED_ORCHESTRAL_NASHEED" if ns_key == "accompanied" else "TRACK_C_TAWASHIH_IBTIHAL_MAWLID"
    elif g_key in ("operetta",):
        eff_mode_in = "TRACK_B_DIGNIFIED_ORCHESTRAL_NASHEED"
    elif g_key in ("nai", "ibtihalat", "tawashih", "muwashah", "mawlid", "jalwat", "zafah"):
        eff_mode_in = "TRACK_C_TAWASHIH_IBTIHAL_MAWLID"
    else:
        eff_mode_in = track_mode

    mode_key = _resolve_track_mode(eff_mode_in)
    spec = FIVE_BAND_SPECTRAL_OCCUPANCY[mode_key]
    d_key = (dialect or "iraqi").strip().lower()
    is_rubato = g_key in ("nai", "ibtihalat")
    if is_rubato:
        eff_bpm = None
    elif bpm is not None and int(bpm) > 0:
        eff_bpm = int(bpm)
    elif g_key == "latmiya":
        eff_bpm = 60 if st_key == "modern_studio" else 58
    elif g_key in ("tawashih", "muwashah"):
        eff_bpm = 74
    elif g_key == "nasheed":
        eff_bpm = 90
    elif g_key in ("mawlid", "jalwat"):
        eff_bpm = 98
    elif g_key == "zafah":
        eff_bpm = 104
    elif g_key == "operetta":
        eff_bpm = 78
    else:
        eff_bpm = 58

    dialect_map = {
        "bahrani": "Strict authentic Bahraini Khaleeji phonetic delivery (No-MSA drift, zero Fusha Tanween)",
        "qatifi": "Strict authentic Eastern Arabian Qatifi-Hasawi phonetic delivery (NC35, No-MSA drift, zero Fusha Tanween)",
        "iraqi": (
            "Strict authentic Southern Iraqi Karbalaei phonetic delivery: pronounce Iraqi 'گ' strictly as voiced velar [g] "
            "(NEVER Egyptian/Levantine 'ج' [dʒ]), lock Fatha on 'هالمَكان / مَكان', lock Damma on 'دُخان', lock Kasra+Shadda "
            "on 'وِيّاي', preserve Sukun on closed C2 syllables ('المَشْرَعه، شِفْتَك'), and ban Fusha Tanween & construct "
            "tā' marbūṭah '-ti l-' liaison on feminine '-ه' names (NC56/NC81/NC86/NC102)."
        ),
        "fusha": "Crystal-clear Classical Arabic Fusha with Tajweed-grade Shadda, pure Fusha Qaf [q] (NC66) & Makharij (NC37)",
        "iraqi_bahrani": "Dual-stage dialect lock: Fusha narrative intro + colloquial emotional chorus isolated cleanly",
    }
    default_vocal = (
        "Consistent commanding warm Iraqi Karbalaei Baritone Radood timbre dominant in foreground (>= +3.0 dB, wobble <= 28c) locked across the session"
        if mode_key in ("TRACK_A_PURE_ACAPELLA_LATMIYA", "TRACK_A_MODERN_STUDIO_VOCAL_SYMPHONY")
        else "Consistent dignified resonant male Munshid/Khatib Baritone timbre dominant in foreground locked across the session"
    )

    if g_key == "latmiya" and st_key == "modern_studio":
        acoustic_lock_msg = (
            "لطمية حسينية استوديوية حديثة وقورة تجمع بين نبض لطم الصدر البشري العميق وخلفية موسيقية حزينة وقورة؛ "
            "avoid upbeat dance grooves, fast club tempo, commercial pop styling, bright celebratory rhythms."
        )
    elif g_key == "latmiya":
        acoustic_lock_msg = (
            "أكابيلا صوتية بشرية خالصة بدون موسيقى وبدون أي آلات عزف — Strictly 100% unaccompanied human voices "
            "and bare-palm chest-latm pulse ONLY (NC1/NC39/NC96)."
        )
    elif g_key == "nai":
        acoustic_lock_msg = (
            "نعي منبري فردي مرسل حرّ الوزن بصوت حنجري بشري منفرد خالص فقط (Strictly 100% solo unaccompanied "
            "free-meter human vocal recitative ONLY — NC1/NC39/NC96)."
        )
    elif g_key in ("tawashih", "ibtihalat", "muwashah"):
        acoustic_lock_msg = (
            "أداء ديني تراثي أصيل باللغة العربية الفصحى ومخارج التجويد الواضحة ([q] protection) — Strictly pure classical "
            "Fusha human voice (Bitanah choir or solo rubato Ibtihal ONLY)."
        )
    elif g_key == "nasheed" and ns_key == "acapella":
        acoustic_lock_msg = (
            "نشيد إسلامي بأكابيلا صوتية بشرية خالصة — Strictly 100% pure uplifting human vocal harmonies ONLY."
        )
    else:
        acoustic_lock_msg = (
            "أداء إنشادي/احتفالي إسلامي وقور وملهم مع كورال متزن ومرافقة موسيقية وقورة وإيقاع دف إطاري تراثي؛ "
            "avoid upbeat dance grooves or commercial pop styling."
        )

    return {
        "session_bootstrap": {
            "action": "INITIALIZE_AND_LOCK_STATE_ONLY_DO_NOT_GENERATE",
            "stage_purpose": "STATE_LOCK_ONLY_PRECONDITIONING",
            "confirmation_required": "Confirm locked MASTER_STATE rules in 3 concise bullet points and wait for Stage 1 input (DO NOT generate audio yet).",
            "architecture_layer": (
                "Layer 1 (Gemini Producer MASTER_STATE Context Lock) -> Layer 2 (Lyria 4 Pre-Generation Timestamped Song Plan & 48 kHz Co-Production)"
            ),
            "lyria_model_lock": "Lyria 4 (lyria-4 — 48 kHz stereo WAV/MP3, ~45s-5:00 Song Plan)",
            "track_mode": mode_key,
            "genre": g_key,
            "latmiya_style": st_key,
            "nasheed_style": ns_key,
            "husseini_4layer_ontology": HUSSEINI_4LAYER_ONTOLOGY,
            "maqam_modulation_blueprint": get_maqam_modulation_blueprint(maqam),
            "custom_instructions_profile": get_flowmusic_custom_instructions(g_key, st_key, ns_key),
            "session_ui_checklist": {
                "1_new_session": "Open a fresh session on flowmusic.google / flowmusic.app (select Model = Lyria 4)",
                "2_memories_off": "Set Memories = OFF (NC64 — block cross-session genre/pop bleed)",
                "3_instrumental_off": "Verify Instrumental = OFF",
                "4_optional_guide_stem": (
                    "Optional (NC90): Attach clean 48 kHz vocal-free 24-EDO Maqam guide WAV (--export-lyria4-guide-stem) to lock quarter-tones & tempo"
                ),
                "5_send_step0_first": "Paste this JSON in Producer Chat FIRST -> wait for 3-bullet confirmation -> then run Compose > Lyrics (Primary NC84)",
            },
            "master_state": {
                "target_total_duration": target_duration,
                "single_pass_ceiling": "05:00 / 307s (Lyria 4 Timestamped Song Plan, 48 kHz stereo WAV/MP3; ~45s minimum floor — NC89/NC93)",
                "target_sample_rate_hz": 48000,
                "latmiya_style": st_key,
                "nasheed_style": ns_key,
                "primary_maqam_lock": (maqam or "saba_zamzam").strip().lower(),
                "global_bpm": eff_bpm,
                "tempo_mode": "free_rubato" if eff_bpm is None else "metered",
                "vocal_identity": vocal_identity or default_vocal,
                "dialect_lock": dialect_map.get(d_key, dialect_map["iraqi"]),
                "verbatim_lyrics_lock": (
                    "STRICT_100_PERCENT_VERBATIM_LOCK: Never author, paraphrase, rewrite, duplicate, or triple any Arabic "
                    "poem line; sing every line ONCE in exact order; strictly ZERO sung words or invented choir vocables "
                    "in [Intro] or [Outro] (closed-mouth hum or bare pulse ONLY — NC84/NC85)."
                ),
                "punctuation_and_choir_lock": (
                    "Unison [Chorus] lines use ZERO outer (...) parentheses (NC63-B/NC99); enforce strictly simultaneous "
                    "time-aligned unison male choir in ALL [Chorus] occurrences including the final climax [Chorus] with "
                    "ZERO delayed call-and-response canon echo or climax ad-lib shouts (NC78/NC103); solo unadorned lead "
                    "voice in [Verse 1..N] and [Bridge]; closed-lip humming ('ممم') ONLY in [Outro] with zero open-mouth 'آه'."
                ),
                "strict_constraints": {
                    "acoustic_purity_lock": acoustic_lock_msg,
                    "allowed_percussion": spec["allowed_percussion"],
                    "allowed_elements": spec["allowed_elements"],
                    "anti_negative_prompt_inversion": (
                        "Always occupy all 5 spectral bands (40 Hz - 16 kHz) positively without naming banned instrument "
                        "nouns in initial Sound prompts (NC1/NC39/NC96)."
                    ),
                },
                "five_band_positive_occupancy": spec["bands"],
                "stage_roadmap": [
                    "Step 0 (Pre-Conditioning Lock): INITIALIZE_AND_LOCK_STATE_ONLY_DO_NOT_GENERATE — Lock MASTER_STATE in Producer Chat",
                    "Stage 1 (~45s to 05:00 / 307s Song Plan): GENERATE_INITIAL (<=28 lines in one coherent 48 kHz pass) via Compose > Lyrics (Primary NC84) or Stage-1 JSON using Arabic-first Sound prompt",
                    "Post-Stage-1 Gate: Full-track 1.0x + 0.65x Ear + --audit-six-pillars -> Quality-First Routing (Flow Music Inpaint/Stems, GPU Demucs, SoundCraft 32-bit float 8-Stage Mix, or LoopCraft Organic Kit)",
                    "Outpainting (>28-Line Long Poems Only): Prepend intro before 0:00, Insert breakdown, or isolated <=3-line Extend up to 307s (NC17 Lyrics Clear)",
                ],
            },
            "customize_producer_tips": {
                "instructions": "Save the genre-appropriate Custom Instructions profile under Flow Music > Customize Producer > Instructions.",
                "flows": "Save this Step-0 JSON as a reusable /flow shortcut to initialize every new session with consistent acoustic quality.",
                "memories": "Set Memories = OFF when starting new poems or switching genres/styles to prevent cross-session bleed (NC64).",
            },
        }
    }


build_session_bootstrap = build_session_bootstrap_json


def validate_spectral_occupancy(json_payload: dict) -> dict:
    """Enforce 5-band (40 Hz - 16 kHz) positive spectral occupancy & block Negative-Prompt Inversion."""
    if not isinstance(json_payload, dict):
        raise ValueError("json_payload must be a dict")
    if "session_bootstrap" in json_payload:
        ms = json_payload["session_bootstrap"].get("master_state", {})
        constraints = ms.get("strict_constraints", {})
        five_bands = ms.get("five_band_positive_occupancy", {})
    elif "project_settings" in json_payload:
        constraints = json_payload["project_settings"].get("strict_constraints", {})
        five_bands = json_payload["project_settings"].get("five_band_positive_occupancy", {})
    else:
        constraints = json_payload.get("strict_constraints", json_payload)
        five_bands = json_payload.get("five_band_positive_occupancy", {})

    has_negative = bool(constraints.get("exclude_instruments") or constraints.get("exclude_styles"))
    positive_pool = (
        list(constraints.get("allowed_percussion", []))
        + list(constraints.get("allowed_elements", []))
        + ([constraints["articulation_lock"]] if constraints.get("articulation_lock") else [])
    )
    has_positive = len(positive_pool) >= 2
    inversion_risk = bool(has_negative and not has_positive)

    required_bands = (
        "band_1_40_120hz",
        "band_2_120_400hz",
        "band_3_400_2000hz",
        "band_4_2000_5000hz",
        "band_5_5000_16000hz",
    )
    missing_bands = [b for b in required_bands if not str(five_bands.get(b, "")).strip()]

    return {
        "nc39_passed": (not inversion_risk) and len(missing_bands) == 0,
        "has_negative_constraints": has_negative,
        "has_positive_replacements": has_positive,
        "negative_prompt_inversion_risk": inversion_risk,
        "missing_spectral_bands": missing_bands,
        "positive_elements_count": len(positive_pool),
    }


def validate_maqam_orchestration_compatibility(maqam, uses_western_12tet_chords=False):
    """Guard Quarter-Tone Eastern Maqams against 12-TET Piano/Guitar chord clash (NC36)."""
    m_key = str(maqam or "saba").strip().lower()
    if m_key not in MAQAM_FREQS:
        raise ValueError(f"Unsupported Maqam for orchestration check: {maqam}")
    has_qt = m_key in QUARTER_TONE_EASTERN_MAQAMS
    clash = bool(has_qt and uses_western_12tet_chords)
    if clash:
        rec = (
            f"Maqam '{m_key}' contains 24-EDO quarter-tones: avoid Western 12-TET chordal accompaniment. "
            "Use Pure Acapella, 24-EDO reed ney/oud/bowed accompaniment, or Oriental Quarter-Tone tuning — or "
            "modulate to a 12-TET-safe Maqam (nahawand, kurd, hijaz, ajam) for Western orchestral harmony."
        )
    elif has_qt:
        rec = (
            f"Maqam '{m_key}' is a pure 24-EDO quarter-tone Eastern Maqam: disable 12-TET pitch snap "
            "and pair with vocal acapella, reed ney, oud, or fretless bowed accompaniment."
        )
    else:
        rec = (
            f"Maqam '{m_key}' is 12-TET orchestral-compatible (zero quarter-tones): safely supports "
            "dignified non-lahwi bowed orchestral accompaniment, woodwinds, and subtle harmonic beds (NC36)."
        )
    return {
        "maqam": m_key,
        "contains_quarter_tone": has_qt,
        "orchestral_12tet_compatible": not has_qt,
        "uses_western_12tet_chords": bool(uses_western_12tet_chords),
        "quarter_tone_clash_risk": clash,
        "nc36_passed": not clash,
        "recommendation": rec,
    }


def build_four_stage_latmiya_plan(dialect="iraqi", latmiya_style="traditional_majlis"):
    """Return the 4-Stage Common Jins Maqam & Atwar progression for Lyria 4."""
    is_bahrani = dialect == "bahrani"
    st_key = (latmiya_style or "traditional_majlis").strip().lower()
    if st_key == "both":
        return {
            "protocol_version": SKILL_VERSION,
            "lyria_model": LYRIA4_MODEL_ID,
            "dialect": dialect,
            "latmiya_style": "both",
            "traditional_majlis": build_four_stage_latmiya_plan(dialect=dialect, latmiya_style="traditional_majlis"),
            "modern_studio": build_four_stage_latmiya_plan(dialect=dialect, latmiya_style="modern_studio"),
        }
    s1_maqam = "kurd" if st_key == "modern_studio" else ("saba" if is_bahrani else "saba_zamzam")
    s1_bpm = 60 if st_key == "modern_studio" else (56 if is_bahrani else 58)
    s1_prompt = build_lyria4_arabic_positive_prompts(
        genre="latmiya",
        dialect=dialect,
        maqam=s1_maqam,
        bpm=s1_bpm,
        latmiya_style=st_key,
    )["sound_arabic_positive"]
    s0_prompt = build_lyria4_arabic_positive_prompts(
        genre="nai",
        dialect="fusha",
        maqam="saba",
        bpm=None,
        target_duration_str="00:52",
    )["sound_arabic_positive"]
    return {
        "protocol_version": SKILL_VERSION,
        "lyria_model": LYRIA4_MODEL_ID,
        "dialect": dialect,
        "latmiya_style": st_key,
        "stage_0_optional_fusha_intro": {
            "session_rule": "Separate Free-Meter Rubato Session (>= 48s — Exclusive Weeping Zone)",
            "bpm": None,
            "tempo_mode": "free_rubato",
            "maqam": "saba",
            "sound_prompt": s0_prompt,
        },
        "stage_1_root_track": {
            "execution": "New Session -> Step 0 Bootstrap -> Compose > Lyrics (Lyria 4 48 kHz Song Plan)",
            "bpm": s1_bpm,
            "maqam": s1_maqam,
            "secondary_maqam": "bayati",
            "sound_prompt": s1_prompt,
        },
        "stage_2_extend_1_narrative": {
            "execution": "Lyria 4 Outpaint Extend (Common Jins Modulation)",
            "bpm": 66 if is_bahrani else s1_bpm,
            "maqam": "hijaz" if is_bahrani else "lami",
            "common_jins_from_stage_1": True,
            "sound_prompt": build_lyria4_arabic_positive_prompts(
                genre="latmiya",
                dialect=dialect,
                maqam="hijaz" if is_bahrani else "lami",
                bpm=66 if is_bahrani else s1_bpm,
                latmiya_style=st_key,
            )["sound_arabic_positive"],
        },
        "stage_3_extend_2_jawab_climax": {
            "execution": "Lyria 4 Outpaint Extend (Ashouri Jawab Peak)",
            "bpm": 84 if is_bahrani else s1_bpm,
            "maqam": "hijaz" if is_bahrani else "saba_zamzam",
            "secondary_maqam": "hijaz",
            "common_jins_from_stage_2": True,
            "sound_prompt": build_lyria4_arabic_positive_prompts(
                genre="latmiya",
                dialect=dialect,
                maqam="hijaz" if is_bahrani else "saba_zamzam",
                bpm=84 if is_bahrani else s1_bpm,
                latmiya_style=st_key,
            )["sound_arabic_positive"],
        },
        "stage_4_extend_3_kasra_finale": {
            "execution": "Lyria 4 Outpaint Extend -> Local 48 kHz DSP (3.0s Audio Drop + -14.0 LUFS)",
            "bpm": 56,
            "maqam": "saba" if is_bahrani else "lami",
            "audio_drop_sec": 3.0,
            "common_jins_from_stage_3": True,
            "sound_prompt": build_lyria4_arabic_positive_prompts(
                genre="latmiya",
                dialect=dialect,
                maqam="saba" if is_bahrani else "lami",
                bpm=56,
                latmiya_style=st_key,
            )["sound_arabic_positive"],
        },
    }


def _split_clean_poem_lines(poem_text):
    """Split raw poem into clean stanzas using tags or decorative dividers."""
    norm_text = poem_text.replace("\\n", "\n")
    divider_re = re.compile(
        r"^[\s💔❤😭✏★☆۞◆◇▪✦🙨🙜❀✿↻↺✍•●○■□►◄▲▼#@+*~=_ـ./\\|\-،:؛؟!⊰⊱─═—–“”\"']+$"
    )
    raw_chunks = []
    cur_chunk = []
    for raw_ln in norm_text.splitlines():
        s_ln = raw_ln.strip()
        if s_ln and divider_re.fullmatch(s_ln):
            if cur_chunk:
                raw_chunks.append("\n".join(cur_chunk))
                cur_chunk = []
        else:
            cur_chunk.append(raw_ln)
    if cur_chunk:
        raw_chunks.append("\n".join(cur_chunk))

    stanzas = []
    current_tag = "[المُسْتَهَلّ]"
    current_lines = []
    for idx_c, chunk_str in enumerate(raw_chunks):
        sanitized = sanitize_poem_decorations(chunk_str)
        if not sanitized.strip():
            continue
        if idx_c > 0 and current_lines:
            stanzas.append((current_tag, current_lines))
            current_lines = []
            current_tag = f"[المَقْطَع {len(stanzas)}]"
        for raw_ln in sanitized.splitlines():
            ln = raw_ln.strip()
            if not ln:
                continue
            if ln.startswith("[") and ln.endswith("]"):
                if current_lines:
                    stanzas.append((current_tag, current_lines))
                    current_lines = []
                current_tag = ln
            else:
                current_lines.append(ln)
    if current_lines:
        stanzas.append((current_tag, current_lines))
    return stanzas


def plan_poem_extend_stages(poem_text, target_method="lyria4_outpaint", bpm=58):
    """Partition long >28-line poems into 3-line Outpaint Extend blocks for Lyria 4."""
    raw_stanzas = _split_clean_poem_lines(poem_text)
    stanzas = []
    for tag, lines in raw_stanzas:
        shaped_lines = [
            ln.strip()
            for ln in detect_and_shape_dialect("\n".join(lines))["shaped_lyrics"].splitlines()
            if ln.strip()
        ]
        if shaped_lines:
            stanzas.append((tag, shaped_lines))

    estehlal_lines = []
    body_stanzas = []
    for tag, lines in stanzas:
        if any(k in tag for k in ("مستهل", "Chorus", "لازمة")) and not estehlal_lines:
            if len(lines) > 4 and len(stanzas) == 1:
                estehlal_lines = lines[:2]
                body_stanzas.append(("[النَّزْلَة 1]", lines[2:]))
            elif len(lines) > 4:
                estehlal_lines = lines[:4]
                body_stanzas.append(("[النَّزْلَة 1]", lines[4:]))
            else:
                estehlal_lines = lines[:4]
        else:
            body_stanzas.append((tag, lines))

    if not estehlal_lines and body_stanzas:
        first_tag, first_lines = body_stanzas[0]
        estehlal_lines = first_lines[:2]
        if len(first_lines) > 2:
            body_stanzas[0] = (first_tag, first_lines[2:])
        else:
            body_stanzas = body_stanzas[1:]

    estehlal_block = "\n".join(
        ["[Chorus]"] + [ln if ln.endswith("..") else f"{ln} .." for ln in estehlal_lines]
    )
    extend_stages = []
    eff_bpm = float(bpm) if bpm and float(bpm) > 0 else 58.0
    sec_per_line = 7.4 * (60.0 / max(40.0, eff_bpm))

    for idx, (tag, lines) in enumerate(body_stanzas, start=1):
        sub_chunks = [lines[i : i + 3] for i in range(0, len(lines), 3)]
        for sub_idx, chunk in enumerate(sub_chunks):
            formatted = (
                format_kasra_three_vertical_lines(chunk)
                if len(chunk) == 4
                else [ln if ln.endswith("..") else f"{ln} .." for ln in chunk]
            )
            is_kasra = (sub_idx % 2 == 1) or ("كسر" in tag)
            stage_code = f"{idx + 1}{'B' if is_kasra else 'A'}" if idx >= 2 or sub_idx > 0 else "Stage_1_Body"
            header = f"[الكَسْرَة {idx}]" if is_kasra else f"[النَّزْلَة {idx}]"
            est_sec = round(len(formatted) * sec_per_line, 1)
            extend_stages.append(
                {
                    "stage_code": stage_code,
                    "section_header": header,
                    "vertical_lines": formatted,
                    "vertical_line_count": len(formatted),
                    "nc16_three_line_compliant": len(formatted) <= 3,
                    "estimated_singing_sec": est_sec,
                    "lyria4_outpaint_fit": "OK (<= 307s Song Plan Outpaint)" if est_sec <= 32.0 else "Tight",
                }
            )

    return {
        "skill_version": SKILL_VERSION,
        "lyria_model": LYRIA4_MODEL_ID,
        "target_method": target_method,
        "bpm": int(round(eff_bpm)),
        "stage_1_estehlal": estehlal_block.splitlines(),
        "total_extend_blocks": len(extend_stages),
        "extend_stages": extend_stages,
        "grand_finale": estehlal_block.splitlines(),
        "mastering_recommendation": (
            "Master exported 48 kHz Lyria 4 WAV locally via '--mode karbalaei_studio_master' or "
            "'--mode vocal_pure_master' (-14.0 LUFS / -1.0 dBTP)."
        ),
    }


def _extract_hemistichs_local(clean_text: str) -> list:
    """Split clean poem lines into hemistichs without circular imports."""
    hemistichs = []
    for raw in clean_text.splitlines():
        st = raw.strip()
        if not st or st.startswith("["):
            continue
        if st.endswith(".."):
            st = st[:-2].strip()
        if st.startswith("(") and st.endswith(")"):
            st = st[1:-1].strip()
        if ".." in st:
            hemistichs.extend([p.strip().strip("() ").strip() for p in st.split("..") if p.strip()])
        elif st:
            hemistichs.append(st)
    return hemistichs


def recommend_tor_and_rhythm_for_poem(text):
    """Recommend Meter, Tor, School, DSP Mode, BPM (None for Rubato), Maqam & Lyria 4 Sound prompt."""
    clean_text = sanitize_poem_decorations(text) or text
    bare_text = re.sub(r"[\u064B-\u0652]", "", clean_text)
    dialect_info = detect_and_shape_dialect(clean_text)
    dialect = dialect_info["detected_dialect"]
    iso = validate_stage1_iso_syllabic_lock(clean_text)
    hemistichs = _extract_hemistichs_local(clean_text)
    avg_syl = (
        int(round(sum(iso["syllable_counts"]) / len(iso["syllable_counts"])))
        if iso["syllable_counts"]
        else 8
    )
    avg_words = sum(len(h.split()) for h in hemistichs) / float(len(hemistichs)) if hemistichs else 5.0

    is_abudhiyah = len(hemistichs) == 4 and validate_abudhiyah_jinas(clean_text).get("is_valid_abudhiyah", False)
    is_zuhayri = len(hemistichs) == 7 and validate_zuhayri_mawal(clean_text).get("is_valid_zuhayri", False)
    is_darmi = len(hemistichs) == 2 and validate_darmi_couplet(clean_text).get("is_valid_darmi", False)
    is_mimar = len(hemistichs) == 4 and validate_mimar_stanza(clean_text).get("is_valid_mimar", False)
    is_faizi = len(hemistichs) == 4 and validate_faizi_stanza(clean_text).get("is_valid_faizi", False)

    service_kw = ("خادم", "خدمنك", "أخدمنك", "هنيالي", "موكب", "مشايه", "مشاية", "راية")
    heroic_kw = ("عباس", "كفيل", "حيدر", "كرار", "صوله", "سيف", "زنجيل")
    shoor_exact = bool(re.search(r"(?<!\S)(?:ال)?ش[و]+ر(?!\S)|\[(?:ال)?شور\]", bare_text))
    shoor_kw = ("حسين حسين", "مامدفون والينه")
    shoor_block_kw = (
        "شمر", "مذبوح", "حوافر", "الزهرا", "فاطمه", "فاطمة", "ضلع",
        "الأربعين", "زوارك", "نبي مرسل", "صلى الله عليك", "المهدي",
        "المرتضى", "ليلة الضربه", "ليلة الضربة", "عبدالله", "فاضوا هياما",
    )
    ecstatic_shoor_kw = ("مجنون", "جنون", "اهواك", "عشگ", "عشق", "شيعي", "حبيب")
    fazzaiya_kw = ("فزاعيه", "فزاعية", "رباطات فزاعية", "تبرالي")
    hosa_kw = ("[هوسة]", "هوسه", "هوسة", "رباطات")
    tawshih_kw = (
        "[تواشيح]", "[ابتهالات]", "تواشيح", "أهل الكساء", "المباهلة",
        "أنشودة", "نشيد", "صلى الله عليك", "نبي مرسل", "قاب قوسين",
    )
    epic_fusha_kw = ("فاضوا هياما", "أنصار الإبا", "ساعة الصفر", "قبضة الكف الخيبرية")
    tragedy_kw = (
        "كربلا", "عاشور", "سبي", "سبايا", "مذبوح", "حوافر", "شمر",
        "مشرعة", "علگمي", "علقمي", "خرابة", "خرابه", "نحر", "على صدره", "عالصدر",
    )
    lami_grief_kw = ("سبي", "خرابة", "خرابه", "غربة", "غربه", "عليل", "سياط", "يمه", "تراب", "عطشان")
    munajat_khidma_kw = (
        "طبع البشر", "الخدمه انكساري", "الخدمة انكساري", "سهرانه عينك",
        "بخدمتك", "بعطائك", "فلسفة الانتظار", "ناطر الغايب", "اترجمها أم البنين",
    )
    journey_kw = ("ناقة", "ناگه", "ظعن", "ضعن", "مسير", "سفر", "صحرا", "طويل", "ليل")
    thulathi_kw = ("[ثلاثي]", "ثلاثي", "وقفة", "وقفه", "زحف", "صمود")
    nai_explicit_kw = ("[نعي]", "[موال]", "[أبوذية]", "[دارمي]", "[ميمر]", "[فائزي]")

    is_ecstatic_shoor = (
        avg_words <= 4.3
        and len(hemistichs) <= 14
        and any(k in bare_text for k in ecstatic_shoor_kw)
        and not any(k in bare_text for k in shoor_block_kw)
    )
    genre_rec = "latmiya"
    if any(k in bare_text for k in nai_explicit_kw) or is_abudhiyah or is_zuhayri or is_darmi or is_mimar:
        genre_rec = "nai"
        mode = "nai"
        bpm = None
        maqam = "saba"
        meter = (
            "abudhiyah"
            if is_abudhiyah
            else ("zuhayri" if is_zuhayri else ("darmi" if is_darmi else ("mimar" if is_mimar else "mujarradat")))
        )
        tor = "tor_nai_kashi"
        school = "School 04 (النعي المنبري والشجن العراقي)"
    elif is_faizi:
        genre_rec = "nai"
        mode = "nai"
        bpm = None
        maqam = "bayati"
        meter = "faizi"
        tor = "tor_faizi_bahrani"
        school = "School 02/03 (الطور الفائزي التراثي)"
    elif any(k in bare_text for k in epic_fusha_kw):
        mode = "zanjeel_bahrani"
        bpm = 82
        maqam = "hijaz"
        meter = "muwashah"
        tor = "tor_bahrani_waqfa"
        school = "School 03 (القصيدة الفصحى الملحمية البحرانية)"
    elif any(k in bare_text for k in tawshih_kw) and not any(k in bare_text for k in tragedy_kw):
        genre_rec = "tawashih"
        mode = "vocal_pure_master"
        bpm = 86
        maqam = "rast"
        meter = "muwashah"
        tor = "tor_tawshih_shia"
        school = "School 03 (التوشيح والقصيدة الإنشادية)"
    elif shoor_exact or any(k in bare_text for k in shoor_kw) or is_ecstatic_shoor:
        mode = "shoor"
        bpm = 132
        maqam = "kurd"
        meter = "rukbani"
        tor = "tor_darj_karbalai"
        school = "School 05 (الشور الكربلائي والإيقاع الحماسي)"
    elif any(k in bare_text for k in hosa_kw):
        if dialect == "bahrani":
            mode, bpm, maqam, meter, tor = "bahrani_haidari", 96, "hijaz", "hosa", "tor_bahrani_haidari"
            school = "School 02/03 (الحيدري والأهزوجة البحرانية)"
        else:
            mode, bpm, maqam, meter, tor = "zanjeel_iraqi", 88, "hijaz", "hosa", "tor_hosa_iraqi"
            school = "School 05 (الأهزوجة والهوسة الموكبية)"
    elif any(k in bare_text for k in fazzaiya_kw) or ("گوم" in bare_text and not any(k in bare_text for k in heroic_kw)):
        if dialect == "bahrani":
            mode, bpm, maqam, meter, tor = "bahrani_waqfa", 84, "hijaz", "thulathi", "tor_bahrani_waqfa"
            school = "School 03/07 (الوقفة البحرانية الفائزية)"
        else:
            mode, bpm, maqam, meter, tor = "fazzaiya", 84, "hijaz", "fazzaiya", "tor_fazzaiya_karbalai"
            school = "School 05/08 (الفزاعية والرباطات الفراتية)"
    elif any(k in bare_text for k in munajat_khidma_kw):
        mode, bpm, maqam, meter, tor = "thaqeel_muwazza", 58, "saba_zamzam", "nassari", "tor_ashouri"
        school = "School 01/06 (المناجاة الكربلائية الثقيلة وطور الخدمة)"
    elif any(k in bare_text for k in heroic_kw) and not any(
        k in bare_text for k in ("ام عباس", "أم عباس", "يا شمر", "سيفك النادم", "سيفه اعلى النحر", "صورة جسد")
    ):
        if dialect == "bahrani":
            mode, bpm, maqam, meter, tor = "bahrani_haidari", 96, "hijaz", "muwashah", "tor_bahrani_haidari"
            school = "School 02/03 (الحيدري البحراني والإحسائي الموكبي)"
        else:
            mode, bpm, maqam, meter, tor = "zanjeel_iraqi", 80, "hijaz", "muwashah", "tor_darj_karbalai"
            school = "School 08 (مواكب البصرة والزنجيل الملحمي)"
    elif any(k in bare_text for k in service_kw):
        if dialect == "bahrani":
            mode, bpm, maqam, meter, tor = "bahrani_thulathi", 76, "bayati", "thulathi", "tor_bahrani_thulathi"
            school = "School 03/07 (اللطم الثلاثي والموكبي البحراني)"
        else:
            mode, bpm, maqam, meter, tor = "bandari", 74, "bayati", "rukbani", "tor_darj_karbalai"
            school = "School 05 (طور الدرج الموكبي والمشاية)"
    elif dialect == "bahrani":
        if any(k in bare_text for k in thulathi_kw) or (avg_syl <= 7 and len(hemistichs) >= 4):
            mode, bpm, maqam, meter, tor = "bahrani_thulathi", 76, "bayati", "thulathi", "tor_bahrani_thulathi"
            school = "School 03/07 (اللطم الثلاثي والوقفة البحرانية)"
        else:
            mode, bpm, maqam, meter, tor = "bahrani_muthakkal", 56, "saba", "faizi", "tor_muthakkal_bahrani"
            school = "School 02/07 (المثكّل والفايزي البحراني/الإحسائي)"
    elif dialect == "iraqi_bahrani":
        mode, bpm, maqam, meter, tor = "thaqeel_muwazza", 58, "saba", "nassari", "tor_ashouri"
        school = "School 02/01 (الهجين العراقي-البحراني الفاخر)"
    elif any(k in bare_text for k in lami_grief_kw) and not any(k in bare_text for k in heroic_kw):
        if any(k in bare_text for k in journey_kw) and avg_syl >= 8:
            mode, bpm, maqam, meter, tor = "studio_arranged", 64, "lami", "tajleeba", "tor_rukbani_nassari"
            school = "School 05/04 (الركباني والتجليبة الفراتية)"
        else:
            mode, bpm, maqam, meter, tor = "thaqeel_muwazza", 56, "lami", "nassari", "tor_lami_iraqi"
            school = "School 04 (الشجن العراقي الثقيل واللامي)"
    elif avg_words <= 4.6 and avg_syl <= 7 and len(hemistichs) >= 4:
        mode, bpm, maqam, meter, tor = "studio_arranged", 68, "bayati", "rukbani", "tor_darj_karbalai"
        school = "School 06 (اللحن الحواري النجفي/الكربلائي)"
    else:
        mode, bpm, maqam = "thaqeel_muwazza", 58, "saba_zamzam"
        meter = "nassari" if avg_syl >= 7 else "rukbani"
        tor = "tor_ashouri"
        school = "School 01 (المدرسة الكربلائية التأسيسية)"

    wazn_map = {
        "abudhiyah": "بحر الأبوذية المربوعة (جناس + قفلة -يَّه)",
        "zuhayri": "الموال السبعوي (الزهيري AAABAAA)",
        "darmi": "الدارمي الشعبي (شطران متكافئان)",
        "mimar": "رباعية الميمر الشعبي",
        "mujarradat": "مجردات / نعي منبري حر",
        "rukbani": "بحر الركباني",
        "tajleeba": "بحر التجليبة والهزج الفراتي",
        "muwashah": "الموشح الملحمي / التوشيح",
        "fazzaiya": "طور الفزاعية والرباطات",
        "hosa": "الأهزوجة والهوسة الحماسية",
        "thulathi": "اللطم الثلاثي والوقفة البحرانية",
        "faizi": "البحر الفائزي التراثي",
        "nassari": "بحر النصاري الفراتي/الكربلائي",
    }
    stage_key = "bahrani" if dialect == "bahrani" else ("iraqi_bahrani" if dialect == "iraqi_bahrani" else "iraqi")
    progression = build_four_stage_latmiya_plan(dialect=stage_key)
    maqam_arc = [
        progression["stage_1_root_track"]["maqam"],
        progression["stage_2_extend_1_narrative"]["maqam"],
        progression["stage_3_extend_2_jawab_climax"]["maqam"],
        progression["stage_4_extend_3_kasra_finale"]["maqam"],
    ]
    prompt = build_lyria4_arabic_positive_prompts(
        genre=genre_rec, dialect=dialect, maqam=maqam, bpm=bpm
    )["sound_arabic_positive"]
    delay_ms = compute_tempo_synced_delay_ms(bpm or 0.0, mode=mode)
    return {
        "detected_dialect": dialect,
        "average_syllables_per_hemistich": avg_syl,
        "recommended_genre": genre_rec,
        "recommended_poetic_meter": meter,
        "detected_poetic_wazn_ar": wazn_map.get(meter, "بحر النصاري"),
        "recommended_performance_tor": tor,
        "recommended_school": school,
        "recommended_dsp_mode": mode,
        "recommended_bpm": bpm,
        "tempo_mode": "free_rubato" if bpm is None else "metered",
        "recommended_maqam": maqam,
        "recommended_maqam_progression": maqam_arc,
        "five_stage_analysis": {
            "stage_1_structural_and_prosodic": {
                "detected_meter": meter,
                "wazn_ar": wazn_map.get(meter, "بحر النصاري"),
                "avg_syllables": avg_syl,
                "syllable_spread": iso["syllable_spread"],
            },
            "stage_2_dramatic_and_thematic": {
                "school": school,
                "emotional_axis": (
                    "munajat_and_loyalty"
                    if any(k in bare_text for k in munajat_khidma_kw)
                    else ("ashura_tragedy_and_masaaib" if any(k in bare_text for k in tragedy_kw) else "husseini_devotion")
                ),
            },
            "stage_3_maqam_and_vocal_contour": {
                "primary_maqam": maqam,
                "four_stage_maqam_arc": maqam_arc,
                "performance_tor": tor,
            },
            "stage_4_rhythmic_and_matam_architecture": {
                "recommended_bpm": bpm,
                "tempo_mode": "free_rubato" if bpm is None else "metered",
                "recommended_dsp_mode": mode,
                "echo_delay_ms": delay_ms,
            },
            "stage_5_phonetic_g2p_and_flowmusic_lock": {
                "detected_dialect": dialect,
                "sound_prompt_dialect": dialect_info["sound_prompt_dialect_declaration"],
                "lyria_model_lock": "Lyria 4 (lyria-4)",
            },
        },
        "recommended_dsp_params": {
            "echo_delay_ms": delay_ms,
            "reverb_rt60_sec": 3.4 if mode in ("mawal", "nai", "thaqeel_muwazza", "bahrani_muthakkal") else 2.4,
            "pre_delay_ms": 22.0 if (bpm is None or bpm <= 64) else 32.0,
            "target_lra_lu": "6.5-8.5",
            "deess_band_hz": "5500-8500",
        },
        "master_sound_prompt": prompt,
    }


def select_melodic_fingerprint(fingerprint_key=None, poem_text=None, dialect=None, axis=None):
    """Select one of 19 diverse Multi-Maqam & 9-School Melodic Fingerprints."""
    if fingerprint_key:
        if fingerprint_key not in MULTI_MAQAM_MELODIC_FINGERPRINT_LIBRARY:
            raise ValueError(f"Unknown melodic fingerprint: {fingerprint_key}")
        entry = dict(MULTI_MAQAM_MELODIC_FINGERPRINT_LIBRARY[fingerprint_key])
        entry["fingerprint_key"] = fingerprint_key
        return entry

    text_norm = sanitize_poem_decorations((poem_text or "").replace("\\n", "\n"))
    det_dialect = dialect
    if not det_dialect and text_norm:
        det_dialect = format_clean_lyrics_for_lyria4(text_norm)["detected_dialect"]
    rec = recommend_tor_and_rhythm_for_poem(text_norm) if text_norm else {}
    rec_mode = rec.get("recommended_dsp_mode", "latm")
    rec_bpm = rec.get("recommended_bpm")

    if any(k in text_norm for k in ("صاحب العصر", "المهدي", "يا مهدي", "أوبريت", "الأوبريت", "فجر الوعود")):
        chosen = "v62_orchestral_mahdawi_anthem_nahawand_kurd_78bpm"
    elif any(k in text_norm for k in ("الحدي", "القزويني", "قريض", "مسير القوافل", "الركباني")):
        chosen = "v62_qarid_hadi_qazwini_caravan_sikah_bayati_68bpm"
    elif any(k in text_norm for k in ("جلوة", "جلوات", "المولد", "هالمولد", "أفراحنا", "يا هلا بهالمولد")):
        chosen = "v61_qatifi_bahrani_jalwat_mawlid_ajam_rast_98bpm"
    elif any(k in text_norm for k in ("الابتهال", "ابتهال", "البطانة", "الخانة", "التسليم", "يا نور طه", "أتيت بابك خاشعا")):
        chosen = "v61_classical_muwashah_ibtihal_husseini_suznak_74bpm"
    elif any(k in text_norm for k in ("الدشتي", "طور دشتي")):
        chosen = "v61_minbar_dashti_qatifi_nai_0bpm"
    elif rec_mode == "nai" or rec_bpm is None:
        chosen = (
            "v61_minbar_dashti_qatifi_nai_0bpm"
            if det_dialect == "qatifi"
            else "v60_minbar_rubato_abudhiyah_nai_sikah_saba_0bpm"
        )
    elif rec_mode == "shoor" or (rec_bpm is not None and rec_bpm >= 115):
        chosen = "v60_iraqi_rapid_shoor_kurd_bayati_shuri_124bpm"
    elif any(k in text_norm for k in ("صلى الإله", "عرفنا خلقك", "سيد الرسل", "صلوا عليه", "بدر التمام")):
        chosen = "v60_classical_devotional_tawashih_rast_ajam_86bpm"
    elif axis == "axis_2_mawkib_procession" or rec_mode in ("zanjeel_bahrani", "zanjeel_iraqi"):
        chosen = "v60_epic_fusha_mawkib_hijaz_kar_88_to_96bpm"
    elif axis == "axis_4_cinematic_sub_foley" or rec_mode == "cinematic_foley_latmiya":
        chosen = "v60_farsi_epic_zamineh_hijaz_kar_kurd_68bpm"
    elif det_dialect == "qatifi":
        chosen = "v61_qatifi_faezi_husseini_saba_66bpm"
    elif det_dialect == "bahrani":
        if rec_mode == "bahrani_thulathi":
            chosen = "v60_bahrani_thulathi_bayati_shuri_nawa_athar_76bpm"
        elif any(k in text_norm for k in ("أشم", "خدك", "رضيع", "مهد", "رباب", "طفل")):
            chosen = "v60_bahrani_cradle_nahawand_kurd_saba_64bpm"
        else:
            chosen = "v60_bahrani_muwashah_bayati_hijaz_saba_72bpm"
    elif axis in ("axis_3_zero_piano_hybrid", "axis_3_modern_studio_solemn"):
        chosen = "v60_ahsa_bujabara_qafila_nawa_athar_hijaz_60bpm"
    elif rec_bpm is not None and rec_bpm >= 68:
        chosen = "v60_najafi_dialogic_nazla_bayati_kurd_70bpm"
    else:
        chosen = "v60_iraqi_karbalaei_pure_saba_zamzam_lami_58bpm"

    entry = dict(MULTI_MAQAM_MELODIC_FINGERPRINT_LIBRARY[chosen])
    entry["fingerprint_key"] = chosen
    return entry


def _estimate_muwashah_segment_syllables(line_text: str) -> tuple:
    """Estimate prosodic word/segment syllable length for Muwashah multi-meter detection."""
    parts = [p.strip() for p in re.split(r"\.\.|/|—", line_text) if p.strip()]
    if not parts:
        return 0.0, 0
    seg_lens = [max(1, count_arabic_syllables(part)) for part in parts]
    avg_seg = float(sum(seg_lens)) / max(1, len(seg_lens))
    return avg_seg, len(parts)


def analyze_multi_meter_muwashah_structure(poem_text: str) -> dict:
    """Detect Multi-Meter Muwashah sections and map Common Jins Maqam & BPM gears."""
    normalized = poem_text.replace("\\n", "\n").strip()
    raw_blocks = re.split(r"(\[[^\]]+\])", normalized)
    parsed_blocks = []
    if len(raw_blocks) > 1:
        cur_tag = "[المستهل]"
        for chunk in raw_blocks:
            if chunk.startswith("[") and chunk.endswith("]"):
                cur_tag = chunk.strip()
            elif chunk.strip():
                lns = [ln.strip() for ln in chunk.splitlines() if ln.strip()]
                if lns:
                    parsed_blocks.append((cur_tag, lns))
    else:
        cur_lines = []
        cur_bucket = None
        sec_idx = 1
        for raw_ln in normalized.splitlines():
            ln = raw_ln.strip()
            if not ln:
                if cur_lines:
                    parsed_blocks.append((f"[المقطع {sec_idx}]", cur_lines))
                    sec_idx += 1
                    cur_lines = []
                    cur_bucket = None
                continue
            avg_seg, n_parts = _estimate_muwashah_segment_syllables(ln)
            is_choir = ln.startswith("(") and ln.endswith(")")
            bucket = (
                "choir"
                if is_choir
                else ("short_staccato" if (avg_seg <= 5.8 and n_parts >= 2) else ("long_narrative" if avg_seg >= 9.0 else "medium_flow"))
            )
            if cur_bucket is not None and bucket != cur_bucket and len(cur_lines) >= 2:
                parsed_blocks.append((f"[المقطع {sec_idx}]", cur_lines))
                sec_idx += 1
                cur_lines = [ln]
                cur_bucket = bucket
            else:
                cur_lines.append(ln)
                cur_bucket = bucket
        if cur_lines:
            parsed_blocks.append((f"[المقطع {sec_idx}]", cur_lines))

    if not parsed_blocks:
        parsed_blocks = [("[المستهل]", [normalized])] if normalized else []

    rec_base = recommend_tor_and_rhythm_for_poem(normalized)
    base_bpm = max(56, min(96, int(rec_base.get("recommended_bpm") or 72)))
    dialect = rec_base.get("detected_dialect", "bahrani")

    archetypes = set()
    section_blueprints = []
    maqam_arc = []
    bpm_gears = []
    for idx, (tag, lines) in enumerate(parsed_blocks):
        seg_vals = [_estimate_muwashah_segment_syllables(ln) for ln in lines]
        avg_syl = round(float(sum(v[0] for v in seg_vals)) / max(1, len(seg_vals)), 2)
        max_parts = max((v[1] for v in seg_vals), default=1)
        joined = " ".join(lines)
        has_choir_parens = any("(" in ln and ")" in ln for ln in lines)
        is_narrative_opening = "سردي" in tag or (idx == 0 and avg_syl >= 8.5 and not has_choir_parens)
        is_choir_tag = any(k in tag for k in ("لازمة", "كورال", "جماعي", "مستهل", "مُسْتَهَلّ", "موشح جماعي"))
        is_elegy_tag = any(k in tag for k in ("زينب", "الختام", "نعي", "مصرع", "كسرة", "فجيعة")) or any(
            k in joined for k in ("زينب", "نحره", "ذبح", "مرمي", "اموت", "أموت")
        )

        if has_choir_parens or (is_choir_tag and not is_narrative_opening):
            archetype, maqam_name, gear_mult, bpm_sec = "collective_choir_anthem", "Hijaz", 1.0, base_bpm
            register = "Jawab (+6 to +9 semitones soaring chest unison)"
            transition = "1-beat silence pause into wide stereo male Majlis choir"
            performer = "Full wide unison Bahrani/Iraqi male Matam congregation choir"
        elif avg_syl <= 6.2 and max_parts >= 2:
            archetype, maqam_name, gear_mult = "short_staccato_muwashah", "Bayati Shuri / Hijaz", 1.25
            bpm_sec = min(130, int(round(base_bpm * 1.15)))
            register = "Wasat (middle energetic narrative register)"
            transition = "Cadential Qa'da rhythm mute drop before locking brisk staccato chest-latm pulse"
            performer = "Solo Radood brisk rhythmic delivery with short choral response"
        elif is_elegy_tag and idx >= max(1, len(parsed_blocks) - 2):
            archetype, maqam_name = "solemn_weeping_elegy", "Saba / Lami"
            gear_mult = 0.75 if base_bpm >= 80 else 1.0
            bpm_sec = max(56, int(round(base_bpm * gear_mult)))
            register = "Jawab emotional peak descending into heartbroken Qarar resolution"
            transition = "Qa'da rhythm mute over solo mournful breath -> slow heavy grief drop"
            performer = "Solo Radood authentic dialect delivery answered by deep unison choir"
        else:
            archetype, maqam_name, gear_mult, bpm_sec = "long_narrative_opening", "Bayati", 1.0, base_bpm
            register = "Qarar (deep warm intimate Baritone chest voice)"
            transition = "Solemn opening bed into steady bare-chest Matam pulse"
            performer = "Solo authentic dialect Radood centered dry-forward"

        archetypes.add(archetype)
        if not maqam_arc or maqam_arc[-1] != maqam_name:
            maqam_arc.append(maqam_name)
        bpm_gears.append(bpm_sec)
        section_blueprints.append(
            {
                "section_index": idx + 1,
                "section_tag": tag,
                "prosodic_archetype": archetype,
                "avg_segment_syllables": avg_syl,
                "max_hemistichs_per_line": max_parts,
                "line_count": len(lines),
                "maqam": maqam_name,
                "target_bpm": bpm_sec,
                "bpm_gear_ratio": gear_mult,
                "vocal_register_arc": register,
                "transition_technique": transition,
                "performer_role": performer,
                "raw_lines": lines,
            }
        )

    return {
        "detected_dialect": dialect,
        "base_bpm": base_bpm,
        "section_count": len(section_blueprints),
        "meter_diversity_count": len(archetypes),
        "is_multi_meter_muwashah": len(archetypes) >= 2 or len(section_blueprints) >= 3,
        "recommended_maqam_arc": maqam_arc,
        "recommended_bpm_gears": bpm_gears,
        "masterwork_blueprints_applied": list(MASTERWORK_DIRECTION_BLUEPRINTS.keys()),
        "section_blueprints": section_blueprints,
    }


def build_multi_tor_melodic_bridge(
    primary_tor, secondary_tor, primary_maqam="saba", secondary_maqam="lami", base_bpm=58
):
    """Build a Common Jins Multi-Tor transition blueprint for Lyria 4 Outpaint Extend."""
    p_key = primary_maqam.lower()
    s_key = secondary_maqam.lower()
    compatible_targets = COMMON_JINS_GRAPH.get(p_key, [])
    jins_compatible = s_key == p_key or s_key in compatible_targets
    pivot_maqam = s_key if jins_compatible else (compatible_targets[0] if compatible_targets else "bayati")

    return {
        "primary_tor": primary_tor,
        "secondary_tor": secondary_tor,
        "primary_maqam": p_key,
        "secondary_maqam": s_key,
        "common_jins_compatible": jins_compatible,
        "recommended_pivot_maqam": pivot_maqam,
        "stage_1_bpm": base_bpm,
        "stage_2_extend_bpm": base_bpm,
        "execution_method": "Lyria 4 Song Plan -> Outpaint Extend (Common Jins Modulation)",
    }


def plan_staged_word_budget(
    poem_text: str,
    track_mode: str = "TRACK_A_PURE_ACAPELLA_LATMIYA",
    dialect: str = "bahrani",
    target_duration_sec: int = 290,
    maqam_arc=None,
) -> dict:
    """Plan Lyria 4 5-minute Song Plan word budget (<= 28 lines, 12-16s/bayt) & 48 kHz mastering."""
    mode_key = _resolve_track_mode(track_mode)
    spec = FIVE_BAND_SPECTRAL_OCCUPANCY[mode_key]
    clean_lines = [
        ln.strip()
        for ln in poem_text.replace("\\n", "\n").splitlines()
        if ln.strip() and not (ln.strip().startswith("[") and ln.strip().endswith("]"))
    ]
    all_words = []
    for ln in clean_lines:
        all_words.extend(re.findall(r"[\u0600-\u06FF]+", ln))
    word_count = len(all_words)
    bayt_count = max(1, math.ceil(len(clean_lines) / 2.0))

    target_sec = max(48, min(307, int(target_duration_sec)))
    breathing_sec = 75 if target_sec >= 240 else int(round(target_sec * 0.28))
    net_vocal_sec = max(40, target_sec - breathing_sec)
    optimal_min_words = int(round((net_vocal_sec / 60.0) * 55.0))
    optimal_max_words = int(round((net_vocal_sec / 60.0) * 80.0))
    sec_per_bayt = round(net_vocal_sec / float(bayt_count), 2)
    requires_extend = len(clean_lines) > 28 or word_count > 165

    if not maqam_arc:
        if mode_key in ("TRACK_A_PURE_ACAPELLA_LATMIYA", "TRACK_A_MODERN_STUDIO_VOCAL_SYMPHONY"):
            maqam_arc = ["saba_zamzam", "bayati", "kurd", "hijaz"]
        elif mode_key == "TRACK_B_DIGNIFIED_ORCHESTRAL_NASHEED":
            maqam_arc = ["nahawand", "kurd", "ajam", "nahawand"]
        else:
            maqam_arc = ["rast", "sikah", "nahawand", "ajam"]

    audio_ref_advisories = []
    for mq in dict.fromkeys(maqam_arc):
        info = MAQAM_LYRIA4_ADHERENCE_MATRIX.get(mq)
        if info and info["audio_reference_policy"] != "optional":
            audio_ref_advisories.append(
                {
                    "maqam": mq,
                    "adherence": info["lyria4_text_adherence"],
                    "policy": info["audio_reference_policy"],
                    "guidance": info["guidance"],
                }
            )

    bootstrap = build_session_bootstrap_json(
        track_mode=mode_key,
        dialect=dialect,
        target_duration=f"{target_sec // 60:02d}:{target_sec % 60:02d}",
    )
    nc39_check = validate_spectral_occupancy(bootstrap)
    nc37_check = audit_fusha_shadda_wasl_and_makharij(poem_text)

    if word_count < optimal_min_words:
        budget_status = "under_budget_expand_or_shorten_target"
    elif word_count > 165:
        budget_status = "over_single_pass_budget_use_outpaint_extend"
    else:
        budget_status = "optimal_lyria4_5min_song_plan_budget"

    return {
        "lyria_model": LYRIA4_MODEL_ID,
        "track_mode": mode_key,
        "dialect": dialect,
        "target_duration_sec": target_sec,
        "lyria4_single_pass_ceiling_sec": 307,
        "requires_outpaint_extend": requires_extend,
        "word_budget": {
            "actual_arabic_words": word_count,
            "vertical_lines": len(clean_lines),
            "bayt_count": bayt_count,
            "breathing_allowance_sec": breathing_sec,
            "net_vocal_sec": net_vocal_sec,
            "optimal_word_range": [optimal_min_words, optimal_max_words],
            "estimated_sec_per_bayt": sec_per_bayt,
            "ideal_sec_per_bayt_range": [12.0, 16.0],
            "status": budget_status,
        },
        "audio_reference_advisories": audio_ref_advisories,
        "nc39_spectral_occupancy": nc39_check,
        "nc37_orthoepy_preflight": {
            "passed": nc37_check["nc37_preflight_passed"],
            "total_issues": nc37_check["total_issues"],
        },
        "stage_0_bootstrap": bootstrap,
        "hybrid_post_production_7_stages": [
            "1. Lyria 4 Single-Stem Surgery (1 stem/turn) or Back-to-Front >=10s Lyric Inpaint",
            "2. Native 48 kHz Stem Export (isolate Radood, Choir, Latm, Accompaniment)",
            "3. Manual 24-EDO Pitch Verification (never snap quarter-tone Maqams to 12-TET)",
            "4. Dynamic EQ: HPF <80Hz, warm cut 200-400Hz, Lyria harshness tamer 2.4-3.8kHz (--tame-lyria-harshness)",
            "5. Serial Compression + Arabic De-Esser (5.5-8.5kHz)",
            "6. Mid-Side Reverb Clarity EQ + Sidechain Ducking (2-4 dB)",
            "7. Multi-Platform EBU R128 Master (-14/-16/-18/-23 LUFS, -1.0 dBTP) + Mono Check (SynthID preserved)",
        ],
        "five_band_positive_occupancy": spec["bands"],
    }


def log_generation_session(log_path, poem_title, poet_name=None, mood="mournful", style_id=None, notes=""):
    """Append structured JSONL session log ensuring zero living-artist impersonation."""
    entry = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "skill_version": SKILL_VERSION,
        "lyria_model": LYRIA4_MODEL_ID,
        "poem_title": poem_title,
        "poet_name": poet_name or "شاعر حسيني",
        "mood": mood,
        "style_id": style_id,
        "living_artist_impersonation": False,
        "notes": notes,
    }
    log_dir = os.path.dirname(os.path.abspath(log_path))
    if log_dir:
        os.makedirs(log_dir, exist_ok=True)
    with open(log_path, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def build_lyria4_5min_full_song_plan(
    poem_text: str,
    title: str = "قصيدة حسينية",
    dialect: str = "iraqi",
    maqam: str = None,
    bpm: int = None,
    latmiya_style: str = "traditional_majlis",
    genre: str = "latmiya",
    nasheed_style: str = "accompanied",
    mustahal_mode: str = "auto",
) -> dict:
    """Compile multi-stanza poem (<=28 lines) into a single-pass Lyria 4 48 kHz Living Majlis Song Plan (NC110)."""
    g_key = (genre or "latmiya").strip().lower()
    eff_dialect = (dialect or ("fusha" if g_key in ("tawashih", "ibtihalat", "muwashah", "nasheed") else "iraqi")).strip().lower()
    eff_style = (latmiya_style or "traditional_majlis").strip().lower()
    eff_ns_style = (nasheed_style or "accompanied").strip().lower()
    m_mode_in = (mustahal_mode or "auto").strip().lower()
    if m_mode_in not in ("auto", "talqeen_jawab", "direct_chorus"):
        raise ValueError(f"Unsupported mustahal_mode '{mustahal_mode}'. Use 'auto', 'talqeen_jawab', or 'direct_chorus'.")
    if g_key == "latmiya" and eff_style == "both":
        return {
            "skill_version": SKILL_VERSION,
            "lyria_model": LYRIA4_MODEL_ID,
            "target_sample_rate_hz": 48000,
            "title": title,
            "genre": "latmiya",
            "latmiya_style": "both",
            "traditional_majlis": build_lyria4_5min_full_song_plan(
                poem_text=poem_text,
                title=title,
                dialect=dialect,
                maqam=maqam,
                bpm=bpm,
                latmiya_style="traditional_majlis",
                genre="latmiya",
                nasheed_style=nasheed_style,
                mustahal_mode=m_mode_in,
            ),
            "modern_studio": build_lyria4_5min_full_song_plan(
                poem_text=poem_text,
                title=title,
                dialect=dialect,
                maqam=maqam,
                bpm=bpm,
                latmiya_style="modern_studio",
                genre="latmiya",
                nasheed_style=nasheed_style,
                mustahal_mode=m_mode_in,
            ),
        }
    default_mq = "kurd" if (g_key == "latmiya" and eff_style == "modern_studio") else "saba_zamzam"
    eff_maqam = (maqam or default_mq).strip().lower()

    is_rubato = g_key in ("nai", "ibtihalat")
    if is_rubato:
        eff_bpm = None
    elif bpm is not None and int(bpm) > 0:
        eff_bpm = int(bpm)
    elif g_key == "latmiya":
        eff_bpm = 60 if eff_style == "modern_studio" else 58
    elif g_key in ("tawashih", "muwashah"):
        eff_bpm = 74
    elif g_key == "nasheed":
        eff_bpm = 90
    else:
        eff_bpm = 58

    raw_in = (poem_text or "").replace("\\n", "\n").strip()
    _sec_hdr_kw = (
        "مستهل", "مُسْتَهَل", "مقطع", "نزلة", "نزله", "كسرة", "كسره", "ختام",
        "لازمة", "لازمه", "مطلع", "موشح", "موال", "نعي", "للردة", "للرده", "الجوقة", "الوقفة",
    )
    raw_lines = []
    for _raw_ln in raw_in.splitlines():
        _s = _raw_ln.strip()
        if not _s or re.fullmatch(r"[\.\-\*_=~،؛]+", _s):
            continue
        if _s.startswith("(") and _s.endswith(")") and any(k in _s for k in _sec_hdr_kw):
            _s = f"[{_s[1:-1].strip()}]"
        raw_lines.append(_s)
    secs = []
    cur_h, cur_ls = "[Chorus]", []
    for ln in raw_lines:
        if ln.startswith("[") and ln.endswith("]"):
            if cur_ls:
                secs.append((cur_h, cur_ls))
                cur_ls = []
            cur_h = ln
        else:
            cleaned_ln = re.sub(
                r"(?:\s*\.{2,})+$",
                "",
                format_clean_lyrics_for_lyria4(
                    ln,
                    dialect=eff_dialect,
                    target_bpm=float(eff_bpm) if eff_bpm else None,
                    strip_chorus_parentheses=True,
                )["clean_lyria4_lyrics"],
            ).strip()
            if cleaned_ln:
                cur_ls.append(cleaned_ln)
    if cur_ls:
        secs.append((cur_h, cur_ls))

    chorus_lines = secs[0][1][:4] if secs else []
    raw_body_secs = secs[1:] if len(secs) > 1 else []
    chorus_norm = [x.strip() for x in chorus_lines]
    filtered_body_secs = [
        (h_s, l_s)
        for h_s, l_s in raw_body_secs
        if not (
            any(k in h_s.lower() for k in ("chorus", "مستهل", "لازم", "مطلع"))
            or (bool(chorus_norm) and [x.strip() for x in l_s] == chorus_norm)
            or (bool(chorus_norm) and all(x.strip() in chorus_norm for x in l_s))
        )
    ]
    body_secs = filtered_body_secs if filtered_body_secs else raw_body_secs

    has_explicit_en_chorus = any(re.fullmatch(r"\[chorus\]", ln, re.I) for ln in raw_lines)
    # NC129: Never silently disable Living Majlis Talqeen -> Jawab on long poems (>28 lines); route excess to Outpaint Extend
    use_talqeen_jawab = (
        g_key == "latmiya"
        and bool(chorus_lines)
        and (
            m_mode_in == "talqeen_jawab"
            or (m_mode_in == "auto" and not has_explicit_en_chorus)
        )
    )
    eff_mustahal_mode = "talqeen_jawab" if use_talqeen_jawab else "direct_chorus"

    if use_talqeen_jawab:
        structure_tags = ["[Intro]", "[Verse 1]", "[Chorus]"]
        compose_blocks = [
            "[Verse 1]\n" + "\n".join(chorus_lines),
            "[Chorus]\n" + "\n".join(chorus_lines),
        ]
        verse_idx = 2
    else:
        structure_tags = ["[Intro]", "[Chorus]"]
        compose_blocks = ["[Chorus]\n" + "\n".join(chorus_lines)] if chorus_lines else []
        verse_idx = 1

    bridge_indices = [
        idx_b for idx_b, (h_b, _) in enumerate(body_secs) if any(k in h_b.lower() for k in ("كسر", "bridge"))
    ]
    final_bridge_idx = bridge_indices[-1] if bridge_indices else -1
    for idx_s, (hdr, b_lines) in enumerate(body_secs):
        is_kasra = any(k in hdr.lower() for k in ("كسر", "bridge"))
        if idx_s == final_bridge_idx:
            c_tag = "[Bridge]"
        else:
            c_tag = f"[Verse {verse_idx}]"
            verse_idx += 1
        structure_tags.append(c_tag)
        compose_blocks.append(f"{c_tag}\n" + "\n".join(b_lines))
        next_is_kasra = (idx_s + 1 < len(body_secs)) and any(
            k in body_secs[idx_s + 1][0].lower() for k in ("كسر", "bridge")
        )
        if chorus_lines and (is_kasra or not next_is_kasra):
            structure_tags.append("[Chorus]")
            compose_blocks.append("[Chorus]\n" + "\n".join(chorus_lines))

    if chorus_lines and structure_tags[-1] != "[Chorus]":
        structure_tags.append("[Chorus]")
        compose_blocks.append("[Chorus]\n" + "\n".join(chorus_lines))
    structure_tags.append("[Outro]")

    compose_lyrics = "\n\n".join(compose_blocks)
    if eff_dialect in ("iraqi", "iraqi_bahrani") and g_key == "latmiya":
        compose_lyrics = audit_iraqi_makharij_and_dialect(compose_lyrics, auto_heal=True)["healed_poem"].strip()

    overload_chk = audit_single_pass_poem_overload(compose_lyrics, stage_role="lyria4_5min_song_plan")
    total_sung = overload_chk["vertical_sung_lines"]
    calc_bpm = eff_bpm or 58
    est_dur_sec = max(55, min(295, 8 + int(round(total_sung * (560.0 / max(48, calc_bpm))))))
    d_mm, d_ss = divmod(est_dur_sec, 60)
    dur_str = f"{d_mm:02d}:{d_ss:02d}"
    structure_str = " -> ".join(structure_tags)

    ar_prompts = build_lyria4_arabic_positive_prompts(
        genre=g_key,
        dialect=eff_dialect,
        maqam=eff_maqam,
        bpm=eff_bpm,
        latmiya_style=eff_style,
        nasheed_style=eff_ns_style,
        structure_outline=structure_str,
        target_duration_str=dur_str,
    )
    base_sound = ar_prompts["sound_arabic_positive"]
    ref_sound = ar_prompts["sound_with_48khz_guide_stem_ref"]

    boot = build_session_bootstrap_json(
        dialect=eff_dialect,
        target_duration=dur_str,
        maqam=eff_maqam,
        bpm=eff_bpm,
        latmiya_style=eff_style,
        genre=g_key,
        nasheed_style=eff_ns_style,
    )
    five_band = boot["session_bootstrap"]["master_state"]["five_band_positive_occupancy"]
    maqam_lbl = eff_maqam.replace("_", " ").title()
    parsed_plan_secs = []
    cur_ptag, cur_plines = None, []
    for c_ln in [ln.strip() for ln in compose_lyrics.splitlines() if ln.strip()]:
        if c_ln.startswith("[") and c_ln.endswith("]"):
            if cur_ptag is not None:
                parsed_plan_secs.append((cur_ptag, cur_plines))
            cur_ptag, cur_plines = c_ln, []
        else:
            cur_plines.append(c_ln)
    if cur_ptag is not None:
        parsed_plan_secs.append((cur_ptag, cur_plines))

    if g_key == "latmiya" and eff_style == "modern_studio":
        inst_rule = (
            "Deep bare-palm/studio chest-latm + dignified solemn mournful accompaniment; "
            "avoid upbeat dance grooves or commercial pop styling (NC96)"
        )
    elif g_key == "nasheed" and eff_ns_style == "accompanied":
        inst_rule = (
            "Dignified vocal choir + traditional Daf frame pulse & solemn accompaniment; "
            "zero chest-latm or elegy tropes (NC96)"
        )
    else:
        inst_rule = (
            "Strictly 100% unaccompanied Husseini Majlis human voices (monophonic/heterophonic male unison & octave + "
            "static pedal tonic drone) and full-band bare-palm chest-latm ONLY (NC1/NC96/NC129)"
        )

    plan_json_sections = []
    tempo_lbl = "Free-Meter Rubato" if eff_bpm is None else f"{eff_bpm} BPM"
    rhythm_mat = resolve_husseini_rhythm_matrix(eff_bpm)
    for sec_i, (p_tag, p_lns) in enumerate(parsed_plan_secs):
        is_ch = "chorus" in p_tag.lower()
        is_br = "bridge" in p_tag.lower()
        is_talqeen_v1 = use_talqeen_jawab and sec_i == 0 and p_tag == "[Verse 1]"
        if is_br:
            if g_key == "latmiya":
                br_maqam = f"Kasra Rhythmic Break & Ghammaz Maqam Modulation (Iraqi Maqam Lami / {maqam_lbl}) — {tempo_lbl}"
            elif g_key in ("tawashih", "ibtihalat", "muwashah"):
                br_maqam = f"Classical Fusha Solo Transition on Maqam {maqam_lbl} — {tempo_lbl}"
            elif g_key == "nai":
                br_maqam = f"Hushed Solo Rubato Maqam {maqam_lbl} Break — {tempo_lbl}"
            else:
                br_maqam = f"Reflective Bridge Modulation on Maqam {maqam_lbl} — {tempo_lbl}"
        elif is_talqeen_v1:
            br_maqam = f"Hushed Solo Qarar Talqeen (Intimate Mustahal Opening, Minimal/No Heavy Beat) — 24-EDO Maqam {maqam_lbl}"
        else:
            br_maqam = f"24-EDO Maqam {maqam_lbl} — {tempo_lbl} ({rhythm_mat['matrix_key']})"
        if is_talqeen_v1:
            sec_perf = (
                "Solo Hushed Grief-Inflected Baritone Radood Talqeen in Qarar Register "
                "(Intimate Solo Mustahal Intonation Before Congregation Drop — NC110)"
            )
        elif is_ch:
            sec_perf = "100% Simultaneous Time-Aligned Unison Male Raddada Congregation + Dual-Band Bare-Palm Chest-Latm Drop"
        else:
            sec_perf = "Solo Commanding Grief-Inflected Baritone Radood Lead (Diaphragmatic Urab, Rhyme Holds & Breathing Rests)"
        plan_json_sections.append(
            {
                "canonical_lyria_tag": p_tag,
                "performer": sec_perf,
                "tor_and_maqam": br_maqam,
                "instrumentation_rule": inst_rule,
                "lyrics_arabic": p_lns,
            }
        )

    producer_song_plan_json = {
        "stage_id": "stage_1_lyria4_full_5min_song_plan",
        "lyria_model": LYRIA4_MODEL_ID,
        "target_sample_rate_hz": 48000,
        "inherit_master_state": True,
        "requires_step_0_preconditioning": (
            "MUST send step_0_preconditioning_prompt_ready in Producer Chat FIRST "
            "and wait for 3-bullet confirmation before sending this Song Plan JSON (NC85)."
        ),
        "verbatim_rewrite_ban": "STRICT_100_PERCENT_VERBATIM_DO_NOT_PARAPHRASE_OR_INVENT_INTRO_OUTRO_WORDS",
        "single_line_pass_rule": "Sing each line in lyrics_register_verbatim ONCE ONLY in exact order.",
        "intro_outro_vocable_ban": (
            "Closed-lip humming ('ممم') or pulse ONLY in [Intro] and [Outro]; zero invented words (NC85/NC103)."
        ),
        "climax_chorus_adlib_ban": (
            "100% simultaneous unison in ALL [Chorus] sections including final climax [Chorus] (NC78/NC103)."
        ),
        "title": title,
        "genre": g_key,
        "latmiya_style": eff_style,
        "nasheed_style": eff_ns_style,
        "target_duration": dur_str,
        "max_lyria4_ceiling": "05:00",
        "global_bpm": eff_bpm,
        "tempo_mode": "free_rubato" if eff_bpm is None else "metered",
        "primary_maqam_lock": eff_maqam,
        "lyria4_song_plan_structure": structure_str,
        "sound_description": base_sound,
        "five_band_positive_occupancy": five_band,
        "lyrics_register_verbatim": [ln.strip() for ln in compose_lyrics.splitlines() if ln.strip()],
        "sections": plan_json_sections,
    }

    dual_api = build_lyria4_dual_api_payloads(
        base_sound,
        compose_lyrics,
        target_duration_str=dur_str,
        sound_with_guide_stem=ref_sound,
    )

    return {
        "skill_version": SKILL_VERSION,
        "lyria_model": LYRIA4_MODEL_ID,
        "target_sample_rate_hz": 48000,
        "title": title,
        "genre": g_key,
        "latmiya_style": eff_style,
        "nasheed_style": eff_ns_style,
        "maqam": eff_maqam,
        "bpm": eff_bpm,
        "tempo_mode": "free_rubato" if eff_bpm is None else "metered",
        "mustahal_mode": eff_mustahal_mode,
        "rhythm_matrix": rhythm_mat,
        "estimated_duration": dur_str,
        "estimated_duration_sec": est_dur_sec,
        "fits_single_5min_lyria4_pass": not overload_chk["single_pass_overload_blocked"],
        "overload_audit": overload_chk,
        "structure_outline": structure_str,
        "flow_music_compose_sound": base_sound,
        "flow_music_compose_sound_with_guide_stem": ref_sound,
        "flow_music_compose_lyrics": compose_lyrics,
        "flow_music_producer_song_plan_json": producer_song_plan_json,
        "gemini_api_v1beta_ready": dual_api,
        "gemini_interactions_api_v1beta_payload": dual_api["interactions_api"],
    }


build_lyria4_song_plan = build_lyria4_5min_full_song_plan


def _compile_multi_section_sequence(
    secs_in: list,
    chorus_perf: str,
    verse_perf: str,
    bridge_perf: str,
    maqam_title: str,
    bpm_val: int,
    chorus_label: str = "[اللازمة]",
) -> tuple:
    """Preserve ALL parsed verses/bridges/outros cleanly without truncating secs_in[2:]."""
    if not secs_in:
        return "[Intro] -> [Chorus] -> [Outro]", "", []
    chorus_hdr, chorus_lines = secs_in[0]
    ordered = [("[Chorus]", chorus_hdr or chorus_label, chorus_lines)]
    verse_idx = 1
    for raw_hdr, sec_lines in secs_in[1:]:
        low_h = (raw_hdr or "").lower()
        if any(k in low_h for k in ("كسر", "bridge", "خانة وسط")):
            c_tag = "[Bridge]"
        elif any(k in low_h for k in ("خاتم", "outro", "قفل")):
            c_tag = "[Outro]"
        elif any(k in low_h for k in ("لازم", "مطلع", "chorus", "مستهل")):
            c_tag = "[Chorus]"
        else:
            c_tag = f"[Verse {verse_idx}]"
            verse_idx += 1
        ordered.append((c_tag, raw_hdr or c_tag, sec_lines))
    if len(secs_in) >= 2 and ordered[-1][0] not in ("[Chorus]", "[Outro]"):
        ordered.append(("[Chorus]", chorus_hdr or chorus_label, chorus_lines))

    struct_tags = ["[Intro]"] + [tag for tag, _, _ in ordered]
    if struct_tags[-1] != "[Outro]":
        struct_tags.append("[Outro]")
    struct_str = " -> ".join(struct_tags)
    compose_txt = "\n\n".join(f"{tag}\n" + "\n".join(lns) for tag, _, lns in ordered)

    json_secs = []
    for tag, raw_hdr, lns in ordered:
        if tag == "[Chorus]":
            perf = chorus_perf
        elif tag == "[Bridge]":
            perf = bridge_perf
        else:
            perf = verse_perf
        json_secs.append(
            {
                "section_tag": raw_hdr,
                "canonical_lyria_tag": tag,
                "performer": perf,
                "tor_and_maqam": f"24-EDO Maqam {maqam_title} — {bpm_val} BPM",
                "lyrics_arabic": lns,
            }
        )
    return struct_str, compose_txt, json_secs


def build_omni_sacred_vocal_package(
    poem_text: str,
    genre: str = "latmiya",
    title: str = "",
    dialect: str = "",
    maqam: str = "",
    bpm=None,
    latmiya_style: str = "traditional_majlis",
    nasheed_style: str = "accompanied",
    mustahal_mode: str = "auto",
) -> dict:
    """Unified Lyria 4-First 48 kHz Production Package Engine across all 5 Sacred Genres (NC95-NC115)."""
    g_key = (genre or "latmiya").strip().lower()
    st_key = (latmiya_style or "traditional_majlis").strip().lower()
    ns_key = (nasheed_style or "accompanied").strip().lower()
    clean_input = (poem_text or "").replace("\\n", "\n").strip()

    if g_key == "latmiya" and st_key == "both":
        return {
            "skill_version": SKILL_VERSION,
            "lyria_model": LYRIA4_MODEL_ID,
            "target_sample_rate_hz": 48000,
            "genre": "latmiya",
            "latmiya_style": "both",
            "traditional_majlis": build_omni_sacred_vocal_package(
                poem_text=poem_text,
                genre="latmiya",
                title=title,
                dialect=dialect,
                maqam=maqam,
                bpm=bpm,
                latmiya_style="traditional_majlis",
                nasheed_style=nasheed_style,
                mustahal_mode=mustahal_mode,
            ),
            "modern_studio": build_omni_sacred_vocal_package(
                poem_text=poem_text,
                genre="latmiya",
                title=title,
                dialect=dialect,
                maqam=maqam,
                bpm=bpm,
                latmiya_style="modern_studio",
                nasheed_style=nasheed_style,
                mustahal_mode=mustahal_mode,
            ),
        }

    if g_key == "latmiya":
        eff_dialect = (dialect or "iraqi").strip().lower()
        default_lat_mq = "kurd" if st_key == "modern_studio" else "saba_zamzam"
        eff_maqam = (maqam or default_lat_mq).strip().lower()
        eff_bpm = (
            (60 if st_key == "modern_studio" else 58)
            if (bpm is None or int(bpm) <= 0)
            else int(bpm)
        )
        eff_title = title.strip() or "لطمية حسينية"
        dsp_cli = (
            f"python scripts/hussaini_dsp_montage.py --input stage1_approved.wav "
            f"--output mastered_modern_latmiya.wav --mode karbalaei_studio_master --vocal-stacking "
            f"--tame-lyria-harshness --bpm {eff_bpm} --maqam-drone {eff_maqam}"
            if st_key == "modern_studio"
            else (
                f"python scripts/hussaini_dsp_montage.py --input stage1_approved.wav "
                f"--output mastered_latmiya.wav --mode karbalaei_studio_master --bpm {eff_bpm} --maqam-drone {eff_maqam}"
            )
        )

        song_plan_5min = build_lyria4_5min_full_song_plan(
            clean_input,
            title=eff_title,
            dialect=eff_dialect,
            maqam=eff_maqam,
            bpm=eff_bpm,
            latmiya_style=st_key,
            genre="latmiya",
            mustahal_mode=mustahal_mode,
        )
        p0_boot = build_session_bootstrap_json(
            "track_a_modern" if st_key == "modern_studio" else "track_a",
            dialect=eff_dialect,
            target_duration=song_plan_5min["estimated_duration"],
            maqam=eff_maqam,
            bpm=eff_bpm,
            latmiya_style=st_key,
            genre="latmiya",
        )
        pf_clean = audit_iraqi_latmiya_preflight(
            song_plan_5min["flow_music_compose_lyrics"],
            target_bpm=float(eff_bpm),
            allow_unwrapped_mustahal=True,
        )
        v73_audit = audit_iraqi_makharij_and_dialect(
            song_plan_5min["flow_music_compose_lyrics"],
            auto_heal=False,
        )
        custom_instr = get_flowmusic_custom_instructions("latmiya", st_key, ns_key)
        nc96_hits = find_banned_lyria_instrument_keywords(
            song_plan_5min["flow_music_compose_sound"],
            allow_dignified_orchestration=(st_key == "modern_studio"),
        )
        out_l4 = {
            "skill_version": SKILL_VERSION,
            "lyria_model": LYRIA4_MODEL_ID,
            "target_sample_rate_hz": 48000,
            "genre": "latmiya",
            "latmiya_style": st_key,
            "nc84_primary_verbatim_channel": "Compose > Lyrics",
            "nc96_zero_banned_instruments_verified": len(nc96_hits) == 0,
            "sacred_wing": "1_elegiac_and_hussaini_arts",
            "dialect": eff_dialect,
            "maqam": eff_maqam,
            "maqam_modulation_blueprint": get_maqam_modulation_blueprint(eff_maqam),
            "husseini_4layer_ontology_lock": HUSSEINI_4LAYER_ONTOLOGY,
            "bpm": eff_bpm,
            "tempo_mode": "metered",
            "mustahal_mode": song_plan_5min["mustahal_mode"],
            "rhythm_matrix": song_plan_5min["rhythm_matrix"],
            "target_duration": song_plan_5min["estimated_duration"],
            "fits_single_5min_lyria4_pass": song_plan_5min["fits_single_5min_lyria4_pass"],
            "overload_audit": song_plan_5min["overload_audit"],
            "lyria4_guide_stem_cli": (
                f"python scripts/hussaini_dsp_montage.py --export-lyria4-guide-stem guide_{eff_maqam}_{eff_bpm}bpm_48k.wav "
                f"--genre latmiya --latmiya-style {st_key} --maqam-drone {eff_maqam} --bpm {eff_bpm} --guide-duration 24 --guide-mode style_ref"
            ),
            "step_0_preconditioning_prompt_ready": {
                "step": "Step 0 — برومت التهيئة المسبقة الإلزامي (الصقه أولاً في Producer Chat وانتظر تأكيد الـ 3 نقاط لقفل الجودة)",
                "lyria_model": LYRIA4_MODEL_ID,
                "session_rules": {"new_session": True, "memories": "OFF", "instrumental": "OFF"},
                "flow_music_custom_instructions_lock": custom_instr,
                "producer_chat_bootstrap_json": p0_boot,
            },
            "primary_compose_ready": {
                "step": "Step 1A (المسار الأساسي المعتمد NC84) — افتح Compose في نفس الجلسة المُهيَّأة والصق Sound و Lyrics",
                "channel": "Compose > Lyrics (Primary NC84 — 100% Verbatim)",
                "lyria_model": LYRIA4_MODEL_ID,
                "target_sample_rate_hz": 48000,
                "requires_step_0_preconditioning_first": True,
                "session_rules": {"new_session": True, "memories": "OFF", "instrumental": "OFF"},
                "title": eff_title,
                "latmiya_style": st_key,
                "maqam": eff_maqam,
                "bpm": eff_bpm,
                "target_duration": song_plan_5min["estimated_duration"],
                "structure": song_plan_5min["structure_outline"],
                "sound": song_plan_5min["flow_music_compose_sound"],
                "sound_with_48khz_guide_stem_ref": song_plan_5min["flow_music_compose_sound_with_guide_stem"],
                "lyrics": song_plan_5min["flow_music_compose_lyrics"],
            },
            "secondary_json_ready": song_plan_5min["flow_music_producer_song_plan_json"],
            "gemini_api_v1beta_ready": song_plan_5min["gemini_api_v1beta_ready"],
            "preflight_orthoepy_and_prosody_audit": pf_clean,
            "nc81_makharij_and_dialect_audit": v73_audit,
            "local_dsp_mastering_cli": dsp_cli,
        }
        if not song_plan_5min["fits_single_5min_lyria4_pass"]:
            all_s_lines = [
                ln for ln in song_plan_5min["flow_music_compose_lyrics"].splitlines()
                if ln.strip() and not (ln.strip().startswith("[") and ln.strip().endswith("]"))
            ]
            rem_lines = all_s_lines[28:]
            out_l4["outpaint_extend_stages"] = [
                plan_lyria4_coproduction_edit(
                    "<previous_interaction_id>",
                    "outpaint_extend",
                    new_lyric="\n".join(rem_lines[i : i + 3]),
                    duration_delta_sec=32,
                    maqam=eff_maqam,
                    bpm=eff_bpm,
                )
                for i in range(0, len(rem_lines), 3)
            ]
        return out_l4

    if g_key == "nai":
        eff_dialect = (dialect or "iraqi").strip().lower()
        eff_maqam = (maqam or "saba").strip().lower()
        eff_title = title.strip() or "نعي حسيني منبري"
        raw_sung = [
            ln.strip()
            for ln in clean_input.splitlines()
            if ln.strip() and not (ln.strip().startswith("[") and ln.strip().endswith("]"))
        ]
        cleaned_lines = [
            re.sub(
                r"(?:\s*\.{2,})+$",
                "",
                format_clean_lyrics_for_lyria4(
                    ln, dialect=eff_dialect, target_bpm=None, strip_chorus_parentheses=True
                )["clean_lyria4_lyrics"],
            ).strip()
            for ln in raw_sung
        ]
        joined_clean = "\n".join(cleaned_lines)
        abud = validate_abudhiyah_jinas(joined_clean)
        mim = validate_mimar_stanza(joined_clean)
        dar = validate_darmi_couplet(joined_clean)
        zuh = validate_zuhayri_mawal(joined_clean)
        faiz = validate_faizi_stanza(joined_clean)
        if abud["is_valid_abudhiyah"]:
            nai_form, form_validation = "abudhiyah", abud
        elif mim["is_valid_mimar"]:
            nai_form, form_validation = "mimar", mim
        elif dar["is_valid_darmi"]:
            nai_form, form_validation = "darmi", dar
        elif zuh["is_valid_zuhayri"]:
            nai_form, form_validation = "zuhayri", zuh
        elif faiz["is_valid_faizi"]:
            nai_form, form_validation = "faizi", faiz
        else:
            nai_form, form_validation = "free_minbar_nai", {"hemistich_count": len(cleaned_lines)}

        est_sec = max(48, min(115, 6 + 11 * max(1, len(cleaned_lines)) + 10))
        mm, ss = divmod(est_sec, 60)
        dur_str = f"{mm:02d}:{ss:02d}"
        v_end_m, v_end_s = divmod(est_sec - 10, 60)
        v_end_str = f"{v_end_m:02d}:{v_end_s:02d}"
        mq_label = eff_maqam.replace("_", " ").title()
        structure_nai = "[Intro] -> [Verse 1] -> [Outro]"
        compose_nai = "\n".join(["[Verse 1]"] + cleaned_lines)
        bootstrap_c = build_session_bootstrap_json(
            "track_c", dialect=eff_dialect, target_duration=dur_str, maqam=eff_maqam, bpm=None, genre="nai"
        )
        nai_dsp_cli = (
            f"python scripts/hussaini_dsp_montage.py --input nai_raw.wav "
            f"--output nai_mastered.wav --mode nai --maqam-drone {eff_maqam} --no-synth-rhythm"
        )
        ar_nai = build_lyria4_arabic_positive_prompts(
            genre="nai",
            dialect=eff_dialect,
            maqam=eff_maqam,
            bpm=None,
            structure_outline=structure_nai,
            target_duration_str=dur_str,
        )
        api_nai = build_lyria4_dual_api_payloads(
            ar_nai["sound_arabic_positive"],
            compose_nai,
            dur_str,
            sound_with_guide_stem=ar_nai["sound_with_48khz_guide_stem_ref"],
        )
        return {
            "skill_version": SKILL_VERSION,
            "lyria_model": LYRIA4_MODEL_ID,
            "target_sample_rate_hz": 48000,
            "nc89_lyria4_min_duration_floor_enforced": True,
            "nc96_zero_banned_instruments_verified": len(ar_nai["nc96_banned_tokens_found"]) == 0,
            "genre": "nai",
            "sacred_wing": "1_elegiac_and_hussaini_arts",
            "detected_nai_meter": nai_form,
            "meter_validation": form_validation,
            "dialect": eff_dialect,
            "maqam": eff_maqam,
            "bpm": None,
            "tempo_mode": "free_rubato",
            "target_duration": dur_str,
            "maqam_modulation_blueprint": get_maqam_modulation_blueprint(eff_maqam),
            "lyria4_guide_stem_cli": (
                f"python scripts/hussaini_dsp_montage.py --export-lyria4-guide-stem guide_{eff_maqam}_rubato_48k.wav "
                f"--genre nai --maqam-drone {eff_maqam} --guide-duration 24 --guide-mode style_ref"
            ),
            "step_0_preconditioning_prompt_ready": {
                "step": "Step 0 — برومت التهيئة المسبقة الإلزامي (الصقه أولاً في Producer Chat وانتظر تأكيد الـ 3 نقاط لقفل الجودة)",
                "lyria_model": LYRIA4_MODEL_ID,
                "session_rules": {"new_session": True, "memories": "OFF", "instrumental": "OFF"},
                "flow_music_custom_instructions_lock": get_flowmusic_custom_instructions("nai"),
                "producer_chat_bootstrap_json": bootstrap_c,
            },
            "primary_compose_ready": {
                "step": "Step 1A (المسار الأساسي المعتمد NC84) — افتح Compose في نفس الجلسة المُهيَّأة والصق Sound و Lyrics",
                "channel": "Compose > Lyrics (Primary NC84 — 100% Verbatim)",
                "lyria_model": LYRIA4_MODEL_ID,
                "target_sample_rate_hz": 48000,
                "requires_step_0_preconditioning_first": True,
                "title": eff_title,
                "maqam": eff_maqam,
                "bpm": None,
                "tempo_mode": "free_rubato",
                "target_duration": dur_str,
                "structure": structure_nai,
                "sound": ar_nai["sound_arabic_positive"],
                "sound_with_48khz_guide_stem_ref": ar_nai["sound_with_48khz_guide_stem_ref"],
                "lyrics": compose_nai,
            },
            "secondary_json_ready": {
                "stage_id": "stage_1_lyria4_rubato_minbar_nai",
                "lyria_model": LYRIA4_MODEL_ID,
                "target_sample_rate_hz": 48000,
                "inherit_master_state": True,
                "track_mode": "TRACK_C_SOLO_RUBATO_MINBAR_NAI",
                "target_duration": dur_str,
                "lyria4_song_plan_structure": structure_nai,
                "global_bpm": None,
                "tempo_mode": "free_rubato",
                "primary_maqam_lock": eff_maqam,
                "title": eff_title,
                "sound_description": ar_nai["sound_arabic_positive"],
                "five_band_positive_occupancy": bootstrap_c["session_bootstrap"]["master_state"]["five_band_positive_occupancy"],
                "lyrics_register_verbatim": ["[Verse 1]"] + cleaned_lines,
                "sections": [
                    {
                        "canonical_lyria_tag": "[Verse 1]",
                        "time_range": f"00:06 - {v_end_str}",
                        "performer": "Solo Grieving Baritone Khatib/Radood (Free-Meter Rubato, Unaccompanied Human Voice)",
                        "tor_and_maqam": f"24-EDO Maqam {mq_label} Furati Minbar Na'i ({nai_form})",
                        "lyrics_arabic": cleaned_lines,
                    }
                ],
            },
            "gemini_api_v1beta_ready": api_nai,
            "local_dsp_mastering_cli": nai_dsp_cli,
        }

    if g_key in ("tawashih", "ibtihalat", "muwashah"):
        eff_dialect = "fusha"
        eff_maqam = (
            maqam or ("saba" if g_key == "ibtihalat" else ("suznak" if g_key == "muwashah" else "hijaz"))
        ).strip().lower()
        is_ibt = g_key == "ibtihalat"
        eff_bpm = None if is_ibt else (74 if bpm is None or int(bpm) <= 0 else int(bpm))
        eff_title = title.strip() or ("ابتهال ديني" if is_ibt else "توشيح وموشح ديني")
        fusha_audit = audit_fusha_shadda_wasl_and_makharij(clean_input)

        raw_lines = [ln.strip() for ln in clean_input.splitlines() if ln.strip()]
        secs_in = []
        cur_h, cur_l = "[المطلع]", []
        for ln in raw_lines:
            if ln.startswith("[") and ln.endswith("]"):
                if cur_l:
                    secs_in.append((cur_h, cur_l))
                    cur_l = []
                cur_h = ln
            else:
                cur_l.append(
                    format_clean_lyrics_for_lyria4(
                        ln, dialect="fusha", target_bpm=float(eff_bpm or 70), strip_chorus_parentheses=True
                    )["clean_lyria4_lyrics"].strip()
                )
        if cur_l:
            secs_in.append((cur_h, cur_l))

        if is_ibt:
            flat_lines = [ln for _, ls in secs_in for ln in ls]
            est_sec = max(48, min(130, 6 + 10 * max(1, len(flat_lines)) + 8))
            mm, ss = divmod(est_sec, 60)
            dur_str = f"{mm:02d}:{ss:02d}"
            struct_tw = "[Intro] -> [Verse 1] -> [Outro]"
            compose_tw = "\n".join(["[Verse 1]"] + flat_lines)
            json_secs = [
                {
                    "section_tag": "[ابتهال مرسل]",
                    "canonical_lyria_tag": "[Verse 1]",
                    "performer": "Solo Resonant Classical Mubtahil Baritone (Free-Meter Rubato, Pure Fusha Makharij)",
                    "tor_and_maqam": f"24-EDO Maqam {eff_maqam.title()} Classical Ibtihal",
                    "lyrics_arabic": flat_lines,
                }
            ]
        else:
            struct_tw, compose_tw, json_secs = _compile_multi_section_sequence(
                secs_in,
                chorus_perf="Unison Male Al-Bitanah Choir with Commanding Munshid Lead",
                verse_perf="Solo Commanding Classical Baritone Munshid in Foreground (Crisp Fusha Qaf [q])",
                bridge_perf="Solo Expressive Classical Baritone Munshid Modulation",
                maqam_title=eff_maqam.title(),
                bpm_val=eff_bpm,
                chorus_label="[المطلع — البطانة]",
            )
            total_l = sum(len(s["lyrics_arabic"]) for s in json_secs)
            est_sec = max(55, min(285, 6 + 7 * max(2, total_l) + 5))
            mm, ss = divmod(est_sec, 60)
            dur_str = f"{mm:02d}:{ss:02d}"

        bootstrap_tw = build_session_bootstrap_json(
            "track_c", dialect="fusha", target_duration=dur_str, maqam=eff_maqam, bpm=eff_bpm, genre=g_key
        )
        tw_dsp_cli = (
            f"python scripts/hussaini_dsp_montage.py --input {g_key}_raw.wav "
            f"--output {g_key}_mastered.wav --mode vocal_pure_master "
            + ("" if is_ibt else f"--bpm {eff_bpm} ")
            + "--no-synth-rhythm"
        )
        ar_tw = build_lyria4_arabic_positive_prompts(
            genre=g_key,
            dialect="fusha",
            maqam=eff_maqam,
            bpm=eff_bpm,
            structure_outline=struct_tw,
            target_duration_str=dur_str,
        )
        api_tw = build_lyria4_dual_api_payloads(
            ar_tw["sound_arabic_positive"],
            compose_tw,
            dur_str,
            sound_with_guide_stem=ar_tw["sound_with_48khz_guide_stem_ref"],
        )
        guide_cli_bpm = "" if is_ibt else f"--bpm {eff_bpm} "
        return {
            "skill_version": SKILL_VERSION,
            "lyria_model": LYRIA4_MODEL_ID,
            "target_sample_rate_hz": 48000,
            "nc96_zero_banned_instruments_verified": len(ar_tw["nc96_banned_tokens_found"]) == 0,
            "genre": g_key,
            "sacred_wing": "2_celebratory_and_spiritual_arts",
            "dialect": "fusha",
            "maqam": eff_maqam,
            "bpm": eff_bpm,
            "tempo_mode": "free_rubato" if is_ibt else "metered",
            "target_duration": dur_str,
            "nc66_fusha_qaf_firewall_active": True,
            "fusha_orthoepy_audit": fusha_audit,
            "maqam_modulation_blueprint": get_maqam_modulation_blueprint(eff_maqam),
            "lyria4_guide_stem_cli": (
                f"python scripts/hussaini_dsp_montage.py --export-lyria4-guide-stem guide_{eff_maqam}_48k.wav "
                f"--genre {g_key} --maqam-drone {eff_maqam} {guide_cli_bpm}--guide-duration 24 --guide-mode style_ref"
            ),
            "step_0_preconditioning_prompt_ready": {
                "step": "Step 0 — برومت التهيئة المسبقة الإلزامي (الصقه أولاً في Producer Chat وانتظر تأكيد الـ 3 نقاط لقفل الجودة)",
                "lyria_model": LYRIA4_MODEL_ID,
                "session_rules": {"new_session": True, "memories": "OFF", "instrumental": "OFF"},
                "flow_music_custom_instructions_lock": get_flowmusic_custom_instructions(g_key),
                "producer_chat_bootstrap_json": bootstrap_tw,
            },
            "primary_compose_ready": {
                "step": "Step 1A (المسار الأساسي المعتمد NC84) — افتح Compose في نفس الجلسة المُهيَّأة والصق Sound و Lyrics",
                "channel": "Compose > Lyrics (Primary NC84 — 100% Verbatim)",
                "lyria_model": LYRIA4_MODEL_ID,
                "target_sample_rate_hz": 48000,
                "requires_step_0_preconditioning_first": True,
                "title": eff_title,
                "maqam": eff_maqam,
                "bpm": eff_bpm,
                "tempo_mode": "free_rubato" if is_ibt else "metered",
                "target_duration": dur_str,
                "structure": struct_tw,
                "sound": ar_tw["sound_arabic_positive"],
                "sound_with_48khz_guide_stem_ref": ar_tw["sound_with_48khz_guide_stem_ref"],
                "lyrics": compose_tw,
            },
            "secondary_json_ready": {
                "stage_id": f"stage_1_lyria4_{g_key}",
                "lyria_model": LYRIA4_MODEL_ID,
                "target_sample_rate_hz": 48000,
                "inherit_master_state": True,
                "track_mode": "TRACK_C_CLASSICAL_TAWASHIH_AND_IBTIHALAT",
                "target_duration": dur_str,
                "lyria4_song_plan_structure": struct_tw,
                "global_bpm": eff_bpm,
                "tempo_mode": "free_rubato" if is_ibt else "metered",
                "primary_maqam_lock": eff_maqam,
                "title": eff_title,
                "sound_description": ar_tw["sound_arabic_positive"],
                "five_band_positive_occupancy": bootstrap_tw["session_bootstrap"]["master_state"]["five_band_positive_occupancy"],
                "lyrics_register_verbatim": [ln.strip() for ln in compose_tw.splitlines() if ln.strip()],
                "sections": json_secs,
            },
            "gemini_api_v1beta_ready": api_tw,
            "local_dsp_mastering_cli": tw_dsp_cli,
        }

    if g_key in ("nasheed", "mawlid", "jalwat", "zafah", "operetta"):
        eff_dialect = (dialect or ("fusha" if g_key in ("nasheed", "operetta") else "iraqi")).strip().lower()
        default_mq = "rast" if g_key == "zafah" else ("ajam" if g_key in ("mawlid", "jalwat") else ("nahawand" if g_key == "operetta" else "bayati"))
        eff_maqam = (maqam or default_mq).strip().lower()
        default_bpm = 104 if g_key == "zafah" else (98 if g_key in ("mawlid", "jalwat") else (78 if g_key == "operetta" else 90))
        eff_bpm = default_bpm if bpm is None or int(bpm) <= 0 else int(bpm)
        eff_title = title.strip() or "نشيد إسلامي وقور"

        raw_lines = [ln.strip() for ln in clean_input.splitlines() if ln.strip()]
        secs_in = []
        cur_h, cur_l = "[اللازمة]", []
        for ln in raw_lines:
            if ln.startswith("[") and ln.endswith("]"):
                if cur_l:
                    secs_in.append((cur_h, cur_l))
                    cur_l = []
                cur_h = ln
            else:
                cur_l.append(
                    format_clean_lyrics_for_lyria4(
                        ln, dialect=eff_dialect, target_bpm=float(eff_bpm), strip_chorus_parentheses=True
                    )["clean_lyria4_lyrics"].strip()
                )
        if cur_l:
            secs_in.append((cur_h, cur_l))

        struct_ns, compose_ns, ns_sections = _compile_multi_section_sequence(
            secs_in,
            chorus_perf="Harmonious Male Vocal Choir with Lead Munshid Anchor",
            verse_perf="Solo Warm Baritone Munshid in Foreground",
            bridge_perf="Solo Reflective Baritone Munshid Modulation",
            maqam_title=eff_maqam.title(),
            bpm_val=eff_bpm,
            chorus_label="[اللازمة الجماعية]",
        )
        total_l = sum(len(s["lyrics_arabic"]) for s in ns_sections)
        est_sec = max(55, min(285, 6 + 6 * max(2, total_l) + 5))
        mm, ss = divmod(est_sec, 60)
        dur_str = f"{mm:02d}:{ss:02d}"
        tm_boot = "track_b" if (g_key == "operetta" or (g_key == "nasheed" and ns_key == "accompanied")) else "track_c"
        bootstrap_ns = build_session_bootstrap_json(
            tm_boot,
            dialect=eff_dialect,
            target_duration=dur_str,
            maqam=eff_maqam,
            bpm=eff_bpm,
            genre=g_key,
            nasheed_style=ns_key,
        )
        ns_dsp_cli = (
            f"python scripts/hussaini_dsp_montage.py --input {g_key}_raw.wav "
            f"--output {g_key}_mastered.wav --mode vocal_pure_master --bpm {eff_bpm} --no-synth-rhythm"
        )
        ar_ns = build_lyria4_arabic_positive_prompts(
            genre=g_key,
            dialect=eff_dialect,
            maqam=eff_maqam,
            bpm=eff_bpm,
            nasheed_style=ns_key,
            structure_outline=struct_ns,
            target_duration_str=dur_str,
        )
        api_ns = build_lyria4_dual_api_payloads(
            ar_ns["sound_arabic_positive"],
            compose_ns,
            dur_str,
            sound_with_guide_stem=ar_ns["sound_with_48khz_guide_stem_ref"],
        )
        return {
            "skill_version": SKILL_VERSION,
            "lyria_model": LYRIA4_MODEL_ID,
            "target_sample_rate_hz": 48000,
            "nc96_zero_banned_instruments_verified": len(ar_ns["nc96_banned_tokens_found"]) == 0,
            "genre": g_key,
            "nasheed_style": ns_key if g_key == "nasheed" else None,
            "sacred_wing": "2_celebratory_and_spiritual_arts",
            "dialect": eff_dialect,
            "maqam": eff_maqam,
            "bpm": eff_bpm,
            "tempo_mode": "metered",
            "target_duration": dur_str,
            "nc66_fusha_qaf_firewall_active": eff_dialect == "fusha",
            "waqar_laws_enforced": WAQAR_AND_MODERNIZATION_LAWS,
            "maqam_modulation_blueprint": get_maqam_modulation_blueprint(eff_maqam),
            "lyria4_guide_stem_cli": (
                f"python scripts/hussaini_dsp_montage.py --export-lyria4-guide-stem guide_{eff_maqam}_{eff_bpm}bpm_48k.wav "
                f"--genre {g_key} --nasheed-style {ns_key} --maqam-drone {eff_maqam} --bpm {eff_bpm} --guide-duration 24 --guide-mode style_ref"
            ),
            "step_0_preconditioning_prompt_ready": {
                "step": "Step 0 — برومت التهيئة المسبقة الإلزامي (الصقه أولاً في Producer Chat وانتظر تأكيد الـ 3 نقاط لقفل الجودة)",
                "lyria_model": LYRIA4_MODEL_ID,
                "session_rules": {"new_session": True, "memories": "OFF", "instrumental": "OFF"},
                "flow_music_custom_instructions_lock": get_flowmusic_custom_instructions(g_key, st_key, ns_key),
                "producer_chat_bootstrap_json": bootstrap_ns,
            },
            "primary_compose_ready": {
                "step": "Step 1A (المسار الأساسي المعتمد NC84) — افتح Compose في نفس الجلسة المُهيَّأة والصق Sound و Lyrics",
                "channel": "Compose > Lyrics (Primary NC84 — 100% Verbatim)",
                "lyria_model": LYRIA4_MODEL_ID,
                "target_sample_rate_hz": 48000,
                "requires_step_0_preconditioning_first": True,
                "title": eff_title,
                "maqam": eff_maqam,
                "bpm": eff_bpm,
                "target_duration": dur_str,
                "structure": struct_ns,
                "sound": ar_ns["sound_arabic_positive"],
                "sound_with_48khz_guide_stem_ref": ar_ns["sound_with_48khz_guide_stem_ref"],
                "lyrics": compose_ns,
            },
            "secondary_json_ready": {
                "stage_id": f"stage_1_lyria4_{g_key}",
                "lyria_model": LYRIA4_MODEL_ID,
                "target_sample_rate_hz": 48000,
                "inherit_master_state": True,
                "target_duration": dur_str,
                "lyria4_song_plan_structure": struct_ns,
                "global_bpm": eff_bpm,
                "tempo_mode": "metered",
                "primary_maqam_lock": eff_maqam,
                "title": eff_title,
                "sound_description": ar_ns["sound_arabic_positive"],
                "five_band_positive_occupancy": bootstrap_ns["session_bootstrap"]["master_state"]["five_band_positive_occupancy"],
                "lyrics_register_verbatim": [ln.strip() for ln in compose_ns.splitlines() if ln.strip()],
                "sections": ns_sections,
            },
            "gemini_api_v1beta_ready": api_ns,
            "local_dsp_mastering_cli": ns_dsp_cli,
        }

    raise ValueError(f"Unsupported sacred vocal genre: {genre}")


build_sacred_package = build_omni_sacred_vocal_package


__all__ = [
    "COMMON_JINS_GRAPH",
    "FIVE_BAND_SPECTRAL_OCCUPANCY",
    "HUSSEINI_4LAYER_ONTOLOGY",
    "HUSSEINI_PROSODIC_RHYTHM_MATRIX",
    "MAQAM_AJNAS_AND_MODULATION_GRAPH",
    "MAQAM_LYRIA4_ADHERENCE_MATRIX",
    "MASTERWORK_DIRECTION_BLUEPRINTS",
    "MODERN_LATMIYA_FOUR_AXES",
    "MULTI_MAQAM_MELODIC_FINGERPRINT_LIBRARY",
    "ORCHESTRAL_12TET_SAFE_MAQAMS",
    "ORCHESTRAL_SIX_FAMILIES_WAQAR",
    "PERFORMANCE_ATWAR_CATALOG",
    "PLATFORM_LUFS_TARGETS",
    "POETIC_METERS_CATALOG",
    "QARID_AND_POPULAR_ATWAR",
    "QUARTER_TONE_EASTERN_MAQAMS",
    "SACRED_AND_CELEBRATORY_ARTS_TAXONOMY",
    "WAQAR_AND_MODERNIZATION_LAWS",
    "analyze_multi_meter_muwashah_structure",
    "build_four_stage_latmiya_plan",
    "build_lyria4_5min_full_song_plan",
    "build_lyria4_arabic_positive_prompts",
    "build_lyria4_song_plan",
    "build_multi_tor_melodic_bridge",
    "build_omni_sacred_vocal_package",
    "build_sacred_package",
    "build_session_bootstrap",
    "build_session_bootstrap_json",
    "get_flowmusic_custom_instructions",
    "get_maqam_modulation_blueprint",
    "load_constitution",
    "log_generation_session",
    "plan_poem_extend_stages",
    "plan_staged_word_budget",
    "recommend_tor_and_rhythm_for_poem",
    "resolve_husseini_rhythm_matrix",
    "select_melodic_fingerprint",
    "validate_maqam_orchestration_compatibility",
    "validate_spectral_occupancy",
]
