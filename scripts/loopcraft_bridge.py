#!/usr/bin/env python3
"""LoopCraft (storytold/loopcraft) 96-PPQ Pattern Sequencer, .loopscript, .loopproj & 32-bit Float Rhythm Bridge."""

import json
import math
from pathlib import Path
import subprocess

import numpy as np
from scipy.io import wavfile

from scripts import SKILL_VERSION
from scripts.dsp_mastering import _write_wav_pcm16, butter_filter, read_wav_any_depth
from scripts.soundcraft_bridge import discover_artcraft_cli_binary

_REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_ORGANIC_KIT_DIR = _REPO_ROOT / "assets" / "organic_kits" / "default_48k_32f"
LOOPCRAFT_PPQ = 96
LOOPCRAFT_STEP_TICKS = 24
LOOPCRAFT_ROOT_KEY = 60
LOOPCRAFT_WAQFA_VACUUM_MS = 180.0

_MAQAM_PAD_ROOT_HZ = {
    "saba": 146.83,
    "saba_zamzam": 146.83,
    "lami": 146.83,
    "kurd": 146.83,
    "bayati": 146.83,
    "bayati_shuri": 146.83,
    "husseini": 146.83,
    "hijaz": 146.83,
    "nahawand": 130.81,
    "rast": 130.81,
    "ajam": 130.81,
    "suznak": 130.81,
    "sikah": 161.0,
    "nawa_athar": 130.81,
}

_TRANSITION_PATTERN_ROLES = (
    (0, "mustahal_main"),
    (1, "verse_narrative"),
    (2, "transition_fill_waqfa"),
    (3, "nazla_climax_drop"),
)


def _build_loopcraft_bar_schedule(eff_bars: int, include_transitions: bool) -> list:
    """Return pattern IDs per bar for single-loop or 4-pattern Husseini transition arrangement (NC127)."""
    if not include_transitions:
        return [0] * eff_bars
    if eff_bars == 1:
        return [2]
    if eff_bars == 2:
        return [2, 3]
    if eff_bars == 3:
        return [0, 2, 3]
    cycle = [0, 1, 2, 3]
    return [cycle[i % 4] for i in range(eff_bars)]


def _pattern_channel_steps_and_vels(ch: dict, pattern_id: int, steps_per_bar: int) -> tuple[list, list]:
    """Derive pattern-specific step indices and velocities (Mustahal, Verse, Fill+Waqfa, Nazla Drop)."""
    base_steps = list(ch["steps"])
    base_vels = [float(v) for v in ch["vel"]]
    if pattern_id == 0:
        return base_steps, base_vels
    if pattern_id == 1:
        return base_steps, [round(max(0.2, v * 0.76), 3) for v in base_vels]
    if pattern_id == 2:
        # Transition Fill + Pre-Nazla Waqfa: escalating strikes in first 75% of bar, silent final beat for Micro-Vacuum
        cutoff = max(2, (3 * steps_per_bar) // 4)
        fill_steps = [s for s in base_steps if s < cutoff]
        pickup = max(1, cutoff - 2)
        if pickup not in fill_steps and pickup < cutoff:
            fill_steps.append(pickup)
        fill_steps = sorted(fill_steps)
        n_f = max(1, len(fill_steps))
        fill_vels = [round(min(0.98, 0.76 + (0.22 * i / max(1, n_f - 1))), 3) for i in range(n_f)]
        return fill_steps, fill_vels
    # Pattern 3: Nazla Climax Drop (+10% downbeat chest weight, clamped <= 1.0)
    return base_steps, [round(min(1.0, v * (1.10 if s == 0 else 1.04)), 3) for s, v in zip(base_steps, base_vels)]


def _synthesize_subtle_modern_maqam_pad(
    n_total: int,
    sr: int,
    maqam: str,
    tonic_hz: float | None = None,
) -> np.ndarray:
    """Synthesize a dignified filtered 24-EDO Maqam low harmonic pad locked to live tonic_hz (HPF 160 Hz, 1-4 kHz pocket, LPF 9 kHz)."""
    if tonic_hz is not None and float(tonic_hz) >= 45.0:
        root_hz = float(tonic_hz)
        while root_hz > 220.0:
            root_hz *= 0.5
        while root_hz < 80.0:
            root_hz *= 2.0
    else:
        root_hz = _MAQAM_PAD_ROOT_HZ.get((maqam or "lami").strip().lower(), 146.83)
    t_ax = np.arange(n_total, dtype=np.float64) / float(sr)
    # Slow breathing fifth + octave harmonic bed (zero vibrato pop shimmer)
    lfo = 0.88 + 0.12 * np.sin(2.0 * math.pi * 0.18 * t_ax)
    raw_l = lfo * (
        0.55 * np.sin(2.0 * math.pi * root_hz * t_ax)
        + 0.30 * np.sin(2.0 * math.pi * (root_hz * 1.4983) * t_ax + 0.35)
        + 0.18 * np.sin(2.0 * math.pi * (root_hz * 2.0) * t_ax + 0.7)
    )
    raw_r = lfo * (
        0.55 * np.sin(2.0 * math.pi * (root_hz * 1.0012) * t_ax + 0.2)
        + 0.30 * np.sin(2.0 * math.pi * (root_hz * 1.4983) * t_ax + 0.85)
        + 0.18 * np.sin(2.0 * math.pi * (root_hz * 2.0) * t_ax + 1.1)
    )
    # Bus 4 Distance Filtering: HPF 160 Hz, LPF 9,000 Hz, and 1-4 kHz vocal pocket attenuation
    pad_l = butter_filter(butter_filter(raw_l, 160.0, sr, btype="high", order=2), 9000.0, sr, btype="low", order=2)
    pad_r = butter_filter(butter_filter(raw_r, 160.0, sr, btype="high", order=2), 9000.0, sr, btype="low", order=2)
    pocket_l = butter_filter(pad_l, [1000.0, 4000.0], sr, btype="band", order=2)
    pocket_r = butter_filter(pad_r, [1000.0, 4000.0], sr, btype="band", order=2)
    pad_l -= 0.35 * pocket_l
    pad_r -= 0.35 * pocket_r

    stereo = np.column_stack((pad_l, pad_r))
    # Smooth fade-in/out & calibrate gently to -19 dBFS RMS so it sits softly behind chest-latm
    fade_n = min(n_total // 4, int(0.4 * sr))
    if fade_n > 1:
        stereo[:fade_n] *= np.linspace(0.0, 1.0, fade_n)[:, None]
        stereo[-fade_n:] *= np.linspace(1.0, 0.0, fade_n)[:, None]
    cur_rms = float(np.sqrt(np.mean(stereo ** 2)) + 1e-12)
    target_rms = 10.0 ** (-19.0 / 20.0)
    return stereo * (target_rms / cur_rms)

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
            {"name": "Bare_Palm_Body", "kind": "palm_thud", "steps": [0, 4, 8, 12], "vel": [0.88, 0.78, 0.84, 0.76], "pan": 0.0},
            {"name": "Majlis_Hall_Air", "kind": "body_room", "steps": [0, 8], "vel": [0.52, 0.48], "pan": 0.0},
            {"name": "Majlis_Breath_Exhale", "kind": "majlis_breath_sigh", "steps": [0, 8], "vel": [0.34, 0.30], "pan": 0.0},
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
    "faizi_3_4": {
        "label_ar": "الطور الفائزي الثلاثي (Faizi 3/4 Elegy)",
        "default_bpm": 66.0,
        "beats_per_bar": 3,
        "beat_unit": 4,
        "steps_per_bar": 12,
        "swing": 0.07,
        "is_chest_latm": True,
        "channels": [
            {"name": "Sub_Chest_Thud", "kind": "sub_chest", "steps": [0, 4, 8], "vel": [0.98, 0.82, 0.88], "pan": 0.0},
            {"name": "Bare_Palm_Body", "kind": "palm_thud", "steps": [0, 4, 8, 11], "vel": [0.80, 0.68, 0.74, 0.52], "pan": 0.0},
            {"name": "Majlis_Hall_Air", "kind": "body_room", "steps": [0], "vel": [0.56], "pan": 0.0},
        ],
    },
    "muwashah_4_4": {
        "label_ar": "موشح وتوشيح تراثي (Muwashah 4/4 Frame Pulse)",
        "default_bpm": 74.0,
        "beats_per_bar": 4,
        "beat_unit": 4,
        "steps_per_bar": 16,
        "swing": 0.04,
        "is_chest_latm": False,
        "channels": [
            {"name": "Daf_Doum", "kind": "daf_doum", "steps": [0, 8], "vel": [0.90, 0.82], "pan": -0.04},
            {"name": "Daf_Tak_Soft", "kind": "daf_tak", "steps": [4, 12], "vel": [0.64, 0.66], "pan": 0.06},
            {"name": "Muted_Frame_Accent", "kind": "frame_soft", "steps": [14], "vel": [0.42], "pan": 0.08},
        ],
    },
}


def _load_organic_sample_hit(samples_dir: str, kind: str, sr: int, variant_idx: int = 0) -> np.ndarray | None:
    """Load a stereo or mono organic WAV one-shot from samples_dir, preserving stereo width (NC128)."""
    if not samples_dir:
        return None
    s_root = Path(samples_dir)
    if not s_root.is_dir():
        return None
    candidates = [
        s_root / f"{kind}_{variant_idx + 1:02d}.wav",
        s_root / f"{kind}.wav",
        s_root / f"organic_hit_{(variant_idx % 4) + 1:02d}.wav",
        s_root / "latm.wav",
    ]
    chosen = next((c for c in candidates if c.is_file()), None)
    if chosen is None:
        return None
    sr_in, stereo_in, _, _ = read_wav_any_depth(str(chosen), return_stereo=True, target_sr=sr)
    if stereo_in.shape[0] < 32:
        return None
    arr = np.asarray(stereo_in, dtype=np.float64)
    if arr.ndim == 1:
        arr = np.column_stack((arr, arr))
    if sr_in != sr:
        n_new = max(32, int(round(arr.shape[0] * (float(sr) / float(sr_in)))))
        x_old = np.linspace(0.0, 1.0, arr.shape[0])
        x_new = np.linspace(0.0, 1.0, n_new)
        arr = np.column_stack((np.interp(x_new, x_old, arr[:, 0]), np.interp(x_new, x_old, arr[:, 1])))
    pk = float(np.max(np.abs(arr))) + 1e-12
    return arr / pk


def discover_loopcraft_cli(cli_path: str = None) -> str | None:
    """Locate loopcraft-cli dynamically via explicit arg, env var, PATH, or standard OS install paths."""
    return discover_artcraft_cli_binary("loopcraft-cli", "LOOPCRAFT_CLI_PATH", "LoopCraft", cli_path=cli_path)


def _synth_loopcraft_hit(kind: str, sr: int, variant_idx: int = 0) -> np.ndarray:
    """Physically-modeled multi-layer membrane + cavity + palm-noise hit (10-13 dB organic crest factor)."""
    rng = np.random.default_rng(8300 + int(variant_idx) * 31)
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
    noise = rng.normal(0.0, 1.0, n_s)

    if kind == "sub_chest":
        f_env = (84.0 * jitter) * np.exp(-t_ax * 30.0) + (52.0 * jitter)
        body = np.sin(2.0 * math.pi * np.cumsum(f_env) / float(sr)) * (1.0 - np.exp(-t_ax * 210.0)) * np.exp(-t_ax * 17.0)
        palm = butter_filter(noise * np.exp(-t_ax * 48.0), [85.0, 210.0], sr, btype="band", order=2)
        hit_out = butter_filter(0.80 * body + 0.34 * palm, min(200.0, 0.4 * sr), sr, btype="low", order=3)
    elif kind == "majlis_breath_sigh":
        n_b = max(64, int(round(0.38 * sr)))
        t_b = np.arange(n_b, dtype=np.float64) / float(sr)
        air_l = butter_filter(rng.normal(0.0, 1.0, n_b), [340.0, min(2600.0, 0.42 * sr)], sr, btype="band", order=2)
        air_r = butter_filter(rng.normal(0.0, 1.0, n_b), [340.0, min(2600.0, 0.42 * sr)], sr, btype="band", order=2)
        env_b = (1.0 - np.exp(-26.0 * t_b)) * np.exp(-8.5 * t_b)
        hit_out = np.column_stack((0.55 * air_l * env_b, 0.55 * air_r * env_b))
    elif kind == "palm_thud":
        # Full-Band Ensemble Bare-Palm Chest-Latm fallback (NC128: 55-4,100 Hz)
        f_env = (148.0 * jitter) * np.exp(-t_ax * 38.0) + (74.0 * jitter)
        thorax = np.sin(2.0 * math.pi * np.cumsum(f_env) / float(sr)) * (1.0 - np.exp(-t_ax * 260.0)) * np.exp(-t_ax * 20.0)
        slap_l = butter_filter(rng.normal(0.0, 1.0, n_s) * np.exp(-t_ax * 62.0), [700.0, min(3900.0, 0.44 * sr)], sr, btype="band", order=2)
        slap_r = butter_filter(rng.normal(0.0, 1.0, n_s) * np.exp(-t_ax * 62.0), [700.0, min(3900.0, 0.44 * sr)], sr, btype="band", order=2)
        hit_out = np.column_stack((0.55 * thorax + 0.95 * slap_l, 0.55 * thorax + 0.95 * slap_r))
    elif kind == "dammam_low":
        f_env = (112.0 * jitter) * np.exp(-t_ax * 22.0) + (66.0 * jitter)
        body = np.sin(2.0 * math.pi * np.cumsum(f_env) / float(sr)) * (1.0 - np.exp(-t_ax * 200.0)) * np.exp(-t_ax * 14.0)
        mallet = butter_filter(noise * np.exp(-t_ax * 52.0), [110.0, 280.0], sr, btype="band", order=2)
        hit_out = butter_filter(0.78 * body + 0.36 * mallet, min(260.0, 0.4 * sr), sr, btype="low", order=3)
    elif kind == "body_room":
        body = np.sin(2.0 * math.pi * (90.0 * jitter) * t_ax) * (1.0 - np.exp(-t_ax * 95.0)) * np.exp(-t_ax * 12.5)
        hall = butter_filter(noise * np.exp(-t_ax * 16.0), [60.0, 195.0], sr, btype="band", order=2)
        hit_out = butter_filter(0.68 * body + 0.32 * hall, min(230.0, 0.4 * sr), sr, btype="low", order=2)
    elif kind == "daf_doum":
        f_env = (144.0 * jitter) * np.exp(-t_ax * 26.0) + (106.0 * jitter)
        body = np.sin(2.0 * math.pi * np.cumsum(f_env) / float(sr)) * (1.0 - np.exp(-t_ax * 250.0)) * np.exp(-t_ax * 16.0)
        head = butter_filter(noise * np.exp(-t_ax * 50.0), [160.0, 380.0], sr, btype="band", order=2)
        hit_out = butter_filter(0.76 * body + 0.32 * head, min(360.0, 0.4 * sr), sr, btype="low", order=3)
    else:
        # daf_tak / frame_soft
        f_env = (275.0 * jitter) * np.exp(-t_ax * 42.0) + (192.0 * jitter)
        body = np.sin(2.0 * math.pi * np.cumsum(f_env) / float(sr)) * (1.0 - np.exp(-t_ax * 320.0)) * np.exp(-t_ax * 32.0)
        rim = butter_filter(noise * np.exp(-t_ax * 65.0), [240.0, 620.0], sr, btype="band", order=2)
        hit_out = butter_filter(0.68 * body + 0.38 * rim, min(520.0, 0.4 * sr), sr, btype="low", order=2)
    return hit_out


def _mix_loopcraft_hit_into_buffer(
    mix: np.ndarray,
    i0: int,
    hit_sig: np.ndarray,
    g_l: float,
    g_r: float,
) -> int:
    """Mix a mono or stereo LoopCraft hit into a stereo buffer at sample index i0."""
    i1 = min(mix.shape[0], i0 + len(hit_sig))
    if i1 <= i0:
        return 0
    span = i1 - i0
    if hit_sig.ndim == 2 and hit_sig.shape[1] >= 2:
        mix[i0:i1, 0] += hit_sig[:span, 0] * g_l * 1.414
        mix[i0:i1, 1] += hit_sig[:span, 1] * g_r * 1.414
    else:
        mix[i0:i1, 0] += hit_sig[:span] * g_l
        mix[i0:i1, 1] += hit_sig[:span] * g_r
    return 1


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
    samples_dir: str = None,
    include_transitions: bool = False,
    include_maqam_pad: bool = False,
    maqam: str = "lami",
    tonic_hz: float | None = None,
) -> dict:
    """Generate a real LoopCraft .loopscript, .loopproj JSON & 48 kHz 32-bit float rhythm WAV with optional 4-pattern transitions (NC127)."""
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
    # Strict Mode Separation (NC127): traditional_majlis forbids tonal pads — bare-palm human chest-latm ONLY
    eff_maqam_pad = bool(include_maqam_pad and style_key != "traditional_majlis")
    eff_maqam_key = (maqam or "lami").strip().lower()
    bar_schedule = _build_loopcraft_bar_schedule(eff_bars, bool(include_transitions))
    pattern_defs = list(_TRANSITION_PATTERN_ROLES) if include_transitions else [(0, "main")]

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
    ]
    for pat_id, pat_role in pattern_defs:
        script_lines.append(f'pattern.add {{"name": "{style_key}_{pat_role}"}}')
        script_lines.append(
            f'pattern.timeSignature {{"pattern": {pat_id}, "beats": {spec["beats_per_bar"]}, "unit": {spec["beat_unit"]}}}'
        )

    proj_channels = []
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

    proj_patterns = []
    for pat_id, pat_role in pattern_defs:
        pattern_notes = {}
        for ch_idx, ch in enumerate(spec["channels"]):
            p_steps, p_vels = _pattern_channel_steps_and_vels(ch, pat_id, steps_per_bar)
            ch_notes = []
            for s_pos, (step_i, vel) in enumerate(zip(p_steps, p_vels)):
                shift_val = round(eff_swing * 0.25 if (step_i % 2 == 1) else 0.0, 4)
                script_lines.append(
                    f'channel.step {{"channel": {ch_idx}, "pattern": {pat_id}, "step": {step_i}, "on": true}}'
                )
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
        proj_patterns.append({"id": pat_id, "name": f"{style_key}_{pat_role}", "steps": steps_per_bar, "notes": pattern_notes})

    playlist_clips = []
    for bar_i, pat_id in enumerate(bar_schedule):
        start_tick = bar_i * bar_ticks
        script_lines.append(
            f'playlist.addClip {{"track": 0, "start": {start_tick}, "pattern": {pat_id}, "len": {bar_ticks}}}'
        )
        playlist_clips.append(
            {"track": 0, "start": start_tick, "len": bar_ticks, "offset": 0, "source": {"pattern": pat_id}, "muted": False}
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
        "include_transitions": bool(include_transitions),
        "transition_waqfa_vacuum_ms": int(LOOPCRAFT_WAQFA_VACUUM_MS) if include_transitions else 0,
        "maqam_pad_applied": eff_maqam_pad,
        "maqam_pad_key": eff_maqam_key if eff_maqam_pad else None,
        "tonic_hz_locked": round(float(tonic_hz), 2) if (tonic_hz is not None and float(tonic_hz) >= 45.0) else None,
        "tempo": round(eff_bpm, 2),
        "swing": round(eff_swing, 3),
        "master_pitch": 0.0,
        "beats_per_bar": int(spec["beats_per_bar"]),
        "beat_unit": int(spec["beat_unit"]),
        "ppq": LOOPCRAFT_PPQ,
        "step_ticks": LOOPCRAFT_STEP_TICKS,
        "channels": proj_channels,
        "patterns": proj_patterns,
        "tracks": [{"id": 0, "name": "Rhythm_Arrangement", "muted": False}],
        "clips": playlist_clips,
        "mixer": [{"insert": 0, "name": "Master", "volume": 1.0, "pan": 0.0, "width": 1.0}]
        + [{"insert": i + 1, "name": c["name"], "volume": 1.0, "pan": c["pan"], "width": 0.45} for i, c in enumerate(spec["channels"])],
        "arrangements": [{"name": "Main", "clips": playlist_clips}],
        "arrangement": 0,
    }
    loopproj_path.write_text(json.dumps(loopproj_doc, ensure_ascii=False, indent=2), encoding="utf-8")

    # Render WAV via real loopcraft-cli if installed, else built-in deterministic 48 kHz 32-bit float sequencer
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
    bar_dur_sec = steps_per_bar * step_dur_sec
    total_dur_sec = eff_bars * bar_dur_sec
    total_hits = 0
    organic_samples_bound = 0
    default_organic_kit_used = samples_dir is None and DEFAULT_ORGANIC_KIT_DIR.is_dir()
    eff_samples_dir = str(DEFAULT_ORGANIC_KIT_DIR) if default_organic_kit_used else samples_dir
    if render_engine != "loopcraft-cli":
        n_total = max(sr, int(round((total_dur_sec + 0.35) * sr)))
        mix = np.zeros((n_total, 2), dtype=np.float64)
        for ch in spec["channels"]:
            bank = []
            for v_idx in range(5):
                org_hit = _load_organic_sample_hit(eff_samples_dir, ch["kind"], sr, v_idx)
                if org_hit is not None:
                    bank.append(org_hit)
                    organic_samples_bound += 1
                else:
                    bank.append(_synth_loopcraft_hit(ch["kind"], sr, v_idx))
            pan = float(ch["pan"])
            g_l = math.cos(0.25 * math.pi * (pan + 1.0))
            g_r = math.sin(0.25 * math.pi * (pan + 1.0))
            for bar_i, pat_id in enumerate(bar_schedule):
                p_steps, p_vels = _pattern_channel_steps_and_vels(ch, pat_id, steps_per_bar)
                for s_idx, (step_i, vel) in enumerate(zip(p_steps, p_vels)):
                    swing_s = eff_swing * 0.18 * step_dur_sec if (step_i % 2 == 1) else 0.0
                    micro_s = 0.0025 * (((bar_i + s_idx) % 3) - 1)
                    t_hit = max(0.0, (bar_i * steps_per_bar + step_i) * step_dur_sec + swing_s + micro_s)
                    i0 = int(round(t_hit * sr))
                    hit_sig = bank[(bar_i + s_idx) % len(bank)] * (float(vel) * (0.95 + 0.05 * ((bar_i + s_idx) % 2)))
                    total_hits += _mix_loopcraft_hit_into_buffer(mix, i0, hit_sig, g_l, g_r)
        if eff_maqam_pad:
            mix += _synthesize_subtle_modern_maqam_pad(n_total, sr, eff_maqam_key, tonic_hz=tonic_hz)
        # Apply exact 180 ms Pre-Nazla Micro-Vacuum dramatic silence at the tail of every Pattern 2 bar (NC127)
        if include_transitions:
            vac_samples = int(round((LOOPCRAFT_WAQFA_VACUUM_MS / 1000.0) * sr))
            ramp_samples = max(1, int(round(0.015 * sr)))
            for bar_i, pat_id in enumerate(bar_schedule):
                if pat_id == 2:
                    bar_end = min(n_total, int(round((bar_i + 1) * bar_dur_sec * sr)))
                    vac_start = max(0, bar_end - vac_samples)
                    fade_start = max(0, vac_start - ramp_samples)
                    if vac_start > fade_start:
                        mix[fade_start:vac_start] *= np.linspace(1.0, 0.0, vac_start - fade_start)[:, None]
                    mix[vac_start:bar_end] = 0.0
        if organic_samples_bound > 0:
            render_engine = "organic_harvested_kit_48k_32f"
        _write_wav_float32_or_pcm16(wav_path, sr, mix, bit_depth="32f" if eff_bits_int == 32 else "16")
    else:
        total_hits = sum(
            len(_pattern_channel_steps_and_vels(c, pat_id, steps_per_bar)[0])
            for pat_id in bar_schedule
            for c in spec["channels"]
        )

    return {
        "skill_version": SKILL_VERSION,
        "pattern_style": style_key,
        "label_ar": spec["label_ar"],
        "is_chest_latm": bool(spec["is_chest_latm"]),
        "include_transitions": bool(include_transitions),
        "patterns_count": len(proj_patterns),
        "transition_waqfa_vacuum_ms": int(LOOPCRAFT_WAQFA_VACUUM_MS) if include_transitions else 0,
        "maqam_pad_applied": eff_maqam_pad,
        "maqam_pad_key": eff_maqam_key if eff_maqam_pad else None,
        "tonic_hz_locked": round(float(tonic_hz), 2) if (tonic_hz is not None and float(tonic_hz) >= 45.0) else None,
        "bpm": round(eff_bpm, 2),
        "bars": eff_bars,
        "ppq": LOOPCRAFT_PPQ,
        "step_ticks": LOOPCRAFT_STEP_TICKS,
        "sample_rate_hz": sr,
        "bit_depth": "32-bit float" if eff_bits_int == 32 else "16-bit PCM",
        "duration_sec": round(total_dur_sec, 3),
        "total_hits_sequenced": int(total_hits),
        "organic_samples_bound": int(organic_samples_bound),
        "default_organic_kit_used": bool(default_organic_kit_used),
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
    "DEFAULT_ORGANIC_KIT_DIR",
    "HUSSAINI_LOOPCRAFT_PATTERNS",
    "LOOPCRAFT_PPQ",
    "LOOPCRAFT_ROOT_KEY",
    "LOOPCRAFT_STEP_TICKS",
    "LOOPCRAFT_WAQFA_VACUUM_MS",
    "build_hussaini_loopcraft_project",
    "discover_loopcraft_cli",
]
