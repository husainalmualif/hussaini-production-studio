#!/usr/bin/env python3
"""SoundCraft (v0.21.0+) MCP & CLI 48 kHz 4-Bus Mixing Session Bridge for Hussaini Production Studio."""

import json
import os
from pathlib import Path

from scripts import SKILL_VERSION
from scripts.dsp_mastering import PLATFORM_LUFS_TARGETS, audit_rendered_audio

_REPO_ROOT = Path(__file__).resolve().parent.parent
SOUNDCRAFT_MIN_VERSION = "0.21.0"
SOUNDCRAFT_DEFAULT_CONFIG_PATH = _REPO_ROOT / ".mcp" / "soundcraft_mcp_config.json"

SOUNDCRAFT_FOUR_BUSES = {
    "bus_radood_lead": {
        "bus_id": "bus_radood_lead",
        "label_ar": "الرادود المنفرد (Radood Lead)",
        "pan": 0.0,
        "gain_db": 2.5,
        "mono_safe": True,
        "inserts": [
            {"id": "hpf_65hz", "cutoff_hz": 65.0, "slope_db_oct": 12},
            {"id": "arabic_deesser", "band_hz": [5500.0, 9200.0], "max_reduction_db": 3.0},
            {"id": "lyria_harshness_tamer", "band_hz": [2400.0, 3800.0], "max_cut_db": 2.4},
            {"id": "optical_vocal_comp", "ratio": 2.5, "threshold_db": -16.0},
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
            {"id": "hpf_90hz", "cutoff_hz": 90.0, "slope_db_oct": 12},
            {"id": "mid_side_chorus_glue", "side_trim_db": -1.5},
        ],
    },
    "bus_latm_percussion": {
        "bus_id": "bus_latm_percussion",
        "label_ar": "اللطم / الإيقاع الوقور (Chest-Latm & Frame Pulse)",
        "pan": 0.0,
        "gain_db": -2.0,
        "mono_safe": True,
        "inserts": [
            {"id": "hpf_35hz", "cutoff_hz": 35.0, "slope_db_oct": 12},
            {"id": "lpf_chest_latm_guard", "cutoff_hz": 220.0, "slope_db_oct": 24},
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
            {"id": "hpf_90hz", "cutoff_hz": 90.0, "slope_db_oct": 12},
            {"id": "lpf_warm_bed", "cutoff_hz": 6500.0, "slope_db_oct": 12},
        ],
    },
}


def load_soundcraft_mcp_config(config_path: str = None) -> dict:
    """Load and validate the portable SoundCraft MCP server configuration JSON."""
    target = Path(config_path) if config_path else SOUNDCRAFT_DEFAULT_CONFIG_PATH
    if not target.is_file():
        raise FileNotFoundError(f"SoundCraft MCP config not found: {target}")
    data = json.loads(target.read_text(encoding="utf-8"))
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


def _discover_stem_tracks(mastered_wav_path: str, stems_dir: str = None) -> list:
    """Resolve explicit stem audio files if stems_dir is supplied, or bind 4 canonical slots."""
    abs_master = os.path.abspath(mastered_wav_path)
    slot_specs = [
        ("track_01_radood", "الرادود المنفرد (Radood Lead)", "bus_radood_lead", ("vocals", "radood", "lead")),
        ("track_02_choir", "الكورس / الردّادة (Unison Choir)", "bus_raddada_choir", ("choir", "raddada", "backing")),
        ("track_03_latm", "اللطم / الإيقاع (Latm & Percussion)", "bus_latm_percussion", ("drums", "latm", "percussion")),
        ("track_04_bed", "الخلفية الوقورة والآهات (Solemn Bed)", "bus_solemn_bed", ("other", "bass", "bed", "ahaat")),
    ]
    found_files = {}
    if stems_dir and os.path.isdir(stems_dir):
        for entry in sorted(os.listdir(stems_dir)):
            full_p = os.path.join(stems_dir, entry)
            if not os.path.isfile(full_p):
                continue
            low = entry.lower()
            for slot_id, _, _, keywords in slot_specs:
                if slot_id not in found_files and any(kw in low for kw in keywords):
                    found_files[slot_id] = os.path.abspath(full_p)

    tracks = []
    for idx, (slot_id, label_ar, bus_id, _) in enumerate(slot_specs, start=1):
        src_path = found_files.get(slot_id)
        if src_path is None and idx == 1:
            src_path = abs_master
        tracks.append(
            {
                "track_index": idx,
                "track_id": slot_id,
                "label_ar": label_ar,
                "bus_id": bus_id,
                "audio_source_path": src_path,
                "stem_mode": "isolated_stem" if slot_id in found_files else ("master_stem_reference" if idx == 1 else "aux_bus_slot"),
                "read_only_source": True,
            }
        )
    return tracks


def export_soundcraft_session(
    mastered_wav_path: str,
    genre: str = "latmiya",
    latmiya_style: str = "traditional_majlis",
    nasheed_style: str = "accompanied",
    platform_target: str = "streaming",
    stems_dir: str = None,
    output_session_path: str = None,
    transition_sec: float = None,
) -> dict:
    """Export a SoundCraft (v0.21.0+) 48 kHz 4-Bus session JSON, MCP batch & CLI commands."""
    if not mastered_wav_path or not os.path.isfile(mastered_wav_path):
        raise FileNotFoundError(f"Mastered audio file not found: {mastered_wav_path}")

    p_key = (platform_target or "streaming").strip().lower()
    if p_key not in PLATFORM_LUFS_TARGETS:
        raise ValueError(f"Unsupported platform_target '{platform_target}'. Valid: {sorted(PLATFORM_LUFS_TARGETS)}")

    aud = audit_rendered_audio(mastered_wav_path, platform_target=p_key)
    lufs_spec = PLATFORM_LUFS_TARGETS[p_key]
    target_lufs = float(lufs_spec["target_lufs"] if isinstance(lufs_spec, dict) else lufs_spec)
    ceiling_dbtp = float(lufs_spec.get("ceiling_dbtp", -1.0) if isinstance(lufs_spec, dict) else -1.0)
    dur_sec = float(aud["duration_sec"])
    pure_vocal = _is_pure_vocal_genre(genre, latmiya_style, nasheed_style)
    free_meter = _is_free_meter_genre(genre, nasheed_style)

    tracks = _discover_stem_tracks(mastered_wav_path, stems_dir=stems_dir)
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
        160.0 if (genre == "latmiya" and latmiya_style == "modern_studio") else 340.0
    )
    buses["bus_solemn_bed"]["enabled"] = not pure_vocal
    if pure_vocal:
        buses["bus_solemn_bed"]["gain_db"] = -96.0

    stem_name = Path(mastered_wav_path).stem
    if output_session_path:
        session_out = Path(output_session_path).resolve()
    else:
        session_out = (_REPO_ROOT / "scratch" / "soundcraft" / f"{stem_name}_soundcraft_session.json").resolve()
    session_out.parent.mkdir(parents=True, exist_ok=True)
    bounce_out = session_out.with_name(f"{stem_name}_soundcraft_master_48k.wav")

    batch_calls = [
        {
            "command": "new_session",
            "params": {
                "name": f"{stem_name}_{genre}",
                "sample_rate_hz": 48000,
                "bit_depth": 16,
            },
        }
    ]
    for trk in tracks:
        if trk["audio_source_path"]:
            batch_calls.append(
                {
                    "command": "import_audio",
                    "params": {
                        "path": trk["audio_source_path"],
                        "track": trk["label_ar"],
                        "at": 0.0,
                    },
                }
            )
    batch_calls.extend(
        [
            {
                "command": "configure_buses",
                "params": {"buses": list(buses.values())},
            },
            {
                "command": "apply_bus_automation",
                "params": automation,
            },
            {
                "command": "configure_master_limiter",
                "params": {
                    "platform_target": p_key,
                    "target_lufs": target_lufs,
                    "true_peak_ceiling_dbtp": ceiling_dbtp,
                    "sample_rate_hz": 48000,
                    "oversampling": 4,
                },
            },
            {
                "command": "save_session",
                "params": {"path": str(session_out), "replace": True},
            },
        ]
    )

    session_doc = {
        "skill_version": SKILL_VERSION,
        "soundcraft_min_version": SOUNDCRAFT_MIN_VERSION,
        "session_path": str(session_out),
        "source_audio_read_only": os.path.abspath(mastered_wav_path),
        "genre": genre,
        "latmiya_style": latmiya_style,
        "nasheed_style": nasheed_style,
        "sample_rate_hz": 48000,
        "channels": 2,
        "bit_depth": "16-bit PCM",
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
            "ebu_r128_meter_enabled": True,
            "bounce_output_path": str(bounce_out),
        },
        "artcraft_mcp_batch_payload": {
            "app": "soundcraft",
            "tool": "batch",
            "arguments": {"calls": batch_calls, "keep_going": False},
        },
        "soundcraft_cli_commands": [
            f'soundcraft-cli session load "{session_out}" --sample-rate 48000',
            f'soundcraft-cli master limiter --target-lufs {target_lufs:.1f} --ceiling-dbtp {ceiling_dbtp:.1f}',
            f'soundcraft-cli bounce "{bounce_out}" --format wav --bit-depth 16',
        ],
    }

    session_out.write_text(json.dumps(session_doc, ensure_ascii=False, indent=2), encoding="utf-8")
    return session_doc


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
    sess["artcraft_mcp_batch_payload"]["arguments"]["calls"].insert(
        -1,
        {"command": "apply_mashup_volume_mute_automation", "params": mashup_auto},
    )
    Path(sess["session_path"]).write_text(json.dumps(sess, ensure_ascii=False, indent=2), encoding="utf-8")
    return sess


__all__ = [
    "SOUNDCRAFT_DEFAULT_CONFIG_PATH",
    "SOUNDCRAFT_FOUR_BUSES",
    "SOUNDCRAFT_MIN_VERSION",
    "build_mashup_transition_automation",
    "build_soundcraft_bus_automation",
    "export_mashup_soundcraft_session",
    "export_soundcraft_session",
    "load_soundcraft_mcp_config",
]
