#!/usr/bin/env python3
"""Sung Arabic ASR Makharij Auditor (NC118) & 3-Tier Hybrid Singing Forced Aligner (NC119)."""

import difflib
import importlib.util
import os
from pathlib import Path
import re
import sys

import numpy as np

from scripts import SKILL_VERSION
from scripts.arabic_makharij import (
    BAHRANI_WORD_SHAPING_MAP,
    HYBRID_WORD_SHAPING_MAP,
    IRAQI_WORD_SHAPING_MAP,
    QATIFI_WORD_SHAPING_MAP,
    classify_section_tag,
    count_arabic_syllables,
    format_clean_lyrics_for_lyria4,
    repair_word_initial_sukun_and_diphthongs,
    shape_words_by_boundary,
)
from scripts.dsp_mastering import butter_filter, read_wav_any_depth

try:
    from faster_whisper import WhisperModel  # type: ignore
    HAS_FASTER_WHISPER = True
except ImportError:
    WhisperModel = None
    HAS_FASTER_WHISPER = False

def _probe_torchaudio_mms_fa() -> bool:
    """Detect whether torchaudio.pipelines.MMS_FA is available without crashing offline."""
    if importlib.util.find_spec("torchaudio") is None:
        return False
    try:
        import torchaudio  # pylint: disable=import-outside-toplevel  # type: ignore
        return hasattr(getattr(torchaudio, "pipelines", None), "MMS_FA")
    except (ImportError, OSError, RuntimeError):
        return False


HAS_TORCHAUDIO_MMS_FA = _probe_torchaudio_mms_fa()

_WHISPER_MODEL_CACHE: dict = {}
_CUDA_DLLS_PREPARED = False


def _prepare_windows_cuda_dlls() -> None:
    """Register pip-installed NVIDIA cuBLAS/cuDNN DLL folders on Windows before CUDA Whisper init."""
    global _CUDA_DLLS_PREPARED  # pylint: disable=global-statement
    if _CUDA_DLLS_PREPARED or os.name != "nt":
        return
    _CUDA_DLLS_PREPARED = True
    site_roots = [Path(p) for p in sys.path if "site-packages" in str(p).lower()]
    for root in site_roots:
        nvidia_dir = root / "nvidia"
        if not nvidia_dir.is_dir():
            continue
        for bin_dir in nvidia_dir.glob("*/bin"):
            if bin_dir.is_dir():
                try:
                    os.add_dll_directory(str(bin_dir))
                except (AttributeError, OSError):
                    pass
                os.environ["PATH"] = str(bin_dir) + os.pathsep + os.environ.get("PATH", "")


def _get_whisper_singleton(model_size: str = "small"):
    """Load or return cached faster-whisper singleton (CUDA float16 -> CPU int8 fallback)."""
    if not HAS_FASTER_WHISPER or WhisperModel is None:
        return None, "unavailable"
    size_key = (model_size or "small").strip()
    if size_key in _WHISPER_MODEL_CACHE:
        return _WHISPER_MODEL_CACHE[size_key]
    _prepare_windows_cuda_dlls()
    for dev, ctype in (("cuda", "float16"), ("cpu", "int8")):
        try:
            model = WhisperModel(size_key, device=dev, compute_type=ctype)
            pair = (model, f"faster_whisper_{dev}_{ctype}")
            _WHISPER_MODEL_CACHE[size_key] = pair
            return pair
        except (RuntimeError, OSError, ValueError):
            continue
    return None, "offline_fallback"


def normalize_arabic_for_sung_alignment(text: str, dialect: str = "iraqi") -> str:
    """Normalize Arabic lyrics/ASR text for dialect-aware sung alignment (preserving Makharij signals)."""
    clean = re.sub(r"[\u064B-\u065F\u0670\u0640]", "", str(text or ""))
    clean = re.sub(r"\[[^\]]*\]", " ", clean)
    clean = re.sub(r"[^\u0621-\u064A\u067E\u0686\u06AF\s]", " ", clean)
    clean = clean.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ٱ", "ا")
    clean = clean.replace("ى", "ي").replace("ة", "ه").replace("ؤ", "و").replace("ئ", "ي")
    if (dialect or "iraqi").strip().lower() != "fusha":
        # Dialectal Iraqi/Gulf cognates (گ/ق and چ/ك) map smoothly for ASR alignment
        clean = clean.replace("گ", "ق").replace("چ", "ك")
    return re.sub(r"\s+", " ", clean).strip()


def _parse_poem_lines_for_alignment(poem_text: str, dialect: str = "iraqi", bpm: float = None) -> list:
    """Parse poem text into normalized section-tagged lyrical entries with full Tashkeel."""
    shaped = format_clean_lyrics_for_lyria4(
        (poem_text or "").replace("\\n", "\n"),
        dialect=dialect,
        target_bpm=float(bpm) if bpm else None,
        preserve_surgical_vowels=True,
    )
    clean_lines = [ln.strip() for ln in shaped["clean_lyria4_lyrics"].splitlines() if ln.strip()]
    dialect_maps = {
        "iraqi": IRAQI_WORD_SHAPING_MAP,
        "bahrani": BAHRANI_WORD_SHAPING_MAP,
        "qatifi": QATIFI_WORD_SHAPING_MAP,
        "iraqi_bahrani": HYBRID_WORD_SHAPING_MAP,
    }
    w_map = dialect_maps.get((dialect or "iraqi").strip().lower(), {})

    entries = []
    cur_section = "[Verse 1]"
    verse_counter = 0
    for ln in clean_lines:
        if ln.startswith("[") and ln.endswith("]"):
            low_tag = ln.lower()
            sec_kind = classify_section_tag(ln)
            if "intro" in low_tag or "مقدمة" in ln or "تمهيد" in ln:
                cur_section = "[Intro]"
            elif "outro" in low_tag or "خاتمة" in ln:
                cur_section = "[Outro]"
            elif "bridge" in low_tag or "كسرة" in ln or sec_kind in ("bridge", "kasra"):
                cur_section = "[Bridge]"
            elif sec_kind in ("chorus", "mustahal") or "مستهل" in ln or "لازمة" in ln or "chorus" in low_tag:
                cur_section = "[Chorus]"
            else:
                v_num_m = re.match(r"^\[verse\s+(\d+)\]$", low_tag)
                if v_num_m:
                    v_num = int(v_num_m.group(1))
                    verse_counter = max(verse_counter, v_num)
                    cur_section = f"[Verse {v_num}]"
                else:
                    verse_counter += 1
                    cur_section = f"[Verse {verse_counter}]"
            continue

        repaired_ln = repair_word_initial_sukun_and_diphthongs(ln)
        tashkeel_line = shape_words_by_boundary(repaired_ln, w_map) if w_map else repaired_ln
        has_mid_caesura = ".." in tashkeel_line
        annotated = re.sub(r"\s*\.\.+\s*", " [pause: 0.4s] ", tashkeel_line).strip()
        syl_cnt = max(2, int(count_arabic_syllables(tashkeel_line)))
        pauses = ["[pause: 0.4s]"] if has_mid_caesura else []
        norm_str = normalize_arabic_for_sung_alignment(tashkeel_line, dialect=dialect)
        entries.append(
            {
                "section": cur_section,
                "text_tashkeel": tashkeel_line,
                "text_with_pauses": annotated,
                "pause_markers": pauses,
                "syllable_count": syl_cnt,
                "weight": float(syl_cnt) + (1.2 if has_mid_caesura else 0.0),
                "norm_text": norm_str,
                "norm_tokens": norm_str.split() if norm_str else [],
            }
        )
    return entries


def _compute_vocal_rms_envelope(audio_path: str, hop_sec: float = 0.020) -> tuple:
    """Compute 20ms vocal-band (130-3,800 Hz) RMS envelope in dBFS & total duration strictly read-only."""
    sr, mono, _, _ = read_wav_any_depth(audio_path, return_stereo=False)
    dur_sec = float(len(mono)) / max(1.0, float(sr))
    if len(mono) < 64 or sr < 4000:
        return np.array([-60.0], dtype=np.float64), float(hop_sec), dur_sec
    hi_hz = min(3800.0, 0.44 * float(sr))
    lo_hz = min(130.0, 0.45 * hi_hz)
    band = butter_filter(mono, [lo_hz, hi_hz], sr, btype="band", order=2)
    hop = max(16, int(round(float(hop_sec) * float(sr))))
    n_frames = max(1, len(band) // hop)
    trimmed = band[: n_frames * hop].reshape(n_frames, hop)
    rms = np.sqrt(np.mean(trimmed ** 2, axis=1) + 1e-12)
    db_env = 20.0 * np.log10(rms + 1e-12)
    return db_env, float(hop) / float(sr), dur_sec


def _run_whisper_on_audio(audio_path: str, model_size: str = "small") -> tuple:
    """Transcribe Arabic sung vocals with faster-whisper (condition_on_previous_text=False)."""
    model, engine_tag = _get_whisper_singleton(model_size=model_size)
    if model is None:
        return [], engine_tag
    try:
        sr, mono, _, _ = read_wav_any_depth(audio_path, return_stereo=False, target_sr=16000)
        if sr != 16000 and len(mono) > 16:
            n_16k = max(16, int(round(len(mono) * (16000.0 / float(sr)))))
            mono = np.interp(np.linspace(0.0, 1.0, n_16k), np.linspace(0.0, 1.0, len(mono)), mono)
        audio_f32 = np.asarray(mono, dtype=np.float32)
        seg_iter, _ = model.transcribe(
            audio_f32,
            language="ar",
            beam_size=5,
            word_timestamps=True,
            vad_filter=False,
            condition_on_previous_text=False,
        )
        segments = []
        for seg in seg_iter:
            words_list = []
            for wd in getattr(seg, "words", None) or []:
                words_list.append(
                    {
                        "word": str(getattr(wd, "word", "")).strip(),
                        "start": round(float(getattr(wd, "start", seg.start)), 3),
                        "end": round(float(getattr(wd, "end", seg.end)), 3),
                        "probability": round(float(getattr(wd, "probability", 0.8)), 3),
                    }
                )
            segments.append(
                {
                    "start": round(float(seg.start), 3),
                    "end": round(float(seg.end), 3),
                    "text": str(seg.text or "").strip(),
                    "words": words_list,
                }
            )
        return segments, engine_tag
    except (RuntimeError, OSError, ValueError):
        return [], "acoustic_fallback"


def _flatten_asr_words(asr_segments: list, dialect: str) -> list:
    """Flatten segment/word ASR output into normalized word timing tokens."""
    out = []
    for seg in asr_segments or []:
        seg_start = float(seg.get("start", 0.0))
        seg_end = max(seg_start + 0.05, float(seg.get("end", seg_start + 0.5)))
        raw_words = seg.get("words") or []
        if raw_words:
            for wd in raw_words:
                w_raw = str(wd.get("word", "")).strip()
                w_norm = normalize_arabic_for_sung_alignment(w_raw, dialect=dialect)
                if not w_norm:
                    continue
                for sub_tok in w_norm.split():
                    out.append(
                        {
                            "raw": w_raw,
                            "norm": sub_tok,
                            "start": float(wd.get("start", seg_start)),
                            "end": max(float(wd.get("start", seg_start)) + 0.04, float(wd.get("end", seg_end))),
                            "prob": float(wd.get("probability", 0.8)),
                        }
                    )
        else:
            norm_seg = normalize_arabic_for_sung_alignment(seg.get("text", ""), dialect=dialect)
            toks = norm_seg.split()
            if toks:
                step = (seg_end - seg_start) / float(len(toks))
                for idx, tok in enumerate(toks):
                    out.append(
                        {
                            "raw": tok,
                            "norm": tok,
                            "start": round(seg_start + idx * step, 3),
                            "end": round(seg_start + (idx + 1) * step, 3),
                            "prob": 0.75,
                        }
                    )
    return out


def _extend_melisma_hold_sec(
    db_env: np.ndarray,
    hop_sec: float,
    anchor_end_sec: float,
    hard_limit_sec: float,
    voiced_thresh_db: float = -38.0,
) -> float:
    """Extend a sung phrase end past speech-ASR cutoff across continuous voiced Melisma/Maddat."""
    max_end = min(float(hard_limit_sec), float(anchor_end_sec) + 4.5)
    if db_env.size < 4 or max_end <= anchor_end_sec:
        return float(anchor_end_sec)
    i_start = max(0, min(len(db_env) - 1, int(round(anchor_end_sec / hop_sec))))
    i_limit = max(i_start, min(len(db_env) - 1, int(round(max_end / hop_sec))))
    peak_db = float(np.percentile(db_env, 95))
    dyn_thresh = max(float(voiced_thresh_db), peak_db - 24.0)
    last_voiced = i_start
    silent_run = 0
    for idx in range(i_start, i_limit + 1):
        if float(db_env[idx]) >= dyn_thresh:
            last_voiced = idx
            silent_run = 0
        else:
            silent_run += 1
            if silent_run >= 6:  # >= 120ms real breath valley ends the Melisma hold
                break
    return round(min(max_end, max(float(anchor_end_sec), (last_voiced + 1) * hop_sec)), 3)


def _match_poem_lines_to_asr(entries: list, asr_words: list) -> list:
    """Monotonically align poem lines against flattened ASR word stream."""
    n_asr = len(asr_words)
    matches = []
    cursor = 0
    for entry in entries:
        exp_toks = entry["norm_tokens"]
        if not exp_toks or n_asr == 0:
            matches.append({"ratio": 0.0, "matched_words": [], "token_mismatches": []})
            continue
        win_len = max(len(exp_toks), 1)
        search_end = min(n_asr, cursor + max(12, win_len * 4))
        best_score = -1.0
        best_span = (cursor, cursor)
        for i0 in range(cursor, max(cursor + 1, search_end)):
            for span_w in range(max(1, win_len - 2), min(n_asr - i0, win_len + 3) + 1):
                cand_toks = [w["norm"] for w in asr_words[i0 : i0 + span_w]]
                ratio = difflib.SequenceMatcher(None, " ".join(exp_toks), " ".join(cand_toks)).ratio()
                if ratio > best_score:
                    best_score = ratio
                    best_span = (i0, i0 + span_w)
        matched_slice = asr_words[best_span[0] : best_span[1]] if best_score >= 0.38 else []
        mismatches = []
        if matched_slice:
            cursor = best_span[1]
            cand_norms = [w["norm"] for w in matched_slice]
            matcher = difflib.SequenceMatcher(None, exp_toks, cand_norms)
            for tag, i1, i2, j1, j2 in matcher.get_opcodes():
                if tag == "replace" and (i2 - i1) == 1 and (j2 - j1) == 1:
                    exp_t = exp_toks[i1]
                    cand_t = cand_norms[j1]
                    sim = difflib.SequenceMatcher(None, exp_t, cand_t).ratio()
                    if 0.50 <= sim < 0.86:
                        mismatches.append(
                            {
                                "expected": exp_t,
                                "heard": matched_slice[j1]["raw"],
                                "similarity": round(sim, 3),
                                "time_sec": round(matched_slice[j1]["start"], 3),
                            }
                        )
        matches.append(
            {
                "ratio": round(max(0.0, best_score), 3),
                "matched_words": matched_slice,
                "token_mismatches": mismatches,
            }
        )
    return matches


def audit_sung_lyrics_asr_and_makharij(
    wav_path: str,
    poem_text: str,
    vocals_stem_path: str = None,
    dialect: str = "iraqi",
    model_size: str = "small",
    enable_neural_asr: bool = True,
    mock_asr_segments: list = None,
) -> dict:
    """Audit sung Arabic lyrics via faster-whisper/mock ASR to detect dropped lines, Makharij errors & Outro hallucinations (NC118)."""
    target_audio = vocals_stem_path if (vocals_stem_path and os.path.isfile(vocals_stem_path)) else wav_path
    if not target_audio or not os.path.isfile(target_audio):
        raise FileNotFoundError(f"Audio file not found for ASR audit: {target_audio}")

    db_env, _, dur_sec = _compute_vocal_rms_envelope(target_audio)
    entries = _parse_poem_lines_for_alignment(poem_text, dialect=dialect)

    if mock_asr_segments is not None:
        asr_segments = list(mock_asr_segments)
        engine_used = "mock_asr_segments"
    elif enable_neural_asr and dur_sec >= 5.0 and HAS_FASTER_WHISPER:
        asr_segments, engine_used = _run_whisper_on_audio(target_audio, model_size=model_size)
    else:
        asr_segments = []
        engine_used = "acoustic_energy_offline_fallback"

    asr_words = _flatten_asr_words(asr_segments, dialect=dialect)
    line_matches = _match_poem_lines_to_asr(entries, asr_words)

    dropped_lines = []
    makharij_warnings = []
    outro_hallucinations = []
    ear_defects = []
    lyric_repair_windows = []

    n_lines = max(1, len(entries))
    active_span = max(1.0, dur_sec * 0.88)
    last_matched_end = 0.0

    for idx, (entry, match) in enumerate(zip(entries, line_matches)):
        est_start = round(min(dur_sec - 1.0, (0.06 * dur_sec) + (idx / float(n_lines)) * active_span), 3)
        est_end = round(min(dur_sec, est_start + max(10.0, active_span / float(n_lines))), 3)
        m_words = match["matched_words"]
        if m_words:
            last_matched_end = max(last_matched_end, float(m_words[-1]["end"]))
        if asr_words and match["ratio"] < 0.38:
            w_start = max(0.0, round(est_start - 1.0, 2))
            w_end = min(round(dur_sec, 2), max(w_start + 10.0, round(est_end, 2)))
            dropped_lines.append(
                {
                    "line_index": idx + 1,
                    "section": entry["section"],
                    "expected_lyric": entry["text_tashkeel"],
                    "match_ratio": match["ratio"],
                    "estimated_start_sec": w_start,
                    "estimated_end_sec": w_end,
                }
            )
            ear_defects.append(
                {
                    "type": "dropped_line",
                    "section_name": entry["section"],
                    "start_sec": w_start,
                    "end_sec": w_end,
                    "old_lyric": "",
                    "new_lyric": entry["text_tashkeel"],
                }
            )
            lyric_repair_windows.append(
                {
                    "section_name": entry["section"],
                    "start_sec": w_start,
                    "end_sec": w_end,
                    "old_lyric": "",
                    "new_lyric": entry["text_tashkeel"],
                    "reason": "dropped_line",
                }
            )
        elif match["token_mismatches"]:
            t0 = max(0.0, round(float(m_words[0]["start"]) - 1.0, 2)) if m_words else est_start
            t1 = min(round(dur_sec, 2), max(t0 + 10.0, round(float(m_words[-1]["end"]) + 1.5, 2))) if m_words else est_end
            heard_line = " ".join(w["raw"] for w in m_words)
            makharij_warnings.append(
                {
                    "line_index": idx + 1,
                    "section": entry["section"],
                    "expected_lyric": entry["text_tashkeel"],
                    "heard_lyric": heard_line,
                    "mismatches": match["token_mismatches"],
                    "start_sec": t0,
                    "end_sec": t1,
                }
            )
            ear_defects.append(
                {
                    "type": "mispronounced_word",
                    "section_name": entry["section"],
                    "start_sec": t0,
                    "end_sec": t1,
                    "old_lyric": heard_line,
                    "new_lyric": entry["text_tashkeel"],
                }
            )
            lyric_repair_windows.append(
                {
                    "section_name": entry["section"],
                    "start_sec": t0,
                    "end_sec": t1,
                    "old_lyric": heard_line,
                    "new_lyric": entry["text_tashkeel"],
                    "reason": "makharij_mismatch",
                }
            )

    # Detect [Outro] tail hallucinated lexical words occurring after final matched poem line or in tail 12%
    poem_vocab = {tok for e in entries for tok in e["norm_tokens"]}
    outro_boundary = max(last_matched_end + 0.8, dur_sec * 0.86)
    tail_halluc_words = [
        w for w in asr_words
        if float(w["start"]) >= outro_boundary and w["norm"] not in poem_vocab and len(w["norm"]) >= 2
    ]
    if tail_halluc_words:
        h_start = max(0.0, round(min(w["start"] for w in tail_halluc_words) - 1.5, 2))
        h_end = round(max(dur_sec, h_start + 10.0), 2)
        h_text = " ".join(w["raw"] for w in tail_halluc_words)
        outro_hallucinations.append(
            {
                "start_sec": h_start,
                "end_sec": h_end,
                "hallucinated_text": h_text,
            }
        )
        ear_defects.append(
            {
                "type": "outro_hallucination",
                "section_name": "[Outro]",
                "start_sec": h_start,
                "end_sec": h_end,
                "old_lyric": h_text,
                "new_lyric": "ممممم",
            }
        )
        lyric_repair_windows.append(
            {
                "section_name": "[Outro]",
                "start_sec": h_start,
                "end_sec": h_end,
                "old_lyric": h_text,
                "new_lyric": "ممممم",
                "reason": "outro_hallucination",
            }
        )

    # Enforce strict Back-to-Front descending order & >= 10s window floor (NC92 / NC118)
    lyric_repair_windows.sort(key=lambda item: float(item["start_sec"]), reverse=True)
    matched_ratio_mean = (
        round(sum(m["ratio"] for m in line_matches) / float(len(line_matches)), 3)
        if line_matches
        else 0.0
    )

    return {
        "skill_version": SKILL_VERSION,
        "audio_audited_read_only": os.path.abspath(target_audio),
        "dialect": dialect,
        "duration_sec": round(dur_sec, 3),
        "asr_engine": engine_used,
        "has_faster_whisper": HAS_FASTER_WHISPER,
        "has_torchaudio_mms_fa": HAS_TORCHAUDIO_MMS_FA,
        "expected_lines_count": len(entries),
        "recognized_words_count": len(asr_words),
        "mean_line_match_ratio": matched_ratio_mean,
        "dropped_lines": dropped_lines,
        "makharij_warnings": makharij_warnings,
        "outro_hallucinations": outro_hallucinations,
        "ear_defects": ear_defects,
        "lyric_repair_windows": lyric_repair_windows,
        "needs_lyric_inpaint": len(lyric_repair_windows) > 0,
        "back_to_front_ordered": True,
        "voiced_peak_dbfs": round(float(np.max(db_env)) if db_env.size else -60.0, 2),
    }


def _build_word_cues_within_span(text_tashkeel: str, t_start: float, t_end: float, matched_words: list = None) -> list:
    """Emit monotonic non-overlapping word-level cues strictly inside [t_start, t_end]."""
    raw_tokens = [tok for tok in re.split(r"\s+", text_tashkeel.replace("..", " ").strip()) if tok]
    if not raw_tokens:
        return []
    span = max(0.08, float(t_end) - float(t_start))
    if matched_words and len(matched_words) == len(raw_tokens):
        cues = []
        cursor = float(t_start)
        for idx, (tok, mw) in enumerate(zip(raw_tokens, matched_words)):
            w0 = max(cursor, min(float(t_end) - 0.02, float(mw["start"])))
            w1 = float(t_end) if idx == len(raw_tokens) - 1 else max(w0 + 0.04, min(float(t_end), float(mw["end"])))
            cues.append({"word": tok, "start_sec": round(w0, 3), "end_sec": round(w1, 3)})
            cursor = w1
        return cues

    weights = [max(1.0, float(len(re.sub(r"[\u064B-\u065F\u0670]", "", tok)))) for tok in raw_tokens]
    w_sum = sum(weights) or 1.0
    cues = []
    cursor = float(t_start)
    for idx, (tok, wt) in enumerate(zip(raw_tokens, weights)):
        dur = span * (wt / w_sum)
        w1 = float(t_end) if idx == len(raw_tokens) - 1 else min(float(t_end), cursor + dur)
        cues.append({"word": tok, "start_sec": round(cursor, 3), "end_sec": round(max(cursor + 0.02, w1), 3)})
        cursor = w1
    return cues


def _detect_voiced_islands(db_env: np.ndarray, hop_sec: float, min_valley_sec: float = 0.16) -> list:
    """Detect active voiced phrase islands separated by breath valleys (<= -42 dBFS or local drop)."""
    if db_env.size < 4:
        return []
    peak_db = float(np.percentile(db_env, 95))
    thresh_db = max(-42.0, peak_db - 22.0)
    voiced = db_env >= thresh_db
    min_gap_frames = max(2, int(round(min_valley_sec / max(hop_sec, 1e-4))))

    # Bridge micro-dips shorter than min_valley_sec
    bridged = voiced.copy()
    gap_start = None
    for idx, flag in enumerate(voiced):
        if not flag and gap_start is None:
            gap_start = idx
        elif flag and gap_start is not None:
            if (idx - gap_start) < min_gap_frames:
                bridged[gap_start:idx] = True
            gap_start = None

    islands = []
    i_on = None
    for idx, flag in enumerate(bridged):
        if flag and i_on is None:
            i_on = idx
        elif not flag and i_on is not None:
            if (idx - i_on) >= 4:
                islands.append((round(i_on * hop_sec, 3), round(idx * hop_sec, 3)))
            i_on = None
    if i_on is not None and (len(bridged) - i_on) >= 4:
        islands.append((round(i_on * hop_sec, 3), round(len(bridged) * hop_sec, 3)))
    return islands


def align_lyrics_to_audio_acoustically(
    wav_path: str = None,
    poem_text: str = "",
    vocals_stem_path: str = None,
    dialect: str = "iraqi",
    bpm: float = None,
    total_duration_sec: float = None,
    enable_neural_asr: bool = True,
    mock_asr_segments: list = None,
) -> dict:
    """3-Tier Hybrid Singing Forced Aligner: Neural ASR + Melisma Hold -> Acoustic Breath-Valley -> Prosodic (NC119)."""
    entries = _parse_poem_lines_for_alignment(poem_text, dialect=dialect, bpm=bpm)
    target_audio = vocals_stem_path if (vocals_stem_path and os.path.isfile(vocals_stem_path)) else wav_path

    if target_audio and os.path.isfile(target_audio):
        db_env, hop_sec, dur_sec = _compute_vocal_rms_envelope(target_audio)
    elif total_duration_sec is not None and float(total_duration_sec) > 0.0:
        db_env, hop_sec, dur_sec = np.array([], dtype=np.float64), 0.020, float(total_duration_sec)
    else:
        bpm_factor = 60.0 / max(45.0, float(bpm or 60.0))
        db_env, hop_sec, dur_sec = (
            np.array([], dtype=np.float64),
            0.020,
            max(12.0, sum(e["weight"] * 0.48 * bpm_factor for e in entries) + 6.0),
        )

    # Tier 1: Neural ASR word anchor + Melisma Voiced-Hold Extension
    asr_segments = []
    alignment_mode = "prosodic_pre_audio_fallback"
    if mock_asr_segments is not None:
        asr_segments = list(mock_asr_segments)
    elif target_audio and os.path.isfile(target_audio) and enable_neural_asr and dur_sec >= 5.0 and HAS_FASTER_WHISPER:
        asr_segments, _ = _run_whisper_on_audio(target_audio, model_size="small")

    asr_words = _flatten_asr_words(asr_segments, dialect=dialect)
    line_matches = _match_poem_lines_to_asr(entries, asr_words) if asr_words else []
    anchored_count = sum(1 for m in line_matches if m["matched_words"])

    intro_pad = min(4.0, 0.10 * dur_sec)
    outro_pad = min(4.0, 0.10 * dur_sec)
    islands = _detect_voiced_islands(db_env, hop_sec) if db_env.size > 0 else []

    if anchored_count > 0 and db_env.size > 0:
        alignment_mode = "neural_whisper_melisma_locked"
        first_anchor = min(float(m["matched_words"][0]["start"]) for m in line_matches if m["matched_words"])
        intro_pad = round(max(0.0, min(intro_pad, first_anchor)), 3)
    elif len(islands) >= 2:
        alignment_mode = "acoustic_breath_valley_dtw"
        intro_pad = round(max(0.0, min(islands[0][0], dur_sec * 0.25)), 3)
        outro_pad = round(max(0.0, min(dur_sec - islands[-1][1], dur_sec * 0.25)), 3)
    elif target_audio and os.path.isfile(target_audio):
        alignment_mode = "acoustic_envelope_proportional"

    cues = [
        {
            "index": 1,
            "section": "[Intro]",
            "start_sec": 0.0,
            "end_sec": round(intro_pad, 3),
            "text_tashkeel": "[Intro]",
            "text_with_pauses": "[Intro] [pause: 0.8s]",
            "pause_markers": ["[pause: 0.8s]"],
            "syllable_count": 0,
            "word_cues": [],
        }
    ]

    active_start = intro_pad
    active_end = max(active_start + 0.5, dur_sec - outro_pad)
    total_weight = sum(e["weight"] for e in entries) or 1.0
    cursor = active_start
    prev_sec = "[Intro]"

    for idx, entry in enumerate(entries):
        match = line_matches[idx] if idx < len(line_matches) else {"matched_words": []}
        m_words = match.get("matched_words") or []
        sec_gap = 0.8 if prev_sec not in ("[Intro]", entry["section"]) else 0.0
        prop_dur = (entry["weight"] / total_weight) * (active_end - active_start)

        if m_words and db_env.size > 0:
            next_anchor = active_end
            for nxt_m in line_matches[idx + 1 :]:
                if nxt_m.get("matched_words"):
                    next_anchor = max(float(m_words[-1]["end"]) + 0.05, float(nxt_m["matched_words"][0]["start"]) - 0.08)
                    break
            t_start = max(cursor, float(m_words[0]["start"]))
            t_end = _extend_melisma_hold_sec(db_env, hop_sec, float(m_words[-1]["end"]), next_anchor)
        elif alignment_mode == "acoustic_breath_valley_dtw" and islands:
            isl_idx = min(len(islands) - 1, int(round((idx / float(max(1, len(entries) - 1))) * (len(islands) - 1)))) if len(entries) > 1 else 0
            isl_s, isl_e = islands[isl_idx]
            t_start = max(cursor, min(active_end - 0.15, isl_s if isl_s >= cursor else cursor + min(sec_gap, 0.2 * prop_dur)))
            t_end = min(active_end, max(t_start + 0.25, isl_e if (isl_e > t_start and idx == len(entries) - 1) else cursor + prop_dur))
        else:
            t_start = min(active_end, cursor + min(sec_gap, 0.25 * prop_dur))
            t_end = min(active_end, cursor + prop_dur)

        if t_end <= t_start:
            t_end = min(dur_sec, t_start + 0.25)

        p_tags = list(entry["pause_markers"])
        if sec_gap > 0.0:
            p_tags.append("[pause: 0.8s]")
        w_cues = _build_word_cues_within_span(entry["text_tashkeel"], t_start, t_end, matched_words=m_words)
        cues.append(
            {
                "index": len(cues) + 1,
                "section": entry["section"],
                "start_sec": round(t_start, 3),
                "end_sec": round(t_end, 3),
                "text_tashkeel": entry["text_tashkeel"],
                "text_with_pauses": entry["text_with_pauses"],
                "pause_markers": p_tags,
                "syllable_count": entry["syllable_count"],
                "word_cues": w_cues,
            }
        )
        cursor = max(cursor + prop_dur, t_end) if not m_words else t_end
        prev_sec = entry["section"]

    outro_start = round(max(cues[-1]["end_sec"], 0.0, dur_sec - outro_pad), 3)
    outro_start = min(outro_start, round(dur_sec, 3))
    cues.append(
        {
            "index": len(cues) + 1,
            "section": "[Outro]",
            "start_sec": outro_start,
            "end_sec": round(dur_sec, 3),
            "text_tashkeel": "[Outro]",
            "text_with_pauses": "[Outro] [pause: 0.8s]",
            "pause_markers": ["[pause: 0.8s]"],
            "syllable_count": 0,
            "word_cues": [],
        }
    )

    return {
        "skill_version": SKILL_VERSION,
        "alignment_mode": alignment_mode,
        "total_duration_sec": round(dur_sec, 3),
        "voiced_islands_detected": len(islands),
        "neural_anchored_lines": int(anchored_count),
        "has_faster_whisper": HAS_FASTER_WHISPER,
        "has_torchaudio_mms_fa": HAS_TORCHAUDIO_MMS_FA,
        "cues": cues,
    }


__all__ = [
    "HAS_FASTER_WHISPER",
    "HAS_TORCHAUDIO_MMS_FA",
    "align_lyrics_to_audio_acoustically",
    "audit_sung_lyrics_asr_and_makharij",
    "normalize_arabic_for_sung_alignment",
]
