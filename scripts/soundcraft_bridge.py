#!/usr/bin/env python3
# pylint: disable=too-many-lines
"""SoundCraft (v0.21.0+) Real 485-Command DAW, 32-bit Float & 4-Bus Mixing Session Bridge."""

import copy
import json
import os
from pathlib import Path
import shutil
import subprocess

import numpy as np

from scripts import SKILL_VERSION
from scripts.dsp_mastering import (
    PLATFORM_LUFS_TARGETS,
    _write_wav_float32,
    _write_wav_pcm16,
    audit_rendered_audio,
    normalize_lufs_and_true_peak,
    read_wav_any_depth,
)

_REPO_ROOT = Path(__file__).resolve().parent.parent
SOUNDCRAFT_MIN_VERSION = "0.21.0"
SOUNDCRAFT_DEFAULT_CONFIG_PATH = _REPO_ROOT / ".mcp" / "soundcraft_mcp_config.json"
SOUNDCRAFT_FALLBACK_ASSET_CONFIG_PATH = _REPO_ROOT / "assets" / "mcp" / "soundcraft_mcp_config.json"

DEFAULT_SOUNDCRAFT_MCP_CONFIG = {
    "mcpServers": {
        "soundcraft": {
            "command": "npx",
            "args": ["-y", "@craft-ai/mcp-server", "--app", "soundcraft"],
            "env": {
                "SOUNDCRAFT_MIN_VERSION": "0.21.0",
                "SOUNDCRAFT_SAMPLE_RATE": "48000",
                "SOUNDCRAFT_BIT_DEPTH": "32f",
                "SOUNDCRAFT_WORKSPACE_DIR": "${SOUNDCRAFT_WORKSPACE_DIR:-./scratch/soundcraft}",
            },
        },
        "soundcraft-cli": {
            "command": "soundcraft-cli",
            "args": ["mcp"],
            "env": {
                "SOUNDCRAFT_MIN_VERSION": "0.21.0",
                "SOUNDCRAFT_BIT_DEPTH": "32f",
                "SOUNDCRAFT_TARGET_LUFS": "${SOUNDCRAFT_TARGET_LUFS:--14.0}",
                "SOUNDCRAFT_TRUE_PEAK_DBTP": "-1.0",
            },
        },
        "loopcraft": {
            "command": "loopcraft-cli",
            "args": [
                "mcp",
                "--automation-read-root",
                "./scratch",
                "--automation-write-root",
                "./scratch",
            ],
            "env": {
                "LOOPCRAFT_PPQ": "96",
                "LOOPCRAFT_SAMPLE_RATE": "48000",
                "LOOPCRAFT_BIT_DEPTH": "32",
            },
        },
    },
    "_template_docs": {
        "skill_version": SKILL_VERSION,
        "soundcraft_min_version": SOUNDCRAFT_MIN_VERSION,
        "default_buses": [
            "bus_radood_lead",
            "bus_raddada_choir",
            "bus_latm_percussion",
            "bus_solemn_bed",
        ],
        "spatial_reverb_returns": [
            "aux_rev_lead_plate",
            "aux_rev_choir_hall",
            "aux_rev_latm_room",
            "aux_rev_bed_lush",
        ],
        "platform_lufs_targets": {
            "streaming": -14.0,
            "apple_music": -16.0,
            "hires_qobuz": -18.0,
            "broadcast_tv": -23.0,
        },
    },
}

SOUNDCRAFT_BUILTIN_PLUGIN_MAP = {
    "hpf_65hz": "eq_7band",
    "hpf_90hz": "eq_7band",
    "hpf_35hz": "eq_7band",
    "lpf_chest_latm_guard": "eq_7band",
    "lpf_warm_bed": "eq_7band",
    "arabic_deesser": "de_esser",
    "lyria_harshness_tamer": "eq_7band",
    "optical_vocal_comp": "compressor",
    "mid_side_chorus_glue": "channel_strip",
    "master_limiter": "maximizer",
    "hall_reverb": "room_reverb",
    "plate_reverb": "plate_reverb",
    "noise_gate": "expander_gate",
    "warm_saturation": "saturator",
    "chest_subharmonic": "subharmonic",
    "subtle_pitch_align": "pitch_shifter",
}

SOUNDCRAFT_FOUR_BUSES = {
    "bus_radood_lead": {
        "bus_id": "bus_radood_lead",
        "label_ar": "الرادود المنفرد (Radood Lead)",
        "pan": 0.0,
        "gain_db": 2.5,
        "mono_safe": True,
        "inserts": [
            {"id": "hpf_100hz", "soundcraft_plugin": "eq_7band", "cutoff_hz": 100.0, "slope_db_oct": 12},
            {"id": "boxiness_cleanup_300hz", "soundcraft_plugin": "eq_7band", "band_hz": [250.0, 350.0], "gain_db": -2.0},
            {"id": "diction_presence_3600hz", "soundcraft_plugin": "eq_7band", "band_hz": [3000.0, 5000.0], "gain_db": 2.5},
            {"id": "optical_vocal_comp", "soundcraft_plugin": "compressor", "ratio": 2.0, "threshold_db": -18.0},
            {"id": "arabic_deesser", "soundcraft_plugin": "de_esser", "band_hz": [6500.0, 8000.0], "max_reduction_db": 3.0},
        ],
    },
    "bus_raddada_choir": {
        "bus_id": "bus_raddada_choir",
        "label_ar": "الكورس / الردّادة (Unison Choir)",
        "pan": 0.0,
        "stereo_width": 0.45,
        "gain_db": -1.5,
        "mono_safe": True,
        "inserts": [
            {"id": "hpf_140hz", "soundcraft_plugin": "eq_7band", "cutoff_hz": 140.0, "slope_db_oct": 12},
            {"id": "lead_vocal_pocket_3500hz", "soundcraft_plugin": "eq_7band", "band_hz": [3000.0, 4000.0], "gain_db": -3.0},
            {"id": "choral_air_11khz", "soundcraft_plugin": "eq_7band", "band_hz": [10000.0, 12000.0], "gain_db": 1.5},
            {"id": "mid_side_chorus_glue", "soundcraft_plugin": "compressor", "ratio": 2.0, "threshold_db": -20.0},
        ],
    },
    "bus_latm_percussion": {
        "bus_id": "bus_latm_percussion",
        "label_ar": "اللطم / الإيقاع الوقور (Chest-Latm & Frame Pulse)",
        "pan": 0.0,
        "stereo_width": 0.55,
        "gain_db": -2.0,
        "mono_safe": True,
        "inserts": [
            {"id": "hpf_38hz", "soundcraft_plugin": "eq_7band", "cutoff_hz": 38.0, "slope_db_oct": 12},
            {"id": "chest_weight_78hz", "soundcraft_plugin": "eq_7band", "band_hz": [65.0, 90.0], "gain_db": 2.0},
            {"id": "boxiness_carve_330hz", "soundcraft_plugin": "eq_7band", "band_hz": [280.0, 380.0], "gain_db": -2.0},
            {"id": "palm_slap_presence_1650hz", "soundcraft_plugin": "eq_7band", "band_hz": [1200.0, 2200.0], "gain_db": 2.2},
            {"id": "lpf_chest_latm_guard", "soundcraft_plugin": "eq_7band", "cutoff_hz": 4200.0, "slope_db_oct": 12},
        ],
    },
    "bus_solemn_bed": {
        "bus_id": "bus_solemn_bed",
        "label_ar": "الخلفية الوقورة والآهات (Solemn Bed & Ahaat)",
        "pan": 0.0,
        "stereo_width": 0.65,
        "gain_db": -6.0,
        "sidechain_source": "bus_radood_lead",
        "sidechain_duck_db": -4.5,
        "mono_safe": True,
        "inserts": [
            {"id": "hpf_160hz", "soundcraft_plugin": "eq_7band", "cutoff_hz": 160.0, "slope_db_oct": 12},
            {"id": "vocal_eq_pocket_1_4khz", "soundcraft_plugin": "eq_7band", "band_hz": [1000.0, 4000.0], "gain_db": -3.5},
            {"id": "lpf_warm_bed", "soundcraft_plugin": "eq_7band", "cutoff_hz": 9000.0, "slope_db_oct": 12},
        ],
    },
}

# 4-Tier Front-to-Back Spatial Depth Reverb Architecture + Abbey Road Reverb Return Rule (NC124 / NC125)
SOUNDCRAFT_FOUR_SPATIAL_REVERBS = {
    "bus_radood_lead": {
        "tier": 1,
        "role_ar": "صدى الرادود الأمامي (Plate / Medium Hall)",
        "rev_bus": "rev_lead_plate",
        "aux_track": "aux_rev_lead_plate",
        "plugin": "plate_reverb",
        "return_hpf_hz": 190.0,
        "return_lpf_hz": 6000.0,
        "send_level_db": -16.5,
        "wet_pct_range": [12, 18],
        "reverb_params": {
            "pre_delay": 42.0,
            "decay": 1.6,
            "low_cut": 190.0,
            "damping": 6000.0,
            "diffusion": 88.0,
            "size": 58.0,
            "width": 90.0,
            "mix": 100.0,
        },
    },
    "bus_raddada_choir": {
        "tier": 2,
        "role_ar": "صدى الكورال والردّادة (Large Hall / Majlis Space)",
        "rev_bus": "rev_choir_hall",
        "aux_track": "aux_rev_choir_hall",
        "plugin": "room_reverb",
        "return_hpf_hz": 200.0,
        "return_lpf_hz": 6000.0,
        "send_level_db": -12.0,
        "wet_pct_range": [22, 30],
        "reverb_params": {
            "pre_delay": 20.0,
            "decay": 2.5,
            "low_cut": 200.0,
            "damping": 6000.0,
            "diffusion": 80.0,
            "size": 82.0,
            "width": 100.0,
            "mix": 100.0,
        },
    },
    "bus_latm_percussion": {
        "tier": 3,
        "role_ar": "صدى اللطم القصير (Short Room / Husseiniya Ambient)",
        "rev_bus": "rev_latm_room",
        "aux_track": "aux_rev_latm_room",
        "plugin": "room_reverb",
        "return_hpf_hz": 180.0,
        "return_lpf_hz": 6000.0,
        "send_level_db": -18.5,
        "wet_pct_range": [8, 14],
        "reverb_params": {
            "pre_delay": 5.0,
            "decay": 0.75,
            "low_cut": 180.0,
            "damping": 6000.0,
            "diffusion": 65.0,
            "size": 32.0,
            "width": 75.0,
            "mix": 100.0,
        },
    },
    "bus_solemn_bed": {
        "tier": 4,
        "role_ar": "صدى الخلفية والآهات الممتد (Long Lush Hall)",
        "rev_bus": "rev_bed_lush",
        "aux_track": "aux_rev_bed_lush",
        "plugin": "room_reverb",
        "return_hpf_hz": 190.0,
        "return_lpf_hz": 6000.0,
        "send_level_db": -7.5,
        "wet_pct_range": [35, 50],
        "reverb_params": {
            "pre_delay": 0.0,
            "decay": 3.5,
            "low_cut": 190.0,
            "damping": 6000.0,
            "diffusion": 90.0,
            "size": 95.0,
            "width": 100.0,
            "mix": 100.0,
        },
    },
}


def compute_vocal_sidechain_ducking_points(
    lead_wav_path: str,
    duck_db: float = -4.5,
    threshold_dbfs: float = -33.0,
    attack_ms: float = 18.0,
    hold_ms: float = 25.0,
    release_ms: float = 320.0,
    max_points: int = 220,
) -> list:
    """Compute sample-accurate SoundCraft volume automation points ducking Bus 4 when Radood sings (NC126)."""
    if not lead_wav_path or not os.path.isfile(lead_wav_path):
        return [{"sample": 0, "time_sec": 0.0, "db": 0.0}]
    sr, mono, _, _ = read_wav_any_depth(lead_wav_path, return_stereo=False, target_sr=48000)
    n_samp = int(mono.size)
    if n_samp < 960:
        return [{"sample": 0, "time_sec": 0.0, "db": 0.0}]

    frame_len = max(256, int(round(0.020 * sr)))
    n_frames = max(1, n_samp // frame_len)
    trimmed = mono[: n_frames * frame_len].reshape(n_frames, frame_len)
    rms = np.sqrt(np.mean(trimmed.astype(np.float64) ** 2, axis=1) + 1e-12)
    db_env = 20.0 * np.log10(rms)

    frame_ms = 1000.0 * float(frame_len) / float(sr)
    att_coeff = min(1.0, frame_ms / max(1.0, float(attack_ms)))
    rel_coeff = min(1.0, frame_ms / max(1.0, float(release_ms)))
    hold_frames = max(0, int(round(float(hold_ms) / frame_ms)))

    gain_db = np.zeros(n_frames, dtype=np.float64)
    cur_db = 0.0
    hold_left = 0
    target_duck = float(duck_db)
    for idx in range(n_frames):
        if db_env[idx] >= float(threshold_dbfs):
            hold_left = hold_frames
            cur_db += (target_duck - cur_db) * att_coeff
        elif hold_left > 0:
            hold_left -= 1
        else:
            cur_db += (0.0 - cur_db) * rel_coeff
        gain_db[idx] = cur_db

    # Thin breakpoints while retaining every meaningful transition (>= 0.35 dB)
    raw_pts = [{"sample": 0, "time_sec": 0.0, "db": round(float(gain_db[0]), 2)}]
    last_db = float(gain_db[0])
    for idx in range(1, n_frames - 1):
        val = float(gain_db[idx])
        if abs(val - last_db) >= 0.35:
            samp = int(idx * frame_len)
            raw_pts.append({"sample": samp, "time_sec": round(samp / float(sr), 3), "db": round(val, 2)})
            last_db = val
    end_samp = max(0, (n_frames - 1) * frame_len)
    raw_pts.append({"sample": end_samp, "time_sec": round(end_samp / float(sr), 3), "db": round(float(gain_db[-1]), 2)})

    if len(raw_pts) > int(max_points):
        step = max(1, len(raw_pts) // max(2, int(max_points) - 1))
        thinned = raw_pts[::step]
        if thinned[-1]["sample"] != raw_pts[-1]["sample"]:
            thinned.append(raw_pts[-1])
        return thinned
    return raw_pts


def discover_artcraft_cli_binary(
    exe_stem: str,
    env_var: str,
    app_folder: str,
    cli_path: str = None,
) -> str | None:
    """Locate an ArtCraft/local audio CLI binary via explicit path, env var, PATH, or standard install folders."""
    candidates = []
    if cli_path:
        candidates.append(Path(cli_path))
    env_bin = os.environ.get(env_var, "").strip()
    if env_bin:
        candidates.append(Path(env_bin))
    which_bin = shutil.which(exe_stem)
    if which_bin:
        candidates.append(Path(which_bin))
    for pf_var in ("ProgramFiles", "ProgramW6432"):
        pf_val = os.environ.get(pf_var, "").strip()
        if pf_val:
            candidates.append(Path(pf_val) / "ArtCraft" / app_folder / f"{exe_stem}.exe")
            candidates.append(Path(pf_val) / app_folder / f"{exe_stem}.exe")
    for cand in candidates:
        if cand.is_file():
            return str(cand.resolve())
    return None


def discover_soundcraft_cli(cli_path: str = None) -> str | None:
    """Locate soundcraft-cli dynamically via explicit arg, env var, PATH, or standard OS install roots."""
    return discover_artcraft_cli_binary("soundcraft-cli", "SOUNDCRAFT_CLI_PATH", "SoundCraft", cli_path=cli_path)


def load_soundcraft_mcp_config(config_path: str = None) -> dict:
    """Load and validate the dotfile-immune SoundCraft & LoopCraft MCP server configuration (NC116-A)."""
    if config_path is not None:
        target = Path(config_path)
        if not target.is_file():
            raise FileNotFoundError(f"SoundCraft MCP config not found: {target}")
        data = json.loads(target.read_text(encoding="utf-8"))
    elif SOUNDCRAFT_DEFAULT_CONFIG_PATH.is_file():
        data = json.loads(SOUNDCRAFT_DEFAULT_CONFIG_PATH.read_text(encoding="utf-8"))
    elif SOUNDCRAFT_FALLBACK_ASSET_CONFIG_PATH.is_file():
        data = json.loads(SOUNDCRAFT_FALLBACK_ASSET_CONFIG_PATH.read_text(encoding="utf-8"))
    else:
        data = copy.deepcopy(DEFAULT_SOUNDCRAFT_MCP_CONFIG)
    if "mcpServers" not in data or not isinstance(data["mcpServers"], dict):
        raise ValueError("Invalid SoundCraft MCP config: missing 'mcpServers' object.")
    return data


def _is_pure_vocal_genre(genre: str, latmiya_style: str, nasheed_style: str) -> bool:
    """Return True when the sacred genre prohibits instrumental beds."""
    g_key = (genre or "latmiya").strip().lower()
    st_key = (latmiya_style or "traditional_majlis").strip().lower()
    ns_key = (nasheed_style or "accompanied").strip().lower()
    if g_key == "latmiya":
        return st_key != "modern_studio"
    if g_key in ("nai", "ibtihalat", "zafah"):
        return True
    if g_key == "nasheed":
        return ns_key == "acapella"
    return False


def _is_free_meter_genre(genre: str, nasheed_style: str) -> bool:
    """Return True when the sacred genre has no rhythmic percussion bus."""
    g_key = (genre or "latmiya").strip().lower()
    ns_key = (nasheed_style or "accompanied").strip().lower()
    return g_key in ("nai", "ibtihalat") or (g_key == "nasheed" and ns_key == "acapella")


def build_soundcraft_bus_automation(
    duration_sec: float,
    genre: str = "latmiya",
    latmiya_style: str = "traditional_majlis",
    nasheed_style: str = "accompanied",
    transition_sec: float = None,
) -> dict:
    """Build Bus-send Pan & Mute automation transitioning cleanly from Nai/Mawal into Nazla."""
    dur = max(1.0, float(duration_sec))
    if transition_sec is None:
        t_trans = round(min(18.0, max(0.25 * dur, min(4.0, 0.3 * dur))), 3)
        if dur >= 20.0:
            t_trans = round(min(18.0, 0.22 * dur), 3)
    else:
        t_trans = round(max(0.0, min(dur - 0.1, float(transition_sec))), 3)
    fade_s = min(0.35, max(0.05, 0.05 * dur))
    t_after = round(min(dur, t_trans + fade_s), 3)

    pure_vocal = _is_pure_vocal_genre(genre, latmiya_style, nasheed_style)
    free_meter = _is_free_meter_genre(genre, nasheed_style)
    chorus_start = round(min(dur, t_trans + min(12.0, 0.18 * dur)), 3)
    outro_start = round(max(t_after, dur - min(8.0, 0.12 * dur)), 3)

    return {
        "transition_mode": "nai_mawal_to_nazla",
        "nai_mawal_window_sec": [0.0, t_trans],
        "nazla_window_sec": [t_trans, round(dur, 3)],
        "crossfade_sec": round(fade_s, 3),
        "buses": {
            "bus_radood_lead": {
                "mute": [{"time_sec": 0.0, "muted": False}],
                "pan": [{"time_sec": 0.0, "value": 0.0}],
                "reverb_send_db": [
                    {"time_sec": 0.0, "db": -8.5, "phase": "nai_mawal_spacious"},
                    {"time_sec": t_trans, "db": -8.5, "phase": "transition_start"},
                    {"time_sec": t_after, "db": -12.0, "phase": "nazla_upfront_clarity"},
                ],
            },
            "bus_raddada_choir": {
                "mute": [
                    {"time_sec": 0.0, "muted": True, "phase": "solo_nai_mawal"},
                    {"time_sec": chorus_start, "muted": free_meter, "phase": "unison_chorus_entry"},
                    {"time_sec": outro_start, "muted": True, "phase": "outro_hum_fade"},
                ],
                "pan": [
                    {"time_sec": 0.0, "value": 0.0},
                    {"time_sec": chorus_start, "left_send": -0.22, "right_send": 0.22, "mono_sum": 0.0},
                ],
            },
            "bus_latm_percussion": {
                "mute": [
                    {"time_sec": 0.0, "muted": True, "phase": "nai_mawal_rubato_silence"},
                    {"time_sec": t_trans, "muted": free_meter, "phase": "nazla_latm_entry"},
                    {"time_sec": outro_start, "muted": True, "phase": "outro_fade_to_silence"},
                ],
                "pan": [{"time_sec": 0.0, "value": 0.0}],
                "send_gain_db": [
                    {"time_sec": 0.0, "db": -60.0},
                    {"time_sec": t_trans, "db": -60.0 if free_meter else -8.0},
                    {"time_sec": t_after, "db": -60.0 if free_meter else -2.0},
                ],
            },
            "bus_solemn_bed": {
                "mute": [
                    {"time_sec": 0.0, "muted": pure_vocal, "phase": "genre_purity_gate"},
                    {"time_sec": t_trans, "muted": pure_vocal, "phase": "nazla_bed_state"},
                ],
                "pan": [
                    {"time_sec": 0.0, "value": 0.0},
                    {"time_sec": t_trans, "value": 0.0 if pure_vocal else -0.08},
                    {"time_sec": outro_start, "value": 0.0 if pure_vocal else 0.08},
                ],
                "send_gain_db": [
                    {"time_sec": 0.0, "db": -96.0 if pure_vocal else -9.0},
                    {"time_sec": t_after, "db": -96.0 if pure_vocal else -6.0},
                ],
            },
        },
    }


def _discover_stem_tracks(
    mastered_wav_path: str,
    stems_dir: str = None,
    loopcraft_rhythm_wav: str = None,
) -> list:
    """Resolve multitrack stem layout (Demucs/Lyria stems + optional LoopCraft rhythm stem) read-only."""
    stem_specs = [
        ("radood_lead", "الرادود المنفرد", "bus_radood_lead", ("radood_lead_clean.wav", "radood_lead.wav", "vocals.wav", "vocals.m4a", "vocals.flac")),
        ("raddada_choir", "الكورس والردّادة", "bus_raddada_choir", ("raddada_choir_melody_locked.wav", "raddada_choir.wav", "backing_vocals.wav", "choir.wav")),
        ("latm_percussion", "اللطم والإيقاع الوقور", "bus_latm_percussion", ("latm_ensemble_stereo.wav", "drums.wav", "drums.m4a", "latm.wav")),
        ("solemn_bed", "الخلفية الوقورة والآهات", "bus_solemn_bed", ("ahaat_bed_tonic_locked.wav", "ahaat_bed.wav", "other.wav", "other.m4a", "bass.wav", "no_vocals.wav")),
    ]
    found_any = False
    tracks = []
    if stems_dir and os.path.isdir(stems_dir):
        s_root = Path(stems_dir)
        for tid, label_ar, bus_id, candidates in stem_specs:
            matched = None
            for cand in candidates:
                c_path = s_root / cand
                if c_path.is_file():
                    matched = str(c_path.resolve())
                    found_any = True
                    break
            if tid == "latm_percussion" and loopcraft_rhythm_wav and os.path.isfile(loopcraft_rhythm_wav):
                matched = str(Path(loopcraft_rhythm_wav).resolve())
                found_any = True
            tracks.append(
                {
                    "track_id": tid,
                    "label_ar": label_ar,
                    "target_bus": bus_id,
                    "audio_source_path": matched,
                    "read_only": True,
                    "channel_mode": "stereo",
                    "sample_rate_hz": 48000,
                }
            )
    if not found_any:
        tracks = [
            {
                "track_id": "radood_lead",
                "label_ar": "الرادود المنفرد (الماستر الرئيسي)",
                "target_bus": "bus_radood_lead",
                "audio_source_path": os.path.abspath(mastered_wav_path),
                "read_only": True,
                "channel_mode": "stereo",
                "sample_rate_hz": 48000,
            },
            {
                "track_id": "raddada_choir",
                "label_ar": "الكورس والردّادة (مسار فرعي جاهز)",
                "target_bus": "bus_raddada_choir",
                "audio_source_path": None,
                "read_only": True,
                "channel_mode": "stereo",
                "sample_rate_hz": 48000,
            },
            {
                "track_id": "latm_percussion",
                "label_ar": "اللطم والإيقاع الوقور (مسار فرعي جاهز)",
                "target_bus": "bus_latm_percussion",
                "audio_source_path": (
                    str(Path(loopcraft_rhythm_wav).resolve())
                    if (loopcraft_rhythm_wav and os.path.isfile(loopcraft_rhythm_wav))
                    else None
                ),
                "read_only": True,
                "channel_mode": "stereo",
                "sample_rate_hz": 48000,
            },
            {
                "track_id": "solemn_bed",
                "label_ar": "الخلفية الوقورة والآهات (مسار فرعي جاهز)",
                "target_bus": "bus_solemn_bed",
                "audio_source_path": None,
                "read_only": True,
                "channel_mode": "stereo",
                "sample_rate_hz": 48000,
            },
        ]
    return tracks


def _normalize_bit_depth(bit_depth: str) -> str:
    """Normalize SoundCraft bit depth token to '16', '24', or '32f' (32-bit float)."""
    raw = str(bit_depth or "32f").strip().lower()
    if raw in ("32", "32f", "32-bit", "32-bit float", "float32", "float"):
        return "32f"
    if raw in ("24", "24-bit"):
        return "24"
    if raw in ("16", "16-bit"):
        return "16"
    raise ValueError(f"Unsupported bit_depth '{bit_depth}'. Use '16', '24', or '32f'.")


def _build_real_soundcraft_batch(
    stem_name: str,
    genre: str,
    tracks: list,
    buses: dict,
    scraft_out: Path,
    bounce_out: Path,
    eff_bit: str,
    clap_vst3_plugins: list = None,
    ceiling_dbtp: float = -1.0,
    source_lufs: float = -16.0,
    target_lufs: float = -14.0,
    extra_trim_db: float = 0.0,
    latmiya_style: str = "modern_studio",
) -> tuple[list, dict]:
    """Compile SoundCraft v0.21.0 4-Bus Interlocking EQ, 4-Tier Abbey-Road Reverbs & Sidechain Ducking (NC124-NC126)."""
    calls = [
        {"command": "session.new", "params": {"name": f"{stem_name}_{genre}", "sample_rate": 48000, "bit_depth": 24}},
        {"command": "setup.session", "params": {"bit_depth": eff_bit}},
    ]
    active_tracks = [t for t in tracks if t.get("audio_source_path")]
    is_single_full_mix = len(active_tracks) == 1
    latm_lpf_hz = 4200.0 if (str(genre).strip().lower() == "latmiya" and str(latmiya_style).strip().lower() == "traditional_majlis") else 4800.0

    # 1. Create the 4 Submix Buses (+ stereo aux submix return tracks in multitrack mode for true 4-Bus routing)
    for bus_id in buses:
        calls.append({"command": "mix.new_bus", "params": {"name": bus_id, "format": "stereo"}})
        if not is_single_full_mix:
            aux_sub_name = f"aux_{bus_id}"
            calls.append({"command": "track.new", "params": {"name": aux_sub_name, "kind": "aux", "format": "stereo"}})
            calls.append({"command": "track.input", "params": {"tracks": [aux_sub_name], "input": bus_id}})

    # 2. Instantiate 4 Dedicated Front-to-Back Spatial Reverb Returns with Golden Abbey Road Return EQ (NC124 / NC125)
    for rev_spec in SOUNDCRAFT_FOUR_SPATIAL_REVERBS.values():
        calls.append({"command": "mix.new_bus", "params": {"name": rev_spec["rev_bus"], "format": "stereo"}})
        calls.append({"command": "track.new", "params": {"name": rev_spec["aux_track"], "kind": "aux", "format": "stereo"}})
        calls.append({"command": "track.input", "params": {"tracks": [rev_spec["aux_track"]], "input": rev_spec["rev_bus"]}})
        # Slot 0: Golden Abbey Road Pre-Reverb Filter (180-200 Hz HPF + 6,000 Hz LPF)
        calls.append(
            {
                "command": "mix.insert",
                "params": {
                    "track": rev_spec["aux_track"],
                    "slot": 0,
                    "plugin": "eq_7band",
                    "params": {
                        "hpf_on": 1.0,
                        "hpf_freq": float(rev_spec["return_hpf_hz"]),
                        "hpf_slope": 1.0,
                        "lpf_on": 1.0,
                        "lpf_freq": float(rev_spec["return_lpf_hz"]),
                        "lpf_slope": 1.0,
                    },
                },
            }
        )
        # Slot 1: Dedicated Bus-Matched Spatial Reverb (wet-only mix=100.0)
        calls.append(
            {
                "command": "mix.insert",
                "params": {
                    "track": rev_spec["aux_track"],
                    "slot": 1,
                    "plugin": rev_spec["plugin"],
                    "params": dict(rev_spec["reverb_params"]),
                },
            }
        )

    ext_plugins = [str(p).strip() for p in (clap_vst3_plugins or []) if str(p).strip()]
    base_trim_db = round((-1.5 if is_single_full_mix else -3.5) + float(extra_trim_db), 2)
    lead_source_path = None
    has_solemn_bed_track = False

    for trk in active_tracks:
        t_name = trk["label_ar"]
        t_bus = trk["target_bus"]
        if t_bus == "bus_radood_lead":
            lead_source_path = trk["audio_source_path"]
        elif t_bus == "bus_solemn_bed":
            has_solemn_bed_track = True

        calls.append({"command": "track.new", "params": {"name": t_name, "kind": "audio", "format": "stereo"}})
        calls.append(
            {
                "command": "file.import_audio",
                "params": {"path": trk["audio_source_path"], "track": t_name, "at": 0, "new_tracks": False},
            }
        )
        if not is_single_full_mix:
            # True 4-Bus Submix Routing (zero parallel dry double-summing)
            calls.append({"command": "track.output", "params": {"tracks": [t_name], "output": t_bus}})

        bus_gain_db = 0.0 if is_single_full_mix else float((buses.get(t_bus) or {}).get("gain_db", 0.0))
        track_trim_db = round(base_trim_db + bus_gain_db, 2)
        calls.append({"command": "mix.trim", "params": {"tracks": [t_name], "db": track_trim_db}})

        slot_idx = 0
        if t_bus == "bus_radood_lead":
            # Bus 1 Interlocking EQ: HPF 100 Hz (45 Hz full-mix), -2 dB @ 300 Hz boxiness, +1 dB @ 1.55 kHz Bihhah, +2.5 dB @ 3.6 kHz diction
            calls.append(
                {
                    "command": "mix.insert",
                    "params": {
                        "track": t_name,
                        "slot": slot_idx,
                        "plugin": "eq_7band",
                        "params": {
                            "hpf_on": 1.0,
                            "hpf_freq": 45.0 if is_single_full_mix else 100.0,
                            "hpf_slope": 1.0,
                            "low_mid_freq": 290.0 if is_single_full_mix else 300.0,
                            "low_mid_gain": -1.6 if is_single_full_mix else -2.0,
                            "low_mid_q": 1.6,
                            "mid_freq": 1550.0,
                            "mid_gain": 0.8 if is_single_full_mix else 1.0,
                            "mid_q": 1.1,
                            "high_mid_freq": 3600.0,
                            "high_mid_gain": 1.2 if is_single_full_mix else 2.5,
                            "high_mid_q": 1.2,
                            "high_shelf_freq": 9500.0,
                            "high_shelf_gain": 0.5,
                        },
                    },
                }
            )
            slot_idx += 1
            calls.append(
                {
                    "command": "mix.insert",
                    "params": {
                        "track": t_name,
                        "slot": slot_idx,
                        "plugin": "compressor",
                        "params": {
                            "threshold": -18.0,
                            "ratio": 2.0,
                            "attack": 15.0,
                            "release": 130.0,
                            "knee": 8.0,
                            "sc_hpf_on": 1.0,
                            "sc_hpf_freq": 110.0,
                            "mix": 60.0,
                        },
                    },
                }
            )
            slot_idx += 1
            calls.append(
                {
                    "command": "mix.insert",
                    "params": {
                        "track": t_name,
                        "slot": slot_idx,
                        "plugin": "de_esser",
                        "params": {"freq": 7200.0, "threshold": -24.0, "range": 3.0},
                    },
                }
            )
            slot_idx += 1
        elif t_bus == "bus_raddada_choir":
            # Bus 2 Interlocking EQ: HPF 140 Hz, -3.0 dB @ 3.5 kHz pocket for Lead, +1.5 dB @ 11 kHz choral air
            calls.append(
                {
                    "command": "mix.insert",
                    "params": {
                        "track": t_name,
                        "slot": slot_idx,
                        "plugin": "eq_7band",
                        "params": {
                            "hpf_on": 1.0,
                            "hpf_freq": 140.0,
                            "hpf_slope": 1.0,
                            "low_mid_freq": 310.0,
                            "low_mid_gain": -1.2,
                            "low_mid_q": 1.4,
                            "high_mid_freq": 3500.0,
                            "high_mid_gain": -3.0,
                            "high_mid_q": 1.4,
                            "high_shelf_freq": 11000.0,
                            "high_shelf_gain": 1.5,
                            "high_shelf_q": 0.707,
                        },
                    },
                }
            )
            slot_idx += 1
            calls.append(
                {
                    "command": "mix.insert",
                    "params": {
                        "track": t_name,
                        "slot": slot_idx,
                        "plugin": "compressor",
                        "params": {
                            "threshold": -20.0,
                            "ratio": 2.0,
                            "attack": 22.0,
                            "release": 160.0,
                            "mix": 50.0,
                        },
                    },
                }
            )
            slot_idx += 1
        elif t_bus == "bus_latm_percussion":
            # Bus 3 Interlocking EQ (NC128): HPF 38 Hz, +2.0 dB @ 78 Hz thoracic weight, -2.0 dB @ 330 Hz anti-boxiness, +2.2 dB @ 1650 Hz ensemble palm slap, open LPF (4200 Hz trad / 4800 Hz modern)
            calls.append(
                {
                    "command": "mix.insert",
                    "params": {
                        "track": t_name,
                        "slot": slot_idx,
                        "plugin": "eq_7band",
                        "params": {
                            "hpf_on": 1.0,
                            "hpf_freq": 38.0,
                            "hpf_slope": 1.0,
                            "low_shelf_freq": 78.0,
                            "low_shelf_gain": 2.0,
                            "low_shelf_q": 0.75,
                            "low_mid_freq": 330.0,
                            "low_mid_gain": -2.0,
                            "low_mid_q": 1.5,
                            "mid_freq": 1650.0,
                            "mid_gain": 2.2,
                            "mid_q": 1.1,
                            "lpf_on": 1.0,
                            "lpf_freq": latm_lpf_hz,
                            "lpf_slope": 1.0,
                        },
                    },
                }
            )
            slot_idx += 1
            # Slow-attack (30 ms) low-end punch compressor preserving 50-85 Hz chest fundamental cycle
            calls.append(
                {
                    "command": "mix.insert",
                    "params": {
                        "track": t_name,
                        "slot": slot_idx,
                        "plugin": "compressor",
                        "params": {
                            "threshold": -15.0,
                            "ratio": 2.2,
                            "attack": 30.0,
                            "release": 160.0,
                            "knee": 6.0,
                            "mix": 65.0,
                        },
                    },
                }
            )
            slot_idx += 1
        elif t_bus == "bus_solemn_bed":
            # Bus 4 Interlocking EQ: HPF 160 Hz, broad -3.5 dB @ 2.2 kHz (1-4 kHz pocket), LPF 9,000 Hz warm horizon
            calls.append(
                {
                    "command": "mix.insert",
                    "params": {
                        "track": t_name,
                        "slot": slot_idx,
                        "plugin": "eq_7band",
                        "params": {
                            "hpf_on": 1.0,
                            "hpf_freq": 160.0,
                            "hpf_slope": 1.0,
                            "mid_freq": 2200.0,
                            "mid_gain": -3.5,
                            "mid_q": 0.75,
                            "lpf_on": 1.0,
                            "lpf_freq": 9000.0,
                            "lpf_slope": 1.0,
                        },
                    },
                }
            )
            slot_idx += 1

        for ext_id in ext_plugins:
            if slot_idx <= 9:
                calls.append({"command": "mix.insert", "params": {"track": t_name, "slot": slot_idx, "plugin": ext_id}})
                slot_idx += 1

        # Send to this bus's dedicated Front-to-Back Spatial Reverb Return (NC124)
        rev_spec = SOUNDCRAFT_FOUR_SPATIAL_REVERBS.get(t_bus, SOUNDCRAFT_FOUR_SPATIAL_REVERBS["bus_radood_lead"])
        send_db = -19.0 if is_single_full_mix else float(rev_spec["send_level_db"])
        calls.append(
            {
                "command": "mix.send",
                "params": {"track": t_name, "slot": 0, "bus": rev_spec["rev_bus"], "level_db": send_db},
            }
        )
        calls.append(
            {
                "command": "automation.set_point",
                "params": {"track": t_name, "param": "volume", "at": 0, "value": 0.0},
            }
        )

    # 3. Sample-Accurate Lead-Triggered Sidechain Ducking on Bus 4 Submix (NC126 / NC130: -4.5 dB)
    duck_pts = []
    if (not is_single_full_mix) and lead_source_path and has_solemn_bed_track:
        duck_pts = compute_vocal_sidechain_ducking_points(lead_source_path, duck_db=-4.5)
        for pt in duck_pts:
            calls.append(
                {
                    "command": "automation.set_point",
                    "params": {
                        "track": "aux_bus_solemn_bed",
                        "param": "volume",
                        "at": int(pt["sample"]),
                        "value": float(pt["db"]),
                    },
                }
            )

    # Stage 8: Transparent Peak-Safety Master Limiter (NC113/NC121: Two-Pass mix.trim locks LUFS; keeps LRA >= 6.0 LU)
    makeup_need = float(target_lufs) - (float(source_lufs) + base_trim_db)
    max_thresh = round(-min(2.2, max(0.0, makeup_need * 0.30)), 2)
    calls.append({"command": "track.new", "params": {"kind": "master", "format": "stereo"}})
    calls.append(
        {
            "command": "mix.insert",
            "params": {
                "slot": 0,
                "plugin": "maximizer",
                "params": {"threshold": max_thresh, "ceiling": round(float(ceiling_dbtp), 2), "release": 120.0},
            },
        }
    )
    calls.append({"command": "session.save", "params": {"path": str(scraft_out), "replace": True}})
    calls.append(
        {
            "command": "file.bounce_mix",
            "params": {
                "path": str(bounce_out),
                "format": "wav",
                "bit_depth": eff_bit,
                "normalize": False,
                "dither": eff_bit != "32f",
            },
        }
    )
    batch_meta = {
        "is_single_full_mix": is_single_full_mix,
        "latm_lpf_hz": latm_lpf_hz,
        "sidechain_ducking_applied": bool(duck_pts),
        "sidechain_ducking_points_count": len(duck_pts),
    }
    return calls, batch_meta


def export_soundcraft_session(
    mastered_wav_path: str,
    genre: str = "latmiya",
    latmiya_style: str = "traditional_majlis",
    nasheed_style: str = "accompanied",
    platform_target: str = "streaming",
    stems_dir: str = None,
    output_session_path: str = None,
    transition_sec: float = None,
    bit_depth: str = "32f",
    clap_vst3_plugins: list = None,
    loopcraft_rhythm_wav: str = None,
    extra_trim_db: float = 0.0,
) -> dict:
    """Export a SoundCraft (v0.21.0+) 48 kHz 4-Bus session JSON, real .scscript & 32-bit float MCP batch."""
    if not mastered_wav_path or not os.path.isfile(mastered_wav_path):
        raise FileNotFoundError(f"Mastered audio file not found: {mastered_wav_path}")

    p_key = (platform_target or "streaming").strip().lower()
    if p_key not in PLATFORM_LUFS_TARGETS:
        raise ValueError(f"Unsupported platform_target '{platform_target}'. Valid: {sorted(PLATFORM_LUFS_TARGETS)}")
    eff_bit = _normalize_bit_depth(bit_depth)

    aud = audit_rendered_audio(mastered_wav_path, platform_target=p_key)
    lufs_spec = PLATFORM_LUFS_TARGETS[p_key]
    target_lufs = float(lufs_spec["target_lufs"] if isinstance(lufs_spec, dict) else lufs_spec)
    ceiling_dbtp = float(lufs_spec.get("ceiling_dbtp", -1.0) if isinstance(lufs_spec, dict) else -1.0)
    dur_sec = float(aud["duration_sec"])
    pure_vocal = _is_pure_vocal_genre(genre, latmiya_style, nasheed_style)
    free_meter = _is_free_meter_genre(genre, nasheed_style)

    tracks = _discover_stem_tracks(
        mastered_wav_path,
        stems_dir=stems_dir,
        loopcraft_rhythm_wav=loopcraft_rhythm_wav,
    )
    automation = build_soundcraft_bus_automation(
        duration_sec=dur_sec,
        genre=genre,
        latmiya_style=latmiya_style,
        nasheed_style=nasheed_style,
        transition_sec=transition_sec,
    )

    buses = json.loads(json.dumps(SOUNDCRAFT_FOUR_BUSES))
    buses["bus_latm_percussion"]["enabled"] = not free_meter
    buses["bus_latm_percussion"]["inserts"][-1]["cutoff_hz"] = (
        4200.0 if (genre == "latmiya" and latmiya_style == "traditional_majlis") else 4800.0
    )
    has_explicit_bed_stem = any(
        t["track_id"] == "solemn_bed" and t.get("audio_source_path") for t in tracks
    )
    buses["bus_solemn_bed"]["enabled"] = (not pure_vocal) or has_explicit_bed_stem
    if not buses["bus_solemn_bed"]["enabled"]:
        buses["bus_solemn_bed"]["gain_db"] = -96.0

    stem_name = Path(mastered_wav_path).stem
    if output_session_path:
        session_out = Path(output_session_path).resolve()
    else:
        session_out = (Path.cwd() / "scratch" / "soundcraft" / f"{stem_name}_soundcraft_session.json").resolve()
    session_out.parent.mkdir(parents=True, exist_ok=True)
    scraft_out = session_out.with_name(f"{stem_name}.scraft")
    scscript_out = session_out.with_name(f"{stem_name}.scscript")
    bit_tag = "32f" if eff_bit == "32f" else f"{eff_bit}bit"
    bounce_out = session_out.with_name(f"{stem_name}_soundcraft_master_48k_{bit_tag}.wav")

    batch_calls, batch_meta = _build_real_soundcraft_batch(
        stem_name=stem_name,
        genre=genre,
        tracks=tracks,
        buses=buses,
        scraft_out=scraft_out,
        bounce_out=bounce_out,
        eff_bit=eff_bit,
        clap_vst3_plugins=clap_vst3_plugins,
        ceiling_dbtp=ceiling_dbtp,
        source_lufs=float(aud["integrated_lufs"]),
        target_lufs=target_lufs,
        extra_trim_db=extra_trim_db,
        latmiya_style=latmiya_style,
    )

    scscript_lines = [
        f"# SoundCraft v0.21.0+ Headless Engine Script ({SKILL_VERSION})",
        f"# Platform Target: {p_key} ({target_lufs:.1f} LUFS, <= {ceiling_dbtp:.1f} dBTP, bit_depth={eff_bit})",
    ]
    for call in batch_calls:
        scscript_lines.append(f"{call['command']} {json.dumps(call['params'], ensure_ascii=False)}")
    scscript_out.write_text("\n".join(scscript_lines) + "\n", encoding="utf-8")

    session_doc = {
        "skill_version": SKILL_VERSION,
        "soundcraft_min_version": SOUNDCRAFT_MIN_VERSION,
        "session_path": str(session_out),
        "scraft_path": str(scraft_out),
        "scscript_path": str(scscript_out),
        "source_audio_read_only": os.path.abspath(mastered_wav_path),
        "genre": genre,
        "latmiya_style": latmiya_style,
        "nasheed_style": nasheed_style,
        "sample_rate_hz": 48000,
        "channels": 2,
        "bit_depth": "32-bit float" if eff_bit == "32f" else f"{eff_bit}-bit PCM",
        "bit_depth_code": eff_bit,
        "plugin_formats_supported": ["built_in", "CLAP", "VST3", "AU"],
        "real_engine_commands_count": len(batch_calls),
        "duration_sec": round(dur_sec, 3),
        "source_audio_telemetry": {
            "sample_rate_hz": aud["sample_rate"],
            "integrated_lufs": aud["integrated_lufs"],
            "true_peak_dbtp": aud["true_peak_dbtp"],
        },
        "tracks": tracks,
        "buses": buses,
        "spatial_reverb_returns": copy.deepcopy(SOUNDCRAFT_FOUR_SPATIAL_REVERBS),
        "automation": automation,
        "master_bus": {
            "platform_target": p_key,
            "target_lufs": target_lufs,
            "true_peak_ceiling_dbtp": ceiling_dbtp,
            "limiter_enabled": True,
            "lra_preserving_transparent_limiting": True,
            "target_lra_lu_range": [6.0, 11.5],
            "ebu_r128_meter_enabled": True,
            "bounce_output_path": str(bounce_out),
        },
        "eight_stage_mix_metadata": {
            "stage_1_gain_staging_trim_db": -1.5 if batch_meta["is_single_full_mix"] else -3.5,
            "stage_2_interlocking_4bus_eq": (
                f"Lead(HPF 100Hz, -2dB@300Hz, +1dB@1.55kHz, +2.5dB@3.6kHz) | "
                f"Choir(HPF 140Hz, -3dB@3.5kHz, +1.5dB@11kHz) | "
                f"Latm(HPF 38Hz, +2dB@78Hz, -2dB@330Hz, +2.2dB@1.65kHz, LPF {int(batch_meta['latm_lpf_hz'])}Hz) | "
                f"Bed(HPF 160Hz, -3.5dB@2.2kHz Q=0.75, LPF 9kHz, Sidechain -4.5dB)"
            ),
            "stage_3_parallel_comp": "Lead(2.0:1, 15ms/130ms, mix 60%, sc_hpf 110Hz) | Latm(2.2:1, 30ms/160ms, mix 65%)",
            "stage_4_arabic_deesser": "de_esser (7.2 kHz, threshold -24 dB, range 3.0 dB)",
            "stage_6_four_tier_abbey_road_reverbs": (
                "4 dedicated reverb returns (aux_rev_lead_plate 42ms/1.6s, aux_rev_choir_hall 20ms/2.5s, "
                "aux_rev_latm_room 5ms/0.75s, aux_rev_bed_lush 0ms/3.5s) — all guarded by 180-200 Hz HPF + 6 kHz LPF"
            ),
            "stage_6_sidechain_ducking_applied": batch_meta["sidechain_ducking_applied"],
            "stage_6_sidechain_ducking_points_count": batch_meta["sidechain_ducking_points_count"],
            "stage_8_transparent_ceiling": f"maximizer (target-calibrated to {target_lufs:.1f} LUFS + Two-Pass 32f DAW trim, ceiling {ceiling_dbtp:.1f} dBTP, release 120 ms)",
        },
        "artcraft_mcp_batch_payload": {
            "app": "soundcraft",
            "tool": "batch",
            "arguments": {"calls": batch_calls, "keep_going": False},
        },
        "soundcraft_cli_commands": [
            f'soundcraft-cli script "{scscript_out}" --inspect --compact',
            f'soundcraft-cli info "{bounce_out}"',
        ],
    }

    session_out.write_text(json.dumps(session_doc, ensure_ascii=False, indent=2), encoding="utf-8")
    return session_doc


def execute_soundcraft_session(
    mastered_wav_path: str,
    genre: str = "latmiya",
    latmiya_style: str = "modern_studio",
    nasheed_style: str = "accompanied",
    platform_target: str = "streaming",
    stems_dir: str = None,
    output_dir: str = None,
    bit_depth: str = "32f",
    clap_vst3_plugins: list = None,
    loopcraft_rhythm_wav: str = None,
    cli_path: str = None,
) -> dict:
    """Export & execute a real SoundCraft v0.21.0 .scscript headlessly to save .scraft & bounce 32-bit float WAV."""
    out_root = Path(output_dir).resolve() if output_dir else (Path.cwd() / "scratch" / "soundcraft").resolve()
    out_root.mkdir(parents=True, exist_ok=True)
    stem_name = Path(mastered_wav_path).stem
    sess = export_soundcraft_session(
        mastered_wav_path=mastered_wav_path,
        genre=genre,
        latmiya_style=latmiya_style,
        nasheed_style=nasheed_style,
        platform_target=platform_target,
        stems_dir=stems_dir,
        output_session_path=str(out_root / f"{stem_name}_soundcraft_session.json"),
        bit_depth=bit_depth,
        clap_vst3_plugins=clap_vst3_plugins,
        loopcraft_rhythm_wav=loopcraft_rhythm_wav,
    )
    sc_bin = discover_soundcraft_cli(cli_path=cli_path)
    if not sc_bin:
        return {
            "skill_version": SKILL_VERSION,
            "executed_headless": False,
            "soundcraft_cli_found": False,
            "reason": "soundcraft-cli binary not found in PATH or standard ArtCraft install path; .scscript & MCP batch ready.",
            "session": sess,
        }

    proc = subprocess.run(
        [sc_bin, "script", sess["scscript_path"], "--inspect", "--compact"],
        capture_output=True,
        text=True,
        check=False,
    )
    bounce_path = Path(sess["master_bus"]["bounce_output_path"])
    scraft_path = Path(sess["scraft_path"])
    bounce_audit = (
        audit_rendered_audio(str(bounce_path), platform_target=platform_target)
        if bounce_path.is_file() and bounce_path.stat().st_size > 44
        else None
    )
    lufs_calibrated = False
    two_pass_daw_trim_applied = False
    pass2_trim_delta_db = 0.0
    target_lufs = float(sess["master_bus"]["target_lufs"])
    ceiling_dbtp = float(sess["master_bus"]["true_peak_ceiling_dbtp"])
    if (
        proc.returncode == 0
        and bounce_audit is not None
        and float(bounce_audit["duration_sec"]) >= 3.0
        and abs(float(bounce_audit["integrated_lufs"]) - target_lufs) > 0.6
    ):
        # Pass 2 Native SoundCraft .scscript DAW Trim Lock (NC121)
        pass2_trim_delta_db = round(max(-14.0, min(14.0, target_lufs - float(bounce_audit["integrated_lufs"]))), 2)
        sess = export_soundcraft_session(
            mastered_wav_path=mastered_wav_path,
            genre=genre,
            latmiya_style=latmiya_style,
            nasheed_style=nasheed_style,
            platform_target=platform_target,
            stems_dir=stems_dir,
            output_session_path=str(out_root / f"{stem_name}_soundcraft_session.json"),
            bit_depth=bit_depth,
            clap_vst3_plugins=clap_vst3_plugins,
            loopcraft_rhythm_wav=loopcraft_rhythm_wav,
            extra_trim_db=pass2_trim_delta_db,
        )
        proc2 = subprocess.run(
            [sc_bin, "script", sess["scscript_path"], "--inspect", "--compact"],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc2.returncode == 0 and bounce_path.is_file() and bounce_path.stat().st_size > 44:
            proc = proc2
            two_pass_daw_trim_applied = True
            bounce_audit = audit_rendered_audio(str(bounce_path), platform_target=platform_target)
            if abs(float(bounce_audit["integrated_lufs"]) - target_lufs) <= 0.8:
                lufs_calibrated = True
        if (
            proc.returncode == 0
            and bounce_audit is not None
            and abs(float(bounce_audit["integrated_lufs"]) - target_lufs) > 0.8
        ):
            sr_b, st_b, _, _ = read_wav_any_depth(str(bounce_path), return_stereo=True)
            cal_res = normalize_lufs_and_true_peak(st_b, sr_b, target_lufs=target_lufs, ceiling_dbtp=ceiling_dbtp)
            cal_st = cal_res[0] if isinstance(cal_res, tuple) else cal_res
            if sess["bit_depth_code"] == "32f":
                _write_wav_float32(str(bounce_path), sr_b, cal_st)
            else:
                _write_wav_pcm16(str(bounce_path), sr_b, cal_st)
            bounce_audit = audit_rendered_audio(str(bounce_path), platform_target=platform_target)
            lufs_calibrated = True
    return {
        "skill_version": SKILL_VERSION,
        "executed_headless": proc.returncode == 0 and bounce_path.is_file(),
        "soundcraft_cli_found": True,
        "returncode": int(proc.returncode),
        "scraft_saved": scraft_path.is_file(),
        "scraft_path": str(scraft_path),
        "bounced_wav_exists": bounce_path.is_file(),
        "bounced_wav_path": str(bounce_path),
        "bounced_bit_depth": sess["bit_depth"],
        "lufs_target_calibrated": lufs_calibrated,
        "two_pass_daw_trim_applied": two_pass_daw_trim_applied,
        "pass2_trim_delta_db": pass2_trim_delta_db,
        "bounced_audio_audit": bounce_audit,
        "stdout_tail": (proc.stdout or "")[-600:],
        "stderr_tail": (proc.stderr or "")[-400:],
        "session_path": sess["session_path"],
        "scscript_path": sess["scscript_path"],
    }


def build_mashup_transition_automation(
    part1_end_sec: float,
    bridge_duration_sec: float = 4.0,
    total_duration_sec: float = None,
) -> dict:
    """Build SoundCraft Volume & Mute automation ramping Latm & Choir smoothly across a two-Tor mashup bridge."""
    b_dur = max(1.0, float(bridge_duration_sec))
    p1_end = max(0.5, float(part1_end_sec))
    t_start = round(max(0.0, p1_end - 0.5 * b_dur), 3)
    t_mid = round(t_start + 0.5 * b_dur, 3)
    t_end = round(t_start + b_dur, 3)
    t_choir_full = round(t_end + min(1.5, 0.35 * b_dur), 3)
    tot_dur = round(max(t_choir_full + 0.5, float(total_duration_sec or (t_end + 10.0))), 3)

    return {
        "transition_mode": "two_tor_mashup_crossfade_bridge",
        "part1_end_sec": round(p1_end, 3),
        "bridge_window_sec": [t_start, t_end],
        "bridge_duration_sec": round(b_dur, 3),
        "total_duration_sec": tot_dur,
        "buses": {
            "bus_radood_lead": {
                "mute": [{"time_sec": 0.0, "muted": False}],
                "reverb_send_db": [
                    {"time_sec": 0.0, "db": -10.0, "phase": "part1_solo"},
                    {"time_sec": t_start, "db": -6.5, "phase": "part1_reverb_tail_wash"},
                    {"time_sec": t_end, "db": -12.0, "phase": "part2_nazla_focus"},
                ],
            },
            "bus_solemn_bed": {
                "mute": [{"time_sec": 0.0, "muted": False}],
                "volume_db": [
                    {"time_sec": 0.0, "db": -18.0, "phase": "part1_subtle_drone"},
                    {"time_sec": t_mid, "db": -6.5, "phase": "bridge_maqam_drone_swell"},
                    {"time_sec": t_end, "db": -10.0, "phase": "part2_settled_bed"},
                ],
            },
            "bus_latm_percussion": {
                "mute": [
                    {"time_sec": 0.0, "muted": True, "phase": "part1_rubato_no_latm"},
                    {"time_sec": t_mid, "muted": False, "phase": "bridge_latm_ramp_in"},
                ],
                "volume_db": [
                    {"time_sec": 0.0, "db": -60.0},
                    {"time_sec": t_mid, "db": -36.0},
                    {"time_sec": round(0.5 * (t_mid + t_end), 3), "db": -12.0},
                    {"time_sec": t_end, "db": -2.0},
                ],
            },
            "bus_raddada_choir": {
                "mute": [
                    {"time_sec": 0.0, "muted": True, "phase": "part1_solo_no_choir"},
                    {"time_sec": t_end, "muted": False, "phase": "part2_choir_entry"},
                ],
                "volume_db": [
                    {"time_sec": 0.0, "db": -60.0},
                    {"time_sec": t_end, "db": -24.0},
                    {"time_sec": t_choir_full, "db": -1.5},
                ],
            },
        },
    }


def export_mashup_soundcraft_session(
    mashup_wav_path: str,
    part1_end_sec: float,
    bridge_duration_sec: float = 4.0,
    platform_target: str = "streaming",
    stems_dir: str = None,
    output_session_path: str = None,
) -> dict:
    """Export a SoundCraft v0.21.0+ session with mashup splice Volume & Mute automation curves."""
    sess = export_soundcraft_session(
        mastered_wav_path=mashup_wav_path,
        genre="latmiya",
        latmiya_style="modern_studio",
        platform_target=platform_target,
        stems_dir=stems_dir,
        output_session_path=output_session_path,
        transition_sec=part1_end_sec,
    )
    mashup_auto = build_mashup_transition_automation(
        part1_end_sec=part1_end_sec,
        bridge_duration_sec=bridge_duration_sec,
        total_duration_sec=sess["duration_sec"],
    )
    sess["mashup_transition_automation"] = mashup_auto
    t_mid_samp = int(round(mashup_auto["bridge_window_sec"][0] * 48000))
    t_end_samp = int(round(mashup_auto["bridge_window_sec"][1] * 48000))
    lead_track = sess["tracks"][0]["label_ar"]
    sess["artcraft_mcp_batch_payload"]["arguments"]["calls"].insert(
        -2,
        {"command": "automation.set_point", "params": {"track": lead_track, "param": "volume", "at": t_mid_samp, "value": -1.5}},
    )
    sess["artcraft_mcp_batch_payload"]["arguments"]["calls"].insert(
        -2,
        {"command": "automation.set_point", "params": {"track": lead_track, "param": "volume", "at": t_end_samp, "value": 0.0}},
    )
    Path(sess["session_path"]).write_text(json.dumps(sess, ensure_ascii=False, indent=2), encoding="utf-8")
    return sess


__all__ = [
    "DEFAULT_SOUNDCRAFT_MCP_CONFIG",
    "SOUNDCRAFT_BUILTIN_PLUGIN_MAP",
    "SOUNDCRAFT_DEFAULT_CONFIG_PATH",
    "SOUNDCRAFT_FALLBACK_ASSET_CONFIG_PATH",
    "SOUNDCRAFT_FOUR_BUSES",
    "SOUNDCRAFT_FOUR_SPATIAL_REVERBS",
    "SOUNDCRAFT_MIN_VERSION",
    "build_mashup_transition_automation",
    "build_soundcraft_bus_automation",
    "compute_vocal_sidechain_ducking_points",
    "discover_artcraft_cli_binary",
    "discover_soundcraft_cli",
    "execute_soundcraft_session",
    "export_mashup_soundcraft_session",
    "export_soundcraft_session",
    "load_soundcraft_mcp_config",
]
