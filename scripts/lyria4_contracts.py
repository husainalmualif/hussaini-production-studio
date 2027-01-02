#!/usr/bin/env python3
# pylint: disable=too-many-lines
"""Official Lyria 4 (`lyria-4`, `v1beta`) API contracts, diagnostics, pipeline executor & auto-healing."""

import base64
import importlib
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import urllib.error
import urllib.request
import wave

from scripts import SKILL_VERSION

_REPO_ROOT = Path(__file__).resolve().parent.parent

LYRIA4_MODEL_ID = "lyria-4"
LYRIA4_API_VERSION = "v1beta"
LYRIA4_INTERACTIONS_ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/interactions"
LYRIA4_GENERATE_CONTENT_ENDPOINT = (
    "https://generativelanguage.googleapis.com/v1beta/models/lyria-4:generateContent"
)
LYRIA4_API_REVISION = "2026-05-20"
LYRIA4_MIN_TIMEOUT_SEC = 300.0
LYRIA4_MIN_TIMEOUT_MS = 300000
LYRIA4_MIN_AUDIO_REF_SEC = 3.0
LYRIA4_MAX_AUDIO_REF_SEC = 307.0

BANNED_LYRIA_INSTRUMENT_KEYWORDS = (
    "drums",
    "drum",
    "percussion",
    "synth",
    "synths",
    "synthesizer",
    "rimshot",
    "hi-hats",
    "hi-hat",
    "piano",
    "guitar",
    "violin",
    "viola",
    "cello",
    "flute",
    "saxophone",
    "trumpet",
    "keyboard",
    "bass",
    "snare",
    "clap",
    "claps",
    "strings",
    "oud",
    "drum kit",
    "kick drum",
    "shaker",
)

FORBIDDEN_LYRIA4_API_PARAMS = frozenset(
    (
        "system_instruction",
        "systeminstruction",
        "image",
        "image_inputs",
        "audio/l16",
        "thinking_config",
        "thinkingconfig",
        "thinking_level",
        "thinking_budget",
        "thinking_summaries",
        "tools",
        "google_search",
        "batch_api",
        "context_caching",
        "flex_and_priority_inference",
        "responsemodalities",
        "response_modalities",
    )
)

BANNED_POP_LAHWI_TOKENS = (
    "drum kit",
    "kick drum",
    "snare",
    "rimshot",
    "hi-hats",
    "hi-hat",
    "clap",
    "claps",
    "shaker",
    "synth",
    "synths",
    "synthesizer",
    "808",
    "tr-909",
    "beat drop",
)

FLOWMUSIC_CUSTOM_INSTRUCTIONS_PURE_VOCAL_LOCK = (
    "أداء صوتي بشري خالص بدون موسيقى وبدون أي آلات عزف (100% Pure Unaccompanied Husseini Majlis Human Vocals — "
    "Monophonic/Heterophonic Male Unison & Octave ONLY over a Static Pedal Tonic Drone; ZERO Western triad chords, "
    "ZERO boy-band pop harmonies, ZERO Ooooh backing chords): ابنِ كامل العمل من الحناجر البشرية وحدها — صوت رادود باريتون "
    "كربلائي دافئ متصدر في المقدمة + جوقة ردّادة رجالية ضخمة بالأونيسون وأوكتاف القرار متزامنة 100% في [Chorus] على لحن وكلمات "
    "الرادود نفسها + زنّة قرار مقامية ثابتة وآهات حسينية هابطة تتنفس في فجوات الرادود — مع لطم الصدر البشري الجماعي الحيّ "
    "بعشرات الأكفّ العارية على الصدر (دكّة صدرية عميقة مع صفعة الكفوف الجلدية الدافئة الواسعة في فضاء الحسينية وزفير المجلس "
    "الجماعي، بلا تصفيق كفوف حاد وبلا نقرات معدنية)، وأغلق جميع مسارات العزف الآلي تماماً. "
    "طبّق القوس الدرامي الخماسي للمجلس الحي ولزمة الطور الدوري المحفور (NC110/NC111/NC129): تمهيد خاشع ثم تلقين فردي دافئ "
    "وحميمي من الرادود للمستهل في طبقة القرار الصدري بالتنفس الحجابي وبحّة الشجن الحسيني الصادق والعُرب الشرقية ومدّ حروف المدّ "
    "في القوافي ووقفات تنفّس واضحة، يتبعه وقفة صمت خاطفة ثم نزول لطم الصدر الجماعي وترديد الردّادة المتحد بالأونيسون في [Chorus] "
    "ثم الأبيات السردية فكسر إيقاعي وتحويل مقامي عبر جنس الغمّاز في [Bridge] فقفلة نعي خاشعة على درجة القرار. التزم بالنص العربي "
    "وحركات التشكيل الصحيح حرفياً 100% وبمخارج حروف عربية عراقية/فصيحة ناصعة (نطق گ بالجيم القاهرية المجهورة [g]، وقفل الفتحة "
    "على هالمَكان والضمة على دُخان وحفظ حركات المتشابهات)، وترديد جماعي متزامن بصوت واحد في جميع مقاطع [Chorus] بلا تداخل كانون "
    "متأخر، وهمهمة شفاه مطبقة مغلقة الفم فقط في [Intro] و[Outro]."
)

FLOWMUSIC_CUSTOM_INSTRUCTIONS_MODERN_STUDIO = (
    "لطمية حسينية استوديوية معاصرة وقورة ومؤثرة عبر المصفوفات الإيقاعية الخمس (55-145 BPM، وفق ضابط الوقار في الأسلوب والتقنية "
    "غير اللهوية): اجمع بين لطم الصدر البشري الجماعي كامل النطاق والدمام الموكبي الحي (دكّة صدرية عميقة مع صفعة عشرات الأكفّ "
    "الجلدية الدافئة الواسعة في فضاء المأتم وزفير المجلس الجماعي، بلا تصفيق حاد) ومرافقة أوركسترالية حزينة متصلة بطيئة "
    "(slow sweeping legato cello and viola ensemble, mournful eastern reed nay, static modal tonic pedal drone and responsive "
    "breath-gap Maqam Ahaat — monophonic/heterophonic male unison and octave Raddada, ZERO Western triad chord progressions or "
    "Ooooh pop choir) مع حضور صوت الرادود الباريتون الحلقي الدافئ في المقدمة (+4 dB فأعلى) ولزمة طور حسيني دوري محفور ومدى "
    "ديناميكي حي يتنفس (6-10 LU) يبدأ بتمهيد وتلقين فردي خاشع في القرار الصدري بالتنفس الحجابي وبحّة الشجن والعُرب الشرقية "
    "ومدود القوافي ووقفات التنفّس الدرامية، ثم وقفة صمت خاطفة ونزول التصاعد الجماعي للردّادة المتزامنة في [Chorus] وكسر إيقاعي "
    "وتحويل مقامي عبر جنس الغمّاز في [Bridge] فقفلة نعي خاشعة على درجة القرار. التزم بالنص العربي وحركات التشكيل الصحيح حرفياً "
    "100% وبمخارج الحروف العراقية والعربية الدقيقة، واجتنب كلياً الإيقاعات الراقصة أو البوب أو الجاز."
)

FLOWMUSIC_CUSTOM_INSTRUCTIONS_NASHEED_ACCOMPANIED = (
    "نشيد إسلامي وقور وملهم: التزم بالأداء الإنشادي الدافئ بصوت منشد باريتون متصدر في المقدمة وكورال رجالي "
    "متزن في اللازمة مع مرافقة موسيقية وقورة وإيقاع دف إطاري تراثي خفيف، وبمخارج حروف عربية واضحة والتزام "
    "حرفي 100% بالنص. اجتنب الإيقاعات الراقصة السريعة أو أسلوب البوب التجاري."
)

FLOWMUSIC_CUSTOM_INSTRUCTIONS_NAI_RUBATO = (
    "نعي حسيني منبري فردي مرسل حرّ الوزن (Solo Free-Meter Rubato Vocal ONLY): صوت رادود أو خطيب واحد منفرد "
    "فقط بحنجرته الخالصة الحرّة بلا إيقاع وبلا ترديد جماعي. ابدأ بـ 6 ثوانٍ من الونّة المغلقة "
    "الفم ثم النص حرفياً 100% واختم بـ 10 ثوانٍ من الهمهمة المغلقة تتلاشى للصمت التام."
)

FLOWMUSIC_CUSTOM_INSTRUCTIONS_TAWASHIH_FUSHA = (
    "توشيح/ابتهال ديني إسلامي باللغة العربية الفصحى الناصعة ومخارج التجويد الواضحة: التزم بصوت المنشد "
    "الباريتون المتصدر وأداء البطانة المتزامن في التواشيح والموشحات (أو الأداء الفردي المرسل الحر في الابتهال)، "
    "مع الحفاظ الصارم على القاف الفصحى المجهورة [q] والتشديد والوصل والتزام الفصحى التراثية الكاملة."
)

FLOWMUSIC_CUSTOM_INSTRUCTIONS_NASHEED_ACAPELLA = (
    "أكابيلا صوتية بشرية خالصة بدون موسيقى وبدون أي آلات عزف وبدون إيقاع (Pure Human Vocal Harmony A Cappella ONLY): "
    "أغلق جميع مسارات العزف الآلي والإيقاعي تماماً، واعتمد التدرج الصوتي البشري النقي بصوت منشد باريتون متصدر "
    "وهارموني كورالي متزن باللغة الفصحى الناصعة والتزام حرفي 100% بالنص العربي."
)

FLOWMUSIC_CUSTOM_INSTRUCTIONS_CELEBRATORY = (
    "فن إنشادي واحتفالي إسلامي وقور وملهم (مواليد، جلوات، زفة تراثية، أوبريت ديني): أداء مشرق متزن بصوت منشد "
    "باريتون واضح وكورال جماعي منضبط على إيقاع دف تراثي ومرافقة وقورة، مع اجتناب إيقاعات الدانس أو البوب المبتذلة."
)

FLOWMUSIC_PLATFORM_MECHANICS = {
    "platform": (
        "Google Flow Music (flowmusic.google / flowmusic.app) & Gemini Interactions API v1beta — "
        "Gemini Producer + Lyria 4 (`lyria-4`, 48 kHz stereo PCM16 WAV/MP3, ~45s to 5:00 / 307s Song Plan)"
    ),
    "compose_vs_producer_chat": (
        "Step-0 Producer Chat Pre-Conditioning + Compose > Lyrics (Primary NC84) delivers 100% verbatim adherence "
        "with zero intro/outro vocable hallucinations, while Lyria 4 maps a structured timestamped Song Plan before generating "
        "audio and preserves encrypted thought_signature / previous_interaction_id state across multi-turn edits."
    ),
    "deprecated_legacy_sliders": (
        "Legacy weirdness, sound_strength, and lyrics_strength sliders are ignored; legacy real-time streaming music "
        "endpoints were retired on 2026-12-15. All production runs strictly target `lyria-4` on `v1beta`."
    ),
    "parentheses_syntax_rule_nc63": (
        "Official Google Lyria Prompt Guide parses (...) as overlapping backing vocals/echoes/ad-libs. Never wrap unison "
        "[المستهل] or [Chorus] lines inside (...); reserve (...) strictly for short trailing call-and-response echoes."
    ),
    "anti_gibberish_outro_rule_nc64": (
        "Lyria 4 enforces a ~45s minimum song floor (up to 5:00 / 307s ceiling); free-meter rubato Nai/Ibtihal poems MUST "
        "allocate >=48s with non-lyrical closed-mouth Wannah/breath framing (NC89) and zero numeric '0 BPM' tokens so the "
        "model never pads tails with improvised words."
    ),
    "lyria4_capabilities": {
        "song_plan_5min": (
            "Pre-generation timestamped Song Plan (~45s to 5:00 / 307s) supporting up to 28 vertical lines "
            "(2-3 stanzas) in one coherent 48 kHz pass (NC89)."
        ),
        "audio_references_nc90": (
            "Style Conditioning (~30s window) vs Timeline-Locked Direct Arrangement (3s-307s). Raw Gemini API uploads MUST "
            "be purely instrumental (vocal uploads trigger HTTP 400 prohibited_content); prepare 48 kHz vocal-free 24-EDO "
            "Maqam guide WAVs via --export-lyria4-guide-stem or GPU Demucs (--extract-safe-guide)."
        ),
        "single_stem_surgery_nc91": (
            "Isolate, Remove, Swap, or Add ONE stem per turn while locking vocal melody and Maqam (explicit instrument "
            "nouns are reserved exclusively for post-generation single-stem rescue turns)."
        ),
        "inpaint_and_outpaint_nc92": (
            "Target >=10s (10-18s) phrase windows or named Song-Plan sections for melody-preserving lyric edits "
            "(Back-to-Front NC42), plus Prepend (before 0:00), Insert (between sections), and Extend (up to 307s)."
        ),
        "native_48khz_and_api_nc93_nc94": (
            "48 kHz stereo PCM16 WAV (`mime_type: 'audio/wav'`) + SynthID & C2PA; pin `api_version='v1beta'` & "
            "`timeout>=300_000` ms; use `responseFormat: {'audio': {'mimeType': 'AUDIO_WAV'}}` without `responseModalities`; "
            "flat $0.10 per generation/edit turn (GATE 2); keep 100% of NC56-NC105 Arabic Makharij & 6-Pillar audits active."
        ),
    },
    "key_studio_tools": {
        "Instructions_and_Memories": (
            "Select genre-matched Custom Instructions in Flow Music > Producer settings > Instructions (Pure Vocal Lock for "
            "Traditional Majlis/Nai/Tawashih/Acapella Nasheed; Modern Studio / Accompanied Nasheed profiles when instrumentation "
            "is intentional); toggle Memories OFF across new poems or contrasting genres (NC64)."
        ),
        "Live_Session_UI_and_Credits": (
            "In /session, click '+' -> Create -> Style (Lyria 4, BPM or free-meter rubato, Duration up to 5:00) + Create -> "
            "Lyrics (0/3000) + optional Upload -> Audio (48 kHz vocal-free Guide Stem). Lock Step-0 state first."
        ),
        "Upload_Audio_Reference": (
            "Attach a 48 kHz vocal-free 24-EDO Maqam guide WAV (--export-lyria4-guide-stem or GPU Demucs --extract-safe-guide, NC90) "
            "in Flow Music or Gemini API (3s-307s), or a 15-30s Majlis vocal clip inside Flow Music web UI only."
        ),
        "Remix_Replace_Trim_Extend_Cover": (
            "Never re-roll a 90% clean take from scratch: use >=10s Melody-Preserving Lyric Inpaint, Single-Stem Remove/Swap, "
            "Prepend/Insert/Extend Outpainting, or Trim."
        ),
        "Split_Stems_and_Spaces_fmx": (
            "Download native Lyria 4 multi-track stems directly via More options -> Download -> As stems (or Single-Stem "
            "Isolate) for 0-drift 48 kHz vocal isolation, then master via karbalaei_studio_master."
        ),
    },
}

LYRIA4_COPRODUCTION_ARCHITECTURE = {
    "model_id": LYRIA4_MODEL_ID,
    "release_date": "2026-12-15",
    "api_version": LYRIA4_API_VERSION,
    "interactions_api_endpoint": LYRIA4_INTERACTIONS_ENDPOINT,
    "interactions_api_required_headers": {
        "Content-Type": "application/json",
        "Api-Revision": LYRIA4_API_REVISION,
    },
    "interactions_api_response_format": {"type": "audio", "mime_type": "audio/wav"},
    "generate_content_endpoint": LYRIA4_GENERATE_CONTENT_ENDPOINT,
    "generate_content_rest_wav_config": {
        "responseFormat": {"audio": {"mimeType": "AUDIO_WAV"}},
    },
    "recommended_timeout_ms": LYRIA4_MIN_TIMEOUT_MS,
    "native_sample_rate_hz": 48000,
    "default_mime_type": "audio/mpeg",
    "preferred_studio_mime_type": "audio/wav",
    "min_duration_floor_sec": 45,
    "safe_nai_duration_floor_sec": 48,
    "max_duration_ceiling_sec": 307,
    "audio_reference_window_sec": [3, 307],
    "style_conditioning_window_sec": 30,
    "price_per_request_usd": 0.10,
    "price_per_edit_turn_usd": 0.10,
    "paid_tier_only": True,
    "active_models_catalog": {
        "lyria-4": {
            "sample_rate_hz": 48000,
            "duration": "~45s to 5 min (307s)",
            "price_usd": 0.10,
            "editing": "multi-turn & single-stem",
        },
    },
    "forbidden_api_parameters": [
        "system_instruction",
        "image_inputs",
        "audio/l16",
        "thinking_config",
        "thinking_level",
        "thinking_budget",
        "thinking_summaries",
        "tools",
        "google_search",
        "batch_api",
        "context_caching",
        "flex_and_priority_inference",
        "responseModalities",
    ],
    "streaming_behavior": "buffers_until_generation_completes_no_incremental_audio_chunks",
    "prompt_language_rule_nc95": "write_prompt_in_arabic_first_to_adapt_vocal_style_and_arabic_makharij_pronunciation",
    "zero_forbidden_instrument_tokens_rule_nc96": True,
    "no_zero_bpm_token_rule": "never emit '0 BPM' or bpm=0 in Lyria 4 prompts/payloads; express rubato positively",
    "raw_api_upload_rule": "one_purely_instrumental_wav_or_mp3_3s_to_307s_zero_vocals_speech_or_humming",
    "vocal_edit_chaining_rule": (
        "interactions_previous_interaction_id_with_store_true_and_inline_base64_55d_OR_"
        "generate_content_signed_Part_thought_signature"
    ),
    "dual_safety_block_codes": {
        "interactions_api_lowercase": ["prohibited_content", "recitation", "safety", "blocklist", "content_blocked"],
        "generate_content_uppercase": ["PROHIBITED_CONTENT", "RECITATION", "SAFETY", "BLOCKLIST", "OTHER"],
    },
    "provenance": ["SynthID", "C2PA"],
}


def find_banned_lyria_instrument_keywords(text: str, allow_dignified_orchestration: bool = False) -> list:
    """Return any NC96-banned token (all instruments in pure-vocal modes; pop/lahwi drums & synths in accompanied modes)."""
    lower = (text or "").lower()
    vocab = BANNED_POP_LAHWI_TOKENS if allow_dignified_orchestration else BANNED_LYRIA_INSTRUMENT_KEYWORDS
    hits = []
    for kw in vocab:
        if re.search(rf"\b{re.escape(kw)}\b", lower):
            hits.append(kw)
    return hits


def _probe_non_wav_duration_sec(audio_path: str) -> float | None:
    """Measure non-WAV audio duration in seconds via ffprobe or ffmpeg stderr fallback."""
    ffprobe_bin = shutil.which("ffprobe")
    if ffprobe_bin:
        try:
            out = subprocess.check_output(
                [
                    ffprobe_bin,
                    "-v",
                    "error",
                    "-show_entries",
                    "format=duration",
                    "-of",
                    "default=noprint_wrappers=1:nokey=1",
                    audio_path,
                ],
                stderr=subprocess.DEVNULL,
                text=True,
                timeout=20,
            ).strip()
            if out:
                val = float(out)
                if val > 0.0:
                    return val
        except (subprocess.SubprocessError, ValueError, OSError):
            pass

    ffmpeg_bin = shutil.which("ffmpeg")
    if ffmpeg_bin:
        try:
            proc = subprocess.run(
                [ffmpeg_bin, "-hide_banner", "-i", audio_path],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=20,
                check=False,
            )
            m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", proc.stderr or "")
            if m:
                hrs, mins, secs = float(m.group(1)), float(m.group(2)), float(m.group(3))
                val = hrs * 3600.0 + mins * 60.0 + secs
                if val > 0.0:
                    return val
        except (subprocess.SubprocessError, ValueError, OSError):
            pass
    return None


def validate_instrumental_audio_reference(wav_path: str) -> dict:
    """Verify an audio reference file exists and satisfies the 3s-307s Lyria 4 instrumental upload window."""
    if not wav_path or not os.path.isfile(wav_path):
        raise FileNotFoundError(f"Audio reference file not found: {wav_path}")
    ext = os.path.splitext(wav_path)[1].lower()
    sample_rate = None
    if ext == ".wav":
        try:
            with wave.open(wav_path, "rb") as wf:
                n_frames = wf.getnframes()
                sample_rate = wf.getframerate()
                duration_sec = float(n_frames) / max(1.0, float(sample_rate))
        except (wave.Error, EOFError, ValueError):
            from scripts.dsp_mastering import read_wav_any_depth  # pylint: disable=import-outside-toplevel
            sample_rate, mono_arr, _, _ = read_wav_any_depth(wav_path, return_stereo=False)
            duration_sec = float(len(mono_arr)) / max(1.0, float(sample_rate))
    else:
        file_bytes = os.path.getsize(wav_path)
        if file_bytes < 1024:
            raise ValueError(f"Audio reference file appears empty or corrupt: {wav_path}")
        duration_sec = _probe_non_wav_duration_sec(wav_path)
        if duration_sec is None:
            raise ValueError(
                f"Unable to measure audio reference duration for '{wav_path}' (ffprobe/ffmpeg required for {ext})."
            )
    if not LYRIA4_MIN_AUDIO_REF_SEC <= duration_sec <= LYRIA4_MAX_AUDIO_REF_SEC:
        raise ValueError(
            f"Lyria 4 audio reference duration {duration_sec:.2f}s outside allowed 3s-307s window."
        )
    return {
        "path": os.path.abspath(wav_path),
        "mime_type": "audio/wav" if ext == ".wav" else "audio/mpeg",
        "sample_rate_hz": sample_rate,
        "duration_sec": round(duration_sec, 3),
        "valid_window": True,
    }


def _scan_forbidden_keys_recursive(obj, path: str = "") -> list:
    """Collect any forbidden Lyria 4 parameter keys recursively inside a JSON request payload."""
    found = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            cur_path = f"{path}.{k}" if path else str(k)
            if str(k).lower() in FORBIDDEN_LYRIA4_API_PARAMS:
                found.append(cur_path)
            found.extend(_scan_forbidden_keys_recursive(v, cur_path))
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            found.extend(_scan_forbidden_keys_recursive(item, f"{path}[{idx}]"))
    return found


def validate_lyria4_request_payload(payload: dict) -> None:
    """Enforce official Lyria 4 v1beta payload constraints before sending any HTTP request."""
    if not isinstance(payload, dict):
        raise ValueError("Lyria 4 payload must be a dict.")
    bad_keys = _scan_forbidden_keys_recursive(payload)
    if bad_keys:
        raise ValueError(f"Forbidden Lyria 4 API parameter(s) detected: {bad_keys}")
    if "model" in payload and payload["model"] != LYRIA4_MODEL_ID:
        raise ValueError(f"Invalid Lyria model '{payload['model']}'; strictly require '{LYRIA4_MODEL_ID}'.")
    serialized = json.dumps(payload, ensure_ascii=False)
    if re.search(r"(?i)\b0\s*bpm\b", serialized):
        raise ValueError("Undocumented '0 BPM' token is forbidden in Lyria 4 payloads.")
    if "audio/l16" in serialized.lower():
        raise ValueError("Forbidden 'audio/l16' MIME type detected in Lyria 4 payload.")


def build_lyria4_dual_api_payloads(
    sound_prompt: str,
    lyrics_text: str,
    target_duration_str: str = "02:50",
    sound_with_guide_stem: str = None,
    guide_stem_wav_path: str = None,
) -> dict:
    """Build official Gemini API v1beta payloads for Interactions API & generateContent REST."""
    clean_lyr = (lyrics_text or "").strip()
    combined_text = f"{sound_prompt.strip()}\n\nLyrics:\n\n{clean_lyr}"
    ref_prompt = (sound_with_guide_stem or sound_prompt).strip()
    combined_ref_text = f"{ref_prompt}\n\nLyrics:\n\n{clean_lyr}"

    inline_b64 = "<BASE64_48KHZ_INSTRUMENTAL_GUIDE_STEM_WAV>"
    ref_mime = "audio/wav"
    if guide_stem_wav_path and os.path.isfile(guide_stem_wav_path):
        ref_info = validate_instrumental_audio_reference(guide_stem_wav_path)
        ref_mime = ref_info["mime_type"]
        with open(guide_stem_wav_path, "rb") as fh_w:
            inline_b64 = base64.b64encode(fh_w.read()).decode("ascii")

    interactions_headers = {
        "Content-Type": "application/json",
        "Api-Revision": LYRIA4_API_REVISION,
        "x-goog-api-key": "$GEMINI_API_KEY",
    }
    gen_content_headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": "$GEMINI_API_KEY",
    }
    return {
        "target_duration": target_duration_str,
        "interactions_api": {
            "endpoint": LYRIA4_INTERACTIONS_ENDPOINT,
            "headers": interactions_headers,
            "timeout_ms": LYRIA4_MIN_TIMEOUT_MS,
            "body": {
                "model": LYRIA4_MODEL_ID,
                "store": True,
                "input": combined_text,
                "response_format": {"type": "audio", "mime_type": "audio/wav"},
            },
            "body_with_inline_48khz_guide_stem": {
                "model": LYRIA4_MODEL_ID,
                "store": True,
                "input": [
                    {"type": "text", "text": combined_ref_text},
                    {"type": "audio", "mime_type": ref_mime, "data": inline_b64},
                ],
                "response_format": {"type": "audio", "mime_type": "audio/wav"},
            },
            "response_parsing_rule": (
                "Iterate over interaction.steps (step.type == 'model_output') to extract ALL interleaved text "
                "(Song Plan + Lyrics) and base64 audio blocks; interaction.output_audio / output_text return ONLY the last block."
            ),
            "retention_rule": (
                "store=True retains state for 55 days on Paid Tier when passing inline base64 audio data; "
                "Files API URIs expire after 48 hours and break subsequent previous_interaction_id turns."
            ),
        },
        "generate_content_api": {
            "endpoint": LYRIA4_GENERATE_CONTENT_ENDPOINT,
            "headers": gen_content_headers,
            "timeout_ms": LYRIA4_MIN_TIMEOUT_MS,
            "body_rest_wav": {
                "contents": [{"parts": [{"text": combined_text}]}],
                "generationConfig": {
                    "responseFormat": {"audio": {"mimeType": "AUDIO_WAV"}},
                },
            },
            "body_with_inline_48khz_guide_stem": {
                "contents": [
                    {
                        "parts": [
                            {"inline_data": {"mime_type": ref_mime, "data": inline_b64}},
                            {"text": combined_ref_text},
                        ]
                    }
                ],
                "generationConfig": {
                    "responseFormat": {"audio": {"mimeType": "AUDIO_WAV"}},
                },
            },
            "multi_turn_chaining_rule": (
                "Forward the generated audio Part carrying Part.thought_signature (thoughtSignature, up to ~5 MB for "
                "5-min tracks, no 48h expiration) alongside the edit text Part; Python SDK part.inline_data.data is raw "
                "bytes whereas REST inlineData.data is base64, and responseFormat overrides on generateContent are REST-only."
            ),
        },
    }


def diagnose_lyria_api_response(response_payload: dict, api_mode: str = "auto") -> dict:
    """Diagnose Lyria 4 Interactions API & generateContent responses, steps & block codes."""
    if not isinstance(response_payload, dict):
        raise ValueError("response_payload must be a dict")

    mode = (api_mode or "auto").strip().lower()
    if mode == "auto":
        if (
            "candidates" in response_payload
            or "prompt_feedback" in response_payload
            or "promptFeedback" in response_payload
        ):
            mode = "generate_content"
        else:
            mode = "interactions"

    text_blocks = []
    audio_blocks = 0
    block_code = None
    block_message = None
    has_thought_sig = False

    if mode == "interactions":
        err_obj = response_payload.get("error")
        if isinstance(err_obj, dict) and err_obj.get("code"):
            block_code = str(err_obj.get("code"))
            block_message = str(err_obj.get("message", ""))
        elif response_payload.get("status") == "failed" and response_payload.get("errors"):
            first_err = response_payload["errors"][0]
            block_code = str(first_err.get("code", "failed"))
            block_message = str(first_err.get("message", ""))

        for step in response_payload.get("steps", []) or []:
            if isinstance(step, dict) and step.get("type") == "model_output":
                for c_blk in step.get("content", []) or []:
                    if not isinstance(c_blk, dict):
                        continue
                    if c_blk.get("type") == "text" and c_blk.get("text"):
                        text_blocks.append(str(c_blk["text"]))
                    elif c_blk.get("type") == "audio" and c_blk.get("data"):
                        audio_blocks += 1

        usage = response_payload.get("usage") or {}
        out_tokens = int(usage.get("total_output_tokens", 0) or 0)
    else:
        pf_fb = response_payload.get("prompt_feedback") or response_payload.get("promptFeedback") or {}
        if pf_fb.get("block_reason") or pf_fb.get("blockReason"):
            block_code = str(pf_fb.get("block_reason") or pf_fb.get("blockReason"))
            block_message = str(pf_fb.get("block_reason_message") or pf_fb.get("blockReasonMessage") or "")

        for cand in response_payload.get("candidates", []) or []:
            if not isinstance(cand, dict):
                continue
            f_rsn = cand.get("finish_reason") or cand.get("finishReason")
            if f_rsn and str(f_rsn).upper() in ("RECITATION", "PROHIBITED_CONTENT", "SAFETY", "BLOCKLIST"):
                block_code = str(f_rsn)
                block_message = str(cand.get("finish_message") or cand.get("finishMessage") or "")
            content = cand.get("content") or {}
            for prt in content.get("parts", []) or []:
                if not isinstance(prt, dict):
                    continue
                if prt.get("text"):
                    text_blocks.append(str(prt["text"]))
                inl = prt.get("inline_data") or prt.get("inlineData")
                if isinstance(inl, dict) and inl.get("data"):
                    audio_blocks += 1
                if prt.get("thought_signature") or prt.get("thoughtSignature"):
                    has_thought_sig = True

        usage_m = response_payload.get("usage_metadata") or response_payload.get("usageMetadata") or {}
        out_tokens = int(usage_m.get("candidates_token_count", usage_m.get("candidatesTokenCount", 0)) or 0)

    is_blocked = bool(block_code) or audio_blocks == 0
    return {
        "api_mode": mode,
        "has_audio": audio_blocks > 0,
        "audio_blocks_count": audio_blocks,
        "song_plan_and_lyrics_blocks": text_blocks,
        "is_blocked": bool(block_code),
        "block_code": block_code,
        "block_message": block_message,
        "reported_output_tokens": out_tokens,
        "zero_output_tokens_is_normal_flat_billing": True,
        "billed_usd": 0.00 if is_blocked else 0.10,
        "has_thought_signature_for_multiturn": bool(mode == "generate_content" and has_thought_sig),
    }


def estimate_lyria4_production_cost(
    initial_generations: int = 1,
    edit_turns: int = 0,
    model: str = LYRIA4_MODEL_ID,
) -> dict:
    """Pre-flight GATE 2 flat-rate cost estimator strictly for Lyria 4 (`lyria-4`)."""
    norm_m = (model or LYRIA4_MODEL_ID).strip().lower()
    if norm_m != LYRIA4_MODEL_ID:
        raise ValueError(f"Only '{LYRIA4_MODEL_ID}' is supported on v1beta; received '{model}'.")
    init_n = max(0, int(initial_generations))
    edit_n = max(0, int(edit_turns))
    unit_usd = 0.10
    total_calls = init_n + edit_n
    total_usd = round(total_calls * unit_usd, 2)
    return {
        "skill_version": SKILL_VERSION,
        "model": LYRIA4_MODEL_ID,
        "api_version": LYRIA4_API_VERSION,
        "unit_price_usd": unit_usd,
        "initial_generations": init_n,
        "billable_edit_turns": edit_n,
        "total_billable_requests": total_calls,
        "estimated_total_usd": total_usd,
        "preflight_quality_prerequisites_rule": (
            "Complete Step-0 Producer Pre-Conditioning, Makharij Preflight (--audit-makharij), "
            "and optional 48 kHz Guide Stem (--export-lyria4-guide-stem / GPU Demucs --extract-safe-guide) BEFORE generation."
        ),
        "billing_notes": [
            "Every Lyria 4 generation and every edit/inpaint/outpaint/stem turn is billed flat at $0.10.",
            "Blocked safety requests that return no audio are not billed ($0.00); usage.total_output_tokens reports 0.",
        ],
    }


def plan_lyria4_coproduction_edit(
    interaction_or_clip_id: str,
    action: str,
    start_sec=None,
    end_sec=None,
    section_name: str = None,
    old_lyric: str = None,
    new_lyric: str = None,
    target_stem: str = None,
    duration_delta_sec: int = 20,
    maqam: str = "saba_zamzam",
    bpm: int = None,
) -> dict:
    """Plan native Lyria 4 Single-Stem Surgery, >=10s Lyric Inpaint & 3-Mode Outpainting."""
    valid_actions = (
        "stem_remove",
        "stem_isolate",
        "stem_swap",
        "stem_add",
        "lyric_inpaint",
        "outpaint_prepend",
        "outpaint_insert",
        "outpaint_extend",
    )
    act = (action or "").strip().lower()
    if act not in valid_actions:
        raise ValueError(f"Unsupported Lyria 4 edit action '{action}'. Must be one of {valid_actions}.")

    mq_label = (maqam or "saba_zamzam").replace("_", " ").title()
    warnings = []
    stem_lbl = (target_stem or "drum kit, snare, rimshot, and string instruments").strip()
    sec_lbl = (section_name or "[Bridge]").strip()
    eff_bpm = int(bpm) if (bpm is not None and int(bpm) > 0) else None
    tempo_clause = f"{eff_bpm} BPM muffled chest-latm pulse" if eff_bpm else "free-meter rubato pacing"

    if act == "stem_remove":
        prompt_delta = (
            f"Remove all {stem_lbl} across the entire song while keeping the commanding Baritone Radood lead vocal, "
            "simultaneous unison male Raddada choir, Maqam melody, and deep muffled bare-hand chest thud completely unchanged."
        )
    elif act == "stem_isolate":
        iso_target = (target_stem or "lead and backing vocals").strip()
        prompt_delta = f"Isolate only the {iso_target} across the entire song with full 48 kHz studio clarity."
    elif act == "stem_swap":
        swap_bpm = eff_bpm or 58
        prompt_delta = (
            f"Swap the {stem_lbl} for a deep muffled bare-hand Husseiniya chest-latm heartbeat thud at {swap_bpm} BPM "
            "while keeping the lead vocal melody, Arabic pronunciation, and unison chorus completely unchanged."
        )
    elif act == "stem_add":
        add_target = (target_stem or "warm low male human Ahaat vocal drone in Qarar register").strip()
        prompt_delta = (
            f"Add a {add_target} starting in {sec_lbl} through the final chorus using 100% human voices only "
            "without overshadowing the foreground Baritone lead vocal."
        )
    elif act == "lyric_inpaint":
        t_s = 0.0 if start_sec is None else max(0.0, float(start_sec))
        t_e = (t_s + 12.0) if end_sec is None else max(t_s + 1.0, float(end_sec))
        win_len = round(t_e - t_s, 2)
        if win_len < 10.0:
            warnings.append(
                f"Window {win_len}s < 10.0s: Official DeepMind Lyria 4 Prompt Guide recommends targeting a >=10s window "
                "or full named section for cleaner splice transitions than very short local tweaks (NC92)."
            )
        elif win_len > 30.0:
            warnings.append(f"Window {win_len}s > 30.0s: Narrow to 10-18s single phrase/section to keep melody locked.")
        s_mm, s_ss = divmod(int(round(t_s)), 60)
        e_mm, e_ss = divmod(int(round(t_e)), 60)
        clean_fix = (new_lyric or "").strip()
        old_clause = f" from '{old_lyric.strip()}'" if old_lyric and old_lyric.strip() else ""
        sec_clause = f"In {sec_lbl}, between " if section_name else "Between "
        prompt_delta = (
            f"{sec_clause}{s_mm}:{s_ss:02d} and {e_mm}:{e_ss:02d}, rewrite the sung Arabic lyric line{old_clause} "
            f"to '{clean_fix}' with crystal-clear Iraqi/Arabic Makharij while keeping the exact same vocal melody, "
            f"Baritone singer timbre, Maqam {mq_label}, {tempo_clause}, and everything "
            f"before {s_mm}:{s_ss:02d} and after {e_mm}:{e_ss:02d} completely unchanged."
        )
    elif act == "outpaint_prepend":
        d_sec = max(6, min(45, int(duration_delta_sec or 12)))
        intro_pulse = (
            f"deep {eff_bpm} BPM muffled bare-hand chest-latm heartbeat thuds and "
            if eff_bpm
            else "hushed unaccompanied "
        )
        prompt_delta = (
            f"Prepend a {d_sec}-second solemn Husseiniya Majlis intro with {intro_pulse}"
            f"a low closed-mouth Maqam {mq_label} human Zannah hum (zero sung words) "
            "before 0:00, keeping the entire existing song intact right after the intro."
        )
    elif act == "outpaint_insert":
        d_sec = max(10, min(60, int(duration_delta_sec or 18)))
        clean_ins = (new_lyric or "").strip()
        lyric_tail = f" singing verbatim:\n{clean_ins}" if clean_ins else " with hushed closed-mouth weeping Wannah hum"
        prompt_delta = (
            f"Insert a {d_sec}-second hushed Iraqi Maqam Lami Na'i breakdown after {sec_lbl} in the exact same "
            f"Baritone Radood voice ({tempo_clause}, 100% unaccompanied human voice){lyric_tail}."
        )
    else:
        d_sec = max(15, min(90, int(duration_delta_sec or 34)))
        clean_ext = (new_lyric or "").strip()
        lyric_tail = (
            f" singing each line ONCE verbatim:\n{clean_ext}"
            if clean_ext
            else " resolving into a quiet closed-mouth hum fade to silence"
        )
        prompt_delta = (
            f"Extend the end of this track by {d_sec} seconds (staying within the 5-minute ceiling) in the exact "
            f"same Baritone Radood voice, Maqam {mq_label}, and {tempo_clause}{lyric_tail}."
        )

    return {
        "skill_version": SKILL_VERSION,
        "lyria_model": LYRIA4_MODEL_ID,
        "edit_action": act,
        "single_stem_per_turn_rule_enforced": act.startswith("stem_"),
        "previous_interaction_or_clip_id": str(interaction_or_clip_id),
        "estimated_turn_cost_usd": 0.10,
        "prompt_delta": prompt_delta,
        "warnings": warnings,
        "gemini_interactions_api_v1beta_payload": {
            "endpoint": LYRIA4_INTERACTIONS_ENDPOINT,
            "headers": {
                "Content-Type": "application/json",
                "Api-Revision": LYRIA4_API_REVISION,
                "x-goog-api-key": "$GEMINI_API_KEY",
            },
            "timeout_ms": LYRIA4_MIN_TIMEOUT_MS,
            "model": LYRIA4_MODEL_ID,
            "store": True,
            "previous_interaction_id": str(interaction_or_clip_id),
            "input": prompt_delta,
            "response_format": {"type": "audio", "mime_type": "audio/wav"},
        },
        "gemini_generate_content_v1beta_payload": {
            "endpoint": LYRIA4_GENERATE_CONTENT_ENDPOINT,
            "headers": {
                "Content-Type": "application/json",
                "x-goog-api-key": "$GEMINI_API_KEY",
            },
            "timeout_ms": LYRIA4_MIN_TIMEOUT_MS,
            "contents": [
                {
                    "parts": [
                        {
                            "inlineData": {"mimeType": "audio/wav", "data": "<PREVIOUS_TURN_AUDIO_BASE64>"},
                            "thoughtSignature": "<PREVIOUS_TURN_THOUGHT_SIGNATURE>",
                        },
                        {"text": prompt_delta},
                    ]
                }
            ],
            "generationConfig": {
                "responseFormat": {"audio": {"mimeType": "AUDIO_WAV"}},
            },
        },
        "retention_note": (
            "Paid-tier stored Lyria 4 interactions retain state for 55 days (`store=True`), EXCEPT turns referencing "
            "Files API URIs which expire after 48 hours — pass inline base64 audio `data` if long-term editing is needed."
        ),
    }


plan_lyria4_edit = plan_lyria4_coproduction_edit


def extract_wav_from_lyria4_response(response_payload: dict, output_wav_path: str = None) -> dict:
    """Extract base64 WAV audio, text Song Plan blocks & thought_signature from Lyria 4 API JSON."""
    diag = diagnose_lyria_api_response(response_payload)
    audio_b64_chunks = []
    thought_sig = None

    if diag["api_mode"] == "interactions":
        for step in response_payload.get("steps", []) or []:
            if isinstance(step, dict) and step.get("type") == "model_output":
                for c_blk in step.get("content", []) or []:
                    if isinstance(c_blk, dict) and c_blk.get("type") == "audio" and c_blk.get("data"):
                        audio_b64_chunks.append(str(c_blk["data"]))
    else:
        for cand in response_payload.get("candidates", []) or []:
            if not isinstance(cand, dict):
                continue
            for prt in (cand.get("content") or {}).get("parts", []) or []:
                if not isinstance(prt, dict):
                    continue
                inl = prt.get("inline_data") or prt.get("inlineData")
                if isinstance(inl, dict) and inl.get("data"):
                    audio_b64_chunks.append(str(inl["data"]))
                if prt.get("thought_signature") or prt.get("thoughtSignature"):
                    thought_sig = prt.get("thought_signature") or prt.get("thoughtSignature")

    raw_bytes = base64.b64decode(audio_b64_chunks[0]) if audio_b64_chunks else b""
    if output_wav_path and raw_bytes:
        abs_out = os.path.abspath(output_wav_path)
        os.makedirs(os.path.dirname(abs_out), exist_ok=True)
        with open(abs_out, "wb") as fh_out:
            fh_out.write(raw_bytes)
    return {
        "diagnosis": diag,
        "audio_bytes_len": len(raw_bytes),
        "interaction_id": response_payload.get("id") or response_payload.get("name"),
        "thought_signature": thought_sig,
        "output_wav_path": os.path.abspath(output_wav_path) if (output_wav_path and raw_bytes) else None,
    }


def _post_lyria4_json(endpoint: str, headers: dict, body: dict, timeout_sec: float = LYRIA4_MIN_TIMEOUT_SEC) -> dict:
    """Execute a validated HTTPS JSON POST to Gemini v1beta using stdlib urllib.request."""
    validate_lyria4_request_payload(body)
    eff_timeout = max(LYRIA4_MIN_TIMEOUT_SEC, float(timeout_sec))
    req_bytes = json.dumps(body, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(endpoint, data=req_bytes, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=eff_timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")
        try:
            return json.loads(err_body)
        except json.JSONDecodeError:
            return {"error": {"code": str(exc.code), "message": err_body}}


def call_lyria4_interactions_api(
    prompt_text: str,
    api_key: str = None,
    guide_stem_wav_path: str = None,
    previous_interaction_id: str = None,
    timeout_sec: float = LYRIA4_MIN_TIMEOUT_SEC,
) -> dict:
    """Call Lyria 4 Interactions API (`v1beta`, `Api-Revision: 2026-05-20`, `store=True`) via urllib.request."""
    key = api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not key:
        raise RuntimeError("GEMINI_API_KEY or GOOGLE_API_KEY environment variable is required for live API calls.")

    if guide_stem_wav_path:
        ref_info = validate_instrumental_audio_reference(guide_stem_wav_path)
        with open(ref_info["path"], "rb") as fh_ref:
            b64_ref = base64.b64encode(fh_ref.read()).decode("ascii")
        input_payload = [
            {"type": "text", "text": prompt_text},
            {"type": "audio", "mime_type": ref_info["mime_type"], "data": b64_ref},
        ]
    else:
        input_payload = prompt_text

    body = {
        "model": LYRIA4_MODEL_ID,
        "store": True,
        "input": input_payload,
        "response_format": {"type": "audio", "mime_type": "audio/wav"},
    }
    if previous_interaction_id:
        body["previous_interaction_id"] = str(previous_interaction_id)

    headers = {
        "Content-Type": "application/json",
        "Api-Revision": LYRIA4_API_REVISION,
        "x-goog-api-key": key,
    }
    return _post_lyria4_json(LYRIA4_INTERACTIONS_ENDPOINT, headers, body, timeout_sec=timeout_sec)


def call_lyria4_generate_content_api(
    prompt_text: str,
    api_key: str = None,
    guide_stem_wav_path: str = None,
    previous_audio_b64: str = None,
    thought_signature: str = None,
    timeout_sec: float = LYRIA4_MIN_TIMEOUT_SEC,
) -> dict:
    """Call Lyria 4 `generateContent` REST (`v1beta`, `responseFormat` WAV only) via urllib.request."""
    key = api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not key:
        raise RuntimeError("GEMINI_API_KEY or GOOGLE_API_KEY environment variable is required for live API calls.")

    parts = []
    if guide_stem_wav_path:
        ref_info = validate_instrumental_audio_reference(guide_stem_wav_path)
        with open(ref_info["path"], "rb") as fh_ref:
            b64_ref = base64.b64encode(fh_ref.read()).decode("ascii")
        parts.append({"inline_data": {"mime_type": ref_info["mime_type"], "data": b64_ref}})
    if previous_audio_b64:
        prev_part = {"inlineData": {"mimeType": "audio/wav", "data": previous_audio_b64}}
        if thought_signature:
            prev_part["thoughtSignature"] = thought_signature
        parts.append(prev_part)
    parts.append({"text": prompt_text})

    body = {
        "contents": [{"parts": parts}],
        "generationConfig": {
            "responseFormat": {"audio": {"mimeType": "AUDIO_WAV"}},
        },
    }
    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": key,
    }
    return _post_lyria4_json(LYRIA4_GENERATE_CONTENT_ENDPOINT, headers, body, timeout_sec=timeout_sec)


def build_wav_bytes_duration_check(wav_bytes: bytes) -> float:
    """Inspect RIFF header duration in seconds for raw WAV bytes without external dependencies."""
    if len(wav_bytes) < 44 or wav_bytes[:4] != b"RIFF" or wav_bytes[8:12] != b"WAVE":
        raise ValueError("Invalid RIFF/WAVE payload.")
    byte_rate = struct.unpack("<I", wav_bytes[28:32])[0]
    data_idx = wav_bytes.find(b"data", 12)
    if data_idx < 0 or byte_rate <= 0:
        return 0.0
    data_sz = struct.unpack("<I", wav_bytes[data_idx + 4 : data_idx + 8])[0]
    return float(data_sz) / float(byte_rate)


def load_dotenv_if_present(dotenv_path: str = None) -> dict:
    """Load KEY=VALUE pairs from a local .env file via stdlib without exposing secret values."""
    target = Path(dotenv_path) if dotenv_path else (_REPO_ROOT / ".env")
    loaded_keys = []
    if not target.is_file():
        return {"dotenv_found": False, "loaded_keys": loaded_keys}
    for raw_line in target.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        k_clean = key.strip()
        v_clean = val.strip().strip('"').strip("'")
        if k_clean and k_clean not in os.environ:
            os.environ[k_clean] = v_clean
            loaded_keys.append(k_clean)
    return {"dotenv_found": True, "loaded_keys": loaded_keys}


def load_session_state(state_path: str) -> dict:
    """Load a scratch Lyria 4 session state JSON file if present, else return an empty skeleton."""
    p = Path(state_path)
    if p.is_file():
        return json.loads(p.read_text(encoding="utf-8"))
    return {
        "skill_version": SKILL_VERSION,
        "model": LYRIA4_MODEL_ID,
        "api_version": LYRIA4_API_VERSION,
        "api_revision": LYRIA4_API_REVISION,
        "step_0_locked": False,
        "last_interaction_id": None,
        "last_thought_signature": None,
        "total_billed_usd": 0.0,
        "turns": [],
    }


def save_session_state(state_path: str, state: dict) -> str:
    """Persist Lyria 4 multi-turn session state JSON cleanly inside scratch/."""
    p = Path(state_path).resolve()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    return str(p)


def derive_auto_healing_plan_from_audit(
    six_pillar_report: dict,
    interaction_or_clip_id: str,
    maqam: str = "saba_zamzam",
    bpm: int = None,
    lyric_repair_windows: list = None,
    asr_audit_report: dict = None,
) -> list:
    """Derive ordered Lyria 4 auto-healing edits (stem_remove + Back-to-Front >=10s lyric_inpaint via ASR NC118)."""
    edits = []
    art = six_pillar_report.get("artifact_telemetry") or {}
    findings_joined = " ".join(six_pillar_report.get("gate_findings") or []).lower()

    if art.get("piano_leakage_detected") or "piano" in findings_joined:
        edits.append(
            plan_lyria4_coproduction_edit(
                interaction_or_clip_id,
                "stem_remove",
                target_stem="piano, keyboard, and foreign western chord instruments",
                maqam=maqam,
                bpm=bpm,
            )
        )
    if (
        art.get("pop_snare_detected")
        or art.get("sharp_whip_or_clap_transient_detected")
        or "snare" in findings_joined
        or "pop_backbeat" in findings_joined
        or "instrument_or_snare" in findings_joined
    ):
        edits.append(
            plan_lyria4_coproduction_edit(
                interaction_or_clip_id,
                "stem_remove",
                target_stem="drum kit, pop snare backbeat, hi-hats, and handclaps",
                maqam=maqam,
                bpm=bpm,
            )
        )

    eff_windows = list(lyric_repair_windows or [])
    if not eff_windows and isinstance(asr_audit_report, dict):
        eff_windows = list(asr_audit_report.get("lyric_repair_windows") or [])

    if eff_windows:
        sorted_wins = sorted(
            eff_windows,
            key=lambda item: float(item.get("start_sec", 0.0)),
            reverse=True,
        )
        for win in sorted_wins:
            t_start = max(0.0, float(win.get("start_sec", 0.0)))
            t_end = max(t_start + 10.0, float(win.get("end_sec", t_start + 12.0)))
            edits.append(
                plan_lyria4_coproduction_edit(
                    interaction_or_clip_id,
                    "lyric_inpaint",
                    start_sec=t_start,
                    end_sec=t_end,
                    section_name=win.get("section_name"),
                    old_lyric=win.get("old_lyric"),
                    new_lyric=win.get("new_lyric", ""),
                    maqam=maqam,
                    bpm=bpm,
                )
            )
    return edits


def execute_lyria4_end_to_end_pipeline(
    poem_text: str,
    genre: str = "latmiya",
    latmiya_style: str = "traditional_majlis",
    nasheed_style: str = "accompanied",
    dialect: str = "iraqi",
    maqam: str = "saba_zamzam",
    bpm: int = None,
    api_mode: str = "interactions",
    guide_stem_wav_path: str = None,
    scratch_dir: str = None,
    max_heal_turns: int = 2,
    lyric_repair_windows: list = None,
    api_key: str = None,
    dry_run: bool = False,
    package_builder_fn=None,
    six_pillar_evaluator_fn=None,
    enable_asr_auto_heal: bool = True,
    asr_auditor_fn=None,
) -> dict:
    """Execute Step-0 Lock -> Lyria 4 v1beta Generation -> 48 kHz Extraction -> 6-Pillar Auto-Healing Loop."""
    dotenv_info = load_dotenv_if_present()
    out_dir = Path(scratch_dir).resolve() if scratch_dir else (Path.cwd() / "scratch").resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    state_path = out_dir / "session_state.json"

    mode = (api_mode or "interactions").strip().lower()
    if mode not in ("interactions", "generate_content"):
        raise ValueError(f"Unsupported api_mode '{api_mode}'. Must be 'interactions' or 'generate_content'.")
    eff_style = "traditional_majlis" if latmiya_style == "both" else latmiya_style

    if package_builder_fn is None:
        package_builder_fn = importlib.import_module("scripts.sacred_genres").build_omni_sacred_vocal_package
    if six_pillar_evaluator_fn is None:
        six_pillar_evaluator_fn = importlib.import_module("scripts.six_pillar_evaluator").evaluate_six_pillars_hussaini_work

    pkg = package_builder_fn(
        poem_text=poem_text,
        genre=genre,
        dialect=dialect,
        maqam=maqam,
        bpm=bpm,
        latmiya_style=eff_style,
        nasheed_style=nasheed_style,
    )
    step0 = pkg.get("step_0_preconditioning_prompt_ready") or pkg.get("step_0_preconditioning") or {}
    compose_block = pkg["primary_compose_ready"]
    guide_sound = compose_block.get("sound_with_48khz_guide_stem_ref") or compose_block.get("sound_with_guide_stem")
    sound_prompt = guide_sound if (guide_stem_wav_path and guide_sound) else compose_block["sound"]
    lyrics_text = compose_block["lyrics"]

    allow_orch = (
        (genre == "latmiya" and eff_style == "modern_studio")
        or (genre == "nasheed" and nasheed_style == "accompanied")
        or genre in ("operetta", "muwashah", "mawlid", "jalwat")
    )
    nc96_hits = find_banned_lyria_instrument_keywords(sound_prompt, allow_dignified_orchestration=allow_orch)
    if nc96_hits:
        raise ValueError(f"NC96 violation in initial Sound prompt: {nc96_hits}")

    dual_payloads = build_lyria4_dual_api_payloads(
        sound_prompt=sound_prompt,
        lyrics_text=lyrics_text,
        target_duration_str=compose_block.get("target_duration", "02:50"),
        sound_with_guide_stem=guide_sound,
        guide_stem_wav_path=guide_stem_wav_path,
    )

    state = load_session_state(str(state_path))
    state["step_0_locked"] = True
    state["api_mode"] = mode
    state["genre"] = genre
    state["latmiya_style"] = eff_style
    state["nasheed_style"] = nasheed_style
    state["maqam"] = maqam
    state["bpm"] = bpm
    state["step_0_action"] = step0.get("action", "INITIALIZE_AND_LOCK_STATE_ONLY_DO_NOT_GENERATE")
    save_session_state(str(state_path), state)

    if dry_run:
        return {
            "skill_version": SKILL_VERSION,
            "mode": mode,
            "dry_run": True,
            "dotenv": dotenv_info,
            "step_0_locked": True,
            "step_0_action": state["step_0_action"],
            "nc96_clean": True,
            "session_state_path": str(state_path),
            "estimated_cost": estimate_lyria4_production_cost(initial_generations=1, edit_turns=0),
            "ready_payloads": dual_payloads,
            "output_wav_path": None,
            "auto_healing_applied": False,
        }

    combined_prompt = f"{sound_prompt.strip()}\n\nLyrics:\n\n{lyrics_text.strip()}"
    if mode == "interactions":
        raw_resp = call_lyria4_interactions_api(
            combined_prompt,
            api_key=api_key,
            guide_stem_wav_path=guide_stem_wav_path,
        )
    else:
        raw_resp = call_lyria4_generate_content_api(
            combined_prompt,
            api_key=api_key,
            guide_stem_wav_path=guide_stem_wav_path,
        )

    wav_turn0 = out_dir / "lyria4_turn0_48k.wav"
    ext = extract_wav_from_lyria4_response(raw_resp, output_wav_path=str(wav_turn0))
    diag = ext["diagnosis"]
    state["last_interaction_id"] = ext.get("interaction_id")
    state["last_thought_signature"] = ext.get("thought_signature")
    state["total_billed_usd"] = round(float(state.get("total_billed_usd", 0.0)) + float(diag["billed_usd"]), 2)
    state["turns"].append(
        {
            "turn_index": 0,
            "action": "initial_generate",
            "api_mode": mode,
            "interaction_id": ext.get("interaction_id"),
            "has_thought_signature": bool(ext.get("thought_signature")),
            "output_wav_path": ext.get("output_wav_path"),
            "billed_usd": diag["billed_usd"],
            "blocked": diag["is_blocked"],
            "block_code": diag["block_code"],
        }
    )
    save_session_state(str(state_path), state)

    if not ext.get("output_wav_path"):
        return {
            "skill_version": SKILL_VERSION,
            "mode": mode,
            "dry_run": False,
            "step_0_locked": True,
            "session_state_path": str(state_path),
            "diagnosis": diag,
            "output_wav_path": None,
            "auto_healing_applied": False,
            "final_audit": None,
        }

    current_wav = ext["output_wav_path"]
    current_int_id = ext.get("interaction_id") or "turn_0"
    current_sig = ext.get("thought_signature")
    current_audit = six_pillar_evaluator_fn(
        current_wav,
        poem_text=poem_text,
        genre=genre,
        style=eff_style,
        nasheed_style=nasheed_style,
        expected_maqam=maqam,
        target_bpm=float(bpm) if bpm else None,
    )

    healing_history = []
    asr_report = None
    if enable_asr_auto_heal and lyric_repair_windows is None:
        eff_asr_fn = asr_auditor_fn or importlib.import_module("scripts.vocal_asr_aligner").audit_sung_lyrics_asr_and_makharij
        asr_report = eff_asr_fn(current_wav, poem_text=poem_text, dialect=dialect)

    if (
        current_audit.get("veto_triggered")
        or not current_audit.get("release_ready_8_5_plus")
        or (isinstance(asr_report, dict) and asr_report.get("needs_lyric_inpaint"))
    ):
        planned_edits = derive_auto_healing_plan_from_audit(
            current_audit,
            interaction_or_clip_id=current_int_id,
            maqam=maqam,
            bpm=bpm,
            lyric_repair_windows=lyric_repair_windows,
            asr_audit_report=asr_report,
        )
        for heal_idx, edit_plan in enumerate(planned_edits[: max(0, int(max_heal_turns))], start=1):
            if mode == "interactions":
                heal_resp = call_lyria4_interactions_api(
                    edit_plan["prompt_delta"],
                    api_key=api_key,
                    previous_interaction_id=current_int_id,
                )
            else:
                prev_b64 = base64.b64encode(Path(current_wav).read_bytes()).decode("ascii")
                heal_resp = call_lyria4_generate_content_api(
                    edit_plan["prompt_delta"],
                    api_key=api_key,
                    previous_audio_b64=prev_b64,
                    thought_signature=current_sig,
                )
            healed_wav = out_dir / f"lyria4_turn{heal_idx}_healed_48k.wav"
            heal_ext = extract_wav_from_lyria4_response(heal_resp, output_wav_path=str(healed_wav))
            heal_diag = heal_ext["diagnosis"]
            state["total_billed_usd"] = round(
                float(state.get("total_billed_usd", 0.0)) + float(heal_diag["billed_usd"]), 2
            )
            if heal_ext.get("interaction_id"):
                current_int_id = heal_ext["interaction_id"]
                state["last_interaction_id"] = current_int_id
            if heal_ext.get("thought_signature"):
                current_sig = heal_ext["thought_signature"]
                state["last_thought_signature"] = current_sig
            if heal_ext.get("output_wav_path"):
                current_wav = heal_ext["output_wav_path"]
                current_audit = six_pillar_evaluator_fn(
                    current_wav,
                    poem_text=poem_text,
                    genre=genre,
                    style=eff_style,
                    nasheed_style=nasheed_style,
                    expected_maqam=maqam,
                    target_bpm=float(bpm) if bpm else None,
                )
            turn_rec = {
                "turn_index": heal_idx,
                "action": edit_plan["edit_action"],
                "prompt_delta": edit_plan["prompt_delta"],
                "output_wav_path": heal_ext.get("output_wav_path"),
                "billed_usd": heal_diag["billed_usd"],
                "verdict_after_heal": current_audit.get("verdict"),
                "score_after_heal": current_audit.get("overall_six_pillar_score_10"),
            }
            healing_history.append(turn_rec)
            state["turns"].append(turn_rec)
            save_session_state(str(state_path), state)
            if current_audit.get("release_ready_8_5_plus") and not current_audit.get("veto_triggered"):
                break

    return {
        "skill_version": SKILL_VERSION,
        "mode": mode,
        "dry_run": False,
        "dotenv": dotenv_info,
        "step_0_locked": True,
        "session_state_path": str(state_path),
        "last_interaction_id": current_int_id,
        "has_thought_signature": bool(current_sig),
        "output_wav_path": current_wav,
        "total_billed_usd": state["total_billed_usd"],
        "auto_healing_applied": len(healing_history) > 0,
        "healing_history": healing_history,
        "asr_makharij_audit": asr_report,
        "final_audit": current_audit,
    }


__all__ = [
    "BANNED_LYRIA_INSTRUMENT_KEYWORDS",
    "BANNED_POP_LAHWI_TOKENS",
    "FLOWMUSIC_CUSTOM_INSTRUCTIONS_CELEBRATORY",
    "FLOWMUSIC_CUSTOM_INSTRUCTIONS_MODERN_STUDIO",
    "FLOWMUSIC_CUSTOM_INSTRUCTIONS_NAI_RUBATO",
    "FLOWMUSIC_CUSTOM_INSTRUCTIONS_NASHEED_ACAPELLA",
    "FLOWMUSIC_CUSTOM_INSTRUCTIONS_NASHEED_ACCOMPANIED",
    "FLOWMUSIC_CUSTOM_INSTRUCTIONS_PURE_VOCAL_LOCK",
    "FLOWMUSIC_CUSTOM_INSTRUCTIONS_TAWASHIH_FUSHA",
    "FLOWMUSIC_PLATFORM_MECHANICS",
    "FORBIDDEN_LYRIA4_API_PARAMS",
    "LYRIA4_API_REVISION",
    "LYRIA4_API_VERSION",
    "LYRIA4_COPRODUCTION_ARCHITECTURE",
    "LYRIA4_GENERATE_CONTENT_ENDPOINT",
    "LYRIA4_INTERACTIONS_ENDPOINT",
    "LYRIA4_MAX_AUDIO_REF_SEC",
    "LYRIA4_MIN_AUDIO_REF_SEC",
    "LYRIA4_MIN_TIMEOUT_MS",
    "LYRIA4_MIN_TIMEOUT_SEC",
    "LYRIA4_MODEL_ID",
    "build_lyria4_dual_api_payloads",
    "build_wav_bytes_duration_check",
    "call_lyria4_generate_content_api",
    "call_lyria4_interactions_api",
    "derive_auto_healing_plan_from_audit",
    "diagnose_lyria_api_response",
    "estimate_lyria4_production_cost",
    "execute_lyria4_end_to_end_pipeline",
    "extract_wav_from_lyria4_response",
    "find_banned_lyria_instrument_keywords",
    "load_dotenv_if_present",
    "load_session_state",
    "plan_lyria4_coproduction_edit",
    "plan_lyria4_edit",
    "save_session_state",
    "validate_instrumental_audio_reference",
    "validate_lyria4_request_payload",
]
