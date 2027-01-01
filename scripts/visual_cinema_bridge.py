#!/usr/bin/env python3
"""HarfBuzz Arabic Typography Preview, CineFlow Profile-12 EDL, Remotion Captions & 6-Track .otio Bridge (NC122)."""

import html
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import wave

from scripts import SKILL_VERSION
from scripts.dsp_mastering import read_wav_any_depth
from scripts.vocal_asr_aligner import align_lyrics_to_audio_acoustically

_ARABIC_PRESENTATION_FORMS_RX = re.compile(r"[\uFB50-\uFDFF\uFE70-\uFEFF]")


def assert_zero_arabic_presentation_forms(text: str) -> None:
    """Enforce AR_LIBASS_DOUBLE_RESHAPE_GUARD: reject pre-shaped U+FB50..FDFF / U+FE70..FEFF glyphs."""
    hits = _ARABIC_PRESENTATION_FORMS_RX.findall(str(text or ""))
    if hits:
        raise ValueError(
            f"AR_LIBASS_DOUBLE_RESHAPE_GUARD violation: found {len(hits)} Arabic Presentation Forms glyph(s)."
        )


def _format_srt_timestamp(sec: float) -> str:
    """Format floating seconds as SubRip HH:MM:SS,mmm."""
    total_ms = max(0, int(round(float(sec) * 1000.0)))
    hrs, rem = divmod(total_ms, 3600000)
    mins, rem = divmod(rem, 60000)
    secs, ms = divmod(rem, 1000)
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{ms:03d}"


def _probe_wav_duration_for_lyrics(audio_path: str) -> float:
    """Read exact audio duration in seconds from a 48 kHz master WAV (PCM16/24/32f) or ffprobe read-only."""
    if not audio_path or not os.path.isfile(audio_path):
        raise FileNotFoundError(f"Master audio file not found: {audio_path}")
    if audio_path.lower().endswith(".wav"):
        try:
            with wave.open(audio_path, "rb") as wf:
                return float(wf.getnframes()) / max(1.0, float(wf.getframerate()))
        except (wave.Error, EOFError, ValueError):
            sr_w, mono_w, _, _ = read_wav_any_depth(audio_path, return_stereo=False)
            return float(len(mono_w)) / max(1.0, float(sr_w))
    ffprobe_bin = shutil.which("ffprobe")
    if ffprobe_bin:
        cmd_probe = [ffprobe_bin, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", audio_path]
        out = subprocess.check_output(cmd_probe, stderr=subprocess.DEVNULL, text=True, timeout=20).strip()
        return max(1.0, float(out))
    raise ValueError(f"Unable to measure duration of '{audio_path}'; provide WAV or install ffprobe.")


def _discover_headless_chrome() -> str | None:
    """Locate Chrome/Chromium/Edge dynamically via env var, PATH, or standard install folders."""
    candidates = []
    env_c = os.environ.get("CHROME_PATH", "").strip()
    if env_c:
        candidates.append(Path(env_c))
    for name in ("google-chrome", "chromium", "chromium-browser", "chrome", "msedge"):
        w = shutil.which(name)
        if w:
            candidates.append(Path(w))
    for pf_var in ("ProgramFiles", "ProgramFiles(x86)", "ProgramW6432"):
        pf_val = os.environ.get(pf_var, "").strip()
        if pf_val:
            candidates.append(Path(pf_val) / "Google" / "Chrome" / "Application" / "chrome.exe")
            candidates.append(Path(pf_val) / "Microsoft" / "Edge" / "Application" / "msedge.exe")
    for cand in candidates:
        if cand.is_file():
            return str(cand.resolve())
    return None


def _discover_arabic_font_file() -> Path | None:
    """Discover a high-grade Arabic TTF font (Cairo/ReemKufi/Amiri) via env var or standard font directories."""
    font_names = ("Cairo-Bold.ttf", "Cairo-SemiBold.ttf", "ReemKufi-Bold.ttf", "Amiri-Bold.ttf")
    search_dirs = []
    env_dir = os.environ.get("HUSSAINI_FONT_DIR", "").strip()
    if env_dir:
        search_dirs.append(Path(env_dir))
    repo_fonts = Path(__file__).resolve().parent.parent / "assets" / "fonts"
    search_dirs.append(repo_fonts)
    home = Path.home()
    search_dirs.extend(
        [
            home / ".gemini" / "config" / "skills" / "creative-production-studio" / "domains" / "audio" / "audio-beat-sync-director" / "resources" / "hybrid_ps1" / "fonts",
            Path("/usr/share/fonts/truetype/dejavu"),
        ]
    )
    for d in search_dirs:
        if not d.is_dir():
            continue
        for fname in font_names:
            f_path = d / fname
            if f_path.is_file():
                return f_path.resolve()
    return None


def export_timed_lyrics_manifest(
    poem_text: str,
    mastered_wav_path: str = None,
    total_duration_sec: float = None,
    dialect: str = "iraqi",
    bpm: float = None,
    output_dir: str = None,
    base_name: str = "timed_lyrics",
    vocals_stem_path: str = None,
    enable_neural_asr: bool = True,
    mock_asr_segments: list = None,
) -> dict:
    """Export acoustically aligned SRT & FilmCraft/FFmpeg JSON manifest with full Tashkeel & word cues (NC119/NC122)."""
    if mastered_wav_path:
        _probe_wav_duration_for_lyrics(mastered_wav_path)

    aligned = align_lyrics_to_audio_acoustically(
        wav_path=mastered_wav_path,
        poem_text=poem_text,
        vocals_stem_path=vocals_stem_path,
        dialect=dialect,
        bpm=bpm,
        total_duration_sec=total_duration_sec,
        enable_neural_asr=enable_neural_asr,
        mock_asr_segments=mock_asr_segments,
    )
    dur_sec = float(aligned["total_duration_sec"])
    cues = aligned["cues"]

    for cue in cues:
        assert_zero_arabic_presentation_forms(cue["text_tashkeel"])

    out_root = Path(output_dir).resolve() if output_dir else (Path.cwd() / "scratch" / "visual_bridge").resolve()
    out_root.mkdir(parents=True, exist_ok=True)
    safe_base = re.sub(r"[^\w\-]+", "_", base_name).strip("_") or "timed_lyrics"
    srt_path = out_root / f"{safe_base}.srt"
    json_path = out_root / f"{safe_base}.json"

    srt_blocks = []
    for cue in cues:
        ts_line = f"{_format_srt_timestamp(cue['start_sec'])} --> {_format_srt_timestamp(cue['end_sec'])}"
        body = cue["text_tashkeel"] if cue["text_tashkeel"].startswith("[") else f"{cue['section']}\n{cue['text_tashkeel']}"
        srt_blocks.append(f"{cue['index']}\n{ts_line}\n{body}\n")
    srt_content = "\n".join(srt_blocks)
    assert_zero_arabic_presentation_forms(srt_content)
    srt_path.write_text(srt_content, encoding="utf-8")

    beat_period_s = 60.0 / max(48.0, float(bpm or 58.0))
    beat_sync_cues = []
    for cue in cues:
        sec_tag = cue["section"]
        is_peak = sec_tag in ("[Chorus]", "[Bridge]")
        beat_aligned_start = round(round(cue["start_sec"] / beat_period_s) * beat_period_s, 3)
        beat_sync_cues.append(
            {
                "cue_index": cue["index"],
                "section": sec_tag,
                "beat_aligned_start_sec": beat_aligned_start,
                "visual_shot_duration_sec": 4.5 if not is_peak else 3.8,
                "lighting_cue": (
                    "motivated_warm_amber_rim_swell_on_jawab"
                    if is_peak
                    else "deep_chiaroscuro_solemn_key_light_3200K"
                ),
                "typography_motion": (
                    "rtl_tashkeel_land_and_hold_fade"
                    if not is_peak
                    else "rtl_choral_calligraphy_rise_on_latm_downbeat"
                ),
            }
        )

    manifest = {
        "skill_version": SKILL_VERSION,
        "dialect": dialect,
        "sample_rate_hz": 48000,
        "alignment_mode": aligned["alignment_mode"],
        "voiced_islands_detected": aligned["voiced_islands_detected"],
        "neural_anchored_lines": aligned["neural_anchored_lines"],
        "total_duration_sec": round(dur_sec, 3),
        "mastered_audio_read_only": os.path.abspath(mastered_wav_path) if mastered_wav_path else None,
        "srt_path": str(srt_path),
        "json_path": str(json_path),
        "cue_count": len(cues),
        "sections_present": sorted({c["section"] for c in cues}),
        "cues": cues,
        "stem_synced_visual_director": {
            "global_visual_style_lock": {
                "fps": 24,
                "shutter_rule": "180-degree (1/48s)",
                "shot_duration_range_sec": [3.5, 6.0],
                "lighting_temperature_kelvin": 3200,
                "color_palette_max": ["#0B0D12", "#D8C5A0", "#8B1E24"],
                "film_texture": "subtle_35mm_halation_and_grain",
                "forbidden_visual_conflicts": [
                    "high_paced_2s_reels_jump_cuts",
                    "aggressive_whip_pans",
                    "neon_pop_karaoke_bounce",
                ],
            },
            "beat_and_stem_sync_cues": beat_sync_cues,
        },
        "filmcraft_command_batch": {
            "app": "filmcraft",
            "tool": "command_batch",
            "arguments": {
                "steps": [
                    {
                        "id": "media_import",
                        "params": {"paths": [os.path.abspath(mastered_wav_path)] if mastered_wav_path else []},
                    },
                    {
                        "id": "import_captions_srt",
                        "params": {"path": str(srt_path), "rtl": True, "tashkeel_preserved": True},
                    },
                ],
                "stop_on_error": True,
            },
        },
    }
    json_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest


def _render_harfbuzz_chrome_cards(
    chrome_bin: str,
    cues: list,
    cards_dir: Path,
    width: int,
    height: int,
    font_file: Path | None,
) -> list:
    """Render 32-bit RGBA Arabic HarfBuzz lyric cards via Headless Chrome (zero Presentation Forms)."""
    cards_dir.mkdir(parents=True, exist_ok=True)
    font_css = ""
    if font_file and font_file.is_file():
        font_uri = font_file.as_uri()
        font_css = (
            f"@font-face {{ font-family: 'HussainiAr'; src: url('{font_uri}') format('truetype'); "
            "font-weight: 700; font-style: normal; }"
        )
    font_family = "'HussainiAr', 'Cairo', 'Amiri', 'Traditional Arabic', 'Segoe UI', sans-serif"
    safe_x = max(80, int(round(width * 0.10)))
    safe_bottom = max(90, int(round(height * 0.13)))
    font_px = max(34, int(round(height * 0.058)))
    rendered = []

    for cue in cues:
        text_raw = str(cue["text_tashkeel"]).strip()
        if not text_raw or text_raw.startswith("["):
            continue
        assert_zero_arabic_presentation_forms(text_raw)
        sec_label = html.escape(str(cue["section"]).strip("[]"))
        verse_html = html.escape(text_raw).replace("..", "&nbsp;&nbsp;•&nbsp;&nbsp;")
        html_path = cards_dir / f"cue_{cue['index']:03d}.html"
        png_path = cards_dir / f"cue_{cue['index']:03d}.png"
        doc = (
            "<!DOCTYPE html><html lang='ar' dir='rtl'><head><meta charset='utf-8'><style>"
            f"{font_css}"
            f"html,body{{margin:0;padding:0;width:{width}px;height:{height}px;background:transparent;"
            f"overflow:hidden;font-family:{font_family};direction:rtl;unicode-bidi:isolate;}}"
            f".wrap{{position:absolute;left:{safe_x}px;right:{safe_x}px;bottom:{safe_bottom}px;"
            "display:flex;flex-direction:column;align-items:center;text-align:center;gap:14px;}"
            ".sec{font-size:20px;letter-spacing:1.2px;color:#D8C5A0;font-weight:700;"
            "text-shadow:0 2px 12px rgba(0,0,0,0.95);}"
            ".rule{width:92px;height:3px;background:linear-gradient(90deg,transparent,#8B1E24,#D8C5A0,#8B1E24,transparent);}"
            f".verse{{font-size:{font_px}px;line-height:1.68;color:#ECE6DC;font-weight:700;"
            "font-feature-settings:'liga' 1,'calt' 1,'mark' 1,'mkmk' 1;padding:12px 18px;"
            "text-shadow:0 4px 22px rgba(0,0,0,0.98),0 1px 4px rgba(0,0,0,0.95);}"
            "</style></head><body><div class='wrap'>"
            f"<div class='sec'>{sec_label}</div><div class='rule'></div>"
            f"<div class='verse'>{verse_html}</div>"
            "</div></body></html>"
        )
        html_path.write_text(doc, encoding="utf-8")
        cmd = [
            chrome_bin,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--default-background-color=00000000",
            "--force-color-profile=srgb",
            f"--window-size={width},{height}",
            f"--screenshot={png_path}",
            html_path.as_uri(),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False, timeout=25)
        if proc.returncode == 0 and png_path.is_file() and png_path.stat().st_size > 100:
            rendered.append((png_path, float(cue["start_sec"]), float(cue["end_sec"])))
    return rendered


def render_lyric_preview_video(
    mastered_wav_path: str,
    poem_text: str,
    output_mp4_path: str = None,
    dialect: str = "iraqi",
    bpm: float = None,
    resolution: str = "1280x720",
    fps: int = 24,
    vocals_stem_path: str = None,
    enable_harfbuzz_chrome: bool = True,
) -> dict:
    """Render a solemn 24fps preview MP4 via HarfBuzz Chrome RGBA overlays or clean libass fallback (NC122)."""
    if not mastered_wav_path or not os.path.isfile(mastered_wav_path):
        raise FileNotFoundError(f"Mastered audio file not found: {mastered_wav_path}")
    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        raise RuntimeError("FFmpeg is required for --render-lyric-preview.")

    src_audio = Path(mastered_wav_path).resolve()
    if output_mp4_path:
        out_mp4 = Path(output_mp4_path).resolve()
        work_dir = out_mp4.parent
    else:
        work_dir = (Path.cwd() / "scratch" / "visual_bridge").resolve()
        out_mp4 = work_dir / f"{src_audio.stem}_lyric_preview.mp4"
    work_dir.mkdir(parents=True, exist_ok=True)

    manifest = export_timed_lyrics_manifest(
        poem_text=poem_text,
        mastered_wav_path=str(src_audio),
        dialect=dialect,
        bpm=bpm,
        output_dir=str(work_dir),
        base_name=f"{src_audio.stem}_lyrics",
        vocals_stem_path=vocals_stem_path,
    )
    dur_sec = float(manifest["total_duration_sec"])
    w_str, _, h_str = str(resolution).lower().partition("x")
    width, height = int(w_str or 1280), int(h_str or 720)
    font_file = _discover_arabic_font_file()

    # Path 1: HarfBuzz Headless Chrome 32-bit RGBA Arabic cards (zero Presentation Forms, full Tashkeel)
    chrome_bin = _discover_headless_chrome() if enable_harfbuzz_chrome else None
    subtitle_mode = None
    if chrome_bin and len(manifest["cues"]) <= 48:
        cards_dir = work_dir / f"{src_audio.stem}_harfbuzz_cards"
        cards = _render_harfbuzz_chrome_cards(chrome_bin, manifest["cues"], cards_dir, width, height, font_file)
        if cards:
            cmd = [
                ffmpeg_bin,
                "-y",
                "-v",
                "error",
                "-f",
                "lavfi",
                "-i",
                f"color=c=#0b0d12:s={width}x{height}:r={int(fps)}:d={dur_sec:.3f}",
                "-i",
                str(src_audio),
            ]
            for png_p, _, _ in cards:
                cmd.extend(["-loop", "1", "-i", str(png_p)])
            filter_parts = ["[0:v]format=rgba[base0]"]
            prev_lbl = "base0"
            for idx, (_, t0, t1) in enumerate(cards, start=1):
                in_idx = idx + 1
                next_lbl = f"v{idx}"
                filter_parts.append(
                    f"[{prev_lbl}][{in_idx}:v]overlay=0:0:shortest=1:enable='between(t,{t0:.3f},{t1:.3f})'[{next_lbl}]"
                )
                prev_lbl = next_lbl
            filter_parts.append(f"[{prev_lbl}]format=yuv420p,setsar=1[vout]")
            cmd.extend(
                [
                    "-filter_complex",
                    ";".join(filter_parts),
                    "-map",
                    "[vout]",
                    "-map",
                    "1:a:0",
                    "-c:v",
                    "libx264",
                    "-preset",
                    "fast",
                    "-colorspace",
                    "bt709",
                    "-color_primaries",
                    "bt709",
                    "-color_trc",
                    "bt709",
                    "-c:a",
                    "aac",
                    "-ar",
                    "48000",
                    "-b:a",
                    "256k",
                    "-shortest",
                    str(out_mp4),
                ]
            )
            proc = subprocess.run(cmd, cwd=str(work_dir), capture_output=True, text=True, check=False)
            if proc.returncode == 0 and out_mp4.is_file() and out_mp4.stat().st_size > 0:
                subtitle_mode = "harfbuzz_headless_chrome_rgba"

    # Path 2: Clean libass fallback (with fontsdir if Arabic TTF found; zero Presentation Forms)
    if subtitle_mode is None:
        srt_rel = Path(manifest["srt_path"]).name
        font_name = "Cairo" if (font_file and "cairo" in font_file.name.lower()) else "Arial"
        fontsdir_opt = ""
        if font_file and font_file.parent.is_dir():
            safe_fdir = str(font_file.parent).replace("\\", "/").replace(":", "\\:")
            fontsdir_opt = f":fontsdir='{safe_fdir}'"
        burn_cmd = [
            ffmpeg_bin,
            "-y",
            "-v",
            "error",
            "-f",
            "lavfi",
            "-i",
            f"color=c=#0b0d12:s={width}x{height}:r={int(fps)}:d={dur_sec:.3f}",
            "-i",
            str(src_audio),
            "-vf",
            (
                f"subtitles={srt_rel}{fontsdir_opt}:force_style="
                f"'FontName={font_name},FontSize=28,PrimaryColour=&H00ECE6DC,OutlineColour=&H00101014,"
                "BackColour=&H800B0D12,Alignment=2,MarginV=54'"
            ),
            "-c:v",
            "libx264",
            "-preset",
            "ultrafast",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-ar",
            "48000",
            "-b:a",
            "192k",
            "-shortest",
            str(out_mp4),
        ]
        proc = subprocess.run(burn_cmd, cwd=str(work_dir), capture_output=True, text=True, check=False)
        if proc.returncode == 0 and out_mp4.is_file() and out_mp4.stat().st_size > 0:
            subtitle_mode = "burned_libass_srt"

    # Path 3: Embedded mov_text fallback when FFmpeg lacks libass
    if subtitle_mode is None:
        subtitle_mode = "embedded_mov_text_srt_fallback"
        fallback_cmd = [
            ffmpeg_bin,
            "-y",
            "-v",
            "error",
            "-f",
            "lavfi",
            "-i",
            f"color=c=#0b0d12:s={width}x{height}:r={int(fps)}:d={dur_sec:.3f}",
            "-i",
            str(src_audio),
            "-i",
            str(manifest["srt_path"]),
            "-c:v",
            "libx264",
            "-preset",
            "ultrafast",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-ar",
            "48000",
            "-b:a",
            "192k",
            "-c:s",
            "mov_text",
            "-shortest",
            str(out_mp4),
        ]
        subprocess.run(fallback_cmd, cwd=str(work_dir), check=True)

    return {
        "skill_version": SKILL_VERSION,
        "output_mp4_path": str(out_mp4),
        "srt_path": manifest["srt_path"],
        "json_manifest_path": manifest["json_path"],
        "alignment_mode": manifest["alignment_mode"],
        "duration_sec": round(dur_sec, 3),
        "resolution": f"{width}x{height}",
        "fps": int(fps),
        "subtitle_mode": subtitle_mode,
        "size_bytes": out_mp4.stat().st_size,
    }


def _otio_time_range(start_sec: float, duration_sec: float, fps: float) -> dict:
    """Build an OpenTimelineIO TimeRange.1 dictionary."""
    rate = float(fps)
    return {
        "OTIO_SCHEMA": "TimeRange.1",
        "start_time": {"OTIO_SCHEMA": "RationalTime.1", "rate": rate, "value": round(float(start_sec) * rate, 2)},
        "duration": {"OTIO_SCHEMA": "RationalTime.1", "rate": rate, "value": round(max(1.0, float(duration_sec) * rate), 2)},
    }


def _otio_audio_track(name: str, wav_path: str | None, dur_sec: float, fps: float) -> dict:
    """Build an OpenTimelineIO Audio Track.1 with ExternalReference.1 or Gap.1."""
    if wav_path and os.path.isfile(wav_path):
        abs_p = Path(wav_path).resolve()
        child = {
            "OTIO_SCHEMA": "Clip.1",
            "name": abs_p.stem,
            "media_reference": {
                "OTIO_SCHEMA": "ExternalReference.1",
                "target_url": abs_p.as_uri(),
                "available_range": _otio_time_range(0.0, dur_sec, fps),
            },
            "source_range": _otio_time_range(0.0, dur_sec, fps),
        }
    else:
        child = {"OTIO_SCHEMA": "Gap.1", "name": f"{name}_gap", "source_range": _otio_time_range(0.0, dur_sec, fps)}
    return {"OTIO_SCHEMA": "Track.1", "name": name, "kind": "Audio", "children": [child]}


def export_cineflow_and_remotion_timeline(
    mastered_wav_path: str,
    poem_text: str,
    dialect: str = "iraqi",
    bpm: float = None,
    genre: str = "latmiya",
    latmiya_style: str = "modern_studio",
    aspect_ratio: str = "16:9",
    fps: int = 24,
    stems_dir: str = None,
    output_dir: str = None,
    base_name: str = None,
    enable_neural_asr: bool = True,
    mock_asr_segments: list = None,
) -> dict:
    """Export CineFlow Profile-12 EDL, Remotion @remotion/captions JSON & 6-Track OpenTimelineIO (.otio) (NC122)."""
    if not mastered_wav_path or not os.path.isfile(mastered_wav_path):
        raise FileNotFoundError(f"Mastered audio file not found: {mastered_wav_path}")

    src_audio = Path(mastered_wav_path).resolve()
    out_root = Path(output_dir).resolve() if output_dir else (Path.cwd() / "scratch" / "cineflow_bridge").resolve()
    out_root.mkdir(parents=True, exist_ok=True)
    safe_base = re.sub(r"[^\w\-]+", "_", base_name or src_audio.stem).strip("_") or "hussaini_project"

    vocals_stem = None
    choir_stem = None
    latm_stem = None
    if stems_dir and os.path.isdir(stems_dir):
        s_root = Path(stems_dir)
        for cand in ("radood_lead.wav", "vocals.wav"):
            if (s_root / cand).is_file():
                vocals_stem = str((s_root / cand).resolve())
                break
        for cand in ("raddada_choir.wav", "choir.wav", "other.wav"):
            if (s_root / cand).is_file():
                choir_stem = str((s_root / cand).resolve())
                break
        for cand in ("drums.wav", "latm.wav"):
            if (s_root / cand).is_file():
                latm_stem = str((s_root / cand).resolve())
                break

    manifest = export_timed_lyrics_manifest(
        poem_text=poem_text,
        mastered_wav_path=str(src_audio),
        dialect=dialect,
        bpm=bpm,
        output_dir=str(out_root),
        base_name=f"{safe_base}_lyrics",
        vocals_stem_path=vocals_stem,
        enable_neural_asr=enable_neural_asr,
        mock_asr_segments=mock_asr_segments,
    )
    dur_sec = float(manifest["total_duration_sec"])
    cues = manifest["cues"]
    eff_fps = int(fps or 24)

    # 1. CineFlow Profile-12 (12_music_poetic_visuals) Shotlist EDL
    is_vertical = str(aspect_ratio).strip() == "9:16"
    safe_zone = (
        {"width": 1080, "height": 1920, "x_min": 90, "x_max": 930, "y_min": 240, "y_max": 1500}
        if is_vertical
        else {"width": 1920, "height": 1080, "x_min": 160, "x_max": 1760, "y_min": 90, "y_max": 940}
    )
    shots = []
    for cue in cues:
        t0, t1 = float(cue["start_sec"]), float(cue["end_sec"])
        sec = cue["section"]
        is_peak = sec in ("[Chorus]", "[Bridge]")
        shots.append(
            {
                "shot_id": f"shot_{cue['index']:03d}",
                "section": sec,
                "start_sec": round(t0, 3),
                "end_sec": round(t1, 3),
                "duration_sec": round(max(0.1, t1 - t0), 3),
                "speech_mode": "offscreen_narrator",
                "camera_motion": "slow_dolly_push_in_180deg" if is_peak else "locked_chiaroscuro_contemplative_frame",
                "lighting_kelvin": 3200,
                "vfx_without_cg": ["subtle_35mm_grain_10pct", "optical_halation_amber_rim" if is_peak else "soft_candle_haze"],
                "typography_policy": "rtl_harfbuzz_land_and_hold_zero_dark_box",
                "lyric_tashkeel": cue["text_tashkeel"],
            }
        )

    edl_doc = {
        "schema_version": "cineflow_02_shotlist_edl_v1",
        "skill_version": SKILL_VERSION,
        "profile_id": "12_music_poetic_visuals",
        "genre": genre,
        "latmiya_style": latmiya_style,
        "dialect": dialect,
        "bpm": float(bpm) if bpm else None,
        "aspect_ratio": "9:16" if is_vertical else "16:9",
        "fps": eff_fps,
        "shutter_angle_deg": 180,
        "color_space": "Rec.709",
        "palette_60_30_10": ["#0B0D12", "#D8C5A0", "#8B1E24"],
        "safe_zone_pixels": safe_zone,
        "speech_mode": "offscreen_narrator",
        "alignment_mode": manifest["alignment_mode"],
        "total_duration_sec": round(dur_sec, 3),
        "audio_master_read_only": str(src_audio),
        "shots": shots,
    }
    edl_path = out_root / f"{safe_base}_cineflow_02_shotlist_edl.json"
    edl_path.write_text(json.dumps(edl_doc, ensure_ascii=False, indent=2), encoding="utf-8")

    # 2. Remotion @remotion/captions JSON (zero Presentation Forms)
    remotion_captions = []
    for cue in cues:
        for wc in cue.get("word_cues") or []:
            assert_zero_arabic_presentation_forms(wc["word"])
            s_ms = int(round(float(wc["start_sec"]) * 1000.0))
            e_ms = max(s_ms + 20, int(round(float(wc["end_sec"]) * 1000.0)))
            remotion_captions.append(
                {
                    "text": wc["word"],
                    "startMs": s_ms,
                    "endMs": e_ms,
                    "timestampMs": s_ms,
                    "confidence": 0.92 if manifest["alignment_mode"] == "neural_whisper_melisma_locked" else 0.78,
                }
            )
    remotion_path = out_root / f"{safe_base}_remotion_captions.json"
    remotion_path.write_text(json.dumps(remotion_captions, ensure_ascii=False, indent=2), encoding="utf-8")

    # 3. 6-Track OpenTimelineIO (.otio) Timeline (V1..V3 + A1..A3)
    v1_clips = []
    v3_titles = []
    for shot in shots:
        s_dur = max(0.1, float(shot["duration_sec"]))
        v1_clips.append(
            {
                "OTIO_SCHEMA": "Clip.1",
                "name": f"{shot['shot_id']}_{shot['section'].strip('[]')}",
                "metadata": {"camera_motion": shot["camera_motion"], "lighting_kelvin": shot["lighting_kelvin"]},
                "source_range": _otio_time_range(0.0, s_dur, eff_fps),
            }
        )
        v3_titles.append(
            {
                "OTIO_SCHEMA": "Clip.1",
                "name": f"Title_{shot['shot_id']}",
                "metadata": {"rtl": True, "tashkeel_text": shot["lyric_tashkeel"], "harfbuzz_required": True},
                "source_range": _otio_time_range(0.0, s_dur, eff_fps),
            }
        )

    v2_vfx = [
        {
            "OTIO_SCHEMA": "Clip.1",
            "name": "VFX_Without_CG_35mm_Grain_And_Halation",
            "metadata": {"blend_mode": "soft_light_rgb", "grain_pct": 10.0, "color_space": "Rec.709"},
            "source_range": _otio_time_range(0.0, dur_sec, eff_fps),
        }
    ]

    otio_doc = {
        "OTIO_SCHEMA": "Timeline.1",
        "name": f"{safe_base}_Hussaini_V85_6Track",
        "global_start_time": {"OTIO_SCHEMA": "RationalTime.1", "rate": float(eff_fps), "value": 0.0},
        "metadata": {
            "skill_version": SKILL_VERSION,
            "profile_id": "12_music_poetic_visuals",
            "aspect_ratio": edl_doc["aspect_ratio"],
            "alignment_mode": manifest["alignment_mode"],
        },
        "tracks": {
            "OTIO_SCHEMA": "Stack.1",
            "name": "tracks",
            "children": [
                {"OTIO_SCHEMA": "Track.1", "name": "V1_Visual_Plates", "kind": "Video", "children": v1_clips},
                {"OTIO_SCHEMA": "Track.1", "name": "V2_Atmospheric_Overlays", "kind": "Video", "children": v2_vfx},
                {"OTIO_SCHEMA": "Track.1", "name": "V3_Arabic_HarfBuzz_Titles", "kind": "Video", "children": v3_titles},
                _otio_audio_track("A1_Radood_Lead_Or_Master", vocals_stem or str(src_audio), dur_sec, eff_fps),
                _otio_audio_track("A2_Raddada_Choir_And_Bed", choir_stem, dur_sec, eff_fps),
                _otio_audio_track("A3_Latm_Percussion", latm_stem, dur_sec, eff_fps),
            ],
        },
    }
    otio_path = out_root / f"{safe_base}_timeline_6track.otio"
    otio_path.write_text(json.dumps(otio_doc, ensure_ascii=False, indent=2), encoding="utf-8")

    return {
        "skill_version": SKILL_VERSION,
        "profile_id": "12_music_poetic_visuals",
        "alignment_mode": manifest["alignment_mode"],
        "total_duration_sec": round(dur_sec, 3),
        "fps": eff_fps,
        "aspect_ratio": edl_doc["aspect_ratio"],
        "cineflow_edl_path": str(edl_path),
        "remotion_captions_path": str(remotion_path),
        "otio_6track_path": str(otio_path),
        "srt_path": manifest["srt_path"],
        "timed_manifest_path": manifest["json_path"],
        "shots_count": len(shots),
        "remotion_word_count": len(remotion_captions),
        "otio_tracks_count": 6,
    }


__all__ = [
    "_format_srt_timestamp",
    "_probe_wav_duration_for_lyrics",
    "assert_zero_arabic_presentation_forms",
    "export_cineflow_and_remotion_timeline",
    "export_timed_lyrics_manifest",
    "render_lyric_preview_video",
]
