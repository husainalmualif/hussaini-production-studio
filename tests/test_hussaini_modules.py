#!/usr/bin/env python3
# pylint: disable=too-many-lines
"""Refactored Unit, Integration, Quality Sovereignty & Privacy Test Suite for Hussaini Production Studio (V83.0 HUSSEINI-MASTERY-ARCHITECTURE)."""

import base64
import importlib
import importlib.util
import inspect
import io
import json
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import types
import urllib.request
import wave

import numpy as np
import pytest

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts import dsp_mastering as dm  # noqa: E402  pylint: disable=wrong-import-position
from scripts import hussaini_dsp_montage as hds  # noqa: E402  pylint: disable=wrong-import-position
from scripts import loopcraft_bridge as lcb  # noqa: E402  pylint: disable=wrong-import-position
from scripts import lyria4_contracts as l4c  # noqa: E402  pylint: disable=wrong-import-position
from scripts import sacred_genres as sg  # noqa: E402  pylint: disable=wrong-import-position
from scripts import six_pillar_evaluator as spe  # noqa: E402  pylint: disable=wrong-import-position
from scripts import soundcraft_bridge as scb  # noqa: E402  pylint: disable=wrong-import-position
from scripts import surgical_rescue_router as srr  # noqa: E402  pylint: disable=wrong-import-position


def _write_pcm16_wav(path, sr, data):
    """Write mono or stereo float64 [-1, 1] signal to 16-bit PCM WAV using stdlib wave."""
    arr = np.asarray(data, dtype=np.float64)
    chans = 1 if arr.ndim == 1 else int(arr.shape[1])
    pcm = np.clip(np.round(arr * 32767.0), -32768, 32767).astype("<i2")
    with wave.open(str(path), "wb") as wf:  # pylint: disable=no-member
        wf.setnchannels(chans)  # pylint: disable=no-member
        wf.setsampwidth(2)  # pylint: disable=no-member
        wf.setframerate(int(sr))  # pylint: disable=no-member
        wf.writeframes(pcm.tobytes())  # pylint: disable=no-member


def _write_24bit_wav(path, sr, mono):
    """Write mono float64 [-1, 1] signal to 24-bit PCM RIFF WAV."""
    scaled = np.clip(np.round(np.asarray(mono, dtype=np.float64) * 8388607.0), -8388608, 8388607).astype("<i4")
    raw = scaled.view(np.uint8).reshape(-1, 4)[:, :3].tobytes()
    fmt = struct.pack("<HHIIHH", 1, 1, int(sr), int(sr) * 3, 3, 24)
    with open(path, "wb") as fh:
        fh.write(b"RIFF" + struct.pack("<I", 36 + len(raw)) + b"WAVEfmt " + struct.pack("<I", 16) + fmt)
        fh.write(b"data" + struct.pack("<I", len(raw)) + raw)


def _write_float32_wav(path, sr, stereo):
    """Write stereo float32 IEEE RIFF WAV."""
    arr = np.asarray(stereo, dtype="<f4")
    chans = 1 if arr.ndim == 1 else int(arr.shape[1])
    raw = arr.tobytes()
    fmt = struct.pack("<HHIIHH", 3, chans, int(sr), int(sr) * chans * 4, chans * 4, 32)
    with open(path, "wb") as fh:
        fh.write(b"RIFF" + struct.pack("<I", 36 + len(raw)) + b"WAVEfmt " + struct.pack("<I", 16) + fmt)
        fh.write(b"data" + struct.pack("<I", len(raw)) + raw)


def _wav_bytes_48k(dur_sec=4.0, sr=48000):
    """Build valid 48 kHz stereo PCM16 WAV bytes in memory."""
    t = np.arange(int(round(dur_sec * sr)), dtype=np.float64) / float(sr)
    sig = 0.25 * np.sin(2.0 * np.pi * 146.83 * t)
    buf = io.BytesIO()
    pcm = np.clip(np.round(np.column_stack((sig, sig)) * 32767.0), -32768, 32767).astype("<i2")
    with wave.open(buf, "wb") as wf:  # pylint: disable=no-member
        wf.setnchannels(2)  # pylint: disable=no-member
        wf.setsampwidth(2)  # pylint: disable=no-member
        wf.setframerate(int(sr))  # pylint: disable=no-member
        wf.writeframes(pcm.tobytes())  # pylint: disable=no-member
    return buf.getvalue()


def _synth_chest_latm_bed(n_samp, sr, bpm=58.0):
    """Synthesize soft-attack bare-palm <220 Hz sub-chest Latm heartbeat bed."""
    bed = np.zeros(n_samp, dtype=np.float64)
    period = 60.0 / float(bpm)
    hit_len = int(0.22 * sr)
    ht = np.arange(hit_len, dtype=np.float64) / float(sr)
    pitch = 78.0 * np.exp(-ht * 18.0) + 52.0
    phase = 2.0 * np.pi * np.cumsum(pitch) / float(sr)
    amp = (1.0 - np.exp(-ht * 140.0)) * np.exp(-ht * 14.5)
    thud = dm.butter_filter(np.sin(phase) * amp, 220.0, sr, btype="low", order=3)
    t_cur = 0.25
    while t_cur + 0.12 < n_samp / float(sr):
        i0 = int(round(t_cur * sr))
        i1 = min(n_samp, i0 + hit_len)
        bed[i0:i1] += 0.55 * thud[: i1 - i0]
        t_cur += period
    return bed


def _synth_24edo_vocal(n_samp, sr, with_qt=True):
    """Synthesize stable centered Baritone vocal melody with 24-EDO quarter-tone resolution at 48 kHz."""
    t = np.arange(n_samp, dtype=np.float64) / float(sr)
    notes = [146.83, 322.30, 174.61, 146.83] if with_qt else [146.83, 164.81, 174.61, 146.83]
    seg_len = max(1, n_samp // len(notes))
    sig = np.zeros(n_samp, dtype=np.float64)
    for idx, f0 in enumerate(notes):
        s0 = idx * seg_len
        s1 = n_samp if idx == len(notes) - 1 else (idx + 1) * seg_len
        ts = t[s0:s1]
        env = np.sin(np.pi * np.linspace(0.0, 1.0, s1 - s0)) ** 0.35
        k_formant = max(1, int(round(2900.0 / f0)))
        tone = (
            0.65 * np.sin(2.0 * np.pi * f0 * ts)
            + 0.22 * np.sin(2.0 * np.pi * 2.0 * f0 * ts)
            + 0.10 * np.sin(2.0 * np.pi * 3.0 * f0 * ts)
            + 0.015 * np.sin(2.0 * np.pi * (k_formant * f0) * ts)
        )
        sig[s0:s1] = 0.35 * env * tone
    return sig


def _synth_pop_snare_backbeat(n_samp, sr, bpm=60.0):
    """Synthesize sharp high-periodicity pop snare backbeat (2.5-6 kHz wire + 230 Hz body)."""
    rng = np.random.default_rng(42)
    bed = np.zeros(n_samp, dtype=np.float64)
    period = 60.0 / float(bpm)
    hit_len = int(0.14 * sr)
    ht = np.arange(hit_len, dtype=np.float64) / float(sr)
    t_cur = 0.50
    while t_cur + 0.15 < n_samp / float(sr):
        noise = dm.butter_filter(rng.normal(0.0, 1.0, hit_len), [2400.0, 6800.0], sr, btype="band", order=3)
        body = np.sin(2.0 * np.pi * 230.0 * ht) * np.exp(-ht * 24.0)
        snare = (0.65 * noise * np.exp(-ht * 22.0)) + (0.45 * body)
        i0 = int(round(t_cur * sr))
        i1 = min(n_samp, i0 + hit_len)
        bed[i0:i1] += 0.55 * snare[: i1 - i0]
        t_cur += period
    return bed


def _synth_rigid_piano_notes(n_samp, sr, interval_sec=1.2):
    """Synthesize rigid 12-TET piano hammer notes with zero vibrato & exponential decay."""
    bed = np.zeros(n_samp, dtype=np.float64)
    dur_n = int(0.45 * sr)
    ht = np.arange(dur_n, dtype=np.float64) / float(sr)
    freqs = [440.0, 523.25, 659.25, 587.33]
    t_cur = 0.30
    idx_f = 0
    while t_cur + 0.45 < n_samp / float(sr):
        f0 = freqs[idx_f % len(freqs)]
        note = np.exp(-ht * 8.5) * (
            0.70 * np.sin(2.0 * np.pi * f0 * ht) + 0.25 * np.sin(2.0 * np.pi * 2.0 * f0 * ht)
        )
        i0 = int(round(t_cur * sr))
        i1 = min(n_samp, i0 + dur_n)
        bed[i0:i1] += 0.42 * note[: i1 - i0]
        t_cur += interval_sec
        idx_f += 1
    return bed


class _FakeHttpResponse:
    """Minimal urllib response context manager stub for offline REST contract tests."""

    def __init__(self, payload):
        self._raw = json.dumps(payload).encode("utf-8")

    def read(self):
        """Return serialized JSON bytes."""
        return self._raw

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False


def test_r1_skill_discovery_tree_and_constitution():
    """R1: Validate SKILL.md UTF-8/LF/YAML frontmatter, VERSION lock, constitution schema & consolidated modules."""
    ver_text = (ROOT_DIR / "VERSION").read_text(encoding="utf-8").strip()
    assert ver_text == "V87.0 HUSSEINI-AUTHENTIC-MAJLIS-RECONSTRUCTION"
    assert hds.SKILL_VERSION == ver_text
    assert hds.get_skill_version() == ver_text

    skill_raw = (ROOT_DIR / "SKILL.md").read_bytes()
    assert not skill_raw.startswith(b"\xef\xbb\xbf"), "SKILL.md must not contain UTF-8 BOM"
    assert b"\r\n" not in skill_raw, "SKILL.md must use LF line endings only"
    assert len(skill_raw) <= 10500, f"SKILL.md exceeds 10500 bytes: {len(skill_raw)}"

    skill_txt = skill_raw.decode("utf-8")
    fm_match = re.match(r"^---\n(.*?)\n---\n", skill_txt, re.S)
    assert fm_match is not None, "SKILL.md missing valid YAML frontmatter"
    fm_body = fm_match.group(1)
    assert "name: hussaini-production-studio" in fm_body
    assert "description: >-" in fm_body
    desc_text = " ".join(ln.strip() for ln in fm_body.split("description: >-")[1].splitlines() if ln.strip())
    assert 20 <= len(desc_text) <= 300
    assert not re.search(r"\b0[\s_-]*bpm\b", skill_txt, re.I)
    assert not re.search("lyria" + r"[-_ ]?3\.?5", skill_txt, re.I)

    const = hds.load_constitution()
    for req_key in (
        "protocol_metadata",
        "system_context_directive",
        "genre_profiles",
        "active_nc_laws",
        "retracted_nc_laws",
        "corpus_index_path",
        "qc_matrix",
    ):
        assert req_key in const, f"Missing constitution key: {req_key}"

    meta = const["protocol_metadata"]
    assert meta["protocol_name"] == "Hussaini_Lyria4_Studio_OS"
    assert meta["skill_version"] == ver_text
    assert meta["target_engine"] == "lyria-4"
    assert meta["api_version"] == "v1beta"
    assert meta["target_sample_rate_hz"] == 48000
    assert set(const["genre_profiles"].keys()) >= {
        "latmiya_traditional_majlis",
        "latmiya_modern_studio",
        "nai_rubato",
        "tawashih_ibtihalat_muwashah",
        "nasheed_accompanied",
        "nasheed_acapella",
    }

    expected_modules = (
        "01_lyria4_api_and_stem_coproduction.md",
        "02_five_sacred_genres_and_waqar_laws.md",
        "03_arabic_makharij_dialects_and_065x_locks.md",
        "04_atwar_maqamat_and_nai_rubato_forms.md",
        "05_dsp_48khz_mastering_and_6pillar_qa.md",
        "06_husseini_4layer_ontology_and_8stage_mix.md",
    )
    for mod_name in expected_modules:
        assert (ROOT_DIR / "references" / "modules" / mod_name).is_file()

    removed_legacy = (
        ROOT_DIR / "references" / "hussaini_os_v50_0_constitution.json",
        ROOT_DIR / "references" / "modules" / "experimental_ab_evaluation_and_human_review.md",
        ROOT_DIR / "references" / "modules" / "module_40_41_43_phonetics_and_dialects.md",
        ROOT_DIR / "references" / "modules" / "module_77_v63_flow_music_two_layer_json_5band_spectrum_and_hybrid_stem_mastering.md",
        ROOT_DIR / "references" / "modules" / "module_78_v64_iraqi_ground_truth_cadence_maqam_orthoepy_and_exp36_repair.md",
        ROOT_DIR / "references" / "modules" / "module_80_v66_iraqi_makharij_precision_chest_latm_and_stereo_studio_mastering.md",
        ROOT_DIR / "references" / "modules" / "module_81_v67_postmortem_retraction_anti_inversion_axis1_sovereignty_and_word_final_vowel_ban.md",
    )
    for old_path in removed_legacy:
        assert not old_path.exists(), f"Legacy file should be removed: {old_path}"
    assert not list((ROOT_DIR / "references" / "modules").glob("module_*.md"))


def test_r2_lyria4_contracts_interactions_and_generate_content_rest(tmp_path, monkeypatch):
    """R2: Verify official Lyria 4 Interactions + generateContent REST contracts (no responseModalities)."""
    assert hds.LYRIA4_MODEL_ID == "lyria-4"
    assert hds.LYRIA4_API_VERSION == "v1beta"
    assert hds.LYRIA4_API_REVISION == "2026-05-20"
    assert hds.LYRIA4_MIN_TIMEOUT_MS >= 300000

    guide_wav = tmp_path / "guide_4s_48k.wav"
    res_g = hds.export_lyria4_instrumental_guide_stem(
        str(guide_wav), maqam="kurd", genre="latmiya", style="modern_studio", bpm=60, duration_sec=4.0
    )
    assert res_g["sample_rate_hz"] == 48000
    assert res_g["contains_human_vocals"] is False
    assert res_g["gemini_api_lyria4_upload_safe"] is True
    assert hds.validate_instrumental_audio_reference(str(guide_wav))["valid_window"] is True

    short_wav = tmp_path / "too_short.wav"
    _write_pcm16_wav(short_wav, 48000, np.zeros(48000, dtype=np.float64))
    with pytest.raises(ValueError):
        hds.validate_instrumental_audio_reference(str(short_wav))
    with pytest.raises(FileNotFoundError):
        hds.validate_instrumental_audio_reference(str(tmp_path / "missing.wav"))

    payloads = hds.build_lyria4_dual_api_payloads(
        sound_prompt="لطمية حسينية وقورة على مقام الكرد بسرعة 60 BPM",
        lyrics_text="[Chorus]\nيا حسين بضمايرنا",
        target_duration_str="02:50",
        guide_stem_wav_path=str(guide_wav),
    )
    inter = payloads["interactions_api"]
    assert inter["endpoint"] == "https://generativelanguage.googleapis.com/v1beta/interactions"
    assert inter["headers"]["Api-Revision"] == "2026-05-20"
    assert inter["body"]["model"] == "lyria-4"
    assert inter["body"]["store"] is True
    assert inter["body"]["response_format"] == {"type": "audio", "mime_type": "audio/wav"}
    assert "<BASE64_" not in inter["body_with_inline_48khz_guide_stem"]["input"][1]["data"]
    hds.validate_lyria4_request_payload(inter["body"])
    hds.validate_lyria4_request_payload(inter["body_with_inline_48khz_guide_stem"])

    gc_api = payloads["generate_content_api"]
    assert gc_api["endpoint"] == "https://generativelanguage.googleapis.com/v1beta/models/lyria-4:generateContent"
    assert gc_api["body_rest_wav"]["generationConfig"] == {
        "responseFormat": {"audio": {"mimeType": "AUDIO_WAV"}}
    }
    hds.validate_lyria4_request_payload(gc_api["body_rest_wav"])
    hds.validate_lyria4_request_payload(gc_api["body_with_inline_48khz_guide_stem"])

    serialized_all = json.dumps(payloads, ensure_ascii=False)
    assert ("response" + "Modalities") not in serialized_all
    assert ("response_" + "modalities") not in serialized_all
    assert not re.search(r"(?i)\b0\s*bpm\b", serialized_all)

    for bad_payload in (
        {"model": "lyria-4", "generationConfig": {"response" + "Modalities": ["AUDIO", "TEXT"]}},
        {"model": "lyria-4", "system_instruction": "x"},
        {"model": "lyria-4", "thinking_config": {"thinking_budget": 128}},
        {"model": "lyria-" + "3.5", "input": "test"},
        {"model": "lyria-4", "input": "free 0 " + "BPM recitative"},
        {"model": "lyria-4", "response_format": {"mime_type": "audio/l16"}},
    ):
        with pytest.raises(ValueError):
            hds.validate_lyria4_request_payload(bad_payload)

    wav_b = _wav_bytes_48k(dur_sec=4.0, sr=48000)
    assert abs(hds.build_wav_bytes_duration_check(wav_b) - 4.0) < 0.02
    b64_wav = base64.b64encode(wav_b).decode("ascii")

    inter_resp = {
        "id": "int_test_01",
        "steps": [
            {
                "type": "model_output",
                "content": [
                    {"type": "text", "text": "[Chorus]\nيا حسين"},
                    {"type": "audio", "mime_type": "audio/wav", "data": b64_wav},
                ],
            }
        ],
        "usage": {"total_output_tokens": 0},
    }
    ext_inter = hds.extract_wav_from_lyria4_response(inter_resp, str(tmp_path / "extracted_inter.wav"))
    assert ext_inter["diagnosis"]["api_mode"] == "interactions"
    assert ext_inter["diagnosis"]["has_audio"] is True
    assert ext_inter["diagnosis"]["billed_usd"] == 0.10
    assert (tmp_path / "extracted_inter.wav").is_file()

    gc_resp = {
        "candidates": [
            {
                "content": {
                    "parts": [
                        {"text": "Song Plan"},
                        {
                            "inlineData": {"mimeType": "audio/wav", "data": b64_wav},
                            "thoughtSignature": "sig_abc_123",
                        },
                    ]
                }
            }
        ]
    }
    ext_gc = hds.extract_wav_from_lyria4_response(gc_resp, str(tmp_path / "extracted_gc.wav"))
    assert ext_gc["diagnosis"]["api_mode"] == "generate_content"
    assert ext_gc["diagnosis"]["has_thought_signature_for_multiturn"] is True
    assert ext_gc["thought_signature"] == "sig_abc_123"

    blocked = hds.diagnose_lyria_api_response({"error": {"code": "prohibited_content", "message": "vocal upload"}})
    assert blocked["is_blocked"] is True
    assert blocked["billed_usd"] == 0.00
    gc_blocked = hds.diagnose_lyria_api_response({"promptFeedback": {"blockReason": "PROHIBITED_CONTENT"}})
    assert gc_blocked["block_code"] == "PROHIBITED_CONTENT"
    assert gc_blocked["billed_usd"] == 0.00

    cost = hds.estimate_lyria4_production_cost(initial_generations=1, edit_turns=2)
    assert cost["model"] == "lyria-4"
    assert cost["estimated_total_usd"] == 0.30
    with pytest.raises(ValueError):
        hds.estimate_lyria4_production_cost(1, 0, model="lyria-4-" + "fast")

    edit_rem = hds.plan_lyria4_edit("int_01", "stem_remove", target_stem="drum kit, snare, and strings")
    assert edit_rem["single_stem_per_turn_rule_enforced"] is True
    assert "drum kit" in edit_rem["prompt_delta"].lower()
    assert ("response" + "Modalities") not in json.dumps(edit_rem)
    assert hds.plan_lyria4_edit("int_01", "stem_isolate")["edit_action"] == "stem_isolate"
    assert hds.plan_lyria4_edit("int_01", "stem_swap", bpm=60)["edit_action"] == "stem_swap"
    assert hds.plan_lyria4_edit("int_01", "stem_add")["edit_action"] == "stem_add"

    edit_short = hds.plan_lyria4_edit("int_01", "lyric_inpaint", start_sec=50, end_sec=55, new_lyric="سطر مصحح")
    assert edit_short["warnings"]
    edit_long = hds.plan_lyria4_edit("int_01", "lyric_inpaint", start_sec=40, end_sec=54, section_name="[Bridge]", old_lyric="قديما", new_lyric="جديدا")
    assert not edit_long["warnings"]
    assert hds.plan_lyria4_edit("int_01", "outpaint_prepend", duration_delta_sec=12)["edit_action"] == "outpaint_prepend"
    assert hds.plan_lyria4_edit("int_01", "outpaint_insert", duration_delta_sec=18, new_lyric="نعي")["edit_action"] == "outpaint_insert"
    assert hds.plan_lyria4_edit("int_01", "outpaint_extend", duration_delta_sec=30, new_lyric="خاتمة")["edit_action"] == "outpaint_extend"

    monkeypatch.setattr(urllib.request, "urlopen", lambda req, timeout=300: _FakeHttpResponse(inter_resp))
    assert l4c.call_lyria4_interactions_api("prompt", api_key="test_key", guide_stem_wav_path=str(guide_wav))["id"] == "int_test_01"
    monkeypatch.setattr(urllib.request, "urlopen", lambda req, timeout=300: _FakeHttpResponse(gc_resp))
    assert l4c.call_lyria4_generate_content_api(
        "prompt", api_key="test_key", guide_stem_wav_path=str(guide_wav), previous_audio_b64=b64_wav, thought_signature="sig_1"
    )["candidates"]


def test_r2_legacy_model_removal_dual_imports_and_48khz_defaults():
    """R2: Confirm removed legacy functions/CLI flags, dual-mode imports & 48 kHz defaults."""
    removed_symbols = (
        "build_flowmusic_json_preconditioning",
        "build_stage_orchestration_json",
        "build_v58_combined_muwashah_json",
        "build_remix_replace_inpainting_plan",
        "plan_chained_surgical_replace_v63",
        "build_multipart_json_and_compose_package_v65",
        "build_v73_dual_style_creative_prompts",
        "format_clean_lyrics_for_" + "lyria" + "35",
        "load_v48_5_constitution",
        "MASTER_SOUND_PROMPTS_V48_5",
        "build_vocal_genre_profile",
        "enforce_collective_estehlal_parentheses",
        "audit_legendary_latmiya_pillars",
        "build_lyria4_genre_prompt",
    )
    for sym in removed_symbols:
        assert not hasattr(hds, sym), f"Removed legacy symbol still exposed on hds: {sym}"
        assert not hasattr(sg, sym), f"Removed legacy symbol still in sacred_genres: {sym}"

    removed_flags = (
        ["--compile-clean-" + "lyria", "x"],
        ["--build-stage-json", "x"],
        ["--build-muwashah-json", "x"],
        ["--plan-replace", "id", "1", "12", "a", "b"],
        ["--plan-stages", "x"],
        ["--check-maqam-ref", "saba"],
        ["--plan-v63-workflow", "x"],
        ["--plan-chained-replace", "id", "1-12:a->b"],
        ["--build-multipart-package", "x"],
        ["--lyria-model", "lyria-4"],
        ["--enforce-estehlal", "x"],
    )
    for argv in removed_flags:
        with pytest.raises(SystemExit):
            hds.parse_args(argv)

    for cwd in (ROOT_DIR, ROOT_DIR / "scripts"):
        proc = subprocess.run(
            [sys.executable, str(ROOT_DIR / "scripts" / "hussaini_dsp_montage.py"), "--version"],
            cwd=str(cwd),
            capture_output=True,
            text=True,
            check=True,
        )
        assert "V87.0 HUSSEINI-AUTHENTIC-MAJLIS-RECONSTRUCTION" in proc.stdout

    assert inspect.signature(hds.read_wav_any_depth).parameters["target_sr"].default == 48000
    decode_fn = getattr(dm, "_decode_audio_with_ffmpeg")
    assert inspect.signature(decode_fn).parameters["target_sr"].default == 48000
    assert inspect.signature(hds.export_lyria4_instrumental_guide_stem).parameters["sample_rate"].default == 48000
    assert hds.parse_args([]).bpm is None


def test_r3_five_sacred_genres_calibration_and_nc96_zero_priming(tmp_path):
    """R3: Test all 5 Sacred Genres calibration, NC96 zero banned instrument tokens & 5 Nai validators."""
    latmiya_poem = "[المستهل]\nيا حسين بضمايرنا .. هواك أبد ما يغيب\n[النزلة 1]\nعلى الباب المأتم ضلوعي تنادي"

    trad = hds.build_omni_sacred_vocal_package(
        latmiya_poem, genre="latmiya", latmiya_style="traditional_majlis", dialect="iraqi"
    )
    assert trad["bpm"] == 58
    assert trad["nc96_zero_banned_instruments_verified"] is True
    assert "بدون موسيقى وبدون أي آلات عزف" in trad["primary_compose_ready"]["sound"]
    assert trad["step_0_preconditioning_prompt_ready"]["flow_music_custom_instructions_lock"] == hds.FLOWMUSIC_CUSTOM_INSTRUCTIONS_PURE_VOCAL_LOCK

    mod = hds.build_sacred_package(
        latmiya_poem, genre="latmiya", latmiya_style="modern_studio", dialect="iraqi"
    )
    assert mod["bpm"] == 60
    assert mod["nc96_zero_banned_instruments_verified"] is True
    assert "بدون موسيقى وبدون أي آلات عزف" not in mod["primary_compose_ready"]["sound"]
    assert "avoid upbeat dance grooves" in mod["primary_compose_ready"]["sound"]
    assert mod["step_0_preconditioning_prompt_ready"]["flow_music_custom_instructions_lock"] == hds.FLOWMUSIC_CUSTOM_INSTRUCTIONS_MODERN_STUDIO
    assert mod["step_0_preconditioning_prompt_ready"]["flow_music_custom_instructions_lock"] != hds.FLOWMUSIC_CUSTOM_INSTRUCTIONS_PURE_VOCAL_LOCK

    # Long (>28 line) poem triggers outpaint_extend_stages cleanly
    long_poem = "\n".join(
        ["[المستهل]", "يا حسين بضمايرنا", "[النزلة 1]"]
        + [f"سطر رقم {i} في حب الحسين" for i in range(1, 33)]
    )
    long_pkg = hds.build_omni_sacred_vocal_package(long_poem, genre="latmiya", latmiya_style="traditional_majlis")
    assert long_pkg["fits_single_5min_lyria4_pass"] is False
    assert long_pkg["outpaint_extend_stages"]

    # 3. Free-Meter Rubato Nai (5 validated forms incl. Faizi, >= 48s floor, zero '0 BPM')
    abud = "جفاني الدهر من بعدك يراعي\nوگلبي من الحزن شگگ يراعي\nتظن أنساك يا خويه يراعي\nوحگ دمعي فلا يهدأ شجيه"
    darmi = "يا خويه گوم اشوفك عالنهر عطشان\nضاع الخدر بعدك واحترگ صيوان"
    mimar = "يا دار وين احبابنا الطيبين\nراحوا وظلت وحشة الصيوانين\nبچيت عليهم بالدمع والعلين\nظليت وحدي ومهجتي عالجمر"
    zuhayri = (
        "يا من على التل تراقب بالحزن جمر سلام\n"
        "وشفت الحوافر تدوس بصدره ليل سلام\n"
        "لا تظن ينسى الكفيل المشرعة سلام\n"
        "والشمر صاعد على الصدر الشريف وجال\n"
        "واحنا بقلبنا ألم ما ينحمل يا رجال\n"
        "لو يطول ليل الحزن والدمع ظل سيال\n"
        "يبقى نداء الحسين يزلزل الدنيا سلام"
    )
    faizi = "عفتني بليل غربتنا وحيداً\nوشوفتني الأسى درباً مديداً\nتنوح الدار بعدك يا شهيداً\nفمن يحمي الخيام من العوادي"

    assert hds.validate_abudhiyah_jinas(abud)["is_valid_abudhiyah"] is True
    assert hds.validate_darmi_couplet(darmi)["is_valid_darmi"] is True
    assert hds.validate_mimar_stanza(mimar)["is_valid_mimar"] is True
    assert hds.validate_zuhayri_mawal(zuhayri)["is_valid_zuhayri"] is True
    faizi_res = hds.validate_faizi_stanza(faizi)
    assert faizi_res["is_valid_faizi"] is True
    assert faizi_res["hemistich_count"] == 4
    assert hds.validate_faizi_stanza("سطر واحد فقط")["is_valid_faizi"] is False

    nai_pkg = hds.build_omni_sacred_vocal_package(faizi, genre="nai", dialect="bahrani", maqam="saba")
    assert nai_pkg["detected_nai_meter"] == "faizi"
    assert nai_pkg["bpm"] is None
    assert nai_pkg["tempo_mode"] == "free_rubato"
    mm_n, ss_n = map(int, nai_pkg["target_duration"].split(":"))
    assert mm_n * 60 + ss_n >= 48
    assert not re.search(r'(?i)\b0\s*bpm\b|"bpm":\s*0\b|"global_bpm":\s*0\b', json.dumps(nai_pkg, ensure_ascii=False))

    nai_guide = hds.export_lyria4_instrumental_guide_stem(
        str(tmp_path / "nai_guide.wav"), maqam="saba", genre="nai", duration_sec=6.0
    )
    assert nai_guide["bpm"] is None
    assert nai_guide["tempo_mode"] == "free_rubato"
    assert nai_guide["chest_latm_hits_rendered"] == 0
    assert "0 BPM" not in nai_guide["lyria4_audio_reference_prompt"]

    # 4. Tawashih / Muwashah / Ibtihalat (Fusha [q] protection & Bitanah choir)
    taw_poem = "[المطلع]\nطَلَعَ البَدْرُ عَلَيْنَا مِنْ ثَنِيَّاتِ الوَدَاعْ\n[الدور]\nقَدْ سَرَى نُورُ القُلُوبِ فِي القُرَى"
    taw_pkg = hds.build_omni_sacred_vocal_package(taw_poem, genre="tawashih", dialect="fusha", maqam="hijaz")
    assert taw_pkg["nc66_fusha_qaf_firewall_active"] is True
    assert taw_pkg["fusha_orthoepy_audit"]["fusha_qaf_makhraj_protected"] is True
    assert "گ" not in taw_pkg["primary_compose_ready"]["lyrics"]
    assert "Bitanah" in json.dumps(taw_pkg["secondary_json_ready"], ensure_ascii=False)
    assert hds.audit_fusha_shadda_wasl_and_makharij("الگلب في القرى")["fusha_qaf_makhraj_protected"] is False

    ibt_pkg = hds.build_omni_sacred_vocal_package(
        "يَا قَابِلَ التَّوْبِ اغْفِرْ ذُنُوبَنَا", genre="ibtihalat", dialect="fusha", maqam="saba"
    )
    assert ibt_pkg["bpm"] is None and ibt_pkg["tempo_mode"] == "free_rubato"
    mm_i, ss_i = map(int, ibt_pkg["target_duration"].split(":"))
    assert mm_i * 60 + ss_i >= 48

    # 5. Islamic Nasheed (accompanied vs acapella) & celebratory genres: zero Latmiya bleed
    ns_poem = "[اللازمة]\nنُورُ الهُدَى عَمَّ المَدَى\n[المقطع]\nقُمْ بِالعَزْمِ نَبْنِي غَدَا"
    ns_acc = hds.build_omni_sacred_vocal_package(ns_poem, genre="nasheed", nasheed_style="accompanied", dialect="fusha")
    ns_aca = hds.build_omni_sacred_vocal_package(ns_poem, genre="nasheed", nasheed_style="acapella", dialect="fusha")
    assert ns_acc["step_0_preconditioning_prompt_ready"]["flow_music_custom_instructions_lock"] == hds.FLOWMUSIC_CUSTOM_INSTRUCTIONS_NASHEED_ACCOMPANIED
    assert ns_aca["step_0_preconditioning_prompt_ready"]["flow_music_custom_instructions_lock"] == l4c.FLOWMUSIC_CUSTOM_INSTRUCTIONS_NASHEED_ACAPELLA
    for pkg in (ns_acc, ns_aca):
        snd = pkg["primary_compose_ready"]["sound"]
        assert "لطم" not in snd and "كربلا" not in snd and "ونّة" not in snd and "wannah" not in snd.lower()
        assert "karbalaei_studio_master" not in pkg["local_dsp_mastering_cli"]

    for celeb_g in ("mawlid", "jalwat", "zafah", "operetta", "muwashah"):
        celeb_pkg = hds.build_omni_sacred_vocal_package(ns_poem, genre=celeb_g)
        assert celeb_pkg["nc96_zero_banned_instruments_verified"] is True

    combos = [
        ("latmiya", "traditional_majlis", "accompanied"),
        ("latmiya", "modern_studio", "accompanied"),
        ("nai", "traditional_majlis", "accompanied"),
        ("tawashih", "traditional_majlis", "accompanied"),
        ("ibtihalat", "traditional_majlis", "accompanied"),
        ("muwashah", "traditional_majlis", "accompanied"),
        ("nasheed", "traditional_majlis", "accompanied"),
        ("nasheed", "traditional_majlis", "acapella"),
        ("mawlid", "traditional_majlis", "accompanied"),
        ("jalwat", "traditional_majlis", "accompanied"),
        ("zafah", "traditional_majlis", "accompanied"),
        ("operetta", "traditional_majlis", "accompanied"),
    ]
    for g_name, l_st, n_st in combos:
        pr = hds.build_lyria4_arabic_positive_prompts(genre=g_name, latmiya_style=l_st, nasheed_style=n_st)
        assert not pr["nc96_banned_tokens_found"], f"NC96 hit for {(g_name, l_st, n_st)}: {pr['nc96_banned_tokens_found']}"

    for fp_key, fp_meta in hds.MULTI_MAQAM_MELODIC_FINGERPRINT_LIBRARY.items():
        hits = hds.find_banned_lyria_instrument_keywords(fp_meta["sound_prompt"])
        assert not hits, f"NC96 hit in fingerprint {fp_key}: {hits}"


def test_r3_065x_makharij_phonotactics_historical_and_domain_retention(tmp_path):
    """R3: Verify NC102 0.65x Phoneme Microscope heals, historical verifier, genres routing & domain catalog retention."""
    raw_traps = (
        "رقيه الليله تنادي\n"
        "جسمك بلا تكفين\n"
        "أمسح دما نحرك\n"
        "ما تقبل تنام\n"
        "وما ظل غير الدموع\n"
        "يبو الفضل يا بو السجاد ويبو اليمه"
    )
    makh = hds.audit_iraqi_makharij_and_dialect(raw_traps, auto_heal=True)
    healed = makh["healed_poem"]
    assert "هالليله" in healed
    assert "مَرمي بلا تَكفين" in healed
    assert "دِما شيبك" in healed
    assert "ما تِرضى تنام" in healed
    assert "وما ظَل" in healed
    assert "يا بو الفضل" in healed

    lyria4_clean = hds.format_clean_lyrics_for_lyria4("وياي هالمكان دخان مگطوع ما ظلّي صيوان")["clean_lyria4_lyrics"]
    for tok in ("هالمَكان", "دُخان", "مَگطوع", "وِيّاي", "ما ظَل لي صِيوان"):
        assert tok in lyria4_clean

    # Dialect shaping & prosodic utilities coverage
    assert hds.detect_and_shape_dialect("غناتي هداويش عفر")["detected_dialect"] == "qatifi"
    assert hds.detect_and_shape_dialect("يا بويي ونتي")["detected_dialect"] == "bahrani"
    assert hds.detect_and_shape_dialect("يا خويه بويه شلون")["detected_dialect"] == "iraqi"
    assert hds.detect_and_shape_dialect("إنما الكون نور", dialect="fusha")["detected_dialect"] == "fusha"
    assert hds.detect_and_shape_dialect("بچفك عيوني في كربلاء", dialect="iraqi_bahrani")["detected_dialect"] == "iraqi_bahrani"

    assert ".." in hds.format_ashouri_interactive_ahaat("يا حسين")
    assert "[الفَوْج الأَوَّل]" in hds.format_bahrani_antiphonal_faujain(["يا حسين", "يا عباس"])
    assert hds.split_long_lines_for_steady_pacing("(يا حسين يا نور عيوني في كل وقت ومكان)", max_words_per_line=4)
    assert len(hds.format_kasra_three_vertical_lines(["أ", "ب", "ج", "د"])) == 3
    assert hds.count_arabic_syllables("يَا إِحْسَينْ إِبْگَلْبِي") >= 4
    assert hds.classify_section_tag("[المستهل]") == "chorus"
    assert hds.shape_token_morphologically("الگلب", hds.IRAQI_WORD_SHAPING_MAP)
    assert hds.normalize_iraqi_orthographic_gaf("انجسم نصين")
    assert hds.normalize_daad_dhaa_homographs("ما ضل")

    assert hds.lint_poem("[Chorus]\nيَا إِحْسَينْ إِبْگَلْبِي ..\n[Verse 1]\nوُگَفِتْ إِعْلَه البَابْ ..")["ready_for_generation"] is True
    echo_lint = hds.lint_poem("[المُسْتَهَلّ]\n(يَا إِحْسَينْ إِبْگَلْبِي ..)\n[النَّزْلَة]\nوُگَفِتْ إِعْلَه البَابْ ..")
    assert echo_lint["ready_for_generation"] is False
    assert echo_lint["nc63_chorus_parentheses_echo_violation"] is True
    assert "(يَا" not in echo_lint["auto_repaired_lyrics"]
    dirty_lint = hds.lint_poem("عُيُونِي بدمعٍ [Pre-Chorus]\nhello {json}", stage=2)
    assert dirty_lint["ready_for_generation"] is False
    assert dirty_lint["forbidden_section_tags_detected"] == ["[Pre-Chorus]"]

    strict_ok = hds.compute_strict_production_score(9.5, 9.2, critical_verbal_defects=0)
    assert strict_ok["release_ready"] is True
    assert hds.compute_strict_production_score(9.8, 9.5, critical_verbal_defects=1)["release_ready"] is False
    assert hds.audit_syllable_density("يا حسين يا حسين يا حسين يا حسين يا حسين يا حسين يا حسين", target_bpm=120.0)["exceeds_4_2_syl_per_sec_cap"] is True
    assert hds.audit_single_pass_poem_overload("أ\nب\nج\nد", stage_role="extend_part")["single_pass_overload_blocked"] is True
    assert hds.audit_iraqi_latmiya_preflight("[Verse 1 Long Header — Test]\nوگفت الخِدِر طَاحَ الماي", target_bpm=58.0)["v64_iraqi_preflight_passed"] is False
    assert hds.audit_arabic_singing_phonotactics("صدرك كسير\nأمسح دماك بدمع\nجسمك بلايا كفن", auto_heal=True)["healed_poem"]
    assert hds.audit_fusha_shadda_wasl_and_makharij("(مُحَمَّدٌ)\nقُلْ، طَه .. الِانْجَازْ جُمعةٍ")["total_issues"] >= 4

    assert hds.verify_historical_narratives("الطفل رزقه السهم المثلث")["is_historically_clean"] is True
    assert hds.verify_historical_narratives("العباس شرب الماي من الفرات")["is_historically_clean"] is False

    assert hds.validate_maqam_orchestration_compatibility("saba", uses_western_12tet_chords=True)["nc36_passed"] is False
    assert hds.validate_maqam_orchestration_compatibility("nahawand", uses_western_12tet_chords=True)["nc36_passed"] is True

    budget = hds.plan_staged_word_budget("[المستهل]\nيا حسين بگلبي\n[النزلة 1]\nدمعتي تجري")
    assert budget["nc39_spectral_occupancy"]["nc39_passed"] is True
    assert hds.validate_spectral_occupancy({"strict_constraints": {"exclude_instruments": ["piano"]}})["nc39_passed"] is False
    assert hds.build_four_stage_latmiya_plan("iraqi")["stage_0_optional_fusha_intro"]["bpm"] is None
    assert hds.build_four_stage_latmiya_plan("bahrani", latmiya_style="modern_studio")["stage_1_root_track"]["bpm"] == 60
    assert hds.build_multi_tor_melodic_bridge("tor_ashouri", "tor_lami_iraqi")["common_jins_compatible"] is True
    assert hds.plan_poem_extend_stages("[المستهل]\nيا حسين\n[النزلة 1]\nسطر واحد\nسطر ثاني")["total_extend_blocks"] >= 1
    assert hds.analyze_multi_meter_muwashah_structure("لو اعطي كل واحد قلم هالليلة\n---\n(يا حسين)\nيا زينب")["is_multi_meter_muwashah"] is True

    for sample_p in (
        "يا خويه گوم اشوفك عالنهر عطشان\nضاع الخدر بعدك واحترگ صيوان",
        "[نعي] ونتي يا بويي",
        "حسين حسين مجنون اهواك",
        "[هوسة] صولة كرار",
        "تواشيح صلى الله عليك",
        "عباس كفيل الزينب بالسيف",
        "يا خادم الموكب هنيالي",
        "يا بويي ثلاثي وقفة",
        "سبي وخرابة ويمه",
    ):
        assert hds.recommend_tor_and_rhythm_for_poem(sample_p)["recommended_maqam"]

    for fp_poem in ("صاحب العصر يا نور الأمل", "الحدي مسير القوافل", "جلوة المولد", "ابتهال البطانة", "طور دشتي"):
        assert hds.select_melodic_fingerprint(poem_text=fp_poem)["fingerprint_key"]

    log_entry = hds.log_generation_session(str(tmp_path / "sessions.jsonl"), "قصيدة تجربة")
    assert log_entry["lyria_model"] == "lyria-4"

    # Domain Knowledge Retention Invariant
    assert len(hds.MAQAM_FREQS) == 15
    assert len(hds.MULTI_MAQAM_MELODIC_FINGERPRINT_LIBRARY) == 19
    assert len(hds.ORCHESTRAL_SIX_FAMILIES_WAQAR) == 6
    assert len(hds.SUPPORTED_DSP_MODES) == 21
    mod02 = (ROOT_DIR / "references" / "modules" / "02_five_sacred_genres_and_waqar_laws.md").read_text(encoding="utf-8")
    for idx in range(1, 10):
        assert f"School {idx:02d}" in mod02
    assert (ROOT_DIR / "references" / "radoods_and_khutaba_encyclopedia.md").is_file()
    assert (ROOT_DIR / "references" / "atwar_maqamat_and_poetry_guide.md").is_file()
    corpus_data = json.loads((ROOT_DIR / "references" / "corpus" / "hussaini_175_corpus_master_index.json").read_text(encoding="utf-8"))
    assert corpus_data


def test_r3_r5_genre_calibrated_six_pillar_evaluator_48khz(tmp_path):
    """R3/R5: Verify genre-calibrated 6-pillar DSP evaluation across all 5 sacred genres at 48 kHz."""
    sr = 48000
    n_16 = 16 * sr
    voc_qt = _synth_24edo_vocal(n_16, sr, with_qt=True)
    chest = _synth_chest_latm_bed(n_16, sr, bpm=58.0)

    # 1A. Traditional Majlis Clean -> Passes
    trad_ok = tmp_path / "trad_ok_48k.wav"
    _write_pcm16_wav(trad_ok, sr, np.column_stack((voc_qt + chest, voc_qt + chest)))
    res_trad = hds.evaluate_six_pillars_hussaini_work(
        str(trad_ok), genre="latmiya", style="traditional_majlis", expected_maqam="saba", target_bpm=58.0
    )
    assert res_trad["calibration_profile"] == "traditional_majlis"
    assert res_trad["sample_rate_hz"] == 48000
    assert res_trad["veto_triggered"] is False
    assert res_trad["overall_six_pillar_score_10"] >= 8.5

    # 1B. Traditional Majlis with Piano Leakage -> Vetoed
    trad_piano = tmp_path / "trad_piano_48k.wav"
    piano_bed = _synth_rigid_piano_notes(n_16, sr)
    _write_pcm16_wav(trad_piano, sr, np.column_stack((voc_qt + chest + piano_bed, voc_qt + chest + piano_bed)))
    res_trad_bad = hds.evaluate_six_pillars_hussaini_work(
        str(trad_piano), genre="latmiya", style="traditional_majlis", expected_maqam="saba", target_bpm=58.0
    )
    assert res_trad_bad["veto_triggered"] is True
    assert res_trad_bad["artifact_telemetry"]["piano_leakage_detected"] is True

    # 2A. Modern Studio with solemn sustained harmonic bed + chest-latm -> Passes
    mod_ok = tmp_path / "modern_ok_48k.wav"
    t_16 = np.arange(n_16, dtype=np.float64) / float(sr)
    solemn_bed = 0.08 * np.sin(2.0 * np.pi * 110.0 * t_16) + 0.04 * np.sin(2.0 * np.pi * 220.0 * t_16)
    _write_pcm16_wav(mod_ok, sr, np.column_stack((voc_qt + chest + solemn_bed, voc_qt + chest - solemn_bed)))
    res_mod = hds.evaluate_six_pillars_hussaini_work(
        str(mod_ok), genre="latmiya", style="modern_studio", expected_maqam="kurd", target_bpm=60.0
    )
    assert res_mod["calibration_profile"] == "modern_studio"
    assert res_mod["veto_triggered"] is False

    # 2B. Modern Studio with pop snare backbeat -> Vetoed
    mod_snare = tmp_path / "modern_snare_48k.wav"
    snare_bed = _synth_pop_snare_backbeat(n_16, sr, bpm=60.0)
    _write_pcm16_wav(mod_snare, sr, np.column_stack((voc_qt + chest + snare_bed, voc_qt + chest + snare_bed)))
    res_mod_bad = hds.evaluate_six_pillars_hussaini_work(
        str(mod_snare), genre="latmiya", style="modern_studio", expected_maqam="kurd", target_bpm=60.0
    )
    assert res_mod_bad["veto_triggered"] is True
    assert res_mod_bad["pillars"]["pillar_4_rhythm_and_latm"]["score_10"] <= 4.0

    # 3. Nai Rubato (>= 46s passes without chest-latm; 16s fails < 45s floor)
    n_46 = 46 * sr
    nai_ok = tmp_path / "nai_46s_48k.wav"
    voc_46 = _synth_24edo_vocal(n_46, sr, with_qt=True)
    _write_pcm16_wav(nai_ok, sr, np.column_stack((voc_46, voc_46)))
    res_nai = hds.evaluate_six_pillars_hussaini_work(
        str(nai_ok),
        poem_text="يا خويه گوم اشوفك عالنهر عطشان\nضاع الخدر بعدك واحترگ صيوان",
        genre="nai",
        expected_maqam="saba",
    )
    assert res_nai["calibration_profile"] == "nai_rubato"
    assert res_nai["detected_nai_form"] == "darmi"
    assert res_nai["target_bpm"] is None
    assert res_nai["veto_triggered"] is False

    nai_short = tmp_path / "nai_16s_48k.wav"
    _write_pcm16_wav(nai_short, sr, np.column_stack((voc_qt, voc_qt)))
    res_nai_short = hds.evaluate_six_pillars_hussaini_work(str(nai_short), genre="nai", expected_maqam="saba")
    assert res_nai_short["veto_triggered"] is True
    assert any("45s" in f for f in res_nai_short["gate_findings"])

    # 4. Tawashih Fusha [q] protection
    res_taw_bad = hds.evaluate_six_pillars_hussaini_work(
        str(nai_short), poem_text="في الگلب نور", genre="tawashih", expected_maqam="hijaz"
    )
    assert "fusha_tajweed_or_qaf_makhraj_violation" in res_taw_bad["gate_findings"]
    res_taw_ok = hds.evaluate_six_pillars_hussaini_work(
        str(nai_short), poem_text="نُورُ القُلُوبِ مُشْرِقٌ", genre="tawashih", expected_maqam="hijaz"
    )
    assert res_taw_ok["veto_triggered"] is False

    # 5. Nasheed accompanied vs acapella (never requires chest-latm)
    res_ns_acc = hds.evaluate_six_pillars_hussaini_work(
        str(mod_ok), genre="nasheed", nasheed_style="accompanied", expected_maqam="bayati", target_bpm=90.0
    )
    assert res_ns_acc["calibration_profile"] == "nasheed_accompanied"
    assert res_ns_acc["veto_triggered"] is False

    res_ns_aca_bad = hds.evaluate_six_pillars_hussaini_work(
        str(trad_piano), genre="nasheed", nasheed_style="acapella", expected_maqam="rast", target_bpm=90.0
    )
    assert res_ns_aca_bad["calibration_profile"] == "nasheed_acapella"
    assert res_ns_aca_bad["veto_triggered"] is True


def test_r5_all_21_dsp_modes_48khz_mastering_and_cli(tmp_path, capsys):
    """R5: Test 16/24/32f WAV reading, karbalaei_studio_master, all 21 DSP modes at 48 kHz & CLI dispatch."""
    sr = 48000
    t = np.arange(int(1.2 * sr), dtype=np.float64) / float(sr)
    mono = 0.30 * np.sin(2.0 * np.pi * 180.0 * t)
    stereo = np.column_stack((mono, 0.96 * mono))

    w16 = tmp_path / "in_16.wav"
    w24 = tmp_path / "in_24.wav"
    w32 = tmp_path / "in_32f.wav"
    _write_pcm16_wav(w16, sr, stereo)
    _write_24bit_wav(w24, sr, mono)
    _write_float32_wav(w32, sr, stereo.astype(np.float32))
    assert hds.read_wav_any_depth(str(w16))[0] == sr
    assert hds.read_wav_any_depth(str(w24))[3] == "24-bit PCM"
    assert hds.read_wav_any_depth(str(w32))[3] == "32-bit Float"

    mastered_k = tmp_path / "master_k_48k.wav"
    k_res = hds.master_lyria_studio_latmiya(
        str(w16), str(mastered_k), bpm=58.0, replace_ai_percussion=True, platform_target="streaming"
    )
    assert k_res["sample_rate"] == 48000
    assert k_res["stereo_preserved_mid_side"] is True
    assert k_res["true_peak_dbtp"] <= -0.9

    for mode_name in hds.SUPPORTED_DSP_MODES:
        out_m = tmp_path / f"out_{mode_name}.wav"
        res_m = hds.process_audio_file(
            str(w16),
            str(out_m),
            mode=mode_name,
            maqam_drone="saba_zamzam",
            audio_drop_sec=0.2,
            replace_ai_percussion=True,
            vintage_intro_sec=0.2,
            vocal_stacking=True,
            tame_lyria_harshness=True,
            fade_out_sec=0.1,
        )
        assert res_m["sample_rate"] == 48000
        assert out_m.is_file()

    # CLI dispatch smoke checks across unified entrypoints
    cli_guide = tmp_path / "cli_guide.wav"
    cli_master = tmp_path / "cli_master.wav"
    cli_cases = [
        [],
        ["--export-constitution"],
        ["--explain-flowmusic"],
        ["--list-fingerprints"],
        ["--select-fingerprint", "v60_iraqi_karbalaei_pure_saba_zamzam_lami_58bpm"],
        ["--stage-plan", "iraqi"],
        ["--compile-lyrics", "ياحسين يا بويه بچفك عيوني"],
        ["--lint-poem", "[Chorus]\nيَا إِحْسَينْ .."],
        ["--verify-history", "صوت أم البنين يصيح يبن حذلم"],
        ["--validate-abudhiyah", "جفاني الدهر من بعدك يراعي\nوگلبي من الحزن شگگ يراعي\nتظن أنساك يا خويه يراعي\nوحگ دمعي فلا يهدأ شجيه"],
        ["--validate-zuhayri", "سلام\nسلام\nسلام\nنار\nجمار\nمزار\nسلام"],
        ["--validate-darmi", "يا خويه گوم اشوفك عالنهر عطشان\nضاع الخدر بعدك واحترگ صيوان"],
        ["--validate-mimar", "يا دار وين احبابنا الطيبين\nراحوا وظلت وحشة الصيوانين\nبچيت عليهم بالدمع والعلين\nظليت وحدي ومهجتي عالجمر"],
        ["--validate-faizi", "عفتني بليل غربتنا وحيداً\nوشوفتني الأسى درباً مديداً\nتنوح الدار بعدك يا شهيداً\nفمن يحمي الخيام من العوادي"],
        ["--recommend-tor", "يا خويه گوم اشوفك عالنهر عطشان\nضاع الخدر بعدك واحترگ صيوان"],
        ["--check-orchestration", "saba:12tet"],
        ["--audit-orthoepy", "عَجِّلْ فَدَتْكَ نُفُوسُ المُخْلِصِينْ"],
        ["--audit-iraqi-preflight", "[المستهل]\nدمع زينب على التربان"],
        ["--audit-phonotactics", "دما نحرك"],
        ["--audit-makharij", "رقيه الليله"],
        ["--build-session-bootstrap", "track_a_modern"],
        ["--plan-staged-workflow", "[المستهل]\nيا حسين"],
        ["--build-sacred-package", "[المستهل]\nيا حسين", "--genre", "latmiya", "--latmiya-style", "modern_studio"],
        ["--build-lyria4-song-plan", "[المستهل]\nيا حسين", "--genre", "latmiya"],
        ["--genre", "nasheed", "--nasheed-style", "accompanied"],
        ["--export-lyria4-guide-stem", str(cli_guide), "--genre", "nai", "--maqam-drone", "saba", "--guide-duration", "4"],
        ["--plan-lyria4-edit", "int_1", "lyric_inpaint", "[Bridge]@40-54:قديم->جديد"],
        ["--estimate-lyria4-cost", "1", "1"],
        ["--diagnose-lyria-response", '{"error":{"code":"prohibited_content","message":"vocal"}}'],
        ["--detect-artifacts", str(w16)],
        ["--detect-tail-loop", str(w16)],
        ["--extract-profile", str(w16)],
        ["--audit-vocal-forward", str(w16)],
        ["--audit-ground-truth", str(w16), "--genre", "nasheed", "--nasheed-style", "accompanied"],
        ["--audit-six-pillars", str(w16), "--genre", "nasheed", "--nasheed-style", "accompanied"],
        ["--input", str(w16), "--output", str(cli_master), "--mode", "vocal_pure_master", "--no-synth-rhythm"],
        ["--audit-audio", str(cli_master)],
    ]
    for argv in cli_cases:
        assert hds.main(argv) == 0
        assert capsys.readouterr().out.strip()


def test_r4_automated_privacy_and_zero_contradiction_scan():
    """R4: Scan all repository files confirming zero private paths/handles/titles and zero legacy regressions."""
    privacy_rx = re.compile(
        "|".join(
            [
                "C:" + r"\\Users",
                "/" + "Users/",
                "husain" + "almualif",
                "\u0641\u0627\u0631\u06af\u0646\u064a",
                "\u0644\u0637\u0645\u064a\u0627\u062a \u062a\u062c\u0631\u0628\u0629",
            ]
        ),
        re.I,
    )
    legacy_model_rx = re.compile(
        "|".join(
            [
                "lyria" + r"[-_ ]?3\.?5",
                "lyria" + "35",
                "lyria-4-" + "fast",
                "lyria-" + "realtime",
            ]
        ),
        re.I,
    )
    docs_contradiction_rx = re.compile(
        "|".join(
            [
                "response" + "Modalities",
                "response_" + "modalities",
                r"\b0" + r"[\s_-]*bpm\b",
                r'"bpm":\s*0\b',
                r'"global_bpm":\s*0\b',
            ]
        ),
        re.I,
    )

    skip_parts = {".git", ".pytest_cache", "__pycache__", "scratch", "tmp", ".coverage", "htmlcov"}
    privacy_hits = []
    legacy_hits = []
    contradiction_hits = []

    for fpath in sorted(ROOT_DIR.rglob("*")):
        if not fpath.is_file():
            continue
        rel = fpath.relative_to(ROOT_DIR)
        if any(part in skip_parts for part in rel.parts):
            continue
        try:
            content = fpath.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue

        rel_str = rel.as_posix()
        p_found = privacy_rx.findall(content)
        if p_found:
            privacy_hits.append((rel_str, sorted(set(p_found))))

        l_found = legacy_model_rx.findall(content)
        if l_found:
            legacy_hits.append((rel_str, sorted(set(l_found))))

        is_docs_or_runtime = (
            rel_str in ("SKILL.md", "README.md")
            or rel_str.startswith(("references/", ".github/"))
            or (rel_str.startswith("scripts/") and rel_str != "scripts/lyria4_contracts.py")
        )
        if is_docs_or_runtime:
            c_found = docs_contradiction_rx.findall(content)
            if c_found:
                contradiction_hits.append((rel_str, sorted(set(c_found))))

    assert not privacy_hits, f"Privacy leak(s) found: {privacy_hits}"
    assert not legacy_hits, f"Legacy Lyria model reference(s) found: {legacy_hits}"
    assert not contradiction_hits, f"Contradictory API/BPM token(s) found: {contradiction_hits}"


def test_r4_expanded_ci_repo_and_docs_privacy_scan():
    """R4: Mirror .github/workflows/ci.yml repo_rx & docs_rx across all repo files."""
    repo_rx = re.compile(
        "|".join(
            [
                "lyria" + r"[-_ ]?3\.?5",
                "lyria" + "35",
                "lyria-4-" + "fast",
                "lyria-" + "realtime",
                "C:" + r"\\Users",
                "/" + "Users/",
                "husain" + "almualif",
                "\u0641\u0627\u0631\u06af\u0646\u064a",
                "\u06af\u0639\u062f\u062a \u0639 \u0627\u0644\u062a\u0644",
                "Google" + " Drive",
                "\u062c\u0647\u0627\u0632\u0643",
                r"[\w\u0600-\u06FF -]+" + r"\.mp" + "3",
                "Pure Acapella" + " No Instruments",
                "No Percussion" + " No Instruments",
                "No Melodic" + " Instruments",
                "Hussaini_Production_Studio_OS_" + "V50",
                r"\u0645\u062d\u0627\u0637 \u0628\u0640 " + r"\(\.\.\.\)",
                "12-Line" + " Root Track",
                "lyrics__" + "register",
                "audio__" + "create_song",
                "audio__" + "render_edit",
                "audio__" + "apply_effect",
                "Module" + r"\s*(?:78|80|81)\b",
                "0" + r"[-_ ]?credit",
                "zero" + r"[-_ ]?credit",
                "\u0635\u0641\u0631 " + "\u0631\u0635\u064a\u062f",
                "0 " + "\u0631\u0635\u064a\u062f",
                "\u062a\u0648\u0641\u064a\u0631 " + "\u0627\u0644\u0631\u0635\u064a\u062f",
                "credit_" + "waste",
                "0_" + "CREDITS",
            ]
        ),
        re.I,
    )
    docs_rx = re.compile(
        "|".join(
            [
                "response" + "Modalities",
                "response_" + "modalities",
                r"\b0" + r"[\s_-]*bpm\b",
                r'"bpm":\s*0\b',
                "hussaini_os_" + "v50_0_constitution",
                "Module" + r"\s*(?:39|4[0-9]|5[0-9]|6[0-9]|7[0-9]|8[0-9]|90)\b",
            ]
        ),
        re.I,
    )
    all_targets = [ROOT_DIR / "SKILL.md", ROOT_DIR / "README.md"]
    for d_name in (".mcp", "references", "scripts", "tests", ".github"):
        all_targets.extend(
            p for p in (ROOT_DIR / d_name).rglob("*")
            if p.is_file() and "__pycache__" not in p.parts
        )
    bad_repo = []
    bad_docs = []
    for fpath in sorted(all_targets):
        rel = fpath.relative_to(ROOT_DIR)
        txt = fpath.read_text(encoding="utf-8")
        r_hits = repo_rx.findall(txt)
        if r_hits:
            bad_repo.append((rel.as_posix(), sorted(set(r_hits))))
        if rel.parts[0] not in ("scripts", "tests"):
            d_hits = docs_rx.findall(txt)
            if d_hits:
                bad_docs.append((rel.as_posix(), sorted(set(d_hits))))
    assert not bad_repo, f"Repo-wide leaks/contradictions detected: {bad_repo}"
    assert not bad_docs, f"Docs/CI legacy contradictions detected: {bad_docs}"


def test_gate2_regressions_isolation_multiverse_mp3_eval_both_and_bom(tmp_path, monkeypatch, capsys):
    """Gate 2 Regressions: Genre isolation, multi-verse preservation, MP3 duration, DSP calibration, both-style & BOM CLI."""
    # 1. Genre-isolated Custom Instructions & acoustic_purity_lock
    forbidden_latm = ("لطم الصدر", "bare-palm chest")
    forbidden_iraqi = ("هالمَكان", "دُخان", "الجيم القاهرية")
    for g_name, ns_st in (
        ("nasheed", "accompanied"),
        ("nasheed", "acapella"),
        ("nai", "accompanied"),
        ("tawashih", "accompanied"),
        ("ibtihalat", "accompanied"),
        ("muwashah", "accompanied"),
        ("mawlid", "accompanied"),
        ("jalwat", "accompanied"),
        ("zafah", "accompanied"),
        ("operetta", "accompanied"),
    ):
        ci_txt = hds.get_flowmusic_custom_instructions(genre=g_name, nasheed_style=ns_st)
        boot = hds.build_session_bootstrap_json(genre=g_name, nasheed_style=ns_st)
        purity = boot["session_bootstrap"]["master_state"]["strict_constraints"]["acoustic_purity_lock"]
        for tok in forbidden_latm + forbidden_iraqi:
            assert tok not in ci_txt, f"Forbidden token {tok!r} in Custom Instructions for {(g_name, ns_st)}"
            assert tok not in purity, f"Forbidden token {tok!r} in acoustic_purity_lock for {(g_name, ns_st)}"

    trad_ci = hds.get_flowmusic_custom_instructions(genre="latmiya", latmiya_style="traditional_majlis")
    assert trad_ci == hds.FLOWMUSIC_CUSTOM_INSTRUCTIONS_PURE_VOCAL_LOCK
    assert "لطم الصدر" in trad_ci

    # 2. Full Multi-Verse Preservation (3+ verses + Bridge, no secs_in[2:] truncation)
    taw_multi = (
        "[المطلع]\nطلع البدر علينا\n"
        "[الدور 1]\nسند الأول مشرق هنا\n"
        "[الدور 2]\nسند الثاني يضيء الدنا\n"
        "[الدور 3]\nسند الثالث في القلب سنا\n"
        "[Bridge]\nوصلة روحانية صافية"
    )
    ns_multi = (
        "[اللازمة]\nنور الهدى عم المدى\n"
        "[المقطع 1]\nمقطع أول بالعزم سما\n"
        "[المقطع 2]\nمقطع ثانٍ للخير نما\n"
        "[المقطع 3]\nمقطع ثالث بالنور همى\n"
        "[Bridge]\nجسر هادئ ملهم"
    )
    for g_name, txt_in, ns_st, anchors in (
        ("tawashih", taw_multi, "accompanied", ("الأول", "الثاني", "الثالث", "روحانية")),
        ("muwashah", taw_multi, "accompanied", ("الأول", "الثاني", "الثالث", "روحانية")),
        ("nasheed", ns_multi, "accompanied", ("أول", "ثان", "ثالث", "هادئ")),
        ("nasheed", ns_multi, "acapella", ("أول", "ثان", "ثالث", "هادئ")),
        ("mawlid", ns_multi, "accompanied", ("أول", "ثان", "ثالث", "هادئ")),
    ):
        pkg = hds.build_omni_sacred_vocal_package(txt_in, genre=g_name, nasheed_style=ns_st)
        lyr_out = pkg["primary_compose_ready"]["lyrics"]
        sec_dump = json.dumps(pkg["secondary_json_ready"], ensure_ascii=False)
        for anc in anchors:
            assert anc in lyr_out, f"Missing verse anchor {anc!r} in Compose lyrics for {(g_name, ns_st)}"
            assert anc in sec_dump, f"Missing verse anchor {anc!r} in secondary JSON for {(g_name, ns_st)}"

    # 3. 3s-307s duration enforcement on non-WAV / compressed MP3 references
    ffmpeg_bin = shutil.which("ffmpeg")
    assert ffmpeg_bin, "FFmpeg is required for compressed reference duration check"
    sr = 48000
    wav_2s = tmp_path / "src_2s.wav"
    wav_5s = tmp_path / "src_5s.wav"
    ext_comp = ".mp" + "3"
    comp_2s = tmp_path / ("short_2s" + ext_comp)
    comp_5s = tmp_path / ("valid_5s" + ext_comp)
    _write_pcm16_wav(wav_2s, sr, 0.25 * np.sin(2.0 * np.pi * 146.83 * (np.arange(2 * sr) / float(sr))))
    _write_pcm16_wav(wav_5s, sr, 0.25 * np.sin(2.0 * np.pi * 146.83 * (np.arange(5 * sr) / float(sr))))
    subprocess.run([ffmpeg_bin, "-y", "-v", "error", "-i", str(wav_2s), str(comp_2s)], check=True)
    subprocess.run([ffmpeg_bin, "-y", "-v", "error", "-i", str(wav_5s), str(comp_5s)], check=True)
    with pytest.raises(ValueError, match="3s-307s"):
        hds.validate_instrumental_audio_reference(str(comp_2s))
    info_5s = hds.validate_instrumental_audio_reference(str(comp_5s))
    assert info_5s["valid_window"] is True and info_5s["duration_sec"] >= 3.0

    # 4. Per-genre max_throat_harshness_db, Pillar 4 finding accuracy & Waqar floor
    n_16 = 16 * sr
    t_16 = np.arange(n_16, dtype=np.float64) / float(sr)
    voc_base = _synth_24edo_vocal(n_16, sr, with_qt=True)
    # Add ~2900 Hz energy so throat_harshness_vs_warmth_db sits near -3.6 dB (passes nasheed -1.80, fails modern -4.22 & trad -5.32)
    harsh_tone = 0.09 * np.sin(2.0 * np.pi * 2900.0 * t_16)
    chest = _synth_chest_latm_bed(n_16, sr, bpm=58.0)
    harsh_wav = tmp_path / "harsh_mid_48k.wav"
    _write_pcm16_wav(harsh_wav, sr, np.column_stack((voc_base + harsh_tone + chest, voc_base + harsh_tone + chest)))
    res_ns_harsh = hds.evaluate_six_pillars_hussaini_work(
        str(harsh_wav), genre="nasheed", nasheed_style="accompanied", expected_maqam="bayati", target_bpm=90.0
    )
    res_mod_harsh = hds.evaluate_six_pillars_hussaini_work(
        str(harsh_wav), genre="latmiya", style="modern_studio", expected_maqam="kurd", target_bpm=60.0
    )
    res_trd_harsh = hds.evaluate_six_pillars_hussaini_work(
        str(harsh_wav), genre="latmiya", style="traditional_majlis", expected_maqam="saba", target_bpm=58.0
    )
    assert not any("strained_harsh_throat_timbre" in f for f in res_ns_harsh["gate_findings"])
    assert any("strained_harsh_throat_timbre" in f for f in res_mod_harsh["gate_findings"])
    assert any("strained_harsh_throat_timbre" in f for f in res_trd_harsh["gate_findings"])

    # Pillar 4 secondary backbeat condition in modern_studio (sn_pm > 15.0 and 0.42 <= max_sn_per < 0.54)
    clean_mod_wav = tmp_path / "clean_mod_48k.wav"
    _write_pcm16_wav(clean_mod_wav, sr, np.column_stack((voc_base + chest, voc_base + chest)))
    monkeypatch.setattr(
        spe,
        "detect_piano_and_pop_snare_transients",
        lambda *_a, **_kw: {
            "piano_leakage_detected": False,
            "pop_snare_detected": True,
            "sharp_whip_or_clap_transient_detected": True,
            "passed_nc33_zero_artifact_gate": False,
            "total_rigid_decay_notes": 0,
            "opening_60s_piano_notes": 0,
            "max_chunk_piano_notes": 0,
            "total_snare_hits": 12,
            "snare_hits_per_min": 20.0,
            "max_snare_periodicity": 0.45,
            "flagged_chunks": [],
            "chunks": [],
        },
    )
    res_sec_per = spe.evaluate_six_pillars_hussaini_work(
        str(clean_mod_wav), genre="latmiya", style="modern_studio", expected_maqam="kurd", target_bpm=60.0
    )
    assert res_sec_per["veto_triggered"] is True
    assert res_sec_per["pillars"]["pillar_4_rhythm_and_latm"]["score_10"] <= 4.0
    assert any(">= 0.42" in f and ">= 0.54" not in f for f in res_sec_per["gate_findings"])
    monkeypatch.undo()

    # Modern Studio Waqar floor (1.5 <= vf_db < 2.72 -> capped at 7.4)
    monkeypatch.setattr(
        spe,
        "measure_vocal_forward_waqar_balance",
        lambda *_a, **_kw: {"lead_to_accompaniment_db": 2.0, "vocal_forward_waqar_passed": True, "minimum_required_db": 1.5},
    )
    res_vf_mid = spe.evaluate_six_pillars_hussaini_work(
        str(clean_mod_wav), genre="latmiya", style="modern_studio", expected_maqam="kurd", target_bpm=60.0
    )
    assert res_vf_mid["pillars"]["pillar_6_mixing_and_mastering"]["dsp_ceiling_10"] == 7.4
    assert any("vocal_forward_below_target" in f for f in res_vf_mid["gate_findings"])
    monkeypatch.undo()

    # 5. --latmiya-style both, store=True, genre-aware [Bridge] & UTF-8 BOM CLI
    both_pkg = hds.build_omni_sacred_vocal_package("[المستهل]\nيا حسين", genre="latmiya", latmiya_style="both")
    assert "traditional_majlis" in both_pkg and "modern_studio" in both_pkg
    assert hds.main(["--genre", "latmiya", "--latmiya-style", "both"]) == 0
    both_cli_out = json.loads(capsys.readouterr().out)
    assert "traditional_majlis" in both_cli_out and "modern_studio" in both_cli_out
    with pytest.raises(ValueError):
        hds.resolve_genre_calibration_key("latmiya", "both")

    edit_inter = hds.plan_lyria4_coproduction_edit("int_01", "stem_remove")
    assert edit_inter["gemini_interactions_api_v1beta_payload"]["store"] is True

    ns_plan = hds.build_lyria4_5min_full_song_plan(
        "[المستهل]\nنور الهدى\n[Bridge]\nيا ربنا\n[المقطع 1]\nسيروا معا",
        genre="nasheed",
        nasheed_style="accompanied",
    )
    bridge_secs = [s for s in ns_plan["flow_music_producer_song_plan_json"]["sections"] if s["canonical_lyria_tag"] == "[Bridge]"]
    assert bridge_secs and "Iraqi Maqam Lami" not in bridge_secs[0]["tor_and_maqam"]

    bom_json = tmp_path / "resp_bom.json"
    bom_json.write_bytes(b"\xef\xbb\xbf" + b'{"error":{"code":"prohibited_content","message":"vocal"}}')
    assert hds.main(["--diagnose-lyria-response", str(bom_json)]) == 0
    assert json.loads(capsys.readouterr().out)["block_code"] == "prohibited_content"


def test_m5_live_lyria4_empirical_fixes_fusha_tashkeel_chorus_dedup_acapella_and_style_alias(tmp_path):
    """M5 Empirical Regressions: Fusha diacritic preservation, closing [Chorus] dedup, acapella genre lead, and style alias."""
    # 1. Fusha diacritics preserved + unvocalized homographs disambiguated
    fusha_voc = hds.format_clean_lyrics_for_lyria4("قَدْ أَشْرَقَ الْحَقُّ فِي الدُّنَا أَمْناً", dialect="fusha")["clean_lyria4_lyrics"]
    assert "قَدْ" in fusha_voc and "أَشْرَقَ" in fusha_voc and "الدُّنَا" in fusha_voc and "أَمْناً" in fusha_voc
    fusha_unvoc = hds.format_clean_lyrics_for_lyria4("في الدنا يملأ قلبنا أمنا", dialect="fusha")["clean_lyria4_lyrics"]
    assert "الدُّنا" in fusha_unvoc and "أَمْناً" in fusha_unvoc
    fusha_adv = hds.audit_fusha_shadda_wasl_and_makharij("قد أشرق الحق في قلب المحبينا وننشر الخير في الدنا دوما")
    assert fusha_adv["unvocalized_fusha_irab_advisory"]
    assert hds.format_clean_lyrics_for_lyria4("ودمعي بمحجر العين", dialect="iraqi")["clean_lyria4_lyrics"] == "ودَمعي في محجر العين"

    # 2. Closing [Chorus] reprise in input is NOT duplicated into fake [Verse 2]
    poem_with_closing = (
        "[Chorus]\nيا حسين روحي ودَمعي يجري ليل ونهار\nإنت سر عشگي وإنت نور كل الأحرار\n\n"
        "[Verse 1]\nجيتك بشوگي ووگفت على بابك حزين\nنبض گلبي وشمعتي بدروب السنين\n\n"
        "[Bridge]\nظَلّيت أنادي بنبرة حزن يا مظلوم\nگلبي إنكسر وجفني من السهر محروم\n\n"
        "[Chorus]\nيا حسين روحي ودَمعي يجري ليل ونهار\nإنت سر عشگي وإنت نور كل الأحرار"
    )
    sp = hds.build_lyria4_5min_full_song_plan(poem_with_closing, genre="latmiya", latmiya_style="traditional_majlis")
    assert "[Verse 2]" not in sp["flow_music_compose_lyrics"]
    assert sp["structure_outline"] == "[Intro] -> [Chorus] -> [Verse 1] -> [Bridge] -> [Chorus] -> [Outro]"

    # 3. A Cappella Nasheed leads upfront with pure a cappella genre token & zero NC96 hits
    ns_aca = hds.build_lyria4_arabic_positive_prompts(genre="nasheed", nasheed_style="acapella", dialect="fusha")
    assert ns_aca["sound_arabic_positive"].startswith("أكابيلا صوتية بشرية خالصة بدون موسيقى وبدون أي آلات عزف وبدون إيقاع")
    assert not ns_aca["nc96_banned_tokens_found"]
    assert hds.FLOWMUSIC_CUSTOM_INSTRUCTIONS_NASHEED_ACAPELLA.startswith("أكابيلا صوتية بشرية خالصة")
    assert "بلا تصفيق كفوف حاد" in hds.FLOWMUSIC_CUSTOM_INSTRUCTIONS_PURE_VOCAL_LOCK

    # 4. Iraqi preflight accepts clean 2-hemistich bayt, Iraqi گلبي, and AABA/ABCB 4-line rhyme schemes
    iq_ok = hds.audit_iraqi_latmiya_preflight(
        "[Chorus]\nعلى رمل الطَف تنادي الروح يا مولاي\n[Verse 1]\nباقي الوفا بالگلب لو طالت الأيام\nنرفع راية الصَبُر في غربة الأعوام\nيا غاية الأمل يا صوت المظلومين\nنبقى على عهد الحسين رغم الآلام",
        target_bpm=60.0,
        allow_unwrapped_mustahal=True,
    )
    assert iq_ok["v64_iraqi_preflight_passed"] is True

    # 5. latmiya_style alias on 6-pillar evaluator & calibration key
    assert hds.resolve_genre_calibration_key("latmiya", latmiya_style="modern_studio") == "modern_studio"
    sr = 48000
    n_16 = 16 * sr
    sig = _synth_24edo_vocal(n_16, sr, with_qt=True) + _synth_chest_latm_bed(n_16, sr, bpm=60.0)
    wav_alias = tmp_path / "alias_mod_48k.wav"
    _write_pcm16_wav(wav_alias, sr, np.column_stack((sig, sig)))
    res_alias = hds.evaluate_six_pillars_hussaini_work(
        str(wav_alias),
        genre="latmiya",
        latmiya_style="modern_studio",
        expected_maqam="kurd",
        target_bpm=60.0,
        microscope_output_dir=str(tmp_path / "mic_alias"),
    )
    assert res_alias["calibration_profile"] == "modern_studio"
    assert res_alias["veto_triggered"] is False


def test_v81_soundcraft_mcp_and_session_bridge(tmp_path, capsys):
    """V81 Integration 1: Validate SoundCraft v0.21.0+ MCP config, 4-bus automation, LUFS limiter & CLI."""
    cfg = scb.load_soundcraft_mcp_config()
    assert "soundcraft" in cfg["mcpServers"]
    assert "soundcraft-cli" in cfg["mcpServers"]
    assert cfg["_template_docs"]["soundcraft_min_version"] == "0.21.0"

    auto_trad = hds.build_soundcraft_bus_automation(120.0, genre="latmiya", latmiya_style="traditional_majlis")
    assert auto_trad["transition_mode"] == "nai_mawal_to_nazla"
    assert auto_trad["buses"]["bus_solemn_bed"]["mute"][0]["muted"] is True
    assert auto_trad["buses"]["bus_latm_percussion"]["mute"][0]["muted"] is True
    assert auto_trad["buses"]["bus_latm_percussion"]["mute"][1]["muted"] is False

    auto_nai = hds.build_soundcraft_bus_automation(60.0, genre="nai")
    assert auto_nai["buses"]["bus_latm_percussion"]["mute"][1]["muted"] is True

    auto_mod = hds.build_soundcraft_bus_automation(100.0, genre="latmiya", latmiya_style="modern_studio", transition_sec=14.0)
    assert auto_mod["nai_mawal_window_sec"] == [0.0, 14.0]
    assert auto_mod["buses"]["bus_solemn_bed"]["mute"][0]["muted"] is False

    sr = 48000
    src_dir = tmp_path / "ro_master"
    src_dir.mkdir()
    master_wav = src_dir / "master_48k.wav"
    t = np.arange(4 * sr, dtype=np.float64) / float(sr)
    sig = 0.25 * np.sin(2.0 * np.pi * 165.0 * t)
    _write_pcm16_wav(master_wav, sr, np.column_stack((sig, sig)))

    stems_dir = tmp_path / "stems"
    stems_dir.mkdir()
    for nm in ("vocals.wav", "drums.wav", "other.wav"):
        _write_pcm16_wav(stems_dir / nm, sr, np.column_stack((sig, sig)))

    sess_out = tmp_path / "out_sessions" / "mod_session.json"
    sess = hds.export_soundcraft_session(
        str(master_wav),
        genre="latmiya",
        latmiya_style="modern_studio",
        platform_target="broadcast_tv",
        stems_dir=str(stems_dir),
        output_session_path=str(sess_out),
    )
    assert sess_out.is_file()
    assert sess["soundcraft_min_version"] == "0.21.0"
    assert sess["master_bus"]["target_lufs"] == -23.0
    assert sess["master_bus"]["true_peak_ceiling_dbtp"] == -1.0
    assert len(sess["tracks"]) == 4
    assert sess["artcraft_mcp_batch_payload"]["app"] == "soundcraft"
    assert sess["artcraft_mcp_batch_payload"]["tool"] == "batch"
    assert len(list(src_dir.iterdir())) == 1  # Read-only source directory untouched

    cli_sess = tmp_path / "out_sessions" / "cli_sess.json"
    assert hds.main([
        "--export-soundcraft-session",
        str(master_wav),
        "--genre",
        "nasheed",
        "--nasheed-style",
        "acapella",
        "--platform-target",
        "apple_music",
        "--soundcraft-output",
        str(cli_sess),
    ]) == 0
    cli_data = json.loads(capsys.readouterr().out)
    assert cli_sess.is_file()
    assert cli_data["master_bus"]["target_lufs"] == -16.0
    assert cli_data["buses"]["bus_solemn_bed"]["enabled"] is False


def test_v81_execute_lyria4_pipeline_and_auto_healing_loop(tmp_path, monkeypatch, capsys):
    """V81 Integration 2: Test .env loading, Step-0 lock, session_state.json & Auto-Healing loop (Interactions & generateContent)."""
    dotenv_file = tmp_path / ".env"
    dotenv_file.write_text("# comment\nV81_TEST_ENV_KEY=ok_val\n", encoding="utf-8")
    monkeypatch.delenv("V81_TEST_ENV_KEY", raising=False)
    env_res = l4c.load_dotenv_if_present(str(dotenv_file))
    assert env_res["dotenv_found"] is True
    assert "V81_TEST_ENV_KEY" in env_res["loaded_keys"]

    # Back-to-Front descending order + stem_remove derivation
    fail_audit = {
        "veto_triggered": True,
        "release_ready_8_5_plus": False,
        "gate_findings": ["pop_backbeat_periodicity=0.61", "piano_leakage"],
        "artifact_telemetry": {"piano_leakage_detected": True, "pop_snare_detected": True},
    }
    derived = l4c.derive_auto_healing_plan_from_audit(
        fail_audit,
        "int_00",
        maqam="saba_zamzam",
        bpm=58,
        lyric_repair_windows=[
            {"start_sec": 30, "end_sec": 35, "section_name": "[Verse 1]", "old_lyric": "أ", "new_lyric": "ب"},
            {"start_sec": 120, "end_sec": 134, "section_name": "[Bridge]", "old_lyric": "ج", "new_lyric": "د"},
        ],
    )
    actions = [d["edit_action"] for d in derived]
    assert actions[:2] == ["stem_remove", "stem_remove"]
    inpaint_prompts = [d["prompt_delta"] for d in derived if d["edit_action"] == "lyric_inpaint"]
    assert len(inpaint_prompts) == 2
    assert "2:00 and 2:14" in inpaint_prompts[0]  # Later window first (Back-to-Front!)
    assert "0:30 and 0:40" in inpaint_prompts[1]  # Expanded to >= 10s window

    # 1. Dry-run pipeline (offline validation, Step-0 locked)
    dry_scratch = tmp_path / "pipe_dry"
    dry_res = hds.execute_lyria4_end_to_end_pipeline(
        "[المستهل]\nيا حسين بضمايرنا",
        genre="latmiya",
        latmiya_style="traditional_majlis",
        scratch_dir=str(dry_scratch),
        dry_run=True,
    )
    assert dry_res["dry_run"] is True
    assert dry_res["step_0_locked"] is True
    assert dry_res["nc96_clean"] is True
    assert (dry_scratch / "session_state.json").is_file()

    # 2. Live-mocked Interactions API with Auto-Healing (Turn 0 fails -> Turn 1 stem_remove -> PASS)
    wav_b64 = base64.b64encode(_wav_bytes_48k(dur_sec=4.0, sr=48000)).decode("ascii")
    inter_calls = []

    def _fake_interactions(prompt_text, api_key=None, guide_stem_wav_path=None, previous_interaction_id=None, timeout_sec=300.0):
        _ = (api_key, guide_stem_wav_path, timeout_sec)
        inter_calls.append({"prompt": prompt_text, "prev_id": previous_interaction_id})
        turn_id = f"int_turn_{len(inter_calls) - 1}"
        return {
            "id": turn_id,
            "steps": [{"type": "model_output", "content": [{"type": "audio", "mime_type": "audio/wav", "data": wav_b64}]}],
            "usage": {"total_output_tokens": 0},
        }

    eval_calls = {"n": 0}

    def _fake_eval(wav_p, **_kw):
        _ = wav_p
        eval_calls["n"] += 1
        if eval_calls["n"] == 1:
            return {
                "veto_triggered": True,
                "release_ready_8_5_plus": False,
                "overall_six_pillar_score_10": 4.5,
                "verdict": "REJECTED_DO_NOT_REPLACE_OR_EXTEND",
                "gate_findings": ["pop_backbeat_periodicity=0.62"],
                "artifact_telemetry": {"piano_leakage_detected": False, "pop_snare_detected": True},
            }
        return {
            "veto_triggered": False,
            "release_ready_8_5_plus": True,
            "overall_six_pillar_score_10": 9.75,
            "verdict": "RELEASE_READY_SIX_PILLAR_PASS",
            "gate_findings": [],
            "artifact_telemetry": {"piano_leakage_detected": False, "pop_snare_detected": False},
        }

    monkeypatch.setattr(l4c, "call_lyria4_interactions_api", _fake_interactions)
    pipe_inter = l4c.execute_lyria4_end_to_end_pipeline(
        "[المستهل]\nيا حسين بضمايرنا",
        genre="latmiya",
        latmiya_style="modern_studio",
        api_mode="interactions",
        scratch_dir=str(tmp_path / "pipe_inter"),
        api_key="fake_key",
        six_pillar_evaluator_fn=_fake_eval,
    )
    assert pipe_inter["auto_healing_applied"] is True
    assert len(pipe_inter["healing_history"]) == 1
    assert inter_calls[1]["prev_id"] == "int_turn_0"
    assert pipe_inter["final_audit"]["verdict"] == "RELEASE_READY_SIX_PILLAR_PASS"
    assert pipe_inter["total_billed_usd"] == 0.20
    assert Path(pipe_inter["output_wav_path"]).is_file()

    # 3. Live-mocked generateContent API chaining Part.thought_signature for Back-to-Front lyric_inpaint
    gc_calls = []

    def _fake_gc(prompt_text, api_key=None, guide_stem_wav_path=None, previous_audio_b64=None, thought_signature=None, timeout_sec=300.0):
        _ = (api_key, guide_stem_wav_path, timeout_sec)
        gc_calls.append({"prompt": prompt_text, "has_prev_b64": bool(previous_audio_b64), "sig": thought_signature})
        return {
            "candidates": [
                {
                    "content": {
                        "parts": [
                            {
                                "inlineData": {"mimeType": "audio/wav", "data": wav_b64},
                                "thoughtSignature": f"sig_turn_{len(gc_calls) - 1}",
                            }
                        ]
                    }
                }
            ]
        }

    eval_gc_n = {"n": 0}

    def _fake_eval_gc(wav_p, **_kw):
        _ = wav_p
        eval_gc_n["n"] += 1
        if eval_gc_n["n"] == 1:
            return {
                "veto_triggered": True,
                "release_ready_8_5_plus": False,
                "overall_six_pillar_score_10": 6.5,
                "verdict": "REJECTED_DO_NOT_REPLACE_OR_EXTEND",
                "gate_findings": [],
                "artifact_telemetry": {"piano_leakage_detected": False, "pop_snare_detected": False},
            }
        return {
            "veto_triggered": False,
            "release_ready_8_5_plus": True,
            "overall_six_pillar_score_10": 9.6,
            "verdict": "RELEASE_READY_SIX_PILLAR_PASS",
            "gate_findings": [],
            "artifact_telemetry": {"piano_leakage_detected": False, "pop_snare_detected": False},
        }

    monkeypatch.setattr(l4c, "call_lyria4_generate_content_api", _fake_gc)
    pipe_gc = l4c.execute_lyria4_end_to_end_pipeline(
        "[المستهل]\nيا حسين بضمايرنا",
        genre="latmiya",
        api_mode="generate_content",
        scratch_dir=str(tmp_path / "pipe_gc"),
        api_key="fake_key",
        lyric_repair_windows=[{"start_sec": 60, "end_sec": 72, "section_name": "[Verse 1]", "old_lyric": "س", "new_lyric": "ص"}],
        six_pillar_evaluator_fn=_fake_eval_gc,
    )
    assert pipe_gc["auto_healing_applied"] is True
    assert gc_calls[1]["has_prev_b64"] is True
    assert gc_calls[1]["sig"] == "sig_turn_0"
    assert pipe_gc["has_thought_signature"] is True

    # 4. CLI dry-run smoke
    assert hds.main([
        "--execute-lyria4-pipeline",
        "[المستهل]\nيا حسين بضمايرنا",
        "--scratch-dir",
        str(tmp_path / "pipe_cli"),
        "--pipeline-dry-run",
    ]) == 0
    assert json.loads(capsys.readouterr().out)["step_0_locked"] is True


def test_v81_microscope_065x_and_parselmouth_24edo_contour(tmp_path, monkeypatch, capsys):
    """V81 Integration 3: Verify 0.65x FFmpeg microscope & Parselmouth/fallback 24-EDO vs 12-TET pitch contour."""
    sr = 48000
    src_dir = tmp_path / "ro_audio"
    src_dir.mkdir()
    qt_wav = src_dir / "saba_24edo_48k.wav"
    n_s = 6 * sr
    voc_qt = _synth_24edo_vocal(n_s, sr, with_qt=True)
    _write_pcm16_wav(qt_wav, sr, np.column_stack((voc_qt, voc_qt)))

    mic_dir = tmp_path / "mic_out"
    mic = hds.render_phoneme_microscope_065x(str(qt_wav), output_dir=str(mic_dir))
    assert Path(mic["output_wav_path"]).is_file()
    assert mic["output_wav_path"].endswith("_microscope_0.65x.wav")
    assert mic["microscope_duration_sec"] > mic["source_duration_sec"] * 1.40
    assert len(list(src_dir.iterdir())) == 1  # Read-only source preserved

    # NumPy time-stretch fallback when ffmpeg absent
    monkeypatch.setattr(shutil, "which", lambda _name: None)
    mic_fb = hds.render_phoneme_microscope_065x(str(qt_wav), output_dir=str(tmp_path / "mic_fb"))
    assert mic_fb["engine"] == "numpy_time_stretch_fallback"
    assert Path(mic_fb["output_wav_path"]).is_file()
    monkeypatch.undo()

    # Fallback autocorrelation backend on true 24-EDO audio
    monkeypatch.setattr(spe, "_try_load_optional_module", lambda _name: None)
    c_fb = spe.extract_24edo_maqam_pitch_contour(str(qt_wav), expected_maqam="saba", tonic_hz=146.83)
    assert c_fb["backend_used"] == "scipy_autocorr"
    assert c_fb["voiced_frames_count"] > 20
    assert c_fb["maqam_24edo_verified"] is True
    assert c_fb["quarter_tone_24edo_hit_ratio"] > 0.10

    # Mocked Parselmouth backend: 24-EDO quarter-tone pass vs 12-TET Western collapse detection
    def _build_fake_parselmouth(freqs_arr):
        pitch_obj = types.SimpleNamespace(selected_array={"frequency": np.asarray(freqs_arr, dtype=np.float64)})
        sound_obj = types.SimpleNamespace(to_pitch_ac=lambda **_kw: pitch_obj)
        return types.SimpleNamespace(Sound=lambda _path: sound_obj)

    # 150c neutral second (~160.15 Hz over D3 146.83 Hz) + tonic
    pm_qt = _build_fake_parselmouth(([146.83] * 20) + ([160.15] * 25) + ([174.61] * 15))
    monkeypatch.setattr(spe, "_try_load_optional_module", lambda nm: pm_qt if nm == "parselmouth" else None)
    c_pm_qt = spe.extract_24edo_maqam_pitch_contour(str(qt_wav), expected_maqam="saba", tonic_hz=146.83)
    assert c_pm_qt["backend_used"] == "parselmouth"
    assert c_pm_qt["quarter_tone_24edo_hit_ratio"] > 0.30
    assert c_pm_qt["western_12tet_collapse_detected"] is False

    # Pure 12-TET semitones (0c, 200c, 500c -> zero quarter-tones!)
    pm_12 = _build_fake_parselmouth(([146.83] * 20) + ([164.81] * 20) + ([196.00] * 20))
    monkeypatch.setattr(spe, "_try_load_optional_module", lambda nm: pm_12 if nm == "parselmouth" else None)
    c_pm_12 = spe.extract_24edo_maqam_pitch_contour(str(qt_wav), expected_maqam="saba", tonic_hz=146.83)
    assert c_pm_12["backend_used"] == "parselmouth"
    assert c_pm_12["western_12tet_collapse_detected"] is True
    assert c_pm_12["maqam_24edo_verified"] is False
    monkeypatch.undo()

    # Auto-wired inside evaluate_six_pillars_hussaini_work + CLI flags
    six = hds.evaluate_six_pillars_hussaini_work(
        str(qt_wav),
        genre="nai",
        expected_maqam="saba",
        auto_microscope_065x=True,
        microscope_output_dir=str(tmp_path / "mic_six"),
    )
    assert six["microscope_065x"] is not None
    assert Path(six["microscope_065x"]["output_wav_path"]).is_file()
    assert "pitch_contour_24edo_telemetry" in six

    assert hds.main(["--render-microscope-065x", str(qt_wav), "--scratch-dir", str(tmp_path / "mic_cli")]) == 0
    assert json.loads(capsys.readouterr().out)["speed"] == 0.65
    assert hds.main(["--extract-pitch-contour", str(qt_wav), "--maqam-drone", "saba"]) == 0
    assert "quarter_tone_24edo_hit_ratio" in json.loads(capsys.readouterr().out)


def test_v81_demucs_safe_guide_separation(tmp_path, monkeypatch, capsys):
    """V81 Integration 4: Verify Demucs GPU/CPU vocal deletion, 48 kHz merge & 3s-307s Lyria 4 reference gate."""
    sr = 48000
    ro_dir = tmp_path / "ro_ref"
    ro_dir.mkdir()
    ref_wav = ro_dir / "majlis_ref_5s.wav"
    n_s = 5 * sr
    t = np.arange(n_s, dtype=np.float64) / float(sr)
    bed = _synth_chest_latm_bed(n_s, sr, bpm=60.0)
    voc = 0.25 * np.sin(2.0 * np.pi * 220.0 * t)
    _write_pcm16_wav(ref_wav, sr, np.column_stack((bed + voc, bed + voc)))

    # 1. Mocked Demucs + CUDA GPU detection
    fake_torch = types.SimpleNamespace(cuda=types.SimpleNamespace(is_available=lambda: True))
    orig_import = importlib.import_module
    monkeypatch.setattr(
        importlib,
        "import_module",
        lambda name, *a, **kw: fake_torch if name == "torch" else orig_import(name, *a, **kw),
    )
    orig_find_spec = importlib.util.find_spec
    monkeypatch.setattr(
        importlib.util,
        "find_spec",
        lambda name, *a, **kw: object() if name == "demucs" else orig_find_spec(name, *a, **kw),
    )

    sep_scratch = tmp_path / "demucs_work"
    created_vocals_holder = {}

    def _fake_demucs_run(cmd, check=True):
        _ = check
        out_idx = cmd.index("-o") + 1
        out_root = Path(cmd[out_idx])
        stem_dir = out_root / "htdemucs" / ref_wav.stem
        stem_dir.mkdir(parents=True, exist_ok=True)
        voc_p = stem_dir / "vocals.wav"
        _write_pcm16_wav(voc_p, sr, np.column_stack((voc, voc)))
        _write_pcm16_wav(stem_dir / "drums.wav", sr, np.column_stack((bed, bed)))
        _write_pcm16_wav(stem_dir / "bass.wav", sr, np.column_stack((0.15 * np.sin(2.0 * np.pi * 73.4 * t), 0.15 * np.sin(2.0 * np.pi * 73.4 * t))))
        _write_pcm16_wav(stem_dir / "other.wav", sr, np.zeros((n_s, 2), dtype=np.float64))
        created_vocals_holder["path"] = voc_p

    monkeypatch.setattr(subprocess, "run", _fake_demucs_run)
    guide_out = tmp_path / "safe_out" / "guide_demucs_48k.wav"
    res_demucs = dm.extract_safe_instrumental_guide(
        str(ref_wav),
        output_wav_path=str(guide_out),
        scratch_dir=str(sep_scratch),
        prefer_cuda=True,
    )
    assert res_demucs["device_used"] == "cuda"
    assert res_demucs["vocals_stem_deleted"] is True
    assert not created_vocals_holder["path"].exists()  # Vocals stem physically removed!
    assert res_demucs["gemini_api_lyria4_upload_safe"] is True
    assert res_demucs["validation"]["valid_window"] is True
    assert guide_out.is_file()
    assert len(list(ro_dir.iterdir())) == 1  # Read-only reference dir untouched
    monkeypatch.undo()

    # 2. Missing Demucs raises actionable error by default, succeeds with --allow-guide-fallback
    monkeypatch.setattr(importlib.util, "find_spec", lambda name, *a, **kw: None if name == "demucs" else orig_find_spec(name, *a, **kw))
    monkeypatch.setattr(shutil, "which", lambda name: None if name == "demucs" else shutil.which.__wrapped__(name) if hasattr(shutil.which, "__wrapped__") else None)
    with pytest.raises(RuntimeError, match="Demucs is not installed"):
        dm.extract_safe_instrumental_guide(str(ref_wav), output_wav_path=str(tmp_path / "fail.wav"), allow_spectral_fallback=False)

    fb_out = tmp_path / "safe_out" / "guide_fb_48k.wav"
    assert hds.main([
        "--extract-safe-guide",
        str(ref_wav),
        "--output",
        str(fb_out),
        "--scratch-dir",
        str(tmp_path / "fb_work"),
        "--allow-guide-fallback",
    ]) == 0
    fb_data = json.loads(capsys.readouterr().out)
    assert fb_data["separation_engine"] == "mid_side_lowpass_fallback"
    assert fb_data["gemini_api_lyria4_upload_safe"] is True
    assert fb_out.is_file()


def test_v81_timed_tashkeel_manifest_and_ffmpeg_lyric_preview(tmp_path, capsys):
    """V81 Integration 5: Verify Tashkeel SRT/JSON manifest ([pause: 0.4s], section tags) & FFmpeg MP4 preview."""
    sr = 48000
    ro_dir = tmp_path / "ro_master_vis"
    ro_dir.mkdir()
    wav_p = ro_dir / "master_4s.wav"
    t = np.arange(4 * sr, dtype=np.float64) / float(sr)
    sig = 0.25 * np.sin(2.0 * np.pi * 146.83 * t)
    _write_pcm16_wav(wav_p, sr, np.column_stack((sig, sig)))

    poem = (
        "[المستهل]\n"
        "يا حُسين .. بضَمايرنا\n"
        "[النزلة]\n"
        "دمع زينب .. على التُربان\n"
        "[الكسرة]\n"
        "بَعدك يبو اليِمّه .. دليلي مجروح"
    )
    vis_dir = tmp_path / "visual_out"
    manifest = hds.export_timed_lyrics_manifest(
        poem_text=poem,
        mastered_wav_path=str(wav_p),
        dialect="iraqi",
        bpm=58.0,
        output_dir=str(vis_dir),
        base_name="hussaini_test",
    )
    srt_p = Path(manifest["srt_path"])
    json_p = Path(manifest["json_path"])
    assert srt_p.is_file() and json_p.is_file()
    assert len(list(ro_dir.iterdir())) == 1  # Read-only audio untouched
    srt_txt = srt_p.read_text(encoding="utf-8")
    assert "[Intro]" in srt_txt and "[Chorus]" in srt_txt and "[Outro]" in srt_txt
    assert "-->" in srt_txt
    assert any("[pause: 0.4s]" in c["text_with_pauses"] for c in manifest["cues"])
    assert manifest["filmcraft_command_batch"]["app"] == "filmcraft"

    # Real FFmpeg lyric preview video
    mp4_out = tmp_path / "preview_out" / "lyric_preview.mp4"
    prev = hds.render_lyric_preview_video(
        mastered_wav_path=str(wav_p),
        poem_text=poem,
        output_mp4_path=str(mp4_out),
        dialect="iraqi",
        bpm=58.0,
        resolution="640x360",
        fps=12,
    )
    assert mp4_out.is_file() and prev["size_bytes"] > 1024

    # CLI flags smoke test
    assert hds.main([
        "--export-timed-lyrics",
        poem,
        "--input",
        str(wav_p),
        "--scratch-dir",
        str(tmp_path / "cli_vis"),
    ]) == 0
    assert json.loads(capsys.readouterr().out)["cue_count"] >= 5

    cli_mp4 = tmp_path / "cli_vis" / "cli_preview.mp4"
    assert hds.main([
        "--render-lyric-preview",
        str(wav_p),
        "--poem-text",
        poem,
        "--preview-output",
        str(cli_mp4),
    ]) == 0
    assert cli_mp4.is_file()


def test_v81_addon_remix_archive_vocal(tmp_path, capsys):
    """V81 Add-On 1: Verify archive vocal isolation, 24-EDO/BPM lock, NC96 Lyria 4 payload, 48 kHz master & SoundCraft."""
    sr = 48000
    ro_dir = tmp_path / "ro_archive"
    ro_dir.mkdir()
    arch_wav = ro_dir / "archive_radood_5s.wav"
    n_s = 5 * sr
    voc = _synth_24edo_vocal(n_s, sr, with_qt=True)
    _write_pcm16_wav(arch_wav, sr, np.column_stack((voc, voc)))

    out_wav = tmp_path / "remix_out" / "remixed_48k.wav"
    scratch = tmp_path / "remix_scratch"
    res = hds.remix_archive_radood_vocal(
        str(arch_wav),
        output_wav_path=str(out_wav),
        maqam="auto",
        style="modern_studio",
        scratch_dir=str(scratch),
    )
    assert out_wav.is_file()
    assert res["sample_rate_hz"] == 48000
    assert res["nc96_clean"] is True
    assert res["waqar_anti_pop_passed"] is True
    assert res["root_pitch_hz"] > 60.0
    assert 54.0 <= res["effective_bpm"] <= 76.0
    assert Path(res["isolated_vocal_path"]).is_file()
    assert Path(res["soundcraft_session_path"]).is_file()
    assert abs(res["integrated_lufs"] - (-14.0)) <= 1.5
    assert res["true_peak_dbtp"] <= -0.8
    assert len(list(ro_dir.iterdir())) == 1  # Read-only archive untouched

    cli_out = tmp_path / "remix_out" / "cli_remixed_48k.wav"
    assert hds.main([
        "--remix-archive-vocal",
        str(arch_wav),
        "--maqam-drone",
        "saba",
        "--style",
        "modern_studio",
        "--output",
        str(cli_out),
        "--scratch-dir",
        str(tmp_path / "remix_cli_scratch"),
    ]) == 0
    cli_data = json.loads(capsys.readouterr().out)
    assert cli_out.is_file()
    assert cli_data["effective_maqam"] == "saba"
    assert cli_data["style"] == "modern_studio"


def test_v81_addon_mashup_atwar(tmp_path, capsys):
    """V81 Add-On 2: Verify two-Tor Maqam compatibility check, +/-1 semitone recommendation, drone bridge & SoundCraft."""
    sr = 48000
    ro_dir = tmp_path / "ro_mashup"
    ro_dir.mkdir()
    n_s = 5 * sr
    t = np.arange(n_s, dtype=np.float64) / float(sr)
    p1_sig = _synth_24edo_vocal(n_s, sr, with_qt=True)  # D3 ~146.83 Hz
    # Part 2 shifted up ~2 semitones (~164.81 Hz) + chest latm to trigger harmonic warning & +/-1 semitone cap
    p2_voc = 0.35 * np.sin(2.0 * np.pi * 164.81 * t) + 0.12 * np.sin(2.0 * np.pi * 329.62 * t)
    p2_sig = p2_voc + _synth_chest_latm_bed(n_s, sr, bpm=60.0)
    p1_wav = ro_dir / "part1_nai.wav"
    p2_wav = ro_dir / "part2_nazla.wav"
    _write_pcm16_wav(p1_wav, sr, np.column_stack((p1_sig, p1_sig)))
    _write_pcm16_wav(p2_wav, sr, np.column_stack((p2_sig, p2_sig)))

    out_wav = tmp_path / "mashup_out" / "mashup_48k.wav"
    res = hds.mashup_two_atwar_tracks(
        str(p1_wav),
        str(p2_wav),
        output_wav_path=str(out_wav),
        bridge_duration_sec=4.0,
        auto_pitch_align=True,
        scratch_dir=str(tmp_path / "mashup_scratch"),
    )
    assert out_wav.is_file()
    assert res["sample_rate_hz"] == 48000
    assert res["bridge_duration_sec"] == 4.0
    assert -1.0 <= res["recommended_pitch_shift_semitones"] <= 1.0
    assert res["harmonic_warnings"]
    assert res["applied_pitch_shift_semitones"] == res["recommended_pitch_shift_semitones"]
    assert Path(res["soundcraft_session_path"]).is_file()
    assert res["mashup_automation"]["transition_mode"] == "two_tor_mashup_crossfade_bridge"
    assert res["mashup_automation"]["buses"]["bus_latm_percussion"]["mute"][0]["muted"] is True
    assert res["mashup_automation"]["buses"]["bus_latm_percussion"]["mute"][1]["muted"] is False
    assert len(list(ro_dir.iterdir())) == 2  # Read-only sources untouched

    cli_out = tmp_path / "mashup_out" / "cli_mashup_48k.wav"
    assert hds.main([
        "--mashup-atwar",
        str(p1_wav),
        str(p2_wav),
        "--bridge-duration",
        "3.0",
        "--output",
        str(cli_out),
        "--scratch-dir",
        str(tmp_path / "mashup_cli_scratch"),
    ]) == 0
    assert cli_out.is_file()
    assert json.loads(capsys.readouterr().out)["bridge_duration_sec"] == 3.0


def test_v81_addon_restore_outdoor_majlis(tmp_path, capsys):
    """V81 Add-On 3: Verify 80 Hz wind HPF, 2.2-4.5 kHz PA horn taming, Vocal Rider & latmiya/zanjeel/shor profiles."""
    sr = 48000
    ro_dir = tmp_path / "ro_outdoor"
    ro_dir.mkdir()
    n_s = 5 * sr
    t = np.arange(n_s, dtype=np.float64) / float(sr)
    # Build synthetic outdoor procession audio: 40 Hz wind rumble + varying-distance Radood + 3.2 kHz PA horn glare + crowd
    wind_rumble = 0.28 * np.sin(2.0 * np.pi * 40.0 * t)
    distance_env = np.where(t < 2.5, 1.0, 0.35)
    radood = distance_env * _synth_24edo_vocal(n_s, sr, with_qt=True)
    pa_horn = 0.22 * np.sin(2.0 * np.pi * 3200.0 * t)
    crowd_side = 0.14 * np.sin(2.0 * np.pi * 310.0 * t)
    chest = _synth_chest_latm_bed(n_s, sr, bpm=60.0)
    left = wind_rumble + radood + pa_horn + chest + crowd_side
    right = wind_rumble + radood + pa_horn + chest - crowd_side
    raw_wav = ro_dir / "outdoor_raw_5s.wav"
    _write_pcm16_wav(raw_wav, sr, np.column_stack((left, right)))

    for p_type in ("latmiya", "zanjeel", "shor"):
        out_p = tmp_path / "outdoor_out" / f"restored_{p_type}_48k.wav"
        res = hds.restore_outdoor_majlis_recording(
            str(raw_wav),
            output_wav_path=str(out_p),
            procession_type=p_type,
            scratch_dir=str(tmp_path / f"outdoor_scratch_{p_type}"),
        )
        assert out_p.is_file()
        assert res["sample_rate_hz"] == 48000
        assert res["procession_type"] == p_type
        assert res["wind_hpf_hz"] == 80.0
        assert res["pa_horn_tamed_band_hz"] == [2200.0, 4500.0]
        assert res["vocal_rider_applied"] is True
        assert abs(res["integrated_lufs"] - (-14.0)) <= 1.5
        assert res["true_peak_dbtp"] <= -0.8

        # Confirm sub-65 Hz wind rumble energy dropped significantly vs raw input
        _, rest_st, _, _ = dm.read_wav_any_depth(str(out_p), return_stereo=True, target_sr=sr)
        raw_sub = float(np.mean(dm.butter_filter(0.5 * (left + right), 60.0, sr, btype="low", order=3) ** 2))
        rest_sub = float(np.mean(dm.butter_filter(0.5 * (rest_st[:, 0] + rest_st[:, 1]), 60.0, sr, btype="low", order=3) ** 2))
        assert rest_sub < raw_sub * 0.5

    assert len(list(ro_dir.iterdir())) == 1  # Read-only outdoor audio untouched

    with pytest.raises(ValueError):
        hds.restore_outdoor_majlis_recording(str(raw_wav), procession_type="invalid_mode")

    cli_out = tmp_path / "outdoor_out" / "cli_zanjeel_48k.wav"
    assert hds.main([
        "--restore-outdoor-majlis",
        str(raw_wav),
        "--procession-type",
        "zanjeel",
        "--output",
        str(cli_out),
        "--scratch-dir",
        str(tmp_path / "outdoor_cli_scratch"),
    ]) == 0
    cli_data = json.loads(capsys.readouterr().out)
    assert cli_out.is_file()
    assert cli_data["procession_type"] == "zanjeel"


def test_v82_live_trial_bugfixes_headers_2x_bpm_cwd_scratch_and_zero_drone_guide(tmp_path, monkeypatch):
    """V82 Bugfixes: Preserve English headers, stop 2x-BPM LRA false veto, keep scratch in CWD & zero trad guide drone."""
    # Bug 1: Canonical English [Chorus]/[Verse 1]/[Bridge] headers preserved cleanly in format_clean_lyrics & SRT
    eng_poem = "[Chorus]\nيا حسين روحي فداك\n[Verse 1]\nجيتك بدمعي وحزني\n[Bridge]\nناديت يا بو الفضل\n[Outro]\nممم"
    cleaned = hds.format_clean_lyrics_for_lyria4(eng_poem, dialect="iraqi")["clean_lyria4_lyrics"]
    for tag in ("[Chorus]", "[Verse 1]", "[Bridge]", "[Outro]"):
        assert tag in cleaned
    assert "[المقطع]" not in cleaned

    sr = 48000
    wav_4s = tmp_path / "hdr_4s.wav"
    t = np.arange(4 * sr, dtype=np.float64) / float(sr)
    sig = 0.25 * np.sin(2.0 * np.pi * 146.83 * t)
    _write_pcm16_wav(wav_4s, sr, np.column_stack((sig, sig)))
    man = hds.export_timed_lyrics_manifest(eng_poem, str(wav_4s), output_dir=str(tmp_path / "vis_hdr"))
    sections_seen = [c["section"] for c in man["cues"]]
    assert "[Chorus]" in sections_seen and "[Verse 1]" in sections_seen and "[Bridge]" in sections_seen

    # Bug 2: 2x-BPM harmonic doubling with clean LRA (5.22) & zero pop snare (0.309) must NOT trigger fast_pop_rush veto
    n_16 = 16 * sr
    voc_qt = _synth_24edo_vocal(n_16, sr, with_qt=True)
    chest = _synth_chest_latm_bed(n_16, sr, bpm=58.0)
    wav_2x = tmp_path / "clean_2x_bpm.wav"
    _write_pcm16_wav(wav_2x, sr, np.column_stack((voc_qt + chest, voc_qt + chest)))
    orig_gt = spe.audit_latmiya_audio_ground_truth
    orig_aud = spe.audit_rendered_audio

    def _mock_2x_gt(*args, **kwargs):
        out = orig_gt(*args, **kwargs)
        out["estimated_bpm"] = 117.0  # 2x harmonic doubling of 58 BPM!
        return out

    def _mock_lra_aud(*args, **kwargs):
        out = orig_aud(*args, **kwargs)
        out["duration_sec"] = 240.0
        out["lra_lu"] = 5.22
        return out

    monkeypatch.setattr(spe, "audit_latmiya_audio_ground_truth", _mock_2x_gt)
    monkeypatch.setattr(spe, "audit_rendered_audio", _mock_lra_aud)
    res_2x = spe.evaluate_six_pillars_hussaini_work(
        str(wav_2x), genre="latmiya", style="modern_studio", expected_maqam="lami", target_bpm=58.0, microscope_output_dir=str(tmp_path / "mic_2x")
    )
    assert res_2x["synth_wall_telemetry"]["synth_pad_or_pop_wall_detected"] is False
    assert res_2x["veto_triggered"] is False
    monkeypatch.undo()

    # Bug 3: Default scratch outputs stay in Path.cwd()/scratch, NEVER polluting ROOT_DIR/scratch
    cwd_box = tmp_path / "isolated_cwd"
    cwd_box.mkdir()
    monkeypatch.chdir(cwd_box)
    mic_cwd = hds.render_phoneme_microscope_065x(str(wav_4s))
    assert Path(mic_cwd["output_wav_path"]).is_relative_to(cwd_box / "scratch")
    assert not (ROOT_DIR / "scratch" / "microscope" / Path(mic_cwd["output_wav_path"]).name).exists()
    monkeypatch.undo()

    # Bug 4: traditional_majlis guide stem has ZERO melodic drone (>240 Hz energy negligible vs <180 Hz chest-latm)
    trad_guide = tmp_path / "trad_nodrone_guide.wav"
    g_meta = hds.export_lyria4_instrumental_guide_stem(
        str(trad_guide), maqam="saba_zamzam", bpm=58, duration_sec=6.0, genre="latmiya", style="traditional_majlis"
    )
    assert g_meta["drone_included"] is False
    _, g_st, _, _ = dm.read_wav_any_depth(str(trad_guide), return_stereo=True, target_sr=sr)
    mono_g = 0.5 * (g_st[:, 0] + g_st[:, 1])
    low_e = float(np.mean(dm.butter_filter(mono_g, 190.0, sr, btype="low", order=3) ** 2))
    hi_e = float(np.mean(dm.butter_filter(mono_g, 280.0, sr, btype="high", order=3) ** 2))
    assert low_e > 1e-5 and hi_e < low_e * 0.05


def test_v82_soundcraft_32f_and_loopcraft_96ppq_bridges(tmp_path, monkeypatch, capsys):
    """V82 Bridges: Verify real SoundCraft v0.21.0 .scscript/32f/CLI execution & LoopCraft 96-PPQ sequencer."""
    cfg = scb.load_soundcraft_mcp_config()
    assert "loopcraft" in cfg["mcpServers"]
    assert cfg["mcpServers"]["soundcraft"]["env"]["SOUNDCRAFT_BIT_DEPTH"] == "32f"

    sr = 48000
    src_wav = tmp_path / "sc_in_48k.wav"
    t = np.arange(3 * sr, dtype=np.float64) / float(sr)
    sig = 0.25 * np.sin(2.0 * np.pi * 165.0 * t)
    _write_pcm16_wav(src_wav, sr, np.column_stack((sig, sig)))

    # 1. LoopCraft 96-PPQ pattern generation across Latm + Nasheed Daf (32-bit float WAV + .loopscript + .loopproj)
    lc_dir = tmp_path / "loopcraft_out"
    lc_res = hds.build_hussaini_loopcraft_project(
        pattern_style="modern_studio", bpm=58.0, bars=4, output_dir=str(lc_dir), bit_depth="32f", execute_cli=False
    )
    assert lc_res["ppq"] == 96 and lc_res["step_ticks"] == 24
    assert lc_res["bit_depth"] == "32-bit float"
    assert lc_res["is_chest_latm"] is True
    assert Path(lc_res["loopscript_path"]).is_file()
    assert Path(lc_res["loopproj_path"]).is_file()
    assert Path(lc_res["output_wav_path"]).is_file()
    assert dm.read_wav_any_depth(lc_res["output_wav_path"])[3] == "32-bit Float"
    assert "transport.tempo" in Path(lc_res["loopscript_path"]).read_text(encoding="utf-8")

    lc_daf = lcb.build_hussaini_loopcraft_project(
        pattern_style="nasheed_daf", bpm=92.0, bars=2, output_dir=str(lc_dir), bit_depth="16", execute_cli=False
    )
    assert lc_daf["is_chest_latm"] is False
    assert dm.read_wav_any_depth(lc_daf["output_wav_path"])[3] == "16-bit PCM"
    with pytest.raises(ValueError):
        lcb.build_hussaini_loopcraft_project(pattern_style="invalid_style", output_dir=str(lc_dir))

    # 2. SoundCraft v0.21.0 real commands (.scscript + 32f + CLAP/VST3 + LoopCraft stem) & mocked headless execution
    sc_dir = tmp_path / "soundcraft_exec"
    sess = scb.export_soundcraft_session(
        str(src_wav),
        genre="latmiya",
        latmiya_style="modern_studio",
        output_session_path=str(sc_dir / "real_v82_sess.json"),
        bit_depth="32f",
        clap_vst3_plugins=["clap:org.example.solemn_eq"],
        loopcraft_rhythm_wav=lc_res["output_wav_path"],
    )
    assert sess["bit_depth"] == "32-bit float"
    assert Path(sess["scscript_path"]).is_file()
    scscript_txt = Path(sess["scscript_path"]).read_text(encoding="utf-8")
    for real_cmd in ("session.new", "setup.session", "mix.new_bus", "track.new", "file.import_audio", "mix.insert", "mix.send", "automation.set_point", "session.save", "file.bounce_mix"):
        assert real_cmd in scscript_txt
    assert '"bit_depth": "32f"' in scscript_txt
    assert "clap:org.example.solemn_eq" in scscript_txt

    # Mocked soundcraft-cli headless bounce success & missing-binary graceful report
    monkeypatch.setattr(scb, "discover_soundcraft_cli", lambda cli_path=None: None)
    no_cli = scb.execute_soundcraft_session(str(src_wav), output_dir=str(tmp_path / "sc_nocli"))
    assert no_cli["executed_headless"] is False and no_cli["soundcraft_cli_found"] is False

    def _fake_sc_run(cmd, capture_output=True, text=True, check=False):
        _ = (capture_output, text, check)
        script_lines = Path(cmd[2]).read_text(encoding="utf-8").splitlines()
        for ln in script_lines:
            if ln.startswith("session.save "):
                p_save = Path(json.loads(ln.split(" ", 1)[1])["path"])
                p_save.write_text('{"version":1}', encoding="utf-8")
            elif ln.startswith("file.bounce_mix "):
                p_bnc = Path(json.loads(ln.split(" ", 1)[1])["path"])
                _write_float32_wav(p_bnc, sr, np.column_stack((sig, sig)).astype(np.float32))
        return types.SimpleNamespace(returncode=0, stdout='{"bit_depth":"Float32"}', stderr="")

    monkeypatch.setattr(scb, "discover_soundcraft_cli", lambda cli_path=None: "soundcraft-cli")
    monkeypatch.setattr(subprocess, "run", _fake_sc_run)
    ok_cli = hds.execute_soundcraft_session(str(src_wav), output_dir=str(tmp_path / "sc_okcli"), bit_depth="32f")
    assert ok_cli["executed_headless"] is True
    assert ok_cli["scraft_saved"] is True
    assert ok_cli["bounced_wav_exists"] is True
    monkeypatch.undo()

    # CLI smoke for --probe-audio-toolchain & --build-loopcraft-rhythm
    assert hds.main(["--probe-audio-toolchain"]) == 0
    assert "soundcraft_cli" in json.loads(capsys.readouterr().out)["tools"]
    assert hds.main(["--build-loopcraft-rhythm", "bahrani_thulathi", "--bpm", "66", "--bars", "2", "--scratch-dir", str(tmp_path / "lc_cli")]) == 0
    assert json.loads(capsys.readouterr().out)["pattern_style"] == "bahrani_thulathi"


def test_v82_surgical_rescue_router_and_out_of_the_box_tools(tmp_path, capsys):
    """V82/V83 Quality-Sovereign Router & Precision Splicing Tools: Verify 5-way quality routing & Chorus Transplant."""
    # 1. Quality-Sovereign 5-Way Router routes words to Flow Music (Back-to-Front), leaked instruments to GPU Demucs,
    #    8-stage mix & LRA to SoundCraft, organic percussion to LoopCraft, and clean chorus clones to precision splicer
    fake_six = {
        "artifact_telemetry": {"pop_snare_detected": True, "piano_leakage_detected": False, "max_snare_periodicity": 0.62, "snare_hits_per_min": 24.0},
        "ground_truth_telemetry": {"throat_harshness_vs_warmth_db": -3.1},
        "synth_wall_telemetry": {"lra_lu": 1.8, "duration_sec": 120.0},
        "gate_findings": ["missing_chest_latm_pulse"],
    }
    ear_defects = [
        {"type": "mispronounced_word", "start_sec": 45.0, "end_sec": 56.0, "section_name": "[Verse 1]", "old_lyric": "أ", "new_lyric": "ب"},
        {"type": "makharij_error", "start_sec": 156.0, "end_sec": 168.0, "section_name": "[Verse 2]", "old_lyric": "الصيران", "new_lyric": "الصِيوان"},
        {"type": "choir_canon_overlap_with_clean_anchor", "anchor_start_sec": 18.0, "anchor_end_sec": 51.5, "start_sec": 86.0, "end_sec": 120.0},
        {"type": "leaked_melodic_interlude", "start_sec": 113.0, "end_sec": 129.0},
    ]
    plan = hds.route_quality_first_studio_plan(six_pillar_report=fake_six, ear_defects=ear_defects, interaction_or_song_id="song_99", maqam="lami", bpm=58)
    assert plan["quality_sovereignty_enforced"] is True
    assert plan["lyria4_editor_actions"] == 2
    assert plan["local_gpu_and_daw_actions"] >= 3
    routes_seen = {a["route"] for a in plan["actions"]}
    assert routes_seen == {
        "flowmusic_lyria4_editor",
        "gpu_demucs_neural_separation",
        "soundcraft_daw_8stage",
        "loopcraft_organic_rhythm",
        "precision_chorus_anchor_splice",
    }
    flow_acts = [a for a in plan["actions"] if a["route"] == "flowmusic_lyria4_editor"]
    assert flow_acts[0]["start_sec"] > flow_acts[1]["start_sec"]  # Back-to-Front descending!

    # Acoustic-only defects route cleanly without unnecessary lyric inpaints
    acoustic_plan = srr.route_surgical_rescue_plan(six_pillar_report=fake_six, ear_defects=[])
    assert acoustic_plan["lyria4_editor_actions"] == 0
    assert any(a["defect_type"] == "crushed_dynamic_lra" for a in acoustic_plan["actions"])

    # 2. Precision Tool #1: transplant_clean_chorus_anchor (NCC beat-phase alignment + 32f + .scscript)
    sr = 48000
    n_12 = 12 * sr
    t_12 = np.arange(n_12, dtype=np.float64) / float(sr)
    chest = _synth_chest_latm_bed(n_12, sr, bpm=60.0)
    clean_vox = 0.28 * np.sin(2.0 * np.pi * 196.0 * t_12)
    # Contaminate 7.0s-10.0s with an offending 950 Hz canon clash while 1.0s-4.0s stays clean
    clash = np.where((t_12 >= 7.0) & (t_12 <= 10.0), 0.35 * np.sin(2.0 * np.pi * 950.0 * t_12), 0.0)
    ro_dir = tmp_path / "ro_surgical"
    ro_dir.mkdir()
    src_tr = ro_dir / "chorus_clash_12s.wav"
    _write_pcm16_wav(src_tr, sr, np.column_stack((chest + clean_vox + clash, chest + clean_vox + clash)))

    tr_out = tmp_path / "surgical_out" / "chorus_rescued_32f.wav"
    tr_res = hds.transplant_clean_chorus_anchor(
        str(src_tr),
        output_wav_path=str(tr_out),
        anchor_start_sec=1.0,
        anchor_end_sec=4.0,
        target_windows=[(7.0, 10.0)],
        bit_depth="32f",
    )
    assert tr_out.is_file()
    assert tr_res["transplants_applied"] == 1
    assert tr_res["bit_depth"] == "32-bit float"
    assert Path(tr_res["soundcraft_script_path"]).is_file()
    _, rescued_st, _, depth_str = dm.read_wav_any_depth(str(tr_out), return_stereo=True, target_sr=sr)
    assert depth_str == "32-bit Float"
    # Verify 950 Hz clash inside transplanted window dropped dramatically!
    w_s, w_e = int(7.3 * sr), int(9.5 * sr)
    raw_950 = float(np.mean(dm.butter_filter((chest + clean_vox + clash)[w_s:w_e], [850.0, 1050.0], sr, btype="band", order=3) ** 2))
    res_950 = float(np.mean(dm.butter_filter(rescued_st[w_s:w_e, 0], [850.0, 1050.0], sr, btype="band", order=3) ** 2))
    assert res_950 < raw_950 * 0.15

    # 3. Tool #2: attenuate_unwanted_melodic_interlude (fallback sub-preserving suppressor)
    sax_solo = np.where((t_12 >= 4.0) & (t_12 <= 7.0), 0.35 * np.sin(2.0 * np.pi * 660.0 * t_12), 0.0)
    src_sax = ro_dir / "sax_interlude_12s.wav"
    _write_pcm16_wav(src_sax, sr, np.column_stack((chest + sax_solo, chest + sax_solo)))
    att_out = tmp_path / "surgical_out" / "interlude_clean_32f.wav"
    att_res = hds.attenuate_unwanted_melodic_interlude(
        str(src_sax),
        output_wav_path=str(att_out),
        windows=[(4.0, 7.0)],
        attenuation_db=-18.0,
        preserve_low_hz=210.0,
        bit_depth="32f",
    )
    assert att_out.is_file() and len(att_res["windows_attenuated_sec"]) == 1
    _, att_st, _, _ = dm.read_wav_any_depth(str(att_out), return_stereo=True, target_sr=sr)
    i0, i1 = int(4.5 * sr), int(6.5 * sr)
    raw_hi = float(np.mean(dm.butter_filter((chest + sax_solo)[i0:i1], 400.0, sr, btype="high", order=3) ** 2))
    att_hi = float(np.mean(dm.butter_filter(att_st[i0:i1, 0], 400.0, sr, btype="high", order=3) ** 2))
    raw_lo = float(np.mean(dm.butter_filter((chest + sax_solo)[i0:i1], 180.0, sr, btype="low", order=3) ** 2))
    att_lo = float(np.mean(dm.butter_filter(att_st[i0:i1, 0], 180.0, sr, btype="low", order=3) ** 2))
    assert att_hi < raw_hi * 0.05  # >= 13 dB suppression of leaked 660 Hz solo
    assert att_lo > raw_lo * 0.75  # < 180 Hz chest-latm preserved intact!
    assert len(list(ro_dir.iterdir())) == 2  # Read-only folder untouched

    # 4. CLI smoke for --route-surgical-rescue (including UTF-8 BOM file), --surgical-chorus-transplant & --surgical-interlude-attenuator
    bom_defects = tmp_path / "bom_defects.json"
    bom_defects.write_bytes(
        b"\xef\xbb\xbf"
        + json.dumps([{"type": "mispronounced_word", "start_sec": 30, "end_sec": 42}, {"type": "leaked_snare_backbeat"}]).encode("utf-8")
    )
    assert hds.main(["--route-surgical-rescue", "--ear-defects-json", str(bom_defects)]) == 0
    assert json.loads(capsys.readouterr().out)["lyria4_editor_actions"] == 1

    cli_tr = tmp_path / "surgical_out" / "cli_tr_32f.wav"
    assert hds.main([
        "--surgical-chorus-transplant",
        str(src_tr),
        "--anchor-window",
        "1.0",
        "4.0",
        "--target-windows",
        "7.0:10.0",
        "--output",
        str(cli_tr),
    ]) == 0
    assert cli_tr.is_file()
    assert capsys.readouterr().out.strip()

    cli_att = tmp_path / "surgical_out" / "cli_att_32f.wav"
    assert hds.main([
        "--surgical-interlude-attenuator",
        str(src_sax),
        "--interlude-windows",
        "4.0:7.0",
        "--attenuation-db",
        "-18.0",
        "--output",
        str(cli_att),
    ]) == 0
    assert cli_att.is_file()
    assert capsys.readouterr().out.strip()


def test_v83_husseini_mastery_architecture_ontology_8stage_lra_and_organic_kits(tmp_path, monkeypatch, capsys):
    """V83 Mastery: MaqamWorld graph, scoped NC96, 8-stage mix & LRA gate, extensible 32f WAV, organic kits & 24fps director."""
    # 1. MaqamWorld Ajnas/Ghammaz graph, 4-Layer Ontology, Prosodic Matrix & Scoped NC96
    assert len(hds.MAQAM_AJNAS_AND_MODULATION_GRAPH) == 15
    assert len(hds.HUSSEINI_4LAYER_ONTOLOGY) == 4
    assert len(hds.HUSSEINI_PROSODIC_RHYTHM_MATRIX) >= 8
    saba_bp = hds.get_maqam_modulation_blueprint("saba")
    assert saba_bp["quarter_tone_native"] is True and "F4" in saba_bp["ghammaz"]
    lami_bp = hds.get_maqam_modulation_blueprint("lami")
    assert lami_bp["quarter_tone_native"] is False and lami_bp["is_12tet_orchestral_safe"] is True

    # Scoped NC96: solemn cello/ney allowed in modern_studio, blocked in traditional_majlis; pop snare blocked everywhere
    assert hds.find_banned_lyria_instrument_keywords("legato cello and mournful ney", allow_dignified_orchestration=False)
    assert not hds.find_banned_lyria_instrument_keywords("legato cello and mournful ney", allow_dignified_orchestration=True)
    assert hds.find_banned_lyria_instrument_keywords("upbeat dance pop snare drum kit", allow_dignified_orchestration=True)

    # 2. WAVE_FORMAT_EXTENSIBLE (0xFFFE) 32-bit IEEE Float WAV decoding fix
    sr = 48000
    t_2 = np.arange(2 * sr, dtype=np.float64) / float(sr)
    sig_f = (0.35 * np.sin(2.0 * np.pi * 146.83 * t_2)).astype("<f4")
    st_f = np.column_stack((sig_f, sig_f))
    raw_f = st_f.tobytes()
    ext_wav = tmp_path / "extensible_32f.wav"
    subfmt_float = struct.pack("<H", 3) + b"\x00\x00\x00\x00\x10\x00\x80\x00\x00\xaa\x00\x38\x9b\x71"
    fmt_ext = struct.pack("<HHIIHHHHHI", 0xFFFE, 2, sr, sr * 8, 8, 32, 22, 32, 3, 0)[:24] + subfmt_float
    # Exact 40-byte WAVEFORMATEXTENSIBLE fmt chunk
    fmt_ext = (
        struct.pack("<HHIIHH", 0xFFFE, 2, sr, sr * 8, 8, 32)
        + struct.pack("<HHI", 22, 32, 3)
        + subfmt_float
    )
    with open(ext_wav, "wb") as fh_ext:
        fh_ext.write(b"RIFF" + struct.pack("<I", 4 + 8 + len(fmt_ext) + 8 + len(raw_f)) + b"WAVE")
        fh_ext.write(b"fmt " + struct.pack("<I", len(fmt_ext)) + fmt_ext)
        fh_ext.write(b"data" + struct.pack("<I", len(raw_f)) + raw_f)
    sr_r, dec_st, ch_r, bd_r = dm.read_wav_any_depth(str(ext_wav), return_stereo=True)
    assert sr_r == sr and ch_r == 2 and bd_r == "32-bit Float"
    assert float(np.max(np.abs(dec_st[:, 0] - sig_f))) < 1e-5

    # 3. 8-Stage Husseini Mix Chain + Anti-Brickwall LRA Gate
    n_6 = 6 * sr
    voc_6 = _synth_24edo_vocal(n_6, sr, with_qt=True)
    chest_6 = _synth_chest_latm_bed(n_6, sr, bpm=60.0)
    mix_in = np.column_stack((voc_6 + chest_6, voc_6 + chest_6))
    mix_out, mix_meta = hds.apply_eight_stage_husseini_mix_chain(mix_in, sr)
    assert mix_out.shape == mix_in.shape
    assert mix_meta["stages_applied"] == 8 and mix_meta["mono_safe"] is True

    wav_lra = tmp_path / "lra_gate_test.wav"
    _write_pcm16_wav(wav_lra, sr, mix_in)
    orig_aud = spe.audit_rendered_audio
    monkeypatch.setattr(
        spe,
        "audit_rendered_audio",
        lambda *a, **kw: {**orig_aud(*a, **kw), "duration_sec": 120.0, "lra_lu": 1.66},
    )
    res_crushed = spe.evaluate_six_pillars_hussaini_work(
        str(wav_lra), genre="latmiya", style="modern_studio", expected_maqam="lami", target_bpm=60.0, auto_microscope_065x=False
    )
    assert res_crushed["anti_brickwall_lra_gate"]["passed"] is False
    assert res_crushed["veto_triggered"] is True
    assert any("crushed_brickwall_lra" in f for f in res_crushed["gate_findings"])
    monkeypatch.undo()

    # 4. Organic Percussion Kit Harvest + LoopCraft Binding (10 patterns incl. faizi_3_4 & muwashah_4_4)
    assert len(hds.HUSSAINI_LOOPCRAFT_PATTERNS) >= 10
    kit_dir = tmp_path / "organic_kit"
    monkeypatch.setattr(dm, "_run_demucs_separation", lambda *_a, **_kw: None)
    kit_res = hds.harvest_organic_percussion_kit(str(wav_lra), output_dir=str(kit_dir), allow_spectral_fallback=True)
    monkeypatch.undo()
    assert kit_res["hits_harvested_count"] >= 1
    assert (kit_dir / "kit_manifest.json").is_file()
    assert (kit_dir / "sub_chest.wav").is_file()
    lc_org = hds.build_hussaini_loopcraft_project(
        pattern_style="faizi_3_4", bpm=66.0, bars=2, output_dir=str(tmp_path / "lc_org"), samples_dir=str(kit_dir), execute_cli=False
    )
    assert lc_org["organic_samples_bound"] > 0
    assert lc_org["render_engine"] == "organic_harvested_kit_48k_32f"

    # 5. FilmCraft 24fps Visual Director metadata + CLI flags
    vis_man = hds.export_timed_lyrics_manifest("[Chorus]\nيا حسين روحي فداك", str(wav_lra), output_dir=str(tmp_path / "vis_v83"))
    v_dir = vis_man["stem_synced_visual_director"]
    assert v_dir["global_visual_style_lock"]["fps"] == 24
    assert "180-degree" in v_dir["global_visual_style_lock"]["shutter_rule"]
    assert v_dir["beat_and_stem_sync_cues"]
    assert hds.main(["--maqam-modulation-guide", "saba"]) == 0
    assert json.loads(capsys.readouterr().out)["maqam_key"] == "saba"
    monkeypatch.setattr(dm, "_run_demucs_separation", lambda *_a, **_kw: None)
    assert hds.main(["--harvest-organic-percussion-kit", str(wav_lra), "--scratch-dir", str(tmp_path / "kit_cli")]) == 0
    monkeypatch.undo()
    assert json.loads(capsys.readouterr().out)["hits_harvested_count"] >= 1


def test_v84_living_majlis_talqeen_jawab_dualband_latm_32f_lufs_and_zero_flattery_qa(tmp_path, monkeypatch, capsys):
    """V84 Living Majlis: Talqeen->Jawab arc, 55-145 BPM matrices, Bug Fixes A/B, dual-band latm, 32f LUFS & NC115 QA."""
    # 1. NC110: Default Living Majlis Talqeen->Jawab 5-part arc on Arabic [المستهل] poem vs explicit direct_chorus
    ar_poem = (
        "[المستهل]\n"
        "يا حسين بضمايرنا .. هواك أبد ما يغيب\n"
        "دمع العيون يجري .. والجرح ما يطيب\n"
        "[النزلة 1]\n"
        "على باب المأتم ضلوعي تنادي\n"
        "وشوق الحرم يسري بكل فؤادي\n"
    )
    pkg_tj = hds.build_omni_sacred_vocal_package(
        ar_poem, genre="latmiya", latmiya_style="modern_studio", dialect="iraqi", bpm=62
    )
    assert pkg_tj["mustahal_mode"] == "talqeen_jawab"
    assert pkg_tj["primary_compose_ready"]["structure"].startswith("[Intro] -> [Verse 1] -> [Chorus]")
    secs_tj = pkg_tj["secondary_json_ready"]["sections"]
    assert secs_tj[0]["canonical_lyria_tag"] == "[Verse 1]"
    assert secs_tj[1]["canonical_lyria_tag"] == "[Chorus]"
    assert "Talqeen" in secs_tj[0]["performer"]

    pkg_dc = hds.build_omni_sacred_vocal_package(
        ar_poem, genre="latmiya", latmiya_style="modern_studio", dialect="iraqi", bpm=62, mustahal_mode="direct_chorus"
    )
    assert pkg_dc["mustahal_mode"] == "direct_chorus"
    assert pkg_dc["primary_compose_ready"]["structure"].startswith("[Intro] -> [Chorus]")

    # CLI smoke for --mustahal-mode
    assert hds.main([
        "--build-lyria4-song-plan",
        ar_poem,
        "--genre",
        "latmiya",
        "--latmiya-style",
        "modern_studio",
        "--mustahal-mode",
        "talqeen_jawab",
        "--bpm",
        "88",
    ]) == 0
    cli_sp = json.loads(capsys.readouterr().out)
    assert cli_sp["mustahal_mode"] == "talqeen_jawab" and cli_sp["bpm"] == 88

    # 2. NC114: 5 Research-Guide Prosodic Matrices & 55-145 BPM unlocked in modern_studio
    assert hds.resolve_husseini_rhythm_matrix(62)["matrix_key"] == "heavy_slow"
    assert hds.resolve_husseini_rhythm_matrix(88, meter_hint="faizi")["matrix_key"] == "faizi"
    assert hds.resolve_husseini_rhythm_matrix(98)["matrix_key"] == "muwashah_wahdat_bandariyah"
    assert hds.resolve_husseini_rhythm_matrix(128)["matrix_key"] == "disciplined_shoor"
    shoor_pkg = hds.build_omni_sacred_vocal_package(
        ar_poem, genre="latmiya", latmiya_style="modern_studio", dialect="iraqi", bpm=128
    )
    assert shoor_pkg["bpm"] == 128
    assert shoor_pkg["rhythm_matrix"]["matrix_key"] == "disciplined_shoor"

    # 3. Bug Fix A: format_clean_lyrics_for_lyria4 never rewrites چ -> تش & audit detects ch_tsh_digraph_traps
    ch_line = "يبچي الگلب وبچفك السيف"
    cleaned = hds.format_clean_lyrics_for_lyria4(ch_line, dialect="iraqi")
    assert "تش" not in cleaned["clean_lyria4_lyrics"]
    mk_audit = hds.audit_iraqi_makharij_and_dialect(ch_line)
    assert mk_audit["ch_tsh_digraph_traps"]

    # 4. Bug Fix B: WAVE_FORMAT_EXTENSIBLE (0xFFFE) 32-bit Float WAV works in _probe_wav_duration_for_lyrics & validate_instrumental_audio_reference
    sr = 48000
    t_4 = np.arange(4 * sr, dtype=np.float64) / float(sr)
    sig_32f = (0.18 * np.sin(2.0 * np.pi * 88.0 * t_4)).astype("<f4")
    raw_32f = np.column_stack((sig_32f, sig_32f)).tobytes()
    subfmt_float = struct.pack("<H", 3) + b"\x00\x00\x00\x00\x10\x00\x80\x00\x00\xaa\x00\x38\x9b\x71"
    fmt_ext = struct.pack("<HHIIHH", 0xFFFE, 2, sr, sr * 8, 8, 32) + struct.pack("<HHI", 22, 32, 3) + subfmt_float
    ext_32f_wav = tmp_path / "ext_v84_32f.wav"
    with open(ext_32f_wav, "wb") as fh_w:
        fh_w.write(b"RIFF" + struct.pack("<I", 4 + 8 + len(fmt_ext) + 8 + len(raw_32f)) + b"WAVE")
        fh_w.write(b"fmt " + struct.pack("<I", len(fmt_ext)) + fmt_ext)
        fh_w.write(b"data" + struct.pack("<I", len(raw_32f)) + raw_32f)

    ref_chk = hds.validate_instrumental_audio_reference(str(ext_32f_wav))
    assert ref_chk["valid_window"] is True and abs(ref_chk["duration_sec"] - 4.0) < 0.05
    timed_32f = hds.export_timed_lyrics_manifest(ar_poem, str(ext_32f_wav), output_dir=str(tmp_path / "timed_32f"))
    assert abs(timed_32f["total_duration_sec"] - 4.0) < 0.05

    # 5. NC112/NC113 & V86.0 NC124-NC126: Style-aware Latm LPF, 4-Tier Abbey-Road Reverb Returns (180-200 Hz..6 kHz) & 32f LUFS lock
    sess_v84 = scb.export_soundcraft_session(
        str(ext_32f_wav),
        genre="latmiya",
        latmiya_style="modern_studio",
        output_session_path=str(tmp_path / "sc_v84" / "sess.json"),
        bit_depth="32f",
    )
    assert sess_v84["buses"]["bus_latm_percussion"]["inserts"][-1]["cutoff_hz"] == 4800.0
    assert "180-200 Hz HPF + 6 kHz LPF" in sess_v84["eight_stage_mix_metadata"]["stage_6_four_tier_abbey_road_reverbs"]
    scscript_v84 = Path(sess_v84["scscript_path"]).read_text(encoding="utf-8")
    assert '"hpf_freq": 190.0' in scscript_v84 and '"lpf_freq": 6000.0' in scscript_v84
    assert '"name": "aux_rev_lead_plate"' in scscript_v84 and '"plugin": "plate_reverb"' in scscript_v84
    assert '"high_mid_gain": -1.6' not in scscript_v84
    assert '"high_mid_gain": 1.2' in scscript_v84

    # Mock SoundCraft bouncing a quiet -22 LUFS 32-bit float file -> NC113 auto-calibrates linearly to -14.0 +/- 0.8 LUFS in 32f!
    quiet_sig = (0.04 * np.sin(2.0 * np.pi * 220.0 * t_4)).astype(np.float32)

    def _fake_quiet_sc_run(cmd, capture_output=True, text=True, check=False):
        _ = (capture_output, text, check)
        for ln in Path(cmd[2]).read_text(encoding="utf-8").splitlines():
            if ln.startswith("session.save "):
                Path(json.loads(ln.split(" ", 1)[1])["path"]).write_text('{"version":1}', encoding="utf-8")
            elif ln.startswith("file.bounce_mix "):
                _write_float32_wav(
                    Path(json.loads(ln.split(" ", 1)[1])["path"]),
                    sr,
                    np.column_stack((quiet_sig, quiet_sig)),
                )
        return types.SimpleNamespace(returncode=0, stdout='{"bit_depth":"Float32"}', stderr="")

    monkeypatch.setattr(scb, "discover_soundcraft_cli", lambda cli_path=None: "soundcraft-cli")
    monkeypatch.setattr(subprocess, "run", _fake_quiet_sc_run)
    cal_exec = scb.execute_soundcraft_session(
        str(ext_32f_wav), genre="latmiya", latmiya_style="modern_studio", platform_target="streaming", output_dir=str(tmp_path / "sc_cal"), bit_depth="32f"
    )
    monkeypatch.undo()
    assert cal_exec["executed_headless"] is True
    assert cal_exec["lufs_target_calibrated"] is True
    assert abs(cal_exec["bounced_audio_audit"]["integrated_lufs"] - (-14.0)) <= 0.8
    assert dm.read_wav_any_depth(cal_exec["bounced_wav_path"])[3] == "32-bit Float"

    # 6. NC115: Zero-Flattery Reference-Calibrated 6-Pillar Evaluator vetoes a 95s quiet, muffled, sub-swamped, flat mix!
    rng = np.random.default_rng(84)
    n_95 = 95 * sr
    t_95 = np.arange(n_95, dtype=np.float64) / float(sr)
    # Build a constant quiet (-20 LUFS) sub-heavy (85 Hz) mix with tiny 2 kHz broadband presence (5%) and zero lift/pauses
    sub_swamp = 0.055 * np.sin(2.0 * np.pi * 85.0 * t_95)
    body_hum = 0.032 * np.sin(2.0 * np.pi * 240.0 * t_95)
    weak_broad = dm.butter_filter(rng.normal(0.0, 0.040, n_95), [1300.0, 3200.0], sr, btype="band", order=2)
    muffled_sig = sub_swamp + body_hum + weak_broad
    muffled_wav = tmp_path / "v83_muffled_flat_95s.wav"
    _write_pcm16_wav(muffled_wav, sr, np.column_stack((muffled_sig, muffled_sig)))

    auth_m = hds.measure_husseini_dramatic_and_spectral_authenticity(str(muffled_wav), platform_target="streaming")
    assert auth_m["integrated_lufs"] < -17.0
    assert auth_m["band_40_160_sub_pct"] > 36.0
    assert auth_m["band_1200_3800_pharyngeal_cry_pct"] < 11.5
    assert auth_m["band_900_10000_broadband_pct"] >= 1.5

    ev_muffled = spe.evaluate_six_pillars_hussaini_work(
        str(muffled_wav),
        genre="latmiya",
        style="modern_studio",
        expected_maqam="lami",
        target_bpm=60.0,
        auto_microscope_065x=False,
        platform_target="streaming",
    )
    assert ev_muffled["veto_triggered"] is True
    assert ev_muffled["overall_six_pillar_score_10"] <= 6.9
    assert ev_muffled["verdict"] == "REJECTED_DO_NOT_REPLACE_OR_EXTEND"
    findings_blob = " ".join(ev_muffled["gate_findings"])
    assert "loudness_outside_release_window" in findings_blob
    assert "muffled_pharyngeal_presence_1_2_to_3_8khz" in findings_blob
    assert "excessive_sub_bass_swamp_40_160hz" in findings_blob
    assert "flat_opening_missing_talqeen_to_jawab_lift" in findings_blob


def test_v85_omni_integrated_studio_lexicons_mcp_fallback_organic_kit_lead_choir_asr_aligner_twopass_and_cineflow_otio(
    tmp_path, monkeypatch, capsys
):
    """V85.0 Omni-Integrated Studio: NC116-NC123 lexicons, MCP fallback, default kit, choir split, ASR, 2-pass DAW & CineFlow .otio."""
    # 1. NC123: Modularized 21 dialect lexicons with exact tuple/set/dict types & compact arabic_makharij.py (< 2700 lines)
    lex = hds.load_arabic_dialect_lexicons()
    assert len(lex) == 21
    for t_key in ("BAHRANI_MARKERS", "QATIFI_MARKERS", "IRAQI_MARKERS", "FUSHA_MARKERS", "FUSHA_DIALECT_CLASH_TOKENS"):
        assert isinstance(lex[t_key], tuple) and getattr(hds, t_key) == lex[t_key]
    assert isinstance(lex["NON_SPLIT_PARTICLES"], set) and hds.NON_SPLIT_PARTICLES == lex["NON_SPLIT_PARTICLES"]
    assert isinstance(lex["IRAQI_WORD_SHAPING_MAP"], dict) and hds.IRAQI_WORD_SHAPING_MAP == lex["IRAQI_WORD_SHAPING_MAP"]
    am_lines = len((Path(__file__).resolve().parent.parent / "scripts" / "arabic_makharij.py").read_text(encoding="utf-8").splitlines())
    assert am_lines < 2700

    # 2. NC116-A: Dotfile-immune MCP config fallback (assets/mcp -> embedded dict) while preserving FileNotFoundError on explicit bad path
    missing_dot = tmp_path / "no_such_dot_mcp.json"
    monkeypatch.setattr(scb, "SOUNDCRAFT_DEFAULT_CONFIG_PATH", missing_dot)
    cfg_asset = scb.load_soundcraft_mcp_config()
    assert "soundcraft" in cfg_asset["mcpServers"] and "loopcraft" in cfg_asset["mcpServers"]
    monkeypatch.setattr(scb, "SOUNDCRAFT_FALLBACK_ASSET_CONFIG_PATH", tmp_path / "no_such_asset_mcp.json")
    cfg_embedded = scb.load_soundcraft_mcp_config()
    assert "soundcraft" in cfg_embedded["mcpServers"]
    with pytest.raises(FileNotFoundError):
        scb.load_soundcraft_mcp_config(str(tmp_path / "explicit_missing.json"))
    monkeypatch.undo()

    # 3. NC117: Zero-setup bundled default_48k_32f organic kit auto-bound when samples_dir is None + dual-band palm impact energy
    assert hds.DEFAULT_ORGANIC_KIT_DIR.is_dir()
    lc_auto = hds.build_hussaini_loopcraft_project(
        pattern_style="traditional_majlis",
        bpm=60.0,
        bars=2,
        output_dir=str(tmp_path / "lc_v85_auto"),
        execute_cli=False,
        samples_dir=None,
    )
    assert lc_auto["default_organic_kit_used"] is True
    assert lc_auto["organic_samples_bound"] > 0
    assert lc_auto["render_engine"] == "organic_harvested_kit_48k_32f"
    sr_lc, mono_lc, _, bd_lc = dm.read_wav_any_depth(lc_auto["output_wav_path"], return_stereo=False)
    assert sr_lc == 48000 and bd_lc == "32-bit Float"
    palm_band = dm.butter_filter(mono_lc, [450.0, 1650.0], sr_lc, btype="band", order=2)
    assert float(np.sqrt(np.mean(palm_band ** 2))) > 1e-4

    # 4. NC120: Phase-coherent STFT Wiener soft-mask splitting vocals -> radood_lead.wav + raddada_choir.wav (0.00 dB unity sum)
    sr = 48000
    t_4 = np.arange(4 * sr, dtype=np.float64) / float(sr)
    lead_core = 0.25 * np.sin(2.0 * np.pi * 220.0 * t_4)
    choir_side = 0.14 * np.sin(2.0 * np.pi * 330.0 * t_4) * (t_4 >= 2.0)
    voc_st = np.column_stack((lead_core + choir_side, lead_core - 0.85 * choir_side))
    voc_wav = tmp_path / "vocals_stereo_4s.wav"
    _write_float32_wav(voc_wav, sr, voc_st)

    split_dir = tmp_path / "stems_split"
    sp_res = hds.separate_lead_radood_and_raddada_choir(str(voc_wav), output_dir=str(split_dir), bit_depth="32f")
    assert sp_res["phase_coherent_unity_sum"] is True
    assert sp_res["reconstruction_error_max_abs"] < 1e-3
    assert Path(sp_res["radood_lead_wav"]).is_file() and Path(sp_res["raddada_choir_wav"]).is_file()
    _, lead_r, _, _ = dm.read_wav_any_depth(sp_res["radood_lead_wav"], return_stereo=True)
    _, choir_r, _, _ = dm.read_wav_any_depth(sp_res["raddada_choir_wav"], return_stereo=True)
    assert float(np.max(np.abs((lead_r + choir_r) - voc_st))) < 1e-3

    # Verify SoundCraft auto-discovers BOTH bus_radood_lead and bus_raddada_choir with -15 dB shrine reverb send
    sc_sess_split = scb.export_soundcraft_session(
        str(voc_wav),
        genre="latmiya",
        latmiya_style="modern_studio",
        stems_dir=str(split_dir),
        output_session_path=str(tmp_path / "sc_split" / "sess.json"),
    )
    by_bus = {t["target_bus"]: t["audio_source_path"] for t in sc_sess_split["tracks"]}
    assert by_bus["bus_radood_lead"] is not None and by_bus["bus_radood_lead"].endswith("radood_lead.wav")
    assert by_bus["bus_raddada_choir"] is not None and by_bus["bus_raddada_choir"].endswith("raddada_choir.wav")
    sc_txt = Path(sc_sess_split["scscript_path"]).read_text(encoding="utf-8")
    assert '"level_db": -12.0' in sc_txt and '"name": "aux_rev_choir_hall"' in sc_txt

    # 5. NC118: Sung Arabic ASR Makharij Auditor catches dropped line, Makharij mismatch & Outro hallucination -> Back-to-Front edits
    poem_v85 = (
        "[Chorus]\n"
        "يا حسين بضمايرنا .. هواك أبد ما يغيب\n"
        "[Verse 1]\n"
        "دمع العيون يجري على الخد\n"
        "ظليت وحدي بليل الظلام\n"
    )
    t_30 = np.arange(30 * sr, dtype=np.float64) / float(sr)
    sig_30 = np.zeros_like(t_30)
    # Voiced windows: line 1 (2..8s), line 2 (9..14s), Melisma vowel hold on line 3 (15..20s)
    sig_30[(t_30 >= 2.0) & (t_30 <= 7.8)] = 0.25 * np.sin(2.0 * np.pi * 220.0 * t_30[(t_30 >= 2.0) & (t_30 <= 7.8)])
    sig_30[(t_30 >= 9.0) & (t_30 <= 13.8)] = 0.25 * np.sin(2.0 * np.pi * 220.0 * t_30[(t_30 >= 9.0) & (t_30 <= 13.8)])
    sig_30[(t_30 >= 15.0) & (t_30 <= 19.6)] = 0.25 * np.sin(2.0 * np.pi * 220.0 * t_30[(t_30 >= 15.0) & (t_30 <= 19.6)])
    wav_30 = tmp_path / "sung_30s.wav"
    _write_pcm16_wav(wav_30, sr, np.column_stack((sig_30, sig_30)))

    mock_segs = [
        {
            "start": 2.0,
            "end": 5.5,
            "text": "يا حسين بضمايرنا هواك ابدا ما يغيب",
            "words": [
                {"word": "يا", "start": 2.0, "end": 2.4},
                {"word": "حسين", "start": 2.4, "end": 3.0},
                {"word": "بضمايرنا", "start": 3.0, "end": 3.7},
                {"word": "هواك", "start": 3.7, "end": 4.2},
                {"word": "ابد", "start": 4.2, "end": 4.6},
                {"word": "ما", "start": 4.6, "end": 4.9},
                {"word": "يغيب", "start": 4.9, "end": 5.5},
            ],
        },
        # Verse 1 line 1 dropped completely; line 2 has Makharij mismatch (ضليت vs ظليت / الظلام -> الزلام)
        {
            "start": 15.0,
            "end": 16.2,
            "text": "ضليت وحدي بليل الزلام",
            "words": [
                {"word": "ضليت", "start": 15.0, "end": 15.3},
                {"word": "وحدي", "start": 15.3, "end": 15.6},
                {"word": "بليل", "start": 15.6, "end": 15.9},
                {"word": "الزلام", "start": 15.9, "end": 16.2},
            ],
        },
        # Outro hallucination at 27.5s
        {
            "start": 27.5,
            "end": 29.0,
            "text": "اشتركوا بالقناة الان",
            "words": [
                {"word": "اشتركوا", "start": 27.5, "end": 28.2},
                {"word": "بالقناة", "start": 28.2, "end": 29.0},
            ],
        },
    ]
    asr_rep = hds.audit_sung_lyrics_asr_and_makharij(
        str(wav_30), poem_v85, dialect="iraqi", mock_asr_segments=mock_segs
    )
    assert len(asr_rep["dropped_lines"]) >= 1
    assert len(asr_rep["makharij_warnings"]) >= 1
    assert len(asr_rep["outro_hallucinations"]) == 1
    wins = asr_rep["lyric_repair_windows"]
    assert len(wins) >= 2
    assert wins[0]["start_sec"] >= wins[-1]["start_sec"]  # Back-to-Front descending
    edits = l4c.derive_auto_healing_plan_from_audit(
        {"artifact_telemetry": {}, "gate_findings": []},
        "int_v85",
        maqam="lami",
        bpm=60,
        asr_audit_report=asr_rep,
    )
    assert any(e["edit_action"] == "lyric_inpaint" for e in edits)

    # 6. NC119: Hybrid Singing Forced Aligner extends Melisma hold past 16.2s speech-ASR cutoff to ~19.6s!
    aligned = hds.align_lyrics_to_audio_acoustically(
        str(wav_30), poem_v85, dialect="iraqi", bpm=60.0, mock_asr_segments=mock_segs
    )
    assert aligned["alignment_mode"] == "neural_whisper_melisma_locked"
    # Cue for line 3 ("ظليت وحدي...") had ASR word end at 16.2s, voiced sine holds until 19.6s
    melisma_cue = [c for c in aligned["cues"] if "وحدي" in c["text_tashkeel"] or "وَحدي" in c["text_tashkeel"] or "ظَل" in c["text_tashkeel"] or "ظل" in c["text_tashkeel"]][-1]
    assert melisma_cue["end_sec"] >= 18.5
    assert melisma_cue["word_cues"] and melisma_cue["word_cues"][-1]["end_sec"] >= 18.5

    # 7. NC121: Two-Pass Native SoundCraft .scscript DAW Trim executes soundcraft-cli twice and locks -14.0 +/- 0.6 LUFS
    sc_calls = []

    def _fake_twopass_sc_run(cmd, capture_output=True, text=True, check=False):
        _ = (capture_output, text, check)
        sc_text = Path(cmd[2]).read_text(encoding="utf-8")
        trim_vals = []
        bounce_p = None
        for ln in sc_text.splitlines():
            if ln.startswith("mix.trim "):
                trim_vals.append(float(json.loads(ln.split(" ", 1)[1])["db"]))
            elif ln.startswith("session.save "):
                Path(json.loads(ln.split(" ", 1)[1])["path"]).write_text('{"version":1}', encoding="utf-8")
            elif ln.startswith("file.bounce_mix "):
                bounce_p = Path(json.loads(ln.split(" ", 1)[1])["path"])
        sc_calls.append({"trim_vals": trim_vals})
        # Simulate SoundCraft actually applying mix.trim (Pass 1 ~ -22 LUFS; Pass 2 shifts by +delta_db -> ~ -14 LUFS)
        eff_trim = trim_vals[0] if trim_vals else -1.5
        amp = 0.08 * (10.0 ** ((eff_trim + 1.5) / 20.0))
        sim_sig = np.clip(amp * np.sin(2.0 * np.pi * 220.0 * t_4), -0.89, 0.89).astype(np.float32)
        _write_float32_wav(bounce_p, sr, np.column_stack((sim_sig, sim_sig)))
        return types.SimpleNamespace(returncode=0, stdout='{"ok":true}', stderr="")

    monkeypatch.setattr(scb, "discover_soundcraft_cli", lambda cli_path=None: "soundcraft-cli")
    monkeypatch.setattr(subprocess, "run", _fake_twopass_sc_run)
    tp_exec = scb.execute_soundcraft_session(
        str(voc_wav), genre="latmiya", latmiya_style="modern_studio", platform_target="streaming", output_dir=str(tmp_path / "sc_2pass"), bit_depth="32f"
    )
    monkeypatch.undo()
    assert len(sc_calls) == 2
    assert tp_exec["two_pass_daw_trim_applied"] is True
    assert tp_exec["pass2_trim_delta_db"] > 4.0
    assert abs(tp_exec["bounced_audio_audit"]["integrated_lufs"] - (-14.0)) <= 0.6

    # 8. NC122: CineFlow Profile-12 EDL + Remotion Captions + 6-Track OpenTimelineIO (.otio) + AR_LIBASS_DOUBLE_RESHAPE_GUARD
    with pytest.raises(ValueError, match="AR_LIBASS_DOUBLE_RESHAPE_GUARD"):
        hds.assert_zero_arabic_presentation_forms("نص معطوب \ufee0")

    cf_out = hds.export_cineflow_and_remotion_timeline(
        str(voc_wav),
        poem_text=poem_v85,
        dialect="iraqi",
        bpm=60.0,
        stems_dir=str(split_dir),
        output_dir=str(tmp_path / "cineflow_v85"),
    )
    assert cf_out["profile_id"] == "12_music_poetic_visuals"
    assert cf_out["otio_tracks_count"] == 6
    edl_j = json.loads(Path(cf_out["cineflow_edl_path"]).read_text(encoding="utf-8"))
    rem_j = json.loads(Path(cf_out["remotion_captions_path"]).read_text(encoding="utf-8"))
    otio_j = json.loads(Path(cf_out["otio_6track_path"]).read_text(encoding="utf-8"))
    assert edl_j["fps"] == 24 and edl_j["shutter_angle_deg"] == 180 and edl_j["speech_mode"] == "offscreen_narrator"
    assert len(rem_j) >= 6 and all("startMs" in w and "endMs" in w for w in rem_j)
    assert otio_j["OTIO_SCHEMA"] == "Timeline.1" and len(otio_j["tracks"]["children"]) == 6
    v_tracks = [tr for tr in otio_j["tracks"]["children"] if tr["kind"] == "Video"]
    a_tracks = [tr for tr in otio_j["tracks"]["children"] if tr["kind"] == "Audio"]
    assert len(v_tracks) == 3 and len(a_tracks) == 3

    # CLI flags smoke tests for V85.0
    assert hds.main(["--separate-lead-choir", str(voc_wav), "--scratch-dir", str(tmp_path / "cli_split")]) == 0
    assert json.loads(capsys.readouterr().out)["phase_coherent_unity_sum"] is True
    assert hds.main(["--audit-sung-asr", str(voc_wav), "--poem-text", poem_v85, "--dialect", "iraqi"]) == 0
    assert "expected_lines_count" in json.loads(capsys.readouterr().out)
    assert hds.main(["--export-cineflow-edl", str(voc_wav), "--poem-text", poem_v85, "--scratch-dir", str(tmp_path / "cli_cf")]) == 0
    assert json.loads(capsys.readouterr().out)["otio_tracks_count"] == 6


def test_v86_four_bus_interlocking_eq_abbey_road_4tier_reverb_sidechain_and_loopcraft_transitions(tmp_path, capsys):
    """V86.0 4-Bus Spatial Architect: NC124-NC127 4-Tier Abbey-Road Reverbs, Interlocking EQ, Sidechain Ducking & LoopCraft Transitions."""
    sr = 48000
    t_6 = np.arange(6 * sr, dtype=np.float64) / float(sr)
    # Build 4 distinct stems: active Lead in [1.0..2.8s] and [4.0..5.2s], silence pauses elsewhere
    lead_env = ((t_6 >= 1.0) & (t_6 <= 2.8)) | ((t_6 >= 4.0) & (t_6 <= 5.2))
    lead_sig = (0.28 * np.sin(2.0 * np.pi * 240.0 * t_6) * lead_env).astype(np.float32)
    choir_sig = (0.16 * np.sin(2.0 * np.pi * 320.0 * t_6)).astype(np.float32)
    latm_sig = (0.22 * np.sin(2.0 * np.pi * 75.0 * t_6)).astype(np.float32)
    bed_sig = (0.14 * np.sin(2.0 * np.pi * 196.0 * t_6)).astype(np.float32)

    stems_dir = tmp_path / "v86_stems"
    stems_dir.mkdir(parents=True, exist_ok=True)
    _write_float32_wav(stems_dir / "radood_lead.wav", sr, np.column_stack((lead_sig, lead_sig)))
    _write_float32_wav(stems_dir / "raddada_choir.wav", sr, np.column_stack((choir_sig, choir_sig)))
    _write_float32_wav(stems_dir / "latm.wav", sr, np.column_stack((latm_sig, latm_sig)))
    _write_float32_wav(stems_dir / "other.wav", sr, np.column_stack((bed_sig, bed_sig)))
    mix_wav = stems_dir / "premix.wav"
    _write_float32_wav(mix_wav, sr, np.column_stack((lead_sig + bed_sig, lead_sig + bed_sig)))

    # 1. NC124 & NC125: 4-Tier Spatial Reverbs + Abbey Road Return Filter (180-200 Hz HPF + 6,000 Hz LPF in slot 0 before reverb)
    assert set(hds.SOUNDCRAFT_FOUR_SPATIAL_REVERBS.keys()) == {
        "bus_radood_lead", "bus_raddada_choir", "bus_latm_percussion", "bus_solemn_bed",
    }
    rev_spec = hds.SOUNDCRAFT_FOUR_SPATIAL_REVERBS
    assert rev_spec["bus_radood_lead"]["reverb_params"]["pre_delay"] > rev_spec["bus_raddada_choir"]["reverb_params"]["pre_delay"]
    assert rev_spec["bus_raddada_choir"]["reverb_params"]["pre_delay"] > rev_spec["bus_latm_percussion"]["reverb_params"]["pre_delay"]
    assert rev_spec["bus_latm_percussion"]["reverb_params"]["pre_delay"] > rev_spec["bus_solemn_bed"]["reverb_params"]["pre_delay"]
    for spec in rev_spec.values():
        assert 180.0 <= spec["return_hpf_hz"] <= 200.0
        assert spec["return_lpf_hz"] == 6000.0
        assert spec["reverb_params"]["damping"] == 6000.0

    # 2. NC126: Modern Studio 4-Bus Session (True Submix track.output, Interlocking EQ, 1800 Hz Latm LPF, Sidechain Ducking on aux_bus_solemn_bed)
    sess_mod = scb.export_soundcraft_session(
        str(mix_wav),
        genre="latmiya",
        latmiya_style="modern_studio",
        stems_dir=str(stems_dir),
        output_session_path=str(tmp_path / "sc_v86_mod" / "sess.json"),
        bit_depth="32f",
    )
    sc_mod = Path(sess_mod["scscript_path"]).read_text(encoding="utf-8")
    assert sess_mod["buses"]["bus_latm_percussion"]["inserts"][-1]["cutoff_hz"] == 4800.0
    assert sess_mod["eight_stage_mix_metadata"]["stage_6_sidechain_ducking_applied"] is True
    assert sess_mod["eight_stage_mix_metadata"]["stage_6_sidechain_ducking_points_count"] >= 4
    for aux_name in ("aux_rev_lead_plate", "aux_rev_choir_hall", "aux_rev_latm_room", "aux_rev_bed_lush"):
        assert f'"track": "{aux_name}", "slot": 0, "plugin": "eq_7band"' in sc_mod
    assert '"track": "aux_rev_lead_plate", "slot": 1, "plugin": "plate_reverb"' in sc_mod
    assert '"pre_delay": 42.0' in sc_mod and '"decay": 1.6' in sc_mod
    assert '"pre_delay": 20.0' in sc_mod and '"decay": 2.5' in sc_mod
    assert '"pre_delay": 5.0' in sc_mod and '"decay": 0.75' in sc_mod
    assert '"pre_delay": 0.0' in sc_mod and '"decay": 3.5' in sc_mod
    assert '"high_mid_freq": 3600.0, "high_mid_gain": 2.5' in sc_mod
    assert '"high_mid_freq": 3500.0, "high_mid_gain": -3.0' in sc_mod
    assert '"mid_freq": 2200.0, "mid_gain": -3.5, "mid_q": 0.75' in sc_mod
    assert '"lpf_freq": 4800.0' in sc_mod and '"lpf_freq": 9000.0' in sc_mod
    assert "track.output " in sc_mod and '"track": "aux_bus_solemn_bed"' in sc_mod

    # Verify Lead-Triggered Sidechain Ducking drops to ~ -3.2 dB during active singing and recovers to 0.0 dB in silence
    duck_pts = hds.compute_vocal_sidechain_ducking_points(str(stems_dir / "radood_lead.wav"), duck_db=-3.2)
    assert min(p["db"] for p in duck_pts) <= -2.5
    assert max(p["db"] for p in duck_pts) >= -0.2

    # 3. Traditional Majlis opens bare-palm Bus 3 LPF to 4200 Hz (NC128: preserves 700-4,200 Hz crowd palm slap!)
    sess_trad = scb.export_soundcraft_session(
        str(mix_wav),
        genre="latmiya",
        latmiya_style="traditional_majlis",
        stems_dir=str(stems_dir),
        output_session_path=str(tmp_path / "sc_v86_trad" / "sess.json"),
        bit_depth="32f",
    )
    assert sess_trad["buses"]["bus_latm_percussion"]["inserts"][-1]["cutoff_hz"] == 4200.0
    assert '"lpf_freq": 4200.0' in Path(sess_trad["scscript_path"]).read_text(encoding="utf-8")

    # 4. NC127: LoopCraft 4-Pattern Transitions (180 ms Pre-Nazla Micro-Vacuum) & Strict Mode Separation
    lc_trad = hds.build_hussaini_loopcraft_project(
        pattern_style="traditional_majlis",
        bpm=60.0,
        bars=4,
        output_dir=str(tmp_path / "lc_v86_trad"),
        bit_depth="32f",
        execute_cli=False,
        include_transitions=True,
        include_maqam_pad=True,  # Must be suppressed in traditional_majlis!
        maqam="saba_zamzam",
    )
    assert lc_trad["patterns_count"] == 4
    assert lc_trad["transition_waqfa_vacuum_ms"] == 180
    assert lc_trad["maqam_pad_applied"] is False  # Pure bare-palm chest-latm ONLY!
    proj_trad = json.loads(Path(lc_trad["loopproj_path"]).read_text(encoding="utf-8"))
    assert len(proj_trad["patterns"]) == 4

    lc_mod = hds.build_hussaini_loopcraft_project(
        pattern_style="modern_studio",
        bpm=60.0,
        bars=4,
        output_dir=str(tmp_path / "lc_v86_mod"),
        bit_depth="32f",
        execute_cli=False,
        include_transitions=True,
        include_maqam_pad=True,
        maqam="lami",
    )
    assert lc_mod["patterns_count"] == 4
    assert lc_mod["maqam_pad_applied"] is True
    assert lc_mod["maqam_pad_key"] == "lami"
    # Verify exact 180 ms Micro-Vacuum silence at end of bar 3 (bar index 2 = Pattern 2, at 12.0s @ 60 BPM 4/4)
    sr_m, mono_m, _, _ = dm.read_wav_any_depth(lc_mod["output_wav_path"], return_stereo=False)
    vac_slice = mono_m[int(11.84 * sr_m):int(11.99 * sr_m)]
    assert float(np.max(np.abs(vac_slice))) < 1e-4

    # CLI flags smoke test for V86.0
    assert hds.main([
        "--build-loopcraft-rhythm", "modern_studio", "--bpm", "60", "--bars", "4",
        "--include-transitions", "--include-maqam-pad", "--maqam-drone", "lami",
        "--scratch-dir", str(tmp_path / "lc_v86_cli"),
    ]) == 0
    cli_lc = json.loads(capsys.readouterr().out)
    assert cli_lc["patterns_count"] == 4 and cli_lc["maqam_pad_applied"] is True


def test_v87_authentic_majlis_reconstruction_nc128_to_nc132(tmp_path, capsys):
    """V87.0 Authentic Majlis Reconstruction: NC128 stereo latm kit, NC129 choir/prompts, NC130 Ahaat/SFX, NC131 Tashkeel & NC132 honest gate."""
    # 1. NC128: Default 9-file stereo 32f ensemble kit + palm_thud FFT + full-band Guide Stem + LoopCraft tonic lock
    kit_man = json.loads((hds.DEFAULT_ORGANIC_KIT_DIR / "kit_manifest.json").read_text(encoding="utf-8"))
    assert len(kit_man["hits"]) == 9 and kit_man["channels"] == 2
    sr_p, st_p, ch_p, bd_p = dm.read_wav_any_depth(str(hds.DEFAULT_ORGANIC_KIT_DIR / "palm_thud.wav"), return_stereo=True)
    assert sr_p == 48000 and ch_p == 2 and bd_p == "32-bit Float"
    mono_p = 0.5 * (st_p[:, 0] + st_p[:, 1])
    side_p = 0.5 * (st_p[:, 0] - st_p[:, 1])
    spec_p = np.abs(np.fft.rfft(mono_p)) ** 2
    freqs_p = np.fft.rfftfreq(len(mono_p), d=1.0 / sr_p)
    tot_p = float(spec_p.sum()) + 1e-12
    slap_pct = 100.0 * float(spec_p[(freqs_p >= 700.0) & (freqs_p <= 4200.0)].sum()) / tot_p
    hi5k_pct = 100.0 * float(spec_p[freqs_p > 5000.0].sum()) / tot_p
    sm_p = float(np.sqrt(np.mean(dm.butter_filter(side_p, [700.0, 4200.0], sr_p, btype="band") ** 2))) / (
        float(np.sqrt(np.mean(dm.butter_filter(mono_p, [700.0, 4200.0], sr_p, btype="band") ** 2))) + 1e-12
    )
    assert slap_pct >= 45.0 and hi5k_pct < 8.0 and sm_p >= 0.42

    synth_kit = dm.synthesize_ensemble_husseini_percussion_kit(output_dir=str(tmp_path / "kit_v87"))
    assert len(synth_kit["hits"]) == 9 and (tmp_path / "kit_v87" / "husseini_transition_boom.wav").is_file()

    fb_guide = tmp_path / "fullband_guide_48k.wav"
    g_res = hds.export_lyria4_instrumental_guide_stem(
        str(fb_guide),
        maqam="saba_zamzam",
        genre="latmiya",
        style="traditional_majlis",
        bpm=58,
        duration_sec=10.0,
        full_band_ensemble_guide=True,
    )
    assert g_res["full_band_ensemble_guide"] is True and g_res["chest_latm_hits_rendered"] >= 4
    lc_tonic = lcb.build_hussaini_loopcraft_project(
        pattern_style="modern_studio",
        bpm=60.0,
        bars=2,
        output_dir=str(tmp_path / "lc_v87"),
        execute_cli=False,
        include_maqam_pad=True,
        maqam="lami",
        tonic_hz=138.59,
    )
    assert lc_tonic["tonic_hz_locked"] == 138.59

    # 2. NC129: Unbroken Talqeen -> Jawab on >28-line poem with parenthesized Arabic headers + anti-Western-choir prompts
    assert "A Cappella" not in hds.FLOWMUSIC_CUSTOM_INSTRUCTIONS_PURE_VOCAL_LOCK
    assert "الكوردات" not in hds.FLOWMUSIC_CUSTOM_INSTRUCTIONS_PURE_VOCAL_LOCK
    assert "أكابيلا" not in hds.FLOWMUSIC_CUSTOM_INSTRUCTIONS_PURE_VOCAL_LOCK
    long_poem_lines = [
        "(المستهل - للردة والجوقة)",
        "يا نور عيني .. يا غالي الروح",
        "دمعي على الخد .. بالهمّ مفضوح",
        "يا نور عيني .. يا غالي الروح",
        "دمعي على الخد .. بالهمّ مفضوح",
        "(المقطع الأول - مناجاة)",
    ] + [f"سطر سردي حسيني رقم {i} .. والهمّ دليلي" for i in range(1, 25)]
    plan_long = hds.build_lyria4_5min_full_song_plan(
        "\n".join(long_poem_lines), genre="latmiya", latmiya_style="traditional_majlis", dialect="iraqi", maqam="saba_zamzam", bpm=58
    )
    assert plan_long["mustahal_mode"] == "talqeen_jawab"
    assert plan_long["structure_outline"].startswith("[Intro] -> [Verse 1] -> [Chorus]")
    assert "للردة والجوقة" not in plan_long["flow_music_compose_lyrics"]
    assert "a cappella" not in plan_long["flow_music_compose_sound"].lower()

    # 3. NC131: Smart Author-Tashkeel Preservation (never strips disambiguating vowels, obeys NC45/NC56)
    tashkeel_in = "تْگَعِدْ أَمْشِي بْيَسِرْ .. عَ التُّرْبَة لِيَّه .. سَرْمَدْ بْحُرْگَة وِجْنِتَكْ ضَاعَ"
    tashkeel_out = hds.format_clean_lyrics_for_lyria4(tashkeel_in, dialect="iraqi")["clean_lyria4_lyrics"]
    for expected_tok in ("تگَعِد", "بيَسِر", "عالتُّربه", "ليَّه", "سَرمَد", "بحُرگه", "وِجنِتَك", "ضاع"):
        assert expected_tok in tashkeel_out, f"Missing NC131 preserved token '{expected_tok}' in: {tashkeel_out}"
    assert "ضَاعَ" not in tashkeel_out and "\u0652" not in tashkeel_out

    # 4. NC129 & NC130: Melody-locked 18-voice Raddada + Live-tonic responsive breath-gap Ahaat & Waqfa drop SFX
    sr = 48000
    n_12 = 12 * sr
    t_12 = np.arange(n_12, dtype=np.float64) / float(sr)
    # Two sung phrases at live tonic 164.81 Hz separated by a 1.6s breath gap (4.4s - 6.0s)
    voc_env = np.where(((t_12 >= 0.4) & (t_12 <= 4.3)) | ((t_12 >= 6.0) & (t_12 <= 10.8)), 1.0, 0.0)
    f_mel = np.where(t_12 < 3.0, 196.0, 164.81)
    lead_m = 0.30 * voc_env * (
        0.65 * np.sin(2.0 * np.pi * np.cumsum(f_mel) / sr)
        + 0.25 * np.sin(4.0 * np.pi * np.cumsum(f_mel) / sr)
    )
    lead_wav = tmp_path / "lead_v87.wav"
    _write_float32_wav(lead_wav, sr, np.column_stack((lead_m, lead_m)))

    stems_v87 = tmp_path / "v87_stems"
    choir_res = hds.build_melody_locked_raddada_congregation(
        str(lead_wav), output_dir=str(stems_v87), chorus_windows_sec=[(6.0, 10.8)], bit_depth="32f"
    )
    assert choir_res["total_congregation_voices"] == 18
    assert choir_res["choir_to_lead_chroma_agreement"] >= 0.85
    assert choir_res["choir_stereo_side_mid"] >= 0.45

    ahaat_res = hds.build_tonic_locked_responsive_ahaat_and_sfx(
        choir_res["radood_lead_clean_wav"],
        maqam="saba_zamzam",
        bpm=60.0,
        output_dir=str(stems_v87),
        section_drop_times_sec=[6.0],
        bit_depth="32f",
    )
    assert abs(ahaat_res["live_tonic_hz"] - 164.81) <= 10.0
    assert ahaat_res["breath_gaps_filled"] >= 1
    assert ahaat_res["percussion_palmslap_700_4200_pct"] >= 35.0
    assert ahaat_res["percussion_stereo_side_mid"] >= 0.35

    # 5. NC132: Honest 6-Pillar Gate (warm crowd palm-slap passes snare check; muffled sub-only narrow-mono fails!)
    _, st_latm, _, _ = dm.read_wav_any_depth(ahaat_res["latm_ensemble_wav"], return_stereo=True)
    _, st_choir, _, _ = dm.read_wav_any_depth(choir_res["raddada_choir_wav"], return_stereo=True)
    _, st_bed, _, _ = dm.read_wav_any_depth(ahaat_res["ahaat_bed_wav"], return_stereo=True)
    full_v87 = np.column_stack((lead_m, lead_m)) + 0.55 * st_choir + 0.70 * st_latm + 0.35 * st_bed
    full_v87_wav = tmp_path / "full_v87_good.wav"
    _write_float32_wav(full_v87_wav, sr, full_v87)
    art_v87 = spe.detect_piano_and_pop_snare_transients(str(full_v87_wav))
    assert art_v87["pop_snare_detected"] is False
    maj_good = spe.audit_husseini_latm_choir_and_ahaat_authenticity(
        str(full_v87_wav), genre="latmiya", style="traditional_majlis", stems_dir=str(stems_v87)
    )
    assert maj_good["muffled_sub_sine_latm_detected"] is False
    assert maj_good["discordant_choir_melody_mismatch"] is False

    # Construct defective narrow-stereo sub-sine mix (like V86: Side/Mid ~0.18) -> NC132 MUST reject!
    sub_only = _synth_chest_latm_bed(n_12, sr, bpm=60.0)
    rng_b = np.random.default_rng(77)
    mid_voc_hi = 0.08 * dm.butter_filter(rng_b.normal(0.0, 1.0, n_12), [700.0, 3200.0], sr, btype="band", order=2)
    narrow_side = 0.015 * dm.butter_filter(rng_b.normal(0.0, 1.0, n_12), [200.0, 3200.0], sr, btype="band", order=2)
    bad_l = 0.25 * lead_m + mid_voc_hi + 0.90 * sub_only + narrow_side
    bad_r = 0.25 * lead_m + mid_voc_hi + 0.90 * sub_only - narrow_side
    bad_v86_wav = tmp_path / "bad_v86_sub_only.wav"
    _write_float32_wav(bad_v86_wav, sr, np.column_stack((bad_l, bad_r)))
    maj_bad = spe.audit_husseini_latm_choir_and_ahaat_authenticity(
        str(bad_v86_wav), genre="latmiya", style="traditional_majlis"
    )
    assert maj_bad["muffled_sub_sine_latm_detected"] is True
    assert maj_bad["narrow_mono_collapsed_detected"] is True

    # CLI flags smoke test for V87.0
    assert hds.main(["--build-melody-locked-choir", str(lead_wav), "--scratch-dir", str(tmp_path / "cli_ch")]) == 0
    assert json.loads(capsys.readouterr().out)["total_congregation_voices"] == 18
    assert hds.main([
        "--build-responsive-ahaat-sfx", str(lead_wav), "--maqam-drone", "saba_zamzam",
        "--bpm", "60", "--scratch-dir", str(tmp_path / "cli_ah"),
    ]) == 0
    assert json.loads(capsys.readouterr().out)["percussion_palmslap_700_4200_pct"] >= 35.0
