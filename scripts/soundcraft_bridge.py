#!/usr/bin/env python3
# pylint: disable=too-many-lines
"""SoundCraft (v0.21.0+) Real 485-Command DAW, 32-bit Float & 4-Bus Mixing Session Bridge."""

import copy
import json
import os
from pathlib import Path
import shutil
import subprocess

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
            {"id": "hpf_65hz", "soundcraft_plugin": "eq_7band", "cutoff_hz": 65.0, "slope_db_oct": 12},
            {"id": "arabic_deesser", "soundcraft_plugin": "de_esser", "band_hz": [5500.0, 9200.0], "max_reduction_db": 3.0},
            {"id": "lyria_harshness_tamer", "soundcraft_plugin": "eq_7band", "band_hz": [2400.0, 3800.0], "max_cut_db": 2.4},
            {"id": "optical_vocal_comp", "soundcraft_plugin": "compressor", "ratio": 2.5, "threshold_db": -16.0},
        ],
    },
    "bus_raddada_choir": {
        "bus_id": "bus_raddada_choir",
        "label_ar": "الكورس / الردّادة (Unison Choir)",
        "pan": 0.0,
        "stereo_width": 0.35,
        "gain_db": -1.5,
        "mono_safe": True,
        "inserts": [
            {"id": "hpf_90hz", "soundcraft_plugin": "eq_7band", "cutoff_hz": 90.0, "slope_db_oct": 12},
            {"id": "mid_side_chorus_glue", "soundcraft_plugin": "channel_strip", "side_trim_db": -1.5},
        ],
    },
    "bus_latm_percussion": {
        "bus_id": "bus_latm_percussion",
        "label_ar": "اللطم / الإيقاع الوقور (Chest-Latm & Frame Pulse)",
        "pan": 0.0,
        "gain_db": -2.0,
        "mono_safe": True,
        "inserts": [
            {"id": "hpf_35hz", "soundcraft_plugin": "eq_7band", "cutoff_hz": 35.0, "slope_db_oct": 12},
            {"id": "lpf_chest_latm_guard", "soundcraft_plugin": "eq_7band", "cutoff_hz": 2400.0, "slope_db_oct": 18},
        ],
    },
    "bus_solemn_bed": {
        "bus_id": "bus_solemn_bed",
        "label_ar": "الخلفية الوقورة والآهات (Solemn Bed & Ahaat)",
        "pan": 0.0,
        "stereo_width": 0.55,
        "gain_db": -6.0,
        "sidechain_source": "bus_radood_lead",
        "sidechain_duck_db": -3.5,
        "mono_safe": True,
        "inserts": [
            {"id": "hpf_90hz", "soundcraft_plugin": "eq_7band", "cutoff_hz": 90.0, "slope_db_oct": 12},
            {"id": "lpf_warm_bed", "soundcraft_plugin": "eq_7band", "cutoff_hz": 6500.0, "slope_db_oct": 12},
        ],
    },
}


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
        ("radood_lead", "الرادود المنفرد", "bus_radood_lead", ("radood_lead.wav", "vocals.wav", "vocals.m4a", "vocals.flac")),
        ("raddada_choir", "الكورس والردّادة", "bus_raddada_choir", ("raddada_choir.wav", "backing_vocals.wav", "choir.wav")),
        ("latm_percussion", "اللطم والإيقاع الوقور", "bus_latm_percussion", ("drums.wav", "drums.m4a", "latm.wav")),
        ("solemn_bed", "الخلفية الوقورة والآهات", "bus_solemn_bed", ("other.wav", "other.m4a", "bass.wav", "no_vocals.wav")),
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
) -> list:
    """Compile real SoundCraft v0.21.0 8-Stage LRA-safe & Two-Pass Target-Locked LUFS commands (NC112/NC113/NC120/NC121)."""
    calls = [
        {"command": "session.new", "params": {"name": f"{stem_name}_{genre}", "sample_rate": 48000, "bit_depth": 24}},
        {"command": "setup.session", "params": {"bit_depth": eff_bit}},
    ]
    for bus_id in buses:
        calls.append({"command": "mix.new_bus", "params": {"name": bus_id, "format": "stereo"}})
    calls.append({"command": "mix.new_bus", "params": {"name": "bus_shrine_reverb", "format": "stereo"}})
    calls.append({"command": "track.new", "params": {"name": "aux_shrine_reverb", "kind": "aux", "format": "stereo"}})
    calls.append({"command": "track.input", "params": {"tracks": ["aux_shrine_reverb"], "input": "bus_shrine_reverb"}})
    # Clean 100-400 Hz reverb mud & instantiate wet-only shrine room reverb on aux return (NC112)
    calls.append(
        {
            "command": "mix.insert",
            "params": {
                "track": "aux_shrine_reverb",
                "slot": 0,
                "plugin": "eq_7band",
                "params": {"hpf_on": 1.0, "hpf_freq": 260.0, "lpf_on": 1.0, "lpf_freq": 6800.0},
            },
        }
    )
    calls.append(
        {
            "command": "mix.insert",
            "params": {"track": "aux_shrine_reverb", "slot": 1, "plugin": "room_reverb", "params": {"mix": 100.0}},
        }
    )

    active_tracks = [t for t in tracks if t.get("audio_source_path")]
    is_single_full_mix = len(active_tracks) == 1
    ext_plugins = [str(p).strip() for p in (clap_vst3_plugins or []) if str(p).strip()]
    base_trim_db = round((-1.5 if is_single_full_mix else -3.5) + float(extra_trim_db), 2)

    for trk in active_tracks:
        t_name = trk["label_ar"]
        calls.append({"command": "track.new", "params": {"name": t_name, "kind": "audio", "format": "stereo"}})
        calls.append(
            {
                "command": "file.import_audio",
                "params": {"path": trk["audio_source_path"], "track": t_name, "at": 0, "new_tracks": False},
            }
        )
        # Stage 1: Per-Bus Gain Staging Input Trim (Vocal-Forward Sovereignty + preserves 6.0-11.5 LU natural LRA)
        bus_gain_db = 0.0 if is_single_full_mix else float((buses.get(trk["target_bus"]) or {}).get("gain_db", 0.0))
        track_trim_db = round(base_trim_db + bus_gain_db, 2)
        calls.append({"command": "mix.trim", "params": {"tracks": [t_name], "db": track_trim_db}})

        slot_idx = 0
        if trk["target_bus"] == "bus_radood_lead":
            # Stage 2: Subtractive Mud Cleanup + Pharyngeal Cry Presence Preservation (NC112 — zero blind 3.1 kHz cut)
            calls.append(
                {
                    "command": "mix.insert",
                    "params": {
                        "track": t_name,
                        "slot": slot_idx,
                        "plugin": "eq_7band",
                        "params": {
                            "hpf_on": 1.0,
                            "hpf_freq": 45.0 if is_single_full_mix else 85.0,
                            "hpf_slope": 1.0,
                            "low_mid_freq": 290.0,
                            "low_mid_gain": -1.8,
                            "low_mid_q": 1.8,
                            "mid_freq": 1450.0,
                            "mid_gain": 1.1 if is_single_full_mix else 1.5,
                            "mid_q": 1.2,
                            "high_mid_freq": 2350.0,
                            "high_mid_gain": 0.6 if is_single_full_mix else 1.4,
                            "high_mid_q": 1.6,
                            "high_shelf_freq": 9500.0,
                            "high_shelf_gain": 0.5,
                        },
                    },
                }
            )
            slot_idx += 1
            # Stage 3: Transparent Parallel Glue Compression (preserves natural dynamic LRA >= 6 LU)
            calls.append(
                {
                    "command": "mix.insert",
                    "params": {
                        "track": t_name,
                        "slot": slot_idx,
                        "plugin": "compressor",
                        "params": {
                            "threshold": -18.0,
                            "ratio": 1.8,
                            "attack": 18.0,
                            "release": 140.0,
                            "knee": 10.0,
                            "sc_hpf_on": 1.0,
                            "sc_hpf_freq": 110.0,
                            "mix": 55.0,
                        },
                    },
                }
            )
            slot_idx += 1
            # Stage 4: Gentle Arabic Sibilance De-Esser (6.8 kHz, max 3.5 dB range)
            calls.append(
                {
                    "command": "mix.insert",
                    "params": {
                        "track": t_name,
                        "slot": slot_idx,
                        "plugin": "de_esser",
                        "params": {"freq": 6800.0, "threshold": -24.0, "range": 3.5},
                    },
                }
            )
            slot_idx += 1
        elif trk["target_bus"] == "bus_raddada_choir":
            # Congregational Raddada Choir Processing (NC120): warm enclosure seated smoothly behind lead Radood
            calls.append(
                {
                    "command": "mix.insert",
                    "params": {
                        "track": t_name,
                        "slot": slot_idx,
                        "plugin": "eq_7band",
                        "params": {
                            "hpf_on": 1.0,
                            "hpf_freq": 95.0,
                            "low_mid_freq": 310.0,
                            "low_mid_gain": -1.5,
                            "high_mid_freq": 2500.0,
                            "high_mid_gain": -0.8,
                            "high_shelf_freq": 8500.0,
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
        elif trk["target_bus"] == "bus_latm_percussion":
            # Dual-Band Bare-Palm Chest-Latm (NC112): 55-160 Hz thoracic thud + 450-1,650 Hz skin-on-chest impact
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
                            "lpf_on": 1.0,
                            "lpf_freq": 2400.0,
                            "low_mid_freq": 260.0,
                            "low_mid_gain": -2.5,
                            "mid_freq": 850.0,
                            "mid_gain": 1.2,
                        },
                    },
                }
            )
            slot_idx += 1
        elif trk["target_bus"] == "bus_solemn_bed":
            # Solemn Bed Spectral Pocket (NC36/NC112): clean 95 Hz HPF + 2.2 kHz vocal pocket carve
            calls.append(
                {
                    "command": "mix.insert",
                    "params": {
                        "track": t_name,
                        "slot": slot_idx,
                        "plugin": "eq_7band",
                        "params": {
                            "hpf_on": 1.0,
                            "hpf_freq": 95.0,
                            "lpf_on": 1.0,
                            "lpf_freq": 6500.0,
                            "low_mid_freq": 320.0,
                            "low_mid_gain": -2.2,
                            "high_mid_freq": 2200.0,
                            "high_mid_gain": -2.0,
                        },
                    },
                }
            )
            slot_idx += 1
        for ext_id in ext_plugins:
            if slot_idx <= 9:
                calls.append({"command": "mix.insert", "params": {"track": t_name, "slot": slot_idx, "plugin": ext_id}})
                slot_idx += 1

        # Stage 6: Aux Shrine Reverb Send ONLY (never double-sum dry signal at 0.0 dB onto parallel bus!)
        if not is_single_full_mix:
            calls.append(
                {
                    "command": "mix.send",
                    "params": {"track": t_name, "slot": 0, "bus": trk["target_bus"], "level_db": -6.0},
                }
            )
        shrine_send_db = -15.0 if trk["target_bus"] == "bus_raddada_choir" else -20.0
        calls.append(
            {
                "command": "mix.send",
                "params": {"track": t_name, "slot": 1, "bus": "bus_shrine_reverb", "level_db": shrine_send_db},
            }
        )
        calls.append(
            {
                "command": "automation.set_point",
                "params": {"track": t_name, "param": "volume", "at": 0, "value": 0.0},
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
    return calls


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
    buses["bus_latm_percussion"]["inserts"][1]["cutoff_hz"] = (
        2200.0 if (genre == "latmiya" and latmiya_style == "modern_studio") else 2400.0
    )
    buses["bus_solemn_bed"]["enabled"] = not pure_vocal
    if pure_vocal:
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

    batch_calls = _build_real_soundcraft_batch(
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
            "stage_1_gain_staging_trim_db": -1.5 if len([t for t in tracks if t.get("audio_source_path")]) == 1 else -3.5,
            "stage_2_subtractive_eq": "eq_7band (HPF + -1.6 dB @ 280 Hz mud + +0.6 dB @ 2.35 kHz pharyngeal clarity; dual-band latm 38-2400 Hz)",
            "stage_3_parallel_comp": "compressor (ratio 1.8:1, threshold -18 dB, mix 55%, sc_hpf 110 Hz)",
            "stage_4_arabic_deesser": "de_esser (6.8 kHz, threshold -24 dB, range 3.5 dB)",
            "stage_6_shrine_reverb_aux": "bus_shrine_reverb (260 Hz HPF + -20 dB aux send, zero dry double-summing)",
            "stage_8_transparent_ceiling": f"maximizer (target-calibrated to {target_lufs:.1f} LUFS + 32f linear LUFS calibration, ceiling {ceiling_dbtp:.1f} dBTP, release 120 ms)",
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
    "SOUNDCRAFT_MIN_VERSION",
    "build_mashup_transition_automation",
    "build_soundcraft_bus_automation",
    "discover_artcraft_cli_binary",
    "discover_soundcraft_cli",
    "execute_soundcraft_session",
    "export_mashup_soundcraft_session",
    "export_soundcraft_session",
    "load_soundcraft_mcp_config",
]
