#!/usr/bin/env python3
"""LoopCraft (storytold/loopcraft) 96-PPQ Pattern Sequencer, .loopscript, .loopproj & 32-bit Float Rhythm Bridge."""

import json
import math
from pathlib import Path
import subprocess

import numpy as np
from scipy.io import wavfile

from scripts import SKILL_VERSION
from scripts.dsp_mastering import _write_wav_pcm16, butter_filter
from scripts.soundcraft_bridge import discover_artcraft_cli_binary

LOOPCRAFT_PPQ = 96
LOOPCRAFT_STEP_TICKS = 24
LOOPCRAFT_ROOT_KEY = 60

HUSSAINI_LOOPCRAFT_PATTERNS = {
    "traditional_majlis": {
        "label_ar": "لطم صدري مجلسي مثقّل (Traditional Majlis)",
        "default_bpm": 58.0,
        "beats_per_bar": 4,
        "beat_unit": 4,
        "steps_per_bar": 16,
        "swing": 0.04,
        "is_chest_latm": True,
        "channels": [
            {"name": "Sub_Chest_Thud", "kind": "sub_chest", "steps": [0, 4, 8, 12], "vel": [0.96, 0.84, 0.92, 0.82], "pan": 0.0},
            {"name": "Bare_Palm_Body", "kind": "palm_thud", "steps": [0, 4, 8, 12], "vel": [0.78, 0.68, 0.74, 0.66], "pan": 0.0},
            {"name": "Majlis_Hall_Air", "kind": "body_room", "steps": [0, 8], "vel": [0.52, 0.48], "pan": 0.0},
        ],
    },
    "modern_studio": {
        "label_ar": "لطم استوديوي حديث وقور (Modern Studio)",
        "default_bpm": 60.0,
        "beats_per_bar": 4,
        "beat_unit": 4,
        "steps_per_bar": 16,
        "swing": 0.05,
        "is_chest_latm": True,
        "channels": [
            {"name": "Studio_Sub_Chest", "kind": "sub_chest", "steps": [0, 4, 8, 12], "vel": [0.98, 0.86, 0.94, 0.84], "pan": 0.0},
            {"name": "Bare_Palm_Body", "kind": "palm_thud", "steps": [0, 4, 8, 12], "vel": [0.72, 0.64, 0.70, 0.62], "pan": 0.0},
            {"name": "Muted_Frame_Accent", "kind": "frame_soft", "steps": [2, 10, 14], "vel": [0.34, 0.32, 0.38], "pan": 0.08},
        ],
    },
    "mawkib_fazzaiya": {
        "label_ar": "موكب / فزاعية حسينية (Mawkib Fazzaiya)",
        "default_bpm": 84.0,
        "beats_per_bar": 4,
        "beat_unit": 4,
        "steps_per_bar": 16,
        "swing": 0.06,
        "is_chest_latm": True,
        "channels": [
            {"name": "Sub_Chest_Thud", "kind": "sub_chest", "steps": [0, 4, 8, 12], "vel": [0.98, 0.88, 0.95, 0.88], "pan": 0.0},
            {"name": "Dammam_Low", "kind": "dammam_low", "steps": [0, 6, 8, 14], "vel": [0.85, 0.62, 0.80, 0.66], "pan": -0.08},
            {"name": "Bare_Palm_Body", "kind": "palm_thud", "steps": [0, 4, 8, 12], "vel": [0.82, 0.76, 0.80, 0.74], "pan": 0.08},
        ],
    },
    "bahrani_thulathi": {
        "label_ar": "لطم بحراني ثلاثي (Bahrani Thulathi 3/4)",
        "default_bpm": 66.0,
        "beats_per_bar": 3,
        "beat_unit": 4,
        "steps_per_bar": 12,
        "swing": 0.05,
        "is_chest_latm": True,
        "channels": [
            {"name": "Sub_Chest_Thud", "kind": "sub_chest", "steps": [0, 4, 8], "vel": [0.98, 0.80, 0.86], "pan": 0.0},
            {"name": "Bare_Palm_Body", "kind": "palm_thud", "steps": [0, 4, 8, 10], "vel": [0.80, 0.66, 0.72, 0.54], "pan": 0.0},
        ],
    },
    "zanjeel": {
        "label_ar": "موكب الزنجيل العراقي (Processional Zanjeel)",
        "default_bpm": 74.0,
        "beats_per_bar": 4,
        "beat_unit": 4,
        "steps_per_bar": 16,
        "swing": 0.07,
        "is_chest_latm": True,
        "channels": [
            {"name": "Dammam_Low", "kind": "dammam_low", "steps": [0, 8], "vel": [0.96, 0.90], "pan": 0.0},
            {"name": "Sub_Chest_Thud", "kind": "sub_chest", "steps": [0, 4, 8, 12], "vel": [0.84, 0.74, 0.82, 0.72], "pan": 0.0},
            {"name": "Zanjeel_Cadence_Low", "kind": "body_room", "steps": [2, 6, 10, 14], "vel": [0.48, 0.44, 0.48, 0.46], "pan": 0.12},
        ],
    },
    "shoor": {
        "label_ar": "طور الشور المتسارع (Shoor Pulse)",
        "default_bpm": 128.0,
        "beats_per_bar": 4,
        "beat_unit": 4,
        "steps_per_bar": 16,
        "swing": 0.03,
        "is_chest_latm": True,
        "channels": [
            {"name": "Sub_Chest_Thud", "kind": "sub_chest", "steps": [0, 4, 8, 12], "vel": [0.95, 0.86, 0.93, 0.86], "pan": 0.0},
            {"name": "Bare_Palm_Body", "kind": "palm_thud", "steps": [0, 4, 8, 12], "vel": [0.76, 0.70, 0.75, 0.68], "pan": 0.0},
        ],
    },
    "bandari_6_8": {
        "label_ar": "موكب بندري 6/8 وقور (Bandari 6/8)",
        "default_bpm": 88.0,
        "beats_per_bar": 6,
        "beat_unit": 8,
        "steps_per_bar": 12,
        "swing": 0.16,
        "is_chest_latm": True,
        "channels": [
            {"name": "Dammam_Low", "kind": "dammam_low", "steps": [0, 3, 6, 9], "vel": [0.96, 0.72, 0.90, 0.76], "pan": 0.0},
            {"name": "Bare_Palm_Body", "kind": "palm_thud", "steps": [0, 6, 10], "vel": [0.80, 0.76, 0.64], "pan": 0.06},
        ],
    },
    "nasheed_daf": {
        "label_ar": "دف نشيد إسلامي وقور (Nasheed Frame Daf — Zero Latm)",
        "default_bpm": 92.0,
        "beats_per_bar": 4,
        "beat_unit": 4,
        "steps_per_bar": 16,
        "swing": 0.06,
        "is_chest_latm": False,
        "channels": [
            {"name": "Daf_Doum", "kind": "daf_doum", "steps": [0, 6, 8], "vel": [0.92, 0.70, 0.84], "pan": -0.05},
            {"name": "Daf_Tak_Soft", "kind": "daf_tak", "steps": [4, 12, 14], "vel": [0.68, 0.70, 0.56], "pan": 0.08},
        ],
    },
}


def discover_loopcraft_cli(cli_path: str = None) -> str | None:
    """Locate loopcraft-cli dynamically via explicit arg, env var, PATH, or standard OS install paths."""
    return discover_artcraft_cli_binary("loopcraft-cli", "LOOPCRAFT_CLI_PATH", "LoopCraft", cli_path=cli_path)


def _synth_loopcraft_hit(kind: str, sr: int, variant_idx: int = 0) -> np.ndarray:
    """Synthesize a clean non-lahwi 48 kHz one-shot hit (< 320 Hz for chest-latm, frame resonance for Daf)."""
    jitter = 1.0 + (0.018 * ((variant_idx % 5) - 2))
    dur_map = {
        "sub_chest": 0.24,
        "palm_thud": 0.16,
        "body_room": 0.28,
        "dammam_low": 0.26,
        "frame_soft": 0.14,
        "daf_doum": 0.20,
        "daf_tak": 0.11,
    }
    dur = dur_map.get(kind, 0.20)
    n_s = max(64, int(round(dur * sr)))
    t_ax = np.arange(n_s, dtype=np.float64) / float(sr)

    if kind == "sub_chest":
        f_env = (78.0 * jitter) * np.exp(-t_ax * 19.0) + (52.0 * jitter)
        sig = np.sin(2.0 * math.pi * np.cumsum(f_env) / float(sr)) * (1.0 - np.exp(-t_ax * 150.0)) * np.exp(-t_ax * 14.5)
        return butter_filter(sig, min(180.0, 0.4 * sr), sr, btype="low", order=3)
    if kind == "palm_thud":
        f_env = (168.0 * jitter) * np.exp(-t_ax * 32.0) + (112.0 * jitter)
        sig = np.sin(2.0 * math.pi * np.cumsum(f_env) / float(sr)) * (1.0 - np.exp(-t_ax * 220.0)) * np.exp(-t_ax * 22.0)
        return butter_filter(sig, min(260.0, 0.4 * sr), sr, btype="low", order=3)
    if kind == "dammam_low":
        f_env = (104.0 * jitter) * np.exp(-t_ax * 15.0) + (68.0 * jitter)
        sig = np.sin(2.0 * math.pi * np.cumsum(f_env) / float(sr)) * (1.0 - np.exp(-t_ax * 180.0)) * np.exp(-t_ax * 11.0)
        return butter_filter(sig, min(240.0, 0.4 * sr), sr, btype="low", order=3)
    if kind == "body_room":
        sig = np.sin(2.0 * math.pi * (92.0 * jitter) * t_ax) * (1.0 - np.exp(-t_ax * 70.0)) * np.exp(-t_ax * 9.5)
        return butter_filter(sig, min(220.0, 0.4 * sr), sr, btype="low", order=2)
    if kind == "daf_doum":
        f_env = (138.0 * jitter) * np.exp(-t_ax * 20.0) + (108.0 * jitter)
        sig = np.sin(2.0 * math.pi * np.cumsum(f_env) / float(sr)) * (1.0 - np.exp(-t_ax * 240.0)) * np.exp(-t_ax * 14.0)
        return butter_filter(sig, min(320.0, 0.4 * sr), sr, btype="low", order=3)
    # daf_tak / frame_soft
    f_env = (265.0 * jitter) * np.exp(-t_ax * 38.0) + (195.0 * jitter)
    sig = np.sin(2.0 * math.pi * np.cumsum(f_env) / float(sr)) * (1.0 - np.exp(-t_ax * 300.0)) * np.exp(-t_ax * 28.0)
    return butter_filter(sig, min(420.0, 0.4 * sr), sr, btype="low", order=2)


def _write_wav_float32_or_pcm16(path: Path, sr: int, stereo: np.ndarray, bit_depth: str) -> None:
    """Write stereo audio as 32-bit IEEE float WAV ('32f') or 16-bit PCM WAV."""
    arr = np.asarray(stereo, dtype=np.float64)
    if arr.ndim == 1:
        arr = np.column_stack((arr, arr))
    peak = float(np.max(np.abs(arr))) if arr.size else 0.0
    if peak > 0.89:
        arr = arr * (0.89 / peak)
    if str(bit_depth).strip().lower() in ("32", "32f", "float32"):
        wavfile.write(str(path), int(sr), arr.astype(np.float32))
    else:
        _write_wav_pcm16(str(path), int(sr), arr)


def build_hussaini_loopcraft_project(
    pattern_style: str = "traditional_majlis",
    bpm: float = None,
    bars: int = 8,
    swing: float = None,
    output_dir: str = None,
    base_name: str = None,
    bit_depth: str = "32f",
    execute_cli: bool = True,
    cli_path: str = None,
) -> dict:
    """Generate a real LoopCraft .loopscript, .loopproj JSON & 48 kHz 32-bit float Husseini/Nasheed rhythm WAV."""
    style_key = (pattern_style or "traditional_majlis").strip().lower()
    if style_key not in HUSSAINI_LOOPCRAFT_PATTERNS:
        raise ValueError(
            f"Unsupported LoopCraft pattern_style '{pattern_style}'. Valid: {sorted(HUSSAINI_LOOPCRAFT_PATTERNS)}"
        )

    spec = HUSSAINI_LOOPCRAFT_PATTERNS[style_key]
    eff_bpm = float(bpm) if (bpm is not None and float(bpm) > 0.0) else float(spec["default_bpm"])
    eff_bars = max(1, min(128, int(bars)))
    eff_swing = float(swing) if swing is not None else float(spec["swing"])
    eff_bits_int = 32 if str(bit_depth).strip().lower() in ("32", "32f", "float32") else 16
    sr = 48000

    out_root = Path(output_dir).resolve() if output_dir else (Path.cwd() / "scratch" / "loopcraft").resolve()
    out_root.mkdir(parents=True, exist_ok=True)
    stem = (base_name or f"loopcraft_{style_key}_{int(round(eff_bpm))}bpm").strip()
    loopscript_path = out_root / f"{stem}.loopscript"
    loopproj_path = out_root / f"{stem}.loopproj"
    wav_path = out_root / f"{stem}_48k_{'32f' if eff_bits_int == 32 else '16bit'}.wav"

    steps_per_bar = int(spec["steps_per_bar"])
    bar_ticks = steps_per_bar * LOOPCRAFT_STEP_TICKS
    script_lines = [
        f"# LoopCraft Hussaini/Sacred Rhythm Script ({SKILL_VERSION} — PPQ={LOOPCRAFT_PPQ}, STEP={LOOPCRAFT_STEP_TICKS})",
        f'transport.tempo {{"bpm": {round(eff_bpm, 2)}}}',
        f'pattern.add {{"name": "{style_key}_main"}}',
        f'pattern.timeSignature {{"pattern": 0, "beats": {spec["beats_per_bar"]}, "unit": {spec["beat_unit"]}}}',
    ]

    proj_channels = []
    pattern_notes = {}
    for ch_idx, ch in enumerate(spec["channels"]):
        script_lines.append(f'channel.add {{"kind": "sampler", "name": "{ch["name"]}"}}')
        script_lines.append(f'channel.routeToFree {{"channel": {ch_idx}}}')
        script_lines.append(
            f'mixer.set {{"insert": {ch_idx + 1}, "name": "{ch["name"]}", "volume": 1.0, "pan": {ch["pan"]}, "width": 0.45, "muted": false}}'
        )
        proj_channels.append(
            {
                "id": ch_idx,
                "name": ch["name"],
                "plugin": {"kind": "sampler", "params": {"role": ch["kind"]}},
                "volume": 1.0,
                "pan": ch["pan"],
                "pitch": 0.0,
                "muted": False,
                "solo": False,
                "insert": ch_idx + 1,
            }
        )
        ch_notes = []
        for s_pos, (step_i, vel) in enumerate(zip(ch["steps"], ch["vel"])):
            shift_val = round(eff_swing * 0.25 if (step_i % 2 == 1) else 0.0, 4)
            script_lines.append(f'channel.step {{"channel": {ch_idx}, "pattern": 0, "step": {step_i}, "on": true}}')
            script_lines.append(
                f'step.set {{"channel": {ch_idx}, "step": {step_i}, "velocity": {vel:.3f}, "pan": {ch["pan"]}, "shift": {shift_val}}}'
            )
            ch_notes.append(
                {
                    "start": step_i * LOOPCRAFT_STEP_TICKS,
                    "len": LOOPCRAFT_STEP_TICKS,
                    "key": LOOPCRAFT_ROOT_KEY,
                    "vel": vel,
                    "pan": ch["pan"],
                    "fine": (s_pos % 3) - 1,
                    "muted": False,
                }
            )
        pattern_notes[str(ch_idx)] = ch_notes

    playlist_clips = []
    for bar_i in range(eff_bars):
        start_tick = bar_i * bar_ticks
        script_lines.append(
            f'playlist.addClip {{"track": 0, "start": {start_tick}, "pattern": 0, "len": {bar_ticks}}}'
        )
        playlist_clips.append(
            {"track": 0, "start": start_tick, "len": bar_ticks, "offset": 0, "source": {"pattern": 0}, "muted": False}
        )

    export_params = {
        "path": str(wav_path),
        "format": "wav",
        "mode": "song",
        "sample_rate": sr,
        "bits": eff_bits_int,
        "channels": "stereo",
        "tail_mode": "leave",
        "normalize": -1.0,
    }
    script_lines.append(f"file.export {json.dumps(export_params, ensure_ascii=False)}")
    loopscript_path.write_text("\n".join(script_lines) + "\n", encoding="utf-8")

    loopproj_doc = {
        "version": 1,
        "skill_version": SKILL_VERSION,
        "title": stem,
        "pattern_style": style_key,
        "label_ar": spec["label_ar"],
        "is_chest_latm": bool(spec["is_chest_latm"]),
        "tempo": round(eff_bpm, 2),
        "swing": round(eff_swing, 3),
        "master_pitch": 0.0,
        "beats_per_bar": int(spec["beats_per_bar"]),
        "beat_unit": int(spec["beat_unit"]),
        "ppq": LOOPCRAFT_PPQ,
        "step_ticks": LOOPCRAFT_STEP_TICKS,
        "channels": proj_channels,
        "patterns": [{"id": 0, "name": f"{style_key}_main", "steps": steps_per_bar, "notes": pattern_notes}],
        "tracks": [{"id": 0, "name": "Rhythm_Arrangement", "muted": False}],
        "clips": playlist_clips,
        "mixer": [{"insert": 0, "name": "Master", "volume": 1.0, "pan": 0.0, "width": 1.0}]
        + [{"insert": i + 1, "name": c["name"], "volume": 1.0, "pan": c["pan"], "width": 0.45} for i, c in enumerate(spec["channels"])],
        "arrangements": [{"name": "Main", "clips": playlist_clips}],
        "arrangement": 0,
    }
    loopproj_path.write_text(json.dumps(loopproj_doc, ensure_ascii=False, indent=2), encoding="utf-8")

    # Render WAV via real loopcraft-cli if installed, else built-in deterministic 48 kHz 32-bit float synthesizer
    lc_bin = discover_loopcraft_cli(cli_path=cli_path) if execute_cli else None
    render_engine = "builtin_48k_32f_sequencer"
    cli_returncode = None
    if lc_bin:
        proc = subprocess.run(
            [
                lc_bin,
                "script",
                str(loopscript_path),
                "--bounce",
                str(wav_path),
                "--rate",
                str(sr),
                "--bits",
                str(eff_bits_int),
                "--normalize",
                "-1.0",
                "--save",
                str(loopproj_path),
                "--quiet",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        cli_returncode = int(proc.returncode)
        if proc.returncode == 0 and wav_path.is_file() and wav_path.stat().st_size > 44:
            render_engine = "loopcraft-cli"

    step_dur_sec = (60.0 / eff_bpm) * (4.0 / float(spec["beat_unit"])) / (float(steps_per_bar) / float(spec["beats_per_bar"]))
    total_dur_sec = eff_bars * steps_per_bar * step_dur_sec
    total_hits = 0
    if render_engine != "loopcraft-cli":
        n_total = max(sr, int(round((total_dur_sec + 0.35) * sr)))
        mix = np.zeros((n_total, 2), dtype=np.float64)
        for ch in spec["channels"]:
            bank = [_synth_loopcraft_hit(ch["kind"], sr, v) for v in range(5)]
            pan = float(ch["pan"])
            g_l = math.cos(0.25 * math.pi * (pan + 1.0))
            g_r = math.sin(0.25 * math.pi * (pan + 1.0))
            for bar_i in range(eff_bars):
                for s_idx, (step_i, vel) in enumerate(zip(ch["steps"], ch["vel"])):
                    swing_s = eff_swing * 0.18 * step_dur_sec if (step_i % 2 == 1) else 0.0
                    micro_s = 0.0025 * (((bar_i + s_idx) % 3) - 1)
                    t_hit = max(0.0, (bar_i * steps_per_bar + step_i) * step_dur_sec + swing_s + micro_s)
                    i0 = int(round(t_hit * sr))
                    hit_sig = bank[(bar_i + s_idx) % len(bank)] * (float(vel) * (0.95 + 0.05 * ((bar_i + s_idx) % 2)))
                    i1 = min(n_total, i0 + len(hit_sig))
                    if i1 > i0:
                        mix[i0:i1, 0] += hit_sig[: i1 - i0] * g_l
                        mix[i0:i1, 1] += hit_sig[: i1 - i0] * g_r
                        total_hits += 1
        _write_wav_float32_or_pcm16(wav_path, sr, mix, bit_depth="32f" if eff_bits_int == 32 else "16")
    else:
        total_hits = eff_bars * sum(len(c["steps"]) for c in spec["channels"])

    return {
        "skill_version": SKILL_VERSION,
        "pattern_style": style_key,
        "label_ar": spec["label_ar"],
        "is_chest_latm": bool(spec["is_chest_latm"]),
        "bpm": round(eff_bpm, 2),
        "bars": eff_bars,
        "ppq": LOOPCRAFT_PPQ,
        "step_ticks": LOOPCRAFT_STEP_TICKS,
        "sample_rate_hz": sr,
        "bit_depth": "32-bit float" if eff_bits_int == 32 else "16-bit PCM",
        "duration_sec": round(total_dur_sec, 3),
        "total_hits_sequenced": int(total_hits),
        "render_engine": render_engine,
        "loopcraft_cli_found": lc_bin is not None,
        "loopcraft_cli_returncode": cli_returncode,
        "loopscript_path": str(loopscript_path),
        "loopproj_path": str(loopproj_path),
        "output_wav_path": str(wav_path),
        "soundcraft_import_command": {
            "command": "file.import_audio",
            "params": {"path": str(wav_path), "track": "اللطم والإيقاع الوقور (LoopCraft)", "at": 0, "new_tracks": True},
        },
    }


__all__ = [
    "HUSSAINI_LOOPCRAFT_PATTERNS",
    "LOOPCRAFT_PPQ",
    "LOOPCRAFT_ROOT_KEY",
    "LOOPCRAFT_STEP_TICKS",
    "build_hussaini_loopcraft_project",
    "discover_loopcraft_cli",
]
