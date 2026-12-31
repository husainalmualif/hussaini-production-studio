#!/usr/bin/env python3
"""Quality-Sovereign Studio Decision Router & Precision Audio Tools (V83.0 HUSSEINI-MASTERY-ARCHITECTURE)."""

import importlib
import importlib.util
import json
import os
from pathlib import Path
import shutil

import numpy as np
from scipy.io import wavfile

from scripts import SKILL_VERSION
from scripts.dsp_mastering import _write_wav_pcm16, audit_rendered_audio, butter_filter, read_wav_any_depth

SURGICAL_RESCUE_DECISION_MATRIX = {
    "flowmusic_lyria4_editor": {
        "domain_ar": "إنقاذ الكلمات ومخارج الحروف والأداء المغنّى وجراحة المسارات داخل النموذج",
        "primary_engine": "Google Flow Music (Lyria 4 — Open in editor Beta / Split stems / single-stem stem_remove / Back-to-Front lyric_inpaint)",
        "quality_priority": "flagship_vocal_and_melodic_coherence",
        "defect_types": (
            "mispronounced_word",
            "makharij_error",
            "dropped_line",
            "unanchored_choir_overlap",
            "dialect_slip",
            "leaked_melodic_instrument",
        ),
        "rationale": (
            "Lyria 4 preserves the singer's continuous 24-EDO vocal timbre, room acoustics, and harmonic phrasing; "
            "always use native Lyria 4 stem surgery or Back-to-Front lyric_inpaint whenever sung Arabic or embedded instruments require flagship perfection."
        ),
    },
    "gpu_demucs_neural_separation": {
        "domain_ar": "العزل العصبي الدقيق بالـ GPU (Demucs htdemucs_ft) لإزالة السنيير والآلات المتسربة واستخلاص عينات عضوية",
        "primary_engine": "Demucs Neural 4-Stem Separator (htdemucs_ft on CUDA GPU) + SoundCraft 32-bit float re-assembly",
        "quality_priority": "artifact_free_stem_isolation",
        "defect_types": (
            "leaked_snare_backbeat",
            "leaked_melodic_interlude",
            "stem_isolation",
        ),
        "rationale": (
            "Neural GPU 4-stem separation isolates vocals, drums, bass, and other cleanly without muffling full-mix frequencies, "
            "enabling surgical mute/replacement of unwanted interludes or pop snares while preserving vocal air and chest-latm punch."
        ),
    },
    "soundcraft_daw_8stage": {
        "domain_ar": "السلسلة الهندسية الثمانية والمكساج متعدد المسارات وSidechain وMid-Side Reverb وتصدير 32-bit float بمدى ديناميكي حي",
        "primary_engine": "SoundCraft v0.21.0+ (soundcraft-cli / artcraft MCP soundcraft — 485 commands, CLAP/VST3/AU, 32-bit float, LRA >= 6 LU)",
        "quality_priority": "studio_mastering_and_dynamic_breathing",
        "defect_types": (
            "harsh_2_4khz_vocals",
            "lufs_or_bus_automation",
            "reverb_or_eq_balance",
            "crushed_dynamic_lra",
        ),
        "rationale": (
            "Executes -12..-6 dBFS gain staging, HPF/Dynamic EQ, Serial Compression, De-Esser, Sidechain ducking, "
            "Mid-Side Reverb EQ, Mono Mawkib check, and dynamic-preserving EBU R128 mastering."
        ),
    },
    "loopcraft_organic_rhythm": {
        "domain_ar": "توزيع إيقاعات اللطم الصدري والدمام والمواكب والفائزي والموشح ودف النشيد بعينات عضوية حقيقية",
        "primary_engine": "LoopCraft (96 PPQ, .loopscript/.loopproj, 32-bit float WAV backed by GPU-harvested organic percussion kits)",
        "quality_priority": "organic_high_crest_percussion_authenticity",
        "defect_types": (
            "weak_or_missing_latm",
            "replace_percussion_loop",
            "custom_mawkib_pattern",
            "nasheed_daf_arrangement",
        ),
        "rationale": (
            "Sequences authentic multi-velocity organic chest-latm, dammam, bandir, and timpani kits (10-13 dB crest factor) "
            "into SoundCraft bus_latm_percussion without synthetic single-sine substitutes."
        ),
    },
    "precision_chorus_anchor_splice": {
        "domain_ar": "استنساخ مستهل نظيف متطابق الطبقة والديناميكية عبر محاذاة الطور NCC",
        "primary_engine": "Precision Beat-Phase Chorus Anchor Splicer (--surgical-chorus-transplant) -> SoundCraft 32-bit float master",
        "quality_priority": "phase_locked_unison_perfection_when_anchor_identical",
        "defect_types": ("choir_canon_overlap_with_clean_anchor",),
        "rationale": (
            "Used strictly when an already-recorded identical unison [Chorus] exists in the same key, tempo, and room; "
            "otherwise prefer native Lyria 4 lyric_inpaint for natural dynamic build."
        ),
    },
}


def probe_local_audio_toolchain() -> dict:
    """Inspect installed local DAWs, GPU neural separation & Praat analysis engines without exposing personal paths."""
    sc_mod = importlib.import_module("scripts.soundcraft_bridge")
    lc_mod = importlib.import_module("scripts.loopcraft_bridge")

    has_soundcraft = sc_mod.discover_soundcraft_cli() is not None
    has_loopcraft = lc_mod.discover_loopcraft_cli() is not None
    has_ffmpeg = shutil.which("ffmpeg") is not None
    has_ffprobe = shutil.which("ffprobe") is not None
    has_nvidia_smi = shutil.which("nvidia-smi") is not None
    has_demucs = (shutil.which("demucs") is not None) or (importlib.util.find_spec("demucs") is not None)
    has_parselmouth = importlib.util.find_spec("parselmouth") is not None
    has_librosa = importlib.util.find_spec("librosa") is not None

    cuda_available = False
    try:
        torch_mod = importlib.import_module("torch")
        cuda_available = bool(hasattr(torch_mod, "cuda") and torch_mod.cuda.is_available())
    except ImportError:
        cuda_available = False

    tools = {
        "soundcraft_cli": {
            "available": has_soundcraft,
            "role": "8-stage multitrack DAW mixing, buses, Sidechain/automation, CLAP/VST3/AU, 32-bit float bounce & dynamic LUFS",
            "fallback": "artcraft MCP soundcraft or .scscript export + built-in 8-stage 48 kHz DSP",
        },
        "loopcraft_cli": {
            "available": has_loopcraft,
            "role": "96-PPQ step-sequencer & pattern arrangement (.loopscript/.loopproj) driven by organic percussion sample kits",
            "fallback": "Built-in 48 kHz / 32-bit float organic multi-layer sample sequencer + .loopscript/.loopproj export",
        },
        "ffmpeg": {
            "available": has_ffmpeg and has_ffprobe,
            "role": "0.65x phoneme microscope, 48 kHz decode & FilmCraft/FFmpeg stem-synced lyric preview video",
            "fallback": "NumPy/SciPy WAV I/O fallback",
        },
        "nvidia_gpu": {
            "available": has_nvidia_smi or cuda_available,
            "torch_cuda_ready": cuda_available,
            "role": "CUDA GPU acceleration for Demucs htdemucs_ft 4-stem separation & organic percussion kit harvesting",
            "fallback": "CPU Demucs separation",
        },
        "demucs": {
            "available": has_demucs,
            "role": "Neural GPU 4-stem vocal/drum/bass/other separation & organic chest-latm/dammam kit harvesting",
            "fallback": "Flow Music Download -> As stems / Lyria 4 Single-Stem Surgery",
        },
        "parselmouth": {
            "available": has_parselmouth,
            "role": "Praat 24-EDO Maqam pitch contour extraction",
            "fallback": "librosa YIN or built-in batched scipy autocorrelation F0",
        },
        "librosa": {
            "available": has_librosa,
            "role": "BPM, onset & stem-sync beat grid tracking",
            "fallback": "Built-in 48 kHz envelope autocorrelation",
        },
    }
    missing = [k for k, v in tools.items() if not v["available"]]
    return {
        "skill_version": SKILL_VERSION,
        "tools": tools,
        "missing_optional_tools": missing,
        "quality_sovereignty_policy": (
            "Select every tool strictly by maximum vocal, acoustic, and emotional fidelity: flagship Lyria 4 Editor/Stems "
            "for sung Arabic and phrasing, CUDA GPU Demucs htdemucs_ft for clean stem isolation, SoundCraft 32-bit float "
            "for 8-stage dynamic-preserving mastering (LRA >= 6 LU), and LoopCraft with organic harvested percussion kits."
        ),
    }


def _classify_defect_route(defect_type: str) -> str:
    """Map a normalized defect type onto the highest-fidelity studio engine route."""
    d_key = (defect_type or "").strip().lower()
    for route_key, spec in SURGICAL_RESCUE_DECISION_MATRIX.items():
        if d_key in spec["defect_types"]:
            return route_key
    if any(tok in d_key for tok in ("word", "lyric", "makhraj", "phoneme", "vowel", "shadda", "pronounc")):
        return "flowmusic_lyria4_editor"
    if any(tok in d_key for tok in ("snare", "interlude", "sax", "stem", "bleed")):
        return "gpu_demucs_neural_separation"
    if any(tok in d_key for tok in ("latm", "rhythm", "loop", "daf", "beat", "mawkib")):
        return "loopcraft_organic_rhythm"
    if any(tok in d_key for tok in ("transplant", "chorus_clone", "canon")):
        return "precision_chorus_anchor_splice"
    return "soundcraft_daw_8stage"


def route_quality_first_studio_plan(
    six_pillar_report: dict = None,
    ear_defects: list = None,
    interaction_or_song_id: str = "song_01",
    maqam: str = "lami",
    bpm: int = 58,
) -> dict:
    """Select the highest-fidelity studio engine (Lyria 4, GPU Demucs, SoundCraft 32f, LoopCraft) per defect."""
    defects = [dict(item) for item in (ear_defects or []) if isinstance(item, dict)]

    if isinstance(six_pillar_report, dict):
        art = six_pillar_report.get("artifact_telemetry", {}) or {}
        gt = six_pillar_report.get("ground_truth_telemetry", {}) or {}
        sw = six_pillar_report.get("synth_wall_telemetry", {}) or {}
        findings = six_pillar_report.get("gate_findings", []) or []
        if art.get("pop_snare_detected") or any("snare" in f or "backbeat" in f for f in findings):
            defects.append(
                {
                    "type": "leaked_snare_backbeat",
                    "detail": f"max_snare_periodicity={art.get('max_snare_periodicity')}, hits/min={art.get('snare_hits_per_min')}",
                }
            )
        if art.get("piano_leakage_detected"):
            defects.append({"type": "leaked_melodic_instrument", "detail": "Rigid-decay piano leakage detected"})
        if any("missing_chest_latm" in f for f in findings):
            defects.append({"type": "weak_or_missing_latm", "detail": "Insufficient < 360 Hz organic chest-latm pulse"})
        if float(gt.get("throat_harshness_vs_warmth_db", -12.0)) > -5.0:
            defects.append({"type": "harsh_2_4khz_vocals", "detail": "Elevated 2.4-3.8 kHz vocal harshness"})
        lra_val = sw.get("lra_lu")
        if lra_val is not None and float(lra_val) < 4.0 and float(sw.get("duration_sec", 0.0)) >= 30.0:
            defects.append({"type": "crushed_dynamic_lra", "detail": f"Dynamic range crushed to {lra_val} LU (< 4.0 LU floor)"})

    l4_mod = importlib.import_module("scripts.lyria4_contracts")
    routed_actions = []
    lyria4_turns = 0

    for raw_def in defects:
        d_type = str(raw_def.get("type") or "reverb_or_eq_balance").strip().lower()
        route = _classify_defect_route(d_type)
        spec = SURGICAL_RESCUE_DECISION_MATRIX[route]
        action_item = {
            "defect_type": d_type,
            "route": route,
            "primary_engine": spec["primary_engine"],
            "quality_priority": spec["quality_priority"],
            "start_sec": raw_def.get("start_sec"),
            "end_sec": raw_def.get("end_sec"),
            "detail": raw_def.get("detail", ""),
        }
        if route == "flowmusic_lyria4_editor":
            lyria4_turns += 1
            if d_type == "leaked_melodic_instrument":
                action_item["flowmusic_ui_path"] = "More options -> Open in editor (Beta) / Single-Stem Remove"
                action_item["lyria4_edit_plan"] = l4_mod.plan_lyria4_coproduction_edit(
                    interaction_or_song_id,
                    action="stem_remove",
                    target_stem=raw_def.get("target_stem") or "piano, keyboard, and unwanted melodic solo instruments",
                    maqam=maqam,
                    bpm=bpm,
                )
            else:
                s_sec = float(raw_def.get("start_sec") or 0.0)
                e_sec = float(raw_def.get("end_sec") or (s_sec + 12.0))
                action_item["flowmusic_ui_path"] = "More options -> Open in editor (Beta) -> Add comment / Back-to-Front lyric_inpaint"
                action_item["lyria4_edit_plan"] = l4_mod.plan_lyria4_coproduction_edit(
                    interaction_or_song_id,
                    action="lyric_inpaint",
                    start_sec=s_sec,
                    end_sec=max(e_sec, s_sec + 10.0),
                    section_name=raw_def.get("section_name"),
                    old_lyric=raw_def.get("old_lyric"),
                    new_lyric=raw_def.get("new_lyric"),
                    maqam=maqam,
                    bpm=bpm,
                )
        elif route == "gpu_demucs_neural_separation":
            action_item["recommended_cli"] = (
                "python -m demucs.separate -n htdemucs_ft -d cuda <master_48k.wav> "
                "-> mute/clean 'other' or 'drums' stem window -> re-assemble via SoundCraft 32-bit float"
            )
            action_item["flagship_alternative"] = "Flow Music -> More options -> Split stems / Open in editor (Beta) stem_remove"
        elif route == "soundcraft_daw_8stage":
            action_item["recommended_cli"] = (
                "python scripts/hussaini_dsp_montage.py --execute-soundcraft <master_48k.wav> "
                "--bit-depth 32f --platform-target streaming"
            )
            action_item["soundcraft_plugins"] = ["eq_7band", "de_esser", "compressor", "room_reverb", "maximizer"]
            action_item["dynamic_lra_target_lu"] = [6.0, 11.5]
        elif route == "loopcraft_organic_rhythm":
            action_item["recommended_cli"] = (
                "python scripts/hussaini_dsp_montage.py --harvest-organic-percussion-kit <reference_audio> --scratch-dir scratch/organic_kit && "
                f"python scripts/hussaini_dsp_montage.py --build-loopcraft-rhythm modern_studio --bpm {int(bpm)} --samples-dir scratch/organic_kit --bit-depth 32f"
            )
        else:  # precision_chorus_anchor_splice
            a0 = raw_def.get("anchor_start_sec", 18.0)
            a1 = raw_def.get("anchor_end_sec", 51.5)
            t0 = raw_def.get("start_sec", 85.0)
            t1 = raw_def.get("end_sec", 121.0)
            action_item["recommended_cli"] = (
                f"python scripts/hussaini_dsp_montage.py --surgical-chorus-transplant <master_48k.wav> "
                f"--anchor-window {a0} {a1} --target-windows {t0}:{t1} --output <rescued_32f.wav>"
            )
            action_item["flagship_alternative_if_dynamic_differs"] = "flowmusic_lyria4_editor (Back-to-Front lyric_inpaint)"
        routed_actions.append(action_item)

    # Execute Lyria 4 vocal/lyric edits Back-to-Front (descending timestamp NC42) before stem separation & 8-stage mastering
    lyria_actions = sorted(
        [a for a in routed_actions if a["route"] == "flowmusic_lyria4_editor"],
        key=lambda x: float(x.get("start_sec") or 0.0),
        reverse=True,
    )
    studio_actions = [a for a in routed_actions if a["route"] != "flowmusic_lyria4_editor"]
    ordered_actions = lyria_actions + studio_actions

    return {
        "skill_version": SKILL_VERSION,
        "interaction_or_song_id": interaction_or_song_id,
        "quality_sovereignty_enforced": True,
        "total_defects_routed": len(ordered_actions),
        "lyria4_editor_actions": lyria4_turns,
        "local_gpu_and_daw_actions": len(studio_actions),
        "execution_order_rule": (
            "1) Execute Lyria 4 Back-to-Front vocal/Makharij/stem edits first for native vocal coherence, "
            "2) Apply GPU Demucs htdemucs_ft stem isolation & organic LoopCraft rhythm layering, "
            "3) Finish with SoundCraft v0.21.0+ 8-stage 32-bit float mastering preserving LRA >= 6.0 LU."
        ),
        "actions": ordered_actions,
        "toolchain_snapshot": probe_local_audio_toolchain(),
    }


route_surgical_rescue_plan = route_quality_first_studio_plan
QUALITY_FIRST_STUDIO_DECISION_MATRIX = SURGICAL_RESCUE_DECISION_MATRIX


def _beat_envelope_200hz(stereo: np.ndarray, sr: int) -> tuple:
    """Compute a 200 Hz low-band beat-energy envelope for sub-beat NCC alignment."""
    mono = 0.5 * (stereo[:, 0] + stereo[:, 1]) if stereo.ndim == 2 else stereo.astype(np.float64)
    low = butter_filter(mono, [45.0, min(240.0, 0.42 * sr)], sr, btype="band", order=3)
    hop = max(1, int(round(sr / 200.0)))
    n_f = max(1, len(low) // hop)
    mat = low[: n_f * hop].reshape(n_f, hop)
    env = np.sqrt(np.mean(mat * mat, axis=1) + 1e-12)
    return env, hop


def _find_best_phase_offset_samples(
    full_env: np.ndarray,
    hop: int,
    template_env: np.ndarray,
    approx_samp: int,
    max_search_sec: float,
    sr: int,
) -> tuple:
    """Locate the highest normalized cross-correlation sample offset within +/- max_search_sec."""
    t_len = len(template_env)
    if t_len < 4 or len(full_env) <= t_len + 2:
        return int(approx_samp), 0.0
    center_f = int(round(approx_samp / float(hop)))
    rad_f = max(1, int(round((max_search_sec * sr) / float(hop))))
    lo_f = max(0, center_f - rad_f)
    hi_f = min(len(full_env) - t_len, center_f + rad_f)
    if hi_f <= lo_f:
        return int(approx_samp), 0.0

    tpl = template_env - float(np.mean(template_env))
    tpl_norm = float(np.linalg.norm(tpl)) + 1e-12
    best_f = center_f
    best_ncc = -2.0
    for idx_f in range(lo_f, hi_f + 1):
        seg = full_env[idx_f : idx_f + t_len]
        seg_c = seg - float(np.mean(seg))
        ncc = float(np.dot(tpl, seg_c)) / (tpl_norm * (float(np.linalg.norm(seg_c)) + 1e-12))
        if ncc > best_ncc:
            best_ncc = ncc
            best_f = idx_f
    return int(best_f * hop), round(float(best_ncc), 4)


def _equal_power_join(left: np.ndarray, right: np.ndarray, xfade_samp: int) -> np.ndarray:
    """Join two stereo arrays using an equal-power sin/cos crossfade without clicks."""
    xf = min(int(xfade_samp), len(left) // 3, len(right) // 3)
    if xf < 4:
        return np.vstack((left, right))
    ang = 0.5 * np.pi * np.linspace(0.0, 1.0, xf)
    w_out = np.cos(ang)[:, None]
    w_in = np.sin(ang)[:, None]
    blended = (left[-xf:] * w_out) + (right[:xf] * w_in)
    return np.vstack((left[:-xf], blended, right[xf:]))


def transplant_clean_chorus_anchor(
    wav_path: str,
    output_wav_path: str,
    anchor_start_sec: float,
    anchor_end_sec: float,
    target_windows: list,
    crossfade_ms: float = 85.0,
    max_phase_search_sec: float = 1.2,
    bit_depth: str = "32f",
    export_scscript: bool = True,
) -> dict:
    """Precision beat-phase NCC splicer cloning a verified unison Chorus anchor over canon-overlapping repeats."""
    if not wav_path or not os.path.isfile(wav_path):
        raise FileNotFoundError(f"Audio file not found: {wav_path}")
    if float(anchor_end_sec) <= float(anchor_start_sec) + 0.5:
        raise ValueError("anchor_end_sec must be at least 0.5s greater than anchor_start_sec.")
    if not target_windows:
        raise ValueError("Provide at least one (start_sec, end_sec) tuple in target_windows.")

    sr, raw_st, _, _ = read_wav_any_depth(wav_path, return_stereo=True, target_sr=48000)
    work = raw_st.astype(np.float64)
    n_orig = len(work)
    a0 = max(0, min(n_orig - 1, int(round(float(anchor_start_sec) * sr))))
    a1 = max(a0 + int(0.5 * sr), min(n_orig, int(round(float(anchor_end_sec) * sr))))
    anchor = work[a0:a1].copy()
    anchor_env, hop = _beat_envelope_200hz(anchor, sr)
    head_tpl = anchor_env[: min(len(anchor_env), max(8, int(4.0 * 200)))]
    tail_tpl = anchor_env[-min(len(anchor_env), max(8, int(3.0 * 200))) :]

    xf_samp = max(16, int(round((float(crossfade_ms) / 1000.0) * sr)))
    ordered_targets = sorted(
        [(float(w[0]), float(w[1])) for w in target_windows],
        key=lambda x: x[0],
        reverse=True,
    )
    seam_reports = []
    for t_s, t_e in ordered_targets:
        cur_env, _ = _beat_envelope_200hz(work, sr)
        approx_s = max(0, min(len(work) - 1, int(round(t_s * sr))))
        aligned_s, ncc_in = _find_best_phase_offset_samples(
            cur_env, hop, head_tpl, approx_s, max_phase_search_sec, sr
        )
        approx_e = max(aligned_s + int(0.5 * sr), min(len(work), int(round(t_e * sr))))
        tail_search_start = max(aligned_s, approx_e - int(round(len(tail_tpl) * hop)))
        aligned_tail_start, ncc_out = _find_best_phase_offset_samples(
            cur_env, hop, tail_tpl, tail_search_start, max_phase_search_sec, sr
        )
        aligned_e = min(len(work), aligned_tail_start + int(len(tail_tpl) * hop))
        if aligned_e <= aligned_s + int(0.5 * sr):
            aligned_e = approx_e

        tgt_rms = float(np.sqrt(np.mean(work[aligned_s:aligned_e] ** 2)) + 1e-9)
        anc_rms = float(np.sqrt(np.mean(anchor**2)) + 1e-9)
        gain_match = float(np.clip(tgt_rms / anc_rms, 0.75, 1.33))
        matched_anchor = anchor * gain_match

        prefix = work[:aligned_s]
        suffix = work[aligned_e:]
        mid_joined = _equal_power_join(prefix, matched_anchor, xf_samp)
        work = _equal_power_join(mid_joined, suffix, xf_samp)
        seam_reports.append(
            {
                "requested_window_sec": [round(t_s, 3), round(t_e, 3)],
                "aligned_window_sec": [round(aligned_s / float(sr), 3), round(aligned_e / float(sr), 3)],
                "entry_ncc": ncc_in,
                "exit_ncc": ncc_out,
                "rms_gain_match": round(gain_match, 4),
            }
        )

    out_path = Path(output_wav_path).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    peak = float(np.max(np.abs(work))) if work.size else 0.0
    if peak > 0.89:
        work = work * (0.89 / peak)
    is_32f = str(bit_depth).strip().lower() in ("32", "32f", "float32")
    if is_32f:
        wavfile.write(str(out_path), sr, work.astype(np.float32))
    else:
        _write_wav_pcm16(str(out_path), sr, work)

    scscript_path = None
    if export_scscript:
        scscript_p = out_path.with_name(f"{out_path.stem}_transplant.scscript")
        scraft_p = out_path.with_name(f"{out_path.stem}_transplant.scraft")
        lines = [
            f"# SoundCraft v0.21.0+ Chorus Transplant Review Session ({SKILL_VERSION})",
            f'session.new {{"name": "{out_path.stem}", "sample_rate": 48000, "bit_depth": 24}}',
            'setup.session {"bit_depth": "32f"}',
            'track.new {"name": "Rescued_Master_32f", "kind": "audio", "format": "stereo"}',
            f'file.import_audio {{"path": {json.dumps(str(out_path))}, "track": "Rescued_Master_32f", "at": 0, "new_tracks": false}}',
            f'session.save {{"path": {json.dumps(str(scraft_p))}, "replace": true}}',
        ]
        scscript_p.write_text("\n".join(lines) + "\n", encoding="utf-8")
        scscript_path = str(scscript_p)

    aud_out = audit_rendered_audio(str(out_path), platform_target="streaming")
    return {
        "skill_version": SKILL_VERSION,
        "tool_name": "transplant_clean_chorus_anchor",
        "source_path_read_only": str(Path(wav_path).resolve()),
        "output_wav_path": str(out_path),
        "soundcraft_script_path": scscript_path,
        "sample_rate_hz": sr,
        "bit_depth": "32-bit float" if is_32f else "16-bit PCM",
        "anchor_window_sec": [round(a0 / float(sr), 3), round(a1 / float(sr), 3)],
        "transplants_applied": len(seam_reports),
        "seams": seam_reports,
        "original_duration_sec": round(n_orig / float(sr), 3),
        "output_duration_sec": aud_out["duration_sec"],
        "integrated_lufs": aud_out["integrated_lufs"],
        "lra_lu": aud_out["lra_lu"],
        "true_peak_dbtp": aud_out["true_peak_dbtp"],
    }


def attenuate_unwanted_melodic_interlude(
    wav_path: str,
    output_wav_path: str,
    windows: list,
    attenuation_db: float = -18.0,
    preserve_low_hz: float = 210.0,
    fade_ms: float = 120.0,
    bit_depth: str = "32f",
) -> dict:
    """Emergency non-vocal window attenuator (prefer GPU Demucs neural stem isolation or Lyria 4 stem_remove first)."""
    if not wav_path or not os.path.isfile(wav_path):
        raise FileNotFoundError(f"Audio file not found: {wav_path}")
    if not windows:
        raise ValueError("Provide at least one (start_sec, end_sec) window.")

    sr, raw_st, _, _ = read_wav_any_depth(wav_path, return_stereo=True, target_sr=48000)
    work = raw_st.astype(np.float64)
    n_s = len(work)
    lp_hz = min(max(80.0, float(preserve_low_hz)), 0.42 * sr)

    low_st = np.column_stack(
        (butter_filter(work[:, 0], lp_hz, sr, btype="low", order=4), butter_filter(work[:, 1], lp_hz, sr, btype="low", order=4))
    )
    hi_st = work - low_st

    gain_env = np.ones(n_s, dtype=np.float64)
    target_lin = 10.0 ** (-abs(float(attenuation_db)) / 20.0)
    fade_n = max(16, int(round((float(fade_ms) / 1000.0) * sr)))
    applied_wins = []

    for w_s, w_e in windows:
        i0 = max(0, min(n_s - 1, int(round(float(w_s) * sr))))
        i1 = max(i0 + 32, min(n_s, int(round(float(w_e) * sr))))
        seg_len = i1 - i0
        eff_fade = min(fade_n, seg_len // 3)
        win_g = np.full(seg_len, target_lin, dtype=np.float64)
        if eff_fade > 2:
            ramp = 0.5 * (1.0 - np.cos(np.linspace(0.0, np.pi, eff_fade)))
            win_g[:eff_fade] = 1.0 - (1.0 - target_lin) * ramp
            win_g[-eff_fade:] = target_lin + (1.0 - target_lin) * ramp
        gain_env[i0:i1] = np.minimum(gain_env[i0:i1], win_g)
        applied_wins.append([round(i0 / float(sr), 3), round(i1 / float(sr), 3)])

    out_st = low_st + (hi_st * gain_env[:, None])
    peak = float(np.max(np.abs(out_st))) if out_st.size else 0.0
    if peak > 0.89:
        out_st = out_st * (0.89 / peak)

    out_path = Path(output_wav_path).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    is_32f = str(bit_depth).strip().lower() in ("32", "32f", "float32")
    if is_32f:
        wavfile.write(str(out_path), sr, out_st.astype(np.float32))
    else:
        _write_wav_pcm16(str(out_path), sr, out_st)

    aud_out = audit_rendered_audio(str(out_path), platform_target="streaming")
    return {
        "skill_version": SKILL_VERSION,
        "tool_name": "attenuate_unwanted_melodic_interlude",
        "fidelity_advisory": "Prefer GPU Demucs htdemucs_ft stem isolation or Lyria 4 stem_remove for zero-collateral removal.",
        "source_path_read_only": str(Path(wav_path).resolve()),
        "output_wav_path": str(out_path),
        "sample_rate_hz": sr,
        "bit_depth": "32-bit float" if is_32f else "16-bit PCM",
        "preserve_low_hz": lp_hz,
        "attenuation_db": -abs(float(attenuation_db)),
        "windows_attenuated_sec": applied_wins,
        "duration_sec": aud_out["duration_sec"],
        "integrated_lufs": aud_out["integrated_lufs"],
        "lra_lu": aud_out["lra_lu"],
        "true_peak_dbtp": aud_out["true_peak_dbtp"],
    }


__all__ = [
    "QUALITY_FIRST_STUDIO_DECISION_MATRIX",
    "SURGICAL_RESCUE_DECISION_MATRIX",
    "attenuate_unwanted_melodic_interlude",
    "probe_local_audio_toolchain",
    "route_quality_first_studio_plan",
    "route_surgical_rescue_plan",
    "transplant_clean_chorus_anchor",
]
