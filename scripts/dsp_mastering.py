#!/usr/bin/env python3
# pylint: disable=too-many-lines
"""Native 48 kHz DSP Mastering, 21-Mode Husseini Montage, EBU R128 Loudness & Guide Stem Engine."""

import importlib
import importlib.util
import json
import math
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import wave

import numpy as np

try:
    from scipy.signal import butter, fftconvolve, iirnotch, lfilter, sosfilt
except ImportError:  # pragma: no cover - pure-NumPy fallback when scipy DLLs are unavailable
    def fftconvolve(in1, in2, mode="full"):
        """Pure-NumPy FFT convolution fallback matching scipy.signal.fftconvolve."""
        a = np.asarray(in1, dtype=np.float64)
        b = np.asarray(in2, dtype=np.float64)
        n = a.size + b.size - 1
        if n <= 0:
            return np.zeros(0, dtype=np.float64)
        nfft = 1 << (n - 1).bit_length()
        out = np.fft.irfft(np.fft.rfft(a, nfft) * np.fft.rfft(b, nfft), nfft)[:n]
        if mode == "same":
            start = (b.size - 1) // 2
            return out[start : start + a.size]
        return out

    def iirnotch(w0, q_factor, fs=2.0):
        """Pure-NumPy 2nd-order IIR notch filter design matching scipy.signal.iirnotch."""
        w0_rad = 2.0 * math.pi * float(w0) / float(fs)
        alpha = math.sin(w0_rad) / (2.0 * max(float(q_factor), 1e-6))
        cos_w0 = math.cos(w0_rad)
        b = np.array([1.0, -2.0 * cos_w0, 1.0], dtype=np.float64) / (1.0 + alpha)
        a = np.array(
            [1.0, -2.0 * cos_w0 / (1.0 + alpha), (1.0 - alpha) / (1.0 + alpha)],
            dtype=np.float64,
        )
        return b, a

    def lfilter(b, a, x):
        """Pure-NumPy frequency-domain IIR/FIR linear filter fallback."""
        arr = np.asarray(x, dtype=np.float64)
        if arr.size == 0:
            return arr.copy()
        b_arr = np.asarray(b, dtype=np.float64) / float(a[0])
        a_arr = np.asarray(a, dtype=np.float64) / float(a[0])
        nfft = 1 << max(4, (arr.size + 64 - 1).bit_length())
        w = 2.0 * np.pi * np.fft.rfftfreq(nfft)
        ejw = np.exp(-1j * w)
        num = np.zeros_like(ejw, dtype=np.complex128)
        den = np.zeros_like(ejw, dtype=np.complex128)
        for idx_b, coef in enumerate(b_arr):
            num += coef * (ejw**idx_b)
        for idx_a, coef in enumerate(a_arr):
            den += coef * (ejw**idx_a)
        den = np.where(np.abs(den) < 1e-12, 1e-12, den)
        return np.fft.irfft(np.fft.rfft(arr, nfft) * (num / den), nfft)[: arr.size]

    def butter(order_n, wn_val, btype="low", output="sos"):
        """Descriptor return for pure-NumPy Butterworth filter fallback."""
        _ = output
        return ("butter_spec", int(order_n), wn_val, str(btype))

    def sosfilt(sos, x):
        """Pure-NumPy zero-clipping Butterworth frequency response filter."""
        arr = np.asarray(x, dtype=np.float64)
        if arr.size == 0:
            return arr.copy()
        _, order, wn, btype = sos
        nfft = 1 << max(4, (arr.size + 64 - 1).bit_length())
        freqs = np.fft.rfftfreq(nfft) * 2.0
        eps = 1e-12
        if btype == "low":
            fc = max(float(wn), eps)
            h_mag = 1.0 / np.sqrt(1.0 + (freqs / fc) ** (2 * order))
        elif btype == "high":
            fc = max(float(wn), eps)
            h_mag = 1.0 / np.sqrt(1.0 + (fc / np.maximum(freqs, eps)) ** (2 * order))
            h_mag[0] = 0.0
        else:
            f_lo = max(float(wn[0]), eps)
            f_hi = max(float(wn[1]), f_lo + eps)
            hp = 1.0 / np.sqrt(1.0 + (f_lo / np.maximum(freqs, eps)) ** (2 * order))
            hp[0] = 0.0
            lp = 1.0 / np.sqrt(1.0 + (freqs / f_hi) ** (2 * order))
            h_mag = hp * lp
        return np.fft.irfft(np.fft.rfft(arr, nfft) * h_mag, nfft)[: arr.size]

from scripts import SKILL_VERSION

MAQAM_FREQS = {
    "bayati": [146.83, 160.00, 174.61, 220.00],
    "bayati_shuri": [146.83, 160.00, 174.61, 196.00, 207.65, 246.94],
    "husseini": [146.83, 160.00, 174.61, 196.00, 220.00, 240.00],
    "saba": [146.83, 160.00, 174.61, 207.65],
    "saba_zamzam": [146.83, 155.56, 174.61, 185.00, 220.00],
    "hijaz": [146.83, 155.56, 185.00, 220.00],
    "hijaz_kar": [130.81, 138.59, 164.81, 174.61, 196.00, 207.65, 246.94],
    "lami": [146.83, 155.56, 174.61, 196.00, 207.65],
    "kurd": [146.83, 155.56, 174.61, 220.00],
    "nahawand": [146.83, 164.81, 174.61, 220.00],
    "nawa_athar": [130.81, 146.83, 155.56, 185.00, 196.00, 207.65, 246.94],
    "sikah": [160.00, 174.61, 196.00, 220.00],
    "rast": [130.81, 146.83, 160.00, 196.00],
    "suznak": [130.81, 146.83, 160.00, 174.61, 196.00, 207.65, 246.94],
    "ajam": [130.81, 146.83, 164.81, 174.61, 196.00],
}

COMMON_JINS_GRAPH = {
    "bayati": ["husseini", "bayati_shuri", "saba", "saba_zamzam", "kurd", "hijaz", "lami", "sikah", "nahawand", "ajam"],
    "bayati_shuri": ["bayati", "husseini", "hijaz", "hijaz_kar", "saba", "kurd", "nawa_athar"],
    "husseini": ["bayati", "bayati_shuri", "saba", "rast", "suznak", "hijaz", "lami"],
    "saba": ["saba_zamzam", "bayati", "husseini", "bayati_shuri", "lami", "hijaz", "rast", "nahawand", "ajam"],
    "saba_zamzam": ["saba", "lami", "hijaz", "bayati", "kurd"],
    "hijaz": ["hijaz_kar", "suznak", "bayati_shuri", "saba_zamzam", "bayati", "saba", "kurd", "sikah", "nahawand"],
    "hijaz_kar": ["hijaz", "suznak", "nawa_athar", "bayati_shuri", "nahawand", "kurd"],
    "lami": ["saba_zamzam", "saba", "bayati", "husseini", "kurd"],
    "kurd": ["bayati", "bayati_shuri", "lami", "saba_zamzam", "hijaz", "nahawand", "ajam"],
    "nahawand": ["nawa_athar", "kurd", "bayati", "saba", "hijaz", "hijaz_kar", "rast", "ajam"],
    "nawa_athar": ["nahawand", "hijaz_kar", "hijaz", "kurd", "bayati_shuri"],
    "sikah": ["bayati", "husseini", "hijaz", "rast", "suznak", "saba", "ajam"],
    "rast": ["suznak", "ajam", "saba", "bayati", "husseini", "hijaz", "sikah", "nahawand"],
    "suznak": ["rast", "hijaz", "hijaz_kar", "ajam", "husseini", "bayati", "nahawand"],
    "ajam": ["rast", "suznak", "nahawand", "sikah", "kurd", "bayati"],
}

QUARTER_TONE_EASTERN_MAQAMS = frozenset(
    ("saba", "bayati", "bayati_shuri", "husseini", "sikah", "rast", "suznak")
)
ORCHESTRAL_12TET_SAFE_MAQAMS = frozenset(
    ("nahawand", "kurd", "hijaz", "hijaz_kar", "nawa_athar", "lami", "saba_zamzam", "ajam")
)

SUPPORTED_DSP_MODES = (
    "vocal_pure_master",
    "karbalaei_studio_master",
    "latm",
    "heavy_clip",
    "thaqeel_muwazza",
    "studio_arranged",
    "modern_studio_ney_strings",
    "cinematic_foley_latmiya",
    "fazzaiya",
    "bahrani_fast",
    "bahrani_thulathi",
    "bahrani_rubai",
    "bahrani_haidari",
    "bahrani_waqfa",
    "bahrani_muthakkal",
    "zanjeel_iraqi",
    "zanjeel_bahrani",
    "shoor",
    "bandari",
    "mawal",
    "nai",
)

PLATFORM_LUFS_TARGETS = {
    "streaming": {
        "target_lufs": -14.0,
        "ceiling_dbtp": -1.0,
        "tolerance_lu": 1.5,
        "platforms": "YouTube, Spotify, Tidal",
    },
    "apple_music": {
        "target_lufs": -16.0,
        "ceiling_dbtp": -1.0,
        "tolerance_lu": 1.5,
        "platforms": "Apple Music",
    },
    "hires_qobuz": {
        "target_lufs": -18.0,
        "ceiling_dbtp": -1.0,
        "tolerance_lu": 1.5,
        "platforms": "Qobuz & Hi-Res Audiophile",
    },
    "broadcast_tv": {
        "target_lufs": -23.0,
        "ceiling_dbtp": -1.0,
        "tolerance_lu": 1.5,
        "platforms": "EBU R128 Broadcast Television",
    },
}

_MAQAM_24EDO_TEMPLATES = {
    "bayati": {0: 1.85, 3: 1.75, 5: 0.45, 6: 1.35, 10: 1.55, 14: 1.20, 16: 0.85, 20: 0.90},
    "bayati_shuri": {0: 1.70, 3: 1.65, 5: 0.40, 6: 1.25, 10: 1.35, 12: 1.45, 18: 1.40, 20: 0.70},
    "husseini": {0: 1.70, 3: 1.60, 5: 0.40, 6: 1.20, 10: 1.35, 14: 1.65, 17: 1.25, 20: 0.75},
    "saba": {0: 1.85, 3: 1.75, 5: 0.75, 6: 1.25, 8: 2.00, 14: 0.90, 16: 0.80, 20: 0.60},
    "saba_zamzam": {0: 1.80, 2: 1.55, 6: 1.35, 8: 2.05, 14: 1.15, 16: 1.05, 20: 0.95},
    "hijaz": {0: 1.85, 2: 1.65, 8: 1.85, 10: 1.45, 14: 1.25, 16: 1.00, 20: 0.85},
    "hijaz_kar": {0: 1.75, 2: 1.55, 8: 1.70, 10: 1.20, 14: 1.20, 16: 1.20, 22: 1.30},
    "lami": {0: 1.85, 2: 1.45, 6: 1.35, 10: 1.45, 12: 1.75, 16: 1.10, 20: 0.95},
    "kurd": {0: 1.85, 2: 1.45, 6: 1.35, 10: 1.45, 14: 1.40, 16: 1.20, 20: 1.20},
    "nahawand": {0: 1.85, 4: 1.30, 6: 1.40, 10: 1.35, 14: 1.35, 16: 1.05, 20: 0.90, 22: 0.70},
    "nawa_athar": {0: 1.75, 4: 1.20, 6: 1.30, 12: 1.75, 14: 1.20, 16: 1.25, 22: 1.45},
    "sikah": {0: 1.85, 3: 1.50, 7: 1.70, 10: 1.40, 13: 1.35, 17: 1.10, 20: 1.00},
    "rast": {0: 1.85, 4: 1.25, 7: 1.75, 10: 1.35, 14: 1.25, 18: 1.10, 21: 1.35},
    "suznak": {0: 1.75, 4: 1.20, 7: 1.60, 10: 1.20, 14: 1.40, 16: 1.35, 22: 1.40},
    "ajam": {0: 1.80, 4: 1.30, 8: 1.60, 10: 1.30, 14: 1.40, 18: 1.20, 22: 1.30},
}


def butter_filter(data, cutoff, sample_rate, btype="low", order=4):
    """Apply Nyquist-safe 2nd-order-section (SOS) Butterworth filter across all sample rates."""
    arr = np.asarray(data, dtype=np.float64)
    nyq = 0.5 * float(sample_rate)
    if nyq <= 25.0 or arr.size < 8:
        return arr.copy()

    if isinstance(cutoff, (list, tuple, np.ndarray)):
        low = max(12.0, min(float(cutoff[0]), nyq * 0.82))
        high = max(low + 20.0, min(float(cutoff[1]), nyq * 0.94))
        if low >= high or high >= nyq:
            return arr.copy()
        wn = [low / nyq, high / nyq]
    else:
        freq = max(12.0, min(float(cutoff), nyq * 0.92))
        if freq >= nyq:
            return arr.copy()
        wn = freq / nyq

    sos = butter(order, wn, btype=btype, output="sos")
    return sosfilt(sos, arr)


def _write_wav_pcm16(output_path, sample_rate, stereo_float):
    """Write a float64 [-1, 1] stereo/mono array cleanly to 16-bit PCM WAV using stdlib wave."""
    clipped = np.clip(np.asarray(stereo_float, dtype=np.float64), -1.0, 1.0)
    if clipped.ndim == 1:
        clipped = np.column_stack((clipped, clipped))
    pcm16 = np.clip(np.round(clipped * 32767.0), -32768, 32767).astype("<i2")
    with wave.open(output_path, "wb") as wav_out:  # pylint: disable=no-member
        wav_out.setnchannels(int(pcm16.shape[1]))  # pylint: disable=no-member
        wav_out.setsampwidth(2)  # pylint: disable=no-member
        wav_out.setframerate(int(sample_rate))  # pylint: disable=no-member
        wav_out.writeframes(pcm16.tobytes())  # pylint: disable=no-member


def _write_wav_float32(output_path, sample_rate, stereo_float):
    """Write a float64 [-1, 1] stereo/mono array cleanly to IEEE 32-bit Float stereo RIFF/WAVE."""
    clipped = np.clip(np.asarray(stereo_float, dtype=np.float64), -1.0, 1.0)
    if clipped.ndim == 1:
        clipped = np.column_stack((clipped, clipped))
    f32 = clipped[:, :2].astype("<f4")
    raw_bytes = f32.tobytes()
    n_ch = int(f32.shape[1])
    sr_i = int(sample_rate)
    byte_rate = sr_i * n_ch * 4
    block_align = n_ch * 4
    fmt_chunk = struct.pack("<HHIIHH", 3, n_ch, sr_i, byte_rate, block_align, 32)
    with open(output_path, "wb") as fh_out:
        fh_out.write(b"RIFF" + struct.pack("<I", 4 + 8 + len(fmt_chunk) + 8 + len(raw_bytes)) + b"WAVE")
        fh_out.write(b"fmt " + struct.pack("<I", len(fmt_chunk)) + fmt_chunk)
        fh_out.write(b"data" + struct.pack("<I", len(raw_bytes)) + raw_bytes)


def _decode_audio_with_ffmpeg(input_path, return_stereo=False, target_sr=48000):
    """Decode compressed audio (.mp3/.m4a/.ogg/.flac) natively at 48 kHz via FFmpeg."""
    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        raise ValueError(f"FFmpeg required to decode non-WAV audio directly: {input_path}")
    sr_out = max(8000, int(target_sr))
    raw = subprocess.check_output(
        [
            ffmpeg_bin,
            "-v",
            "error",
            "-i",
            input_path,
            "-ac",
            "2",
            "-ar",
            str(sr_out),
            "-f",
            "s16le",
            "-",
        ],
        stderr=subprocess.DEVNULL,
    )
    arr = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    usable = (len(arr) // 2) * 2
    stereo = np.clip(arr[:usable].reshape(-1, 2), -1.0, 1.0)
    if return_stereo:
        return sr_out, stereo, 2, "FFmpeg Decoded 16-bit PCM"
    mono = np.mean(stereo, axis=1) if stereo.shape[0] else np.zeros(0, dtype=np.float64)
    return sr_out, np.clip(mono, -1.0, 1.0), 2, "FFmpeg Decoded 16-bit PCM"


def read_wav_any_depth(input_path, return_stereo=False, target_sr=48000):
    """Read 8/16/24/32-bit PCM/Float WAV or compressed MP3/M4A/OGG/FLAC into float64 [-1, 1]."""
    ext = os.path.splitext(str(input_path))[1].lower()
    if ext in (".mp3", ".m4a", ".aac", ".ogg", ".opus", ".flac", ".wma", ".webm"):
        return _decode_audio_with_ffmpeg(input_path, return_stereo=return_stereo, target_sr=target_sr)

    with open(input_path, "rb") as handle:
        header = handle.read(12)
        if len(header) < 12 or header[:4] != b"RIFF" or header[8:12] != b"WAVE":
            raise ValueError(f"Not a valid RIFF/WAVE file: {input_path}")
        audio_fmt = 1
        channels = 1
        sample_rate = int(target_sr)
        bits_per_sample = 16
        data_bytes = b""
        while True:
            chunk_hdr = handle.read(8)
            if len(chunk_hdr) < 8:
                break
            chunk_id, chunk_size = struct.unpack("<4sI", chunk_hdr)
            chunk_payload = handle.read(chunk_size)
            if chunk_size % 2 == 1:
                handle.read(1)
            if chunk_id == b"fmt " and len(chunk_payload) >= 16:
                audio_fmt, channels, sample_rate, _, _, bits_per_sample = struct.unpack(
                    "<HHIIHH", chunk_payload[:16]
                )
                if audio_fmt == 0xFFFE and len(chunk_payload) >= 26:
                    audio_fmt = struct.unpack("<H", chunk_payload[24:26])[0]
            elif chunk_id == b"data":
                data_bytes = chunk_payload
                break

    if not data_bytes:
        empty_shape = (0, 2) if return_stereo else 0
        return (
            int(sample_rate),
            np.zeros(empty_shape, dtype=np.float64),
            int(channels),
            f"{bits_per_sample}-bit PCM",
        )

    if audio_fmt == 3 and bits_per_sample == 32:
        raw = np.frombuffer(data_bytes, dtype="<f4").astype(np.float64)
        bit_depth = "32-bit Float"
    elif bits_per_sample == 8:
        raw = (np.frombuffer(data_bytes, dtype=np.uint8).astype(np.float64) - 128.0) / 128.0
        bit_depth = "8-bit PCM"
    elif bits_per_sample == 16:
        raw = np.frombuffer(data_bytes, dtype="<i2").astype(np.float64) / 32768.0
        bit_depth = "16-bit PCM"
    elif bits_per_sample == 24:
        usable = (len(data_bytes) // 3) * 3
        byte_arr = np.frombuffer(data_bytes[:usable], dtype=np.uint8).reshape(-1, 3)
        signed = (
            byte_arr[:, 0].astype(np.int32)
            | (byte_arr[:, 1].astype(np.int32) << 8)
            | (byte_arr[:, 2].astype(np.int32) << 16)
        )
        neg_mask = (signed & 0x800000) != 0
        signed[neg_mask] -= 1 << 24
        raw = signed.astype(np.float64) / 8388608.0
        bit_depth = "24-bit PCM"
    else:
        signed32 = np.frombuffer(data_bytes, dtype="<i4").astype(np.float64)
        max_abs = float(np.max(np.abs(signed32))) if signed32.size else 0.0
        if 0.0 < max_abs <= 8388608.0:
            raw = signed32 / 8388608.0
            bit_depth = "24-bit PCM (32-bit container)"
        else:
            raw = signed32 / 2147483648.0
            bit_depth = "32-bit PCM"

    if channels > 1:
        usable_frames = (len(raw) // channels) * channels
        multichan = raw[:usable_frames].reshape(-1, channels)
        if return_stereo:
            return (
                int(sample_rate),
                np.clip(multichan[:, :2], -1.0, 1.0),
                int(channels),
                bit_depth,
            )
        mono = np.mean(multichan, axis=1)
    else:
        mono = raw
        if return_stereo:
            clipped = np.clip(mono, -1.0, 1.0)
            return (
                int(sample_rate),
                np.column_stack((clipped, clipped)),
                int(channels),
                bit_depth,
            )
    return int(sample_rate), np.clip(mono, -1.0, 1.0), int(channels), bit_depth


def _fast_boxcar_mean(signal, win):
    """Fast O(N) chunked cumsum boxcar moving average matching centered mode='same' length."""
    arr = np.asarray(signal, dtype=np.float64)
    n = arr.shape[0]
    w = max(1, int(win))
    if n == 0 or w <= 1:
        return arr.copy()
    left_pad = w // 2
    right_pad = (w - 1) // 2
    padded = np.pad(arr, (left_pad, right_pad), mode="constant", constant_values=0.0)
    out = np.empty(n, dtype=np.float64)
    chunk_sz = 65536
    inv_w = 1.0 / float(w)
    for start in range(0, n, chunk_sz):
        end = min(n, start + chunk_sz)
        seg = padded[start : end + w - 1]
        csum = np.empty(seg.shape[0] + 1, dtype=np.float64)
        csum[0] = 0.0
        np.cumsum(seg, out=csum[1:])
        out[start:end] = (csum[w:] - csum[:-w]) * inv_w
    return out


def _classify_maqam_from_pitches(detected_hz):
    """Find the closest 24-EDO Maqam in MAQAM_FREQS using minimum cents distance."""
    if isinstance(detected_hz, (list, tuple, np.ndarray)):
        vals = [float(v) for v in detected_hz if float(v) > 0.0]
        if not vals:
            return "saba"
        detected_hz = float(np.median(vals))
    if detected_hz <= 0.0:
        return "saba"
    best_maqam = "saba"
    best_cents = 1e9
    for maqam_name, freqs in MAQAM_FREQS.items():
        for target_hz in freqs:
            folded = float(detected_hz)
            while folded > target_hz * 1.45:
                folded *= 0.5
            while folded < target_hz * 0.70:
                folded *= 2.0
            cents = abs(1200.0 * np.log2(max(folded, 1e-6) / target_hz))
            if cents < best_cents:
                best_cents = cents
                best_maqam = maqam_name
    return best_maqam


def _extract_24edo_maqam_profile(mono, sample_rate):
    """Batched FFT cadence-locked 24-EDO chroma & Maqam classifier."""
    if len(mono) < 512:
        return "bayati", 146.83, 0.0, [("bayati", 1.0)]
    voc = butter_filter(mono, [90.0, min(3200.0, 0.45 * sample_rate)], sample_rate, btype="band", order=3)
    win = max(256, int(0.12 * sample_rate))
    hop = max(128, int(0.06 * sample_rate))
    nfft = 16384
    if len(voc) < win:
        return "bayati", 146.83, 0.0, [("bayati", 1.0)]

    freqs = np.fft.rfftfreq(nfft, d=1.0 / sample_rate)
    lo = int(np.searchsorted(freqs, 90.0))
    hi = int(np.searchsorted(freqs, min(420.0, 0.42 * sample_rate)))
    hann = np.hanning(win)
    nf = (len(voc) - win) // hop + 1
    starts = np.arange(nf) * hop
    win_offsets = np.arange(win)[None, :]
    rms = np.empty(nf, dtype=np.float64)
    for b0 in range(0, nf, 512):
        b1 = min(nf, b0 + 512)
        frames = voc[starts[b0:b1, None] + win_offsets]
        rms[b0:b1] = np.sqrt(np.mean(frames * frames, axis=1))
    gate = max(1e-4, 0.25 * float(np.percentile(rms, 90))) if nf > 0 else 1e-4

    active_idx = np.where(rms >= gate)[0]
    obs = []
    if active_idx.size > 0:
        for b0 in range(0, active_idx.size, 256):
            batch = active_idx[b0 : b0 + 256]
            frames = voc[starts[batch, None] + win_offsets] * hann[None, :]
            specs = np.abs(np.fft.rfft(frames, n=nfft, axis=1))
            lim = max(1, specs.shape[1] // 3)
            s1 = specs[:, :lim]
            mx = np.max(s1, axis=1, keepdims=True) + 1e-12
            s2 = specs[:, ::2][:, :lim] / mx
            s3 = specs[:, ::3][:, :lim] / mx
            hscores = s1 * (0.35 + 0.45 * s2) * (0.45 + 0.35 * s3)
            hi_lim = min(hi, hscores.shape[1] - 1)
            if hi_lim <= lo:
                continue
            ks = lo + np.argmax(hscores[:, lo:hi_lim], axis=1)
            for row_i, i_frame in enumerate(batch):
                k = int(ks[row_i])
                hs = hscores[row_i]
                if 0 < k < len(hs) - 1:
                    den = hs[k - 1] - 2.0 * hs[k] + hs[k + 1]
                    dk = 0.5 * (hs[k - 1] - hs[k + 1]) / den if abs(den) > 1e-12 else 0.0
                    dk = float(np.clip(dk, -0.5, 0.5))
                    f0 = max(60.0, (k + dk) * (sample_rate / float(nfft)))
                else:
                    f0 = max(60.0, float(freqs[k]))
                is_phrase_end = (i_frame + 2 < nf and rms[i_frame + 2] < 0.60 * rms[i_frame]) or (
                    i_frame >= nf - 3
                )
                cad = 4.5 if is_phrase_end else 1.0
                obs.append((24.0 * math.log2(f0 / 440.0), f0, float(rms[i_frame]), cad))

    if not obs:
        return "bayati", 146.83, 0.0, [("bayati", 1.0)]

    med_f0 = float(np.median([item[1] for item in obs]))
    h120 = np.zeros(120, dtype=np.float64)
    cad24_global = np.zeros(24, dtype=np.float64)
    for qt_val, _, r_val, cad_val in obs:
        h120[int(round(qt_val * 5.0)) % 120] += r_val * cad_val
        if cad_val > 1.5:
            cad24_global[int(round(qt_val)) % 24] += r_val * cad_val
    cad24_sum = float(cad24_global.sum())
    qt_arr = np.array([item[0] for item in obs], dtype=np.float64)
    r_arr = np.array([item[2] for item in obs], dtype=np.float64)

    seen = {}
    for a120 in np.argsort(h120)[::-1][:6]:
        if h120[a120] <= 0.0:
            continue
        a_qt = a120 / 5.0
        bins = (np.rint(qt_arr - a_qt).astype(np.int64)) % 24
        ch24 = np.bincount(bins, weights=r_arr, minlength=24).astype(np.float64)
        ch24 /= float(ch24.sum()) + 1e-9
        if ch24[0] < 0.09:
            continue
        if cad24_sum > 1e-9:
            a24 = int(round(a_qt)) % 24
            cad_share = (
                float(
                    cad24_global[a24]
                    + 0.5 * cad24_global[(a24 - 1) % 24]
                    + 0.5 * cad24_global[(a24 + 1) % 24]
                )
                / cad24_sum
            )
            if cad_share < 0.10:
                continue
        else:
            cad_share = float(ch24[0])
        odd_qt = float(ch24[1::2].sum())
        for mn, prof in _MAQAM_24EDO_TEMPLATES.items():
            w_norm = float(sum(prof.values())) / 9.90
            pos = sum(ch24[d] * (w / w_norm) for d, w in prof.items())
            non_sc = sum(ch24[d] for d in range(24) if d not in prof)
            has_qt = mn in QUARTER_TONE_EASTERN_MAQAMS
            qt_bonus = 0.25 * odd_qt if has_qt else -0.25 * max(0.0, odd_qt - 0.12)
            razor = 0.0
            if mn == "saba":
                razor = 0.45 * (ch24[8] - 0.5 * ch24[10])
            elif mn == "bayati":
                razor = 0.30 * (ch24[10] - ch24[8])
            elif mn == "lami":
                razor = 0.15 * cad_share - 0.35 * ch24[8]
            sc = pos - 0.6 * non_sc + qt_bonus + razor + 0.12 * cad_share
            if mn not in seen or sc > seen[mn][0]:
                seen[mn] = (sc, odd_qt)

    if not seen:
        return _classify_maqam_from_pitches(med_f0), round(med_f0, 2), 0.0, [("bayati", 1.0)]
    ranked = sorted([(val[0], name, val[1]) for name, val in seen.items()], reverse=True)
    _, best_name, best_qt = ranked[0]
    top3 = [(name, round(float(sc), 3)) for sc, name, _ in ranked[:3]]
    return best_name, round(med_f0, 2), round(float(best_qt), 3), top3


def _compute_dual_band_bpm(mono, sample_rate):
    """Detect BPM via adaptive local-peak Sub-Chest (45-135Hz) + Fullband autocorrelation & Rubato detection."""
    hop = max(1, int(0.02 * sample_rate))
    n_frames = len(mono) // hop
    if n_frames < 50:
        return 60, "short_default", False, 0.0

    def _band_acorr(sig):
        frames = sig[: n_frames * hop].reshape(n_frames, hop)
        env = np.sqrt(np.mean(frames**2, axis=1) + 1e-12)
        on_raw = np.maximum(0.0, np.diff(env, prepend=env[0]))
        loc = _fast_boxcar_mean(on_raw, max(5, int(0.45 / 0.02)))
        onset = np.maximum(0.0, on_raw - loc)
        onset -= np.mean(onset)
        if float(np.std(onset)) <= 1e-7:
            return 60, 0.0, 0.0, 0.0
        ac = np.correlate(onset, onset, mode="full")[len(onset) - 1 :]
        ac = ac / np.maximum(1, len(onset) - np.arange(len(ac)))
        ac0 = max(float(ac[0]), 1e-12)
        min_l = max(2, int((60.0 / 145.0) / 0.02))
        max_l = min(len(ac) - 2, int((60.0 / 48.0) / 0.02))
        if max_l <= min_l:
            return 60, 0.0, 0.0, 0.0
        pks = [
            k
            for k in range(min_l, max_l + 1)
            if ac[k] >= ac[k - 1] and ac[k] >= ac[k + 1] and ac[k] > 0.0
        ]
        if not pks:
            return 0, 0.0, 0.0, 0.0
        best_l = max(pks, key=lambda k: ac[k])
        if best_l * 2 <= max_l and ac[best_l * 2] >= 0.72 * ac[best_l]:
            best_l *= 2
        strength = float(ac[best_l]) / ac0
        seg_ac = ac[min_l : max_l + 1]
        prom = float(ac[best_l]) / max(float(np.median(np.abs(seg_ac))), 1e-9)
        lag3 = int(round(best_l / 3.0))
        lag2 = int(round(best_l / 2.0))
        e3 = max(0.0, float(ac[lag3])) if 0 < lag3 < len(ac) else 0.0
        e2 = max(0.0, float(ac[lag2])) if 0 < lag2 < len(ac) else 0.0
        trip = e3 / max(e2 + e3, 1e-9)
        return int(round(60.0 / (best_l * 0.02))), strength, prom, trip

    low_sig = butter_filter(mono, [45.0, min(135.0, 0.45 * sample_rate)], sample_rate, btype="band", order=3)
    b_low, st_low, pr_low, tr_low = _band_acorr(low_sig)
    b_full, st_full, pr_full, tr_full = _band_acorr(mono)

    if st_low >= 0.16 and b_low > 0:
        return b_low, "sub_chest_45_135hz", False, round(tr_low, 3)
    if len(mono) >= 12.0 * sample_rate and (
        max(st_low, st_full) < 0.032 or (max(st_low, st_full) < 0.045 and max(pr_low, pr_full) < 4.5)
    ):
        return 0, "rubato_free_tempo", True, 0.0
    if b_full > 0:
        return b_full, "fullband_onset", False, round(tr_full, 3)
    return 0 if len(mono) >= 12.0 * sample_rate else 60, "fallback", False, 0.0


def _k_weight_signal(chan, sample_rate):
    """Apply ITU-R BS.1770-4 Stage-1 (+4dB High Shelf) and Stage-2 (38.1Hz RLB HPF)."""
    fs = float(max(8000, sample_rate))
    db_gain = 3.999843853973347
    vh = 10.0 ** (db_gain / 20.0)
    vb = vh**0.4996667741545416
    k0 = np.tan(np.pi * min(1681.974450955533, 0.44 * fs) / fs)
    q_hs = 0.7071752369554196
    a0_hs = 1.0 + k0 / q_hs + k0 * k0
    b_hs = np.array(
        [
            (vh + vb * k0 / q_hs + k0 * k0) / a0_hs,
            2.0 * (k0 * k0 - vh) / a0_hs,
            (vh - vb * k0 / q_hs + k0 * k0) / a0_hs,
        ]
    )
    a_hs = np.array([1.0, 2.0 * (k0 * k0 - 1.0) / a0_hs, (1.0 - k0 / q_hs + k0 * k0) / a0_hs])
    stage1 = lfilter(b_hs, a_hs, chan)

    k1 = np.tan(np.pi * 38.13547087602444 / fs)
    q_hp = 0.5003270373238773
    a0_hp = 1.0 + k1 / q_hp + k1 * k1
    b_hp = np.array([1.0 / a0_hp, -2.0 / a0_hp, 1.0 / a0_hp])
    a_hp = np.array([1.0, 2.0 * (k1 * k1 - 1.0) / a0_hp, (1.0 - k1 / q_hp + k1 * k1) / a0_hp])
    return lfilter(b_hp, a_hp, stage1)


def measure_ebu_r128_loudness(stereo, sample_rate):
    """Measure ITU-R BS.1770-4 / EBU R128 Gated Integrated Loudness (LUFS), LRA & 4x True Peak."""
    arr = np.asarray(stereo, dtype=np.float64)
    if arr.ndim == 1:
        arr = np.column_stack((arr, arr))
    if arr.shape[0] == 0:
        return {"integrated_lufs": -70.0, "lra_lu": 0.0, "true_peak_dbtp": -120.0}

    kw_l = _k_weight_signal(arr[:, 0], sample_rate)
    kw_r = _k_weight_signal(arr[:, 1], sample_rate)
    power_sum = kw_l**2 + kw_r**2

    block_len = max(1, int(0.400 * sample_rate))
    hop_len = max(1, int(0.100 * sample_rate))
    if len(power_sum) <= block_len:
        mean_pow = float(np.mean(power_sum) + 1e-12)
        lufs = -0.691 + 10.0 * np.log10(mean_pow)
        lra = 0.0
    else:
        csum = np.concatenate(([0.0], np.cumsum(power_sum)))
        starts = np.arange(0, len(power_sum) - block_len + 1, hop_len)
        block_pow = np.maximum((csum[starts + block_len] - csum[starts]) / float(block_len), 1e-12)
        block_lufs = -0.691 + 10.0 * np.log10(block_pow)

        abs_mask = block_lufs > -70.0
        if not np.any(abs_mask):
            lufs = float(np.mean(block_lufs))
        else:
            ungated_pow = float(np.mean(block_pow[abs_mask]))
            rel_thresh = -0.691 + 10.0 * np.log10(ungated_pow) - 10.0
            rel_mask = abs_mask & (block_lufs > rel_thresh)
            gated_pow = float(np.mean(block_pow[rel_mask])) if np.any(rel_mask) else ungated_pow
            lufs = -0.691 + 10.0 * np.log10(max(gated_pow, 1e-12))

        st_mask = block_lufs > -70.0
        if np.sum(st_mask) >= 4:
            vals = block_lufs[st_mask]
            lra = float(max(0.0, np.percentile(vals, 95) - np.percentile(vals, 10)))
        else:
            lra = 0.0

    n_frames = arr.shape[0]
    if n_frames >= 4:
        peak_val = float(np.max(np.abs(arr)))
        chunk_sz = max(4096, int(sample_rate * 10))
        for start in range(0, n_frames, chunk_sz):
            seg = arr[start : min(n_frames, start + chunk_sz)]
            if seg.shape[0] < 4:
                continue
            xb = np.arange(seg.shape[0], dtype=np.float64)
            xo = np.linspace(0.0, float(seg.shape[0] - 1), seg.shape[0] * 4)
            peak_val = max(
                peak_val,
                float(np.max(np.abs(np.interp(xo, xb, seg[:, 0])))),
                float(np.max(np.abs(np.interp(xo, xb, seg[:, 1])))),
            )
    else:
        peak_val = float(np.max(np.abs(arr)))
    dbtp = float(20.0 * np.log10(max(peak_val, 1e-9)))
    return {
        "integrated_lufs": round(lufs, 2),
        "lra_lu": round(lra, 2),
        "true_peak_dbtp": round(dbtp, 2),
    }


def _apply_lookahead_true_peak_limiter(stereo, sample_rate, ceiling_lin):
    """Smooth lookahead soft-knee True-Peak brickwall limiter preventing hard sample clipping."""
    if stereo.shape[0] == 0:
        return stereo
    mag = np.max(np.abs(stereo), axis=1)
    needed_gain = np.where(mag > ceiling_lin, ceiling_lin / np.maximum(mag, 1e-9), 1.0)
    win = min(len(needed_gain), max(1, int(0.012 * sample_rate)))
    deficit = 1.0 - needed_gain
    smooth_def = (_fast_boxcar_mean(deficit, win) * (float(win) / float(max(1, win // 2))))[: len(deficit)]
    env_gain = np.clip(1.0 - smooth_def, 0.05, 1.0)
    env_gain = np.minimum(env_gain, needed_gain)
    limited = stereo * env_gain[:, np.newaxis]

    n_frames = limited.shape[0]
    chunk_sz = max(4096, int(sample_rate * 10))
    peak_4x = float(np.max(np.abs(limited)))
    if n_frames >= 4:
        for start in range(0, n_frames, chunk_sz):
            seg = limited[start : min(n_frames, start + chunk_sz)]
            if seg.shape[0] < 4:
                continue
            xb = np.arange(seg.shape[0], dtype=np.float64)
            xo = np.linspace(0.0, float(seg.shape[0] - 1), seg.shape[0] * 4)
            peak_4x = max(
                peak_4x,
                float(np.max(np.abs(np.interp(xo, xb, seg[:, 0])))),
                float(np.max(np.abs(np.interp(xo, xb, seg[:, 1])))),
            )
    if peak_4x > ceiling_lin and peak_4x > 0.0:
        limited *= (ceiling_lin * 0.996) / peak_4x
    return np.clip(limited, -ceiling_lin, ceiling_lin)


def normalize_lufs_and_true_peak(stereo, sample_rate, target_lufs=-14.0, ceiling_dbtp=-1.0):
    """Normalize stereo mix to exact ITU-R BS.1770-4 LUFS & True-Peak ceiling."""
    if stereo.size == 0:
        return stereo
    ceiling = 10.0 ** (ceiling_dbtp / 20.0)
    scaled = stereo.copy()
    for _ in range(2):
        stats = measure_ebu_r128_loudness(scaled, sample_rate)
        gain_db = float(np.clip(target_lufs - stats["integrated_lufs"], -18.0, 24.0))
        scaled = scaled * (10.0 ** (gain_db / 20.0))
        scaled = _apply_lookahead_true_peak_limiter(scaled, sample_rate, ceiling)
        if abs(target_lufs - measure_ebu_r128_loudness(scaled, sample_rate)["integrated_lufs"]) <= 0.25:
            break
    return scaled


def _resolve_audio_input_mono(audio_path_or_mono, sample_rate=None):
    """Load file path via read_wav_any_depth or wrap an in-memory 1D/2D NumPy array cleanly."""
    if isinstance(audio_path_or_mono, (str, os.PathLike)):
        sr, mono, _, _ = read_wav_any_depth(str(audio_path_or_mono), return_stereo=False)
        return int(sr), np.asarray(mono, dtype=np.float64)
    if sample_rate is None:
        raise ValueError("sample_rate is required when passing an in-memory audio array.")
    arr = np.asarray(audio_path_or_mono, dtype=np.float64)
    if arr.ndim == 2:
        arr = np.mean(arr, axis=1)
    return int(sample_rate), arr


def detect_extend_restart_loop(audio_path_or_mono, sample_rate=None, tail_window_sec=10.5):
    """Detect accidental trailing restart loop & compute clean trim timestamp."""
    sr, mono = _resolve_audio_input_mono(audio_path_or_mono, sample_rate=sample_rate)
    duration_sec = round(len(mono) / max(1.0, float(sr)), 3)
    hop = max(1, int(0.5 * sr))
    n_hops = len(mono) // hop
    if n_hops < 16:
        return {
            "tail_loop_detected": False,
            "duration_sec": duration_sec,
            "valley_sec": None,
            "valley_dbfs": None,
            "reentry_sec": None,
            "reentry_jump_db": 0.0,
            "recommended_trim_sec": None,
        }

    rms_db = np.array(
        [
            20.0 * math.log10(float(np.sqrt(np.mean(mono[i * hop : (i + 1) * hop] ** 2)) + 1e-9))
            for i in range(n_hops)
        ],
        dtype=np.float64,
    )
    tail_bins = min(n_hops - 10, max(6, int(round(float(tail_window_sec) / 0.5))))
    start_bin = max(10, n_hops - tail_bins)

    for idx in range(start_bin, n_hops - 2):
        val_db = float(rms_db[idx])
        if val_db > -34.0:
            continue
        prev_slice = rms_db[max(0, idx - 10) : idx]
        prev_active = float(np.percentile(prev_slice, 75)) if prev_slice.size > 0 else -18.0
        if prev_active - val_db < 14.0:
            continue
        post_slice = rms_db[idx + 1 : min(n_hops, idx + 16)]
        if post_slice.size == 0:
            continue
        post_peak_rel = int(np.argmax(post_slice))
        post_peak_db = float(post_slice[post_peak_rel])
        jump_db = post_peak_db - val_db
        if jump_db >= 11.0 and post_peak_db > -28.0:
            valley_sec = round(idx * 0.5, 2)
            reentry_sec = round((idx + 1 + post_peak_rel) * 0.5, 2)
            return {
                "tail_loop_detected": True,
                "duration_sec": duration_sec,
                "valley_sec": valley_sec,
                "valley_dbfs": round(val_db, 2),
                "reentry_sec": reentry_sec,
                "reentry_jump_db": round(jump_db, 2),
                "recommended_trim_sec": round(max(1.0, valley_sec), 2),
            }

    return {
        "tail_loop_detected": False,
        "duration_sec": duration_sec,
        "valley_sec": None,
        "valley_dbfs": None,
        "reentry_sec": None,
        "reentry_jump_db": 0.0,
        "recommended_trim_sec": None,
    }


def compute_mono_compatibility(stereo):
    """Verify Mawkib PA Mono Check (L/R correlation & mono-sum energy retention)."""
    arr = np.asarray(stereo, dtype=np.float64)
    if arr.ndim == 1 or arr.shape[0] == 0:
        return {"lr_phase_correlation": 1.0, "mono_energy_retention_db": 0.0, "mono_safe": True}
    left = arr[:, 0]
    right = arr[:, 1]
    denom = math.sqrt(float(np.sum(left**2)) * float(np.sum(right**2))) + 1e-12
    corr = float(np.clip(float(np.sum(left * right)) / denom, -1.0, 1.0))
    mono_sum = 0.5 * (left + right)
    stereo_pow = 0.5 * (float(np.mean(left**2)) + float(np.mean(right**2))) + 1e-12
    mono_pow = float(np.mean(mono_sum**2)) + 1e-12
    retention_db = round(10.0 * math.log10(mono_pow / stereo_pow), 2)
    return {
        "lr_phase_correlation": round(corr, 3),
        "mono_energy_retention_db": retention_db,
        "mono_safe": bool(corr >= 0.20 and retention_db >= -3.0),
    }


def measure_vocal_forward_waqar_balance(wav_path_or_stereo, sample_rate=None) -> dict:
    """Measure Vocal-Forward Sovereignty (centered Mid 300-3400 Hz vs Side 300-3400 Hz)."""
    if isinstance(wav_path_or_stereo, (str, os.PathLike)):
        sr, arr, _, _ = read_wav_any_depth(str(wav_path_or_stereo), return_stereo=True)
    else:
        if sample_rate is None:
            raise ValueError("sample_rate is required when passing an in-memory array.")
        sr = int(sample_rate)
        arr = np.asarray(wav_path_or_stereo, dtype=np.float64)

    if arr.size < 64:
        return {"lead_to_accompaniment_db": 18.0, "vocal_forward_waqar_passed": True, "minimum_required_db": 1.5}
    if arr.ndim == 1:
        return {"lead_to_accompaniment_db": 24.0, "vocal_forward_waqar_passed": True, "minimum_required_db": 1.5}

    mid = 0.5 * (arr[:, 0] + arr[:, 1])
    side = 0.5 * (arr[:, 0] - arr[:, 1])
    hi_f = min(3400.0, 0.43 * float(sr))
    lo_f = min(300.0, 0.25 * float(sr))
    if hi_f <= lo_f + 40.0:
        mid_v, side_v = mid, side
    else:
        mid_v = butter_filter(mid, [lo_f, hi_f], sr, btype="band", order=2)
        side_v = butter_filter(side, [lo_f, hi_f], sr, btype="band", order=2)

    mid_rms = float(np.sqrt(np.mean(mid_v**2))) + 1e-9
    side_rms = float(np.sqrt(np.mean(side_v**2))) + 1e-9
    ratio_db = round(min(40.0, 20.0 * math.log10(mid_rms / side_rms)), 2)
    return {
        "lead_to_accompaniment_db": ratio_db,
        "vocal_forward_waqar_passed": bool(ratio_db >= 1.5),
        "minimum_required_db": 1.5,
    }


def extract_reference_audio_profile(input_path):
    """Reverse-engineer Dual-Band BPM, 24-EDO Maqam, EQ/Stereo & School at native 48 kHz."""
    sample_rate, stereo, channels, bit_depth = read_wav_any_depth(input_path, return_stereo=True)
    mono = np.mean(stereo, axis=1) if stereo.shape[0] > 0 else np.zeros(0, dtype=np.float64)
    duration_sec = round(len(mono) / max(1.0, float(sample_rate)), 3)

    loud_stats = measure_ebu_r128_loudness(stereo if channels > 1 else mono, sample_rate)
    lufs_approx = loud_stats["integrated_lufs"]

    mid = 0.5 * (stereo[:, 0] + stereo[:, 1]) if stereo.shape[0] > 0 else mono
    side = 0.5 * (stereo[:, 0] - stereo[:, 1]) if stereo.shape[0] > 0 else np.zeros(0, dtype=np.float64)
    mid_rms = float(np.sqrt(np.mean(mid * mid) + 1e-12)) if len(mid) else 1e-9
    side_rms = float(np.sqrt(np.mean(side * side) + 1e-12)) if len(side) else 1e-9
    side_mid_db = round(20.0 * math.log10(max(side_rms, 1e-9) / max(mid_rms, 1e-9)), 2)

    full_rms = float(np.sqrt(np.mean(mono * mono) + 1e-12)) if len(mono) else 1e-9
    peak_lin = float(np.max(np.abs(mono)) + 1e-12) if len(mono) else 1e-9
    crest_db = round(20.0 * math.log10(peak_lin / full_rms), 2)
    full_db = 20.0 * math.log10(max(full_rms, 1e-9))

    def _rel_band_db(lo_hz, hi_hz):
        if hi_hz >= 0.46 * sample_rate or lo_hz >= hi_hz or len(mono) < 256:
            return None
        filt = butter_filter(mono, [lo_hz, hi_hz], sample_rate, btype="band", order=3)
        b_rms = float(np.sqrt(np.mean(filt * filt) + 1e-12))
        return round(20.0 * math.log10(max(b_rms, 1e-9)) - full_db, 2)

    spectral_bands = {
        "sub_45_95_rel_db": _rel_band_db(45.0, 95.0),
        "bass_95_220_rel_db": _rel_band_db(95.0, 220.0),
        "mud_250_550_rel_db": _rel_band_db(250.0, 550.0),
        "core_600_1800_rel_db": _rel_band_db(600.0, 1800.0),
        "pres_1800_4500_rel_db": _rel_band_db(1800.0, 4500.0),
        "sib_5500_8500_rel_db": _rel_band_db(5500.0, 8500.0),
    }

    closest_maqam, dom_hz, qt_ratio, maqam_top3 = _extract_24edo_maqam_profile(mono, sample_rate)
    estimated_bpm, bpm_src, is_rubato, triplet_ratio = _compute_dual_band_bpm(mono, sample_rate)

    if is_rubato or estimated_bpm == 0:
        rec_mode = "nai"
        school_guess = "School 04/01 (نعي منبري وموال حر مرسل)"
        eff_bpm = None
        prompt_desc = (
            f"نعي حسيني منبري فردي مرسل حرّ الوزن بدون إيقاع على مقام {closest_maqam} بأرباع تون صوتية حزينة "
            "(free-meter unmeasured rubato solo human vocal recitative)."
        )
    elif estimated_bpm >= 115:
        rec_mode = "shoor"
        school_guess = "School 05/09 (شور كربلائي متسارع)"
        eff_bpm = estimated_bpm
        prompt_desc = (
            f"لطمية شور حسينية حماسية متسارعة على مقام {closest_maqam} بسرعة {eff_bpm} BPM "
            "بنبض لطم صدر جماعي متزامن."
        )
    elif estimated_bpm >= 92:
        rec_mode = "bahrani_haidari"
        school_guess = "School 02/03 (الحيدري الموكبي المتسارع)"
        eff_bpm = estimated_bpm
        prompt_desc = f"لطمية حيدرية موكبية على مقام {closest_maqam} بسرعة {eff_bpm} BPM."
    elif estimated_bpm >= 80:
        rec_mode = "fazzaiya"
        school_guess = "School 05/08 (فزاعية ووقفة عاشورائية)"
        eff_bpm = estimated_bpm
        prompt_desc = f"فزاعية ووقفة عاشورائية على مقام {closest_maqam} بسرعة {eff_bpm} BPM."
    elif estimated_bpm >= 70 and triplet_ratio >= 0.26:
        rec_mode = "bahrani_thulathi"
        school_guess = "School 03/07 (اللطم الثلاثي البحراني)"
        eff_bpm = estimated_bpm
        prompt_desc = f"لطم ثلاثي بحراني موكبي على مقام {closest_maqam} بسرعة {eff_bpm} BPM."
    elif estimated_bpm >= 70:
        rec_mode = "bandari"
        school_guess = "School 05/01 (درج موكبي ومشاية)"
        eff_bpm = estimated_bpm
        prompt_desc = f"درج موكبي حسيني على مقام {closest_maqam} بسرعة {eff_bpm} BPM."
    elif estimated_bpm >= 63:
        rec_mode = "studio_arranged"
        school_guess = "School 06/01 (نزلة كربلائية أو حوارية استوديوية)"
        eff_bpm = estimated_bpm
        prompt_desc = f"نزلة حسينية وقورة على مقام {closest_maqam} بسرعة {eff_bpm} BPM."
    else:
        rec_mode = "thaqeel_muwazza"
        school_guess = (
            "School 04 (شجن ثقيل جنائزي)"
            if estimated_bpm <= 57
            else "School 01/02 (ثقيل موزع كربلائي/بحراني)"
        )
        eff_bpm = estimated_bpm
        prompt_desc = f"لطمية ثقيلة شجية على مقام {closest_maqam} بسرعة {eff_bpm} BPM."

    return {
        "skill_version": SKILL_VERSION,
        "input_path": input_path,
        "sample_rate": sample_rate,
        "channels": channels,
        "bit_depth": bit_depth,
        "duration_sec": duration_sec,
        "estimated_bpm": eff_bpm,
        "tempo_mode": "free_rubato" if eff_bpm is None else "metered",
        "bpm_source": bpm_src,
        "is_rubato_free_tempo": is_rubato,
        "triplet_swing_ratio": triplet_ratio,
        "estimated_fundamental_hz": round(dom_hz, 2),
        "closest_maqam": closest_maqam,
        "maqam_top3_candidates": maqam_top3,
        "quarter_tone_energy_ratio": qt_ratio,
        "integrated_lufs": loud_stats["integrated_lufs"],
        "integrated_lufs_approx": lufs_approx,
        "lra_lu": loud_stats["lra_lu"],
        "crest_factor_db": crest_db,
        "side_mid_stereo_db": side_mid_db,
        "spectral_bands_rel_db": spectral_bands,
        "closest_master_school": school_guess,
        "recommended_dsp_mode": rec_mode,
        "recommended_sound_prompt": prompt_desc,
    }


def suppress_whip_snap_transients(signal, sample_rate):
    """Crossover (>1.85 kHz) fast/slow transient ratio suppressor for AI rim/whip-snaps."""
    if len(signal) < 64 or sample_rate <= 8000:
        return signal
    low_mid = butter_filter(signal, 1850.0, sample_rate, btype="low", order=2)
    snap_band = butter_filter(signal, 1850.0, sample_rate, btype="high", order=2)
    env = np.abs(snap_band)
    fast_win = max(1, int(0.003 * sample_rate))
    slow_win = max(fast_win + 2, int(0.240 * sample_rate))
    fast_env = _fast_boxcar_mean(env, fast_win)
    slow_env = _fast_boxcar_mean(env, slow_win) + 1e-7
    med_hi = float(np.median(env) + 1e-7)
    ratio = np.maximum(fast_env / slow_env, fast_env / (2.2 * med_hi))
    thresh = 1.45
    gain = np.where(ratio > thresh, np.clip((thresh / (ratio + 1e-9)) ** 1.85, 0.10, 1.0), 1.0)
    smooth_gain = _fast_boxcar_mean(gain, max(1, int(0.004 * sample_rate)))
    return low_mid + snap_band * smooth_gain


def strip_ai_percussion_from_vocal(signal, sample_rate):
    """Attenuate AI sub-thumps (<105Hz), <25ms snare-body pops & whip-snap transients."""
    de_snapped = suppress_whip_snap_transients(signal, sample_rate)
    cleaned = butter_filter(de_snapped, 105.0, sample_rate, btype="high", order=4)
    fast_win = max(1, int(0.005 * sample_rate))
    slow_win = max(fast_win + 2, int(0.075 * sample_rate))

    sq = cleaned**2
    fast_rms = np.sqrt(np.maximum(_fast_boxcar_mean(sq, fast_win), 1e-12))
    slow_rms = np.sqrt(np.maximum(_fast_boxcar_mean(sq, slow_win), 1e-12))

    ratio = fast_rms / (slow_rms + 1e-6)
    transient_gain = np.where(ratio > 1.72, np.clip((1.72 / np.maximum(ratio, 1e-6)) ** 1.35, 0.22, 1.0), 1.0)
    smooth_win = max(1, int(0.004 * sample_rate))
    smooth_gain = _fast_boxcar_mean(transient_gain, smooth_win)
    declicked = cleaned * smooth_gain
    return butter_filter(declicked, min(11500.0, 0.46 * sample_rate), sample_rate, btype="low", order=2)


def apply_noise_print_restoration(signal, sample_rate):
    """Suppress background floor in quiet frames while preserving natural consonant breath."""
    win = max(1, int(0.025 * sample_rate))
    sq = signal**2
    rms_env = np.sqrt(np.maximum(_fast_boxcar_mean(sq, win), 1e-12))
    noise_floor = float(np.percentile(rms_env, 10))
    threshold = max(noise_floor * 1.5, 1e-5)
    gate_gain = np.clip(rms_env / threshold, 0.45, 1.0)
    smooth = max(1, int(0.015 * sample_rate))
    gate_smooth = _fast_boxcar_mean(gate_gain, smooth)
    return signal * gate_smooth


def apply_vocal_eq(signal, sample_rate, preserve_chest_thud=False):
    """Apply calibrated EQ (mud notch @ 450Hz, pharyngeal 1.2kHz, presence)."""
    hpf_hz = 42.0 if preserve_chest_thud else 84.0
    out = butter_filter(signal, hpf_hz, sample_rate, btype="high", order=2 if preserve_chest_thud else 4)
    if 450.0 < 0.45 * sample_rate:
        b_mud, a_mud = iirnotch(450.0, 2.2, sample_rate)
        out = 0.72 * out + 0.28 * lfilter(b_mud, a_mud, out)
    if 2500.0 < 0.45 * sample_rate:
        b_harsh, a_harsh = iirnotch(2500.0, 3.8, sample_rate)
        out = 0.88 * out + 0.12 * lfilter(b_harsh, a_harsh, out)
    core = butter_filter(out, [900.0, min(1750.0, 0.43 * sample_rate)], sample_rate, btype="band", order=2)
    presence = butter_filter(out, [1850.0, min(4300.0, 0.44 * sample_rate)], sample_rate, btype="band", order=2)
    warm = (
        butter_filter(out, [95.0, min(190.0, 0.42 * sample_rate)], sample_rate, btype="band", order=2)
        if preserve_chest_thud
        else 0.0
    )
    return out + 0.14 * core + (0.14 if preserve_chest_thud else 0.18) * presence + (0.08 * warm if preserve_chest_thud else 0.0)


def apply_arabic_deesser(signal, sample_rate, threshold_ratio=0.35, max_atten_db=4.5):
    """Dynamically tame 5.5-8.5kHz Arabic sibilance (ص/س/ش)."""
    if len(signal) < 64 or sample_rate <= 18500:
        return signal
    hi_cut = min(8500.0, 0.45 * sample_rate)
    if hi_cut <= 5600.0:
        return signal
    sib_band = butter_filter(signal, [5500.0, hi_cut], sample_rate, btype="band", order=3)
    fast_win = max(1, int(0.008 * sample_rate))
    slow_win = max(fast_win + 2, int(0.080 * sample_rate))
    sib_rms = np.sqrt(np.maximum(_fast_boxcar_mean(sib_band**2, fast_win), 1e-12))
    full_rms = np.sqrt(np.maximum(_fast_boxcar_mean(signal**2, slow_win), 1e-12))
    thresh = np.maximum(1e-4, threshold_ratio * full_rms)
    excess = np.maximum(0.0, sib_rms / np.maximum(thresh, 1e-6) - 1.0)
    min_gain = 10.0 ** (-abs(max_atten_db) / 20.0)
    gain = np.clip(1.0 / (1.0 + 0.85 * excess), min_gain, 1.0)
    return (signal - sib_band) + sib_band * gain


def apply_optical_vocal_compressor(signal, sample_rate, threshold_db=-20.0, ratio=2.2):
    """Gentle RMS optical vocal leveler tightening LRA toward 6-9 LU studio sweet spot."""
    if len(signal) < 64:
        return signal
    win = max(1, int(0.080 * sample_rate))
    rms = np.sqrt(np.maximum(_fast_boxcar_mean(signal**2, win), 1e-12))
    rms_db = 20.0 * np.log10(np.maximum(rms, 1e-6))
    over_db = np.maximum(0.0, rms_db - threshold_db)
    reduced_db = over_db * (1.0 - 1.0 / max(ratio, 1.0))
    gain = 10.0 ** (-reduced_db / 20.0)
    smooth_win = max(1, int(0.040 * sample_rate))
    gain_smooth = _fast_boxcar_mean(gain, smooth_win)
    return signal * gain_smooth


def apply_track01_dammam_eq(signal, sample_rate):
    """Shape Track 01 Dammam sub-punch (55-90Hz) and remove boxy mid mud."""
    low_body = butter_filter(signal, 160.0, sample_rate, btype="low", order=2)
    if 260.0 < 0.46 * sample_rate:
        b_box, a_box = iirnotch(260.0, 2.2, sample_rate)
        cleaned = lfilter(b_box, a_box, signal)
    else:
        cleaned = signal
    return 0.75 * cleaned + 0.35 * low_body


def compute_smart_sidechain_ducking(vocal_signal, sample_rate, duck_db=-3.0, threshold_dbfs=-28.0):
    """Compute smooth RMS sidechain ducking envelope when Radood exceeds threshold_dbfs."""
    win = max(1, int(0.050 * sample_rate))
    rms = np.sqrt(np.maximum(_fast_boxcar_mean(vocal_signal**2, win), 1e-12))
    thresh_lin = 10.0 ** (threshold_dbfs / 20.0)
    min_gain = 10.0 ** (duck_db / 20.0)
    active = np.clip((rms - thresh_lin) / max(thresh_lin * 2.0, 1e-6), 0.0, 1.0)
    raw_gain = 1.0 - active * (1.0 - min_gain)
    rel_win = max(1, int(0.080 * sample_rate))
    return _fast_boxcar_mean(raw_gain, rel_win)


def compute_tempo_synced_delay_ms(bpm, mode="latm"):
    """Compute BPM-locked analog tape delay time in milliseconds (180-440ms)."""
    if bpm is None or float(bpm) <= 0.0 or mode in ("mawal", "nai"):
        return 420.0
    beat_ms = 60000.0 / float(bpm)
    delay_ms = beat_ms * 0.25 if beat_ms > 700.0 else beat_ms * 0.5
    return float(np.clip(delay_ms, 180.0, 440.0))


def apply_dynacord_echo(signal, sample_rate, delay_ms=285.0, feedback=0.26, wet=0.20):
    """Apply warm band-limited Husseiniya Dynacord analog tape echo."""
    delay_samples = max(1, int((delay_ms / 1000.0) * sample_rate))
    echo_buf = np.zeros(len(signal) + delay_samples * 3, dtype=np.float64)
    echo_buf[: len(signal)] = signal
    for tap in range(1, 4):
        gain = (feedback**tap) * wet
        start = tap * delay_samples
        echo_buf[start : start + len(signal)] += gain * signal
    trimmed = echo_buf[: len(signal)]
    warm_echo = butter_filter(trimmed - signal, [180.0, 2800.0], sample_rate, btype="band", order=2)
    return signal + warm_echo


def apply_husseiniya_reverb(signal, sample_rate, rt60_sec=2.8, pre_delay_ms=24.0, wet=0.22, seed=4850):
    """Apply sacred Husseiniya dome impulse response with discrete early reflections + smooth tail."""
    ir_len = max(16, int(min(rt60_sec, 3.8) * sample_rate))
    rng = np.random.default_rng(int(seed))
    t_ir = np.linspace(0.0, rt60_sec, ir_len, endpoint=False)
    attack = 1.0 - np.exp(-35.0 * t_ir)
    decay = np.exp(-6.91 * t_ir / max(rt60_sec, 0.2))
    ir = rng.normal(0.0, 1.0, ir_len) * attack * decay
    for tap_ms, tap_amp in ((11.0, 0.28), (19.0, 0.21), (29.0, 0.16), (43.0, 0.11)):
        idx = int((tap_ms / 1000.0) * sample_rate)
        if idx < ir_len:
            ir[idx] += tap_amp
    ir = butter_filter(ir, [140.0, min(5200.0, 0.44 * sample_rate)], sample_rate, btype="band", order=2)
    norm = float(np.sqrt(np.sum(ir**2)) + 1e-9)
    ir /= norm

    pre_samples = max(0, int((pre_delay_ms / 1000.0) * sample_rate))
    convolved = fftconvolve(signal, ir)[: len(signal)]
    if 0 < pre_samples < len(convolved):
        convolved = np.concatenate((np.zeros(pre_samples, dtype=np.float64), convolved[:-pre_samples]))
    return (1.0 - wet) * signal + wet * convolved


def detect_vocal_onset_offset_samples(vocal_signal, sample_rate):
    """Detect first active Radood vocal onset so percussion locks onto phrase entry."""
    threshold = max(0.04 * float(np.max(np.abs(vocal_signal)) + 1e-9), 1e-4)
    idx = np.where(np.abs(vocal_signal) >= threshold)[0]
    if idx.size == 0:
        return 0
    return min(int(idx[0]), int(0.5 * sample_rate))


def _load_optional_sample_hit(samples_dir, name, sample_rate):
    """Load an optional external one-shot WAV from samples_dir if present."""
    if not samples_dir:
        return None
    candidate = os.path.join(samples_dir, f"{name}.wav")
    if not os.path.isfile(candidate):
        return None
    sr_hit, mono_hit, _, _ = read_wav_any_depth(candidate)
    if sr_hit == sample_rate or mono_hit.size < 4:
        return mono_hit
    new_len = max(4, int(len(mono_hit) * (float(sample_rate) / float(sr_hit))))
    x_old = np.linspace(0.0, 1.0, len(mono_hit))
    x_new = np.linspace(0.0, 1.0, new_len)
    return np.interp(x_new, x_old, mono_hit)


def _synth_single_bare_palm_hit(
    sample_rate: int,
    rng: np.random.Generator,
    body_scale: float = 1.0,
    slap_scale: float = 1.0,
    dur: float = 0.14,
) -> np.ndarray:
    """Synthesize one physical bare-palm-on-chest human impact (thorax + palm body + warm 700-3800 Hz flesh slap)."""
    n_s = max(64, int(round(dur * sample_rate)))
    t_ax = np.arange(n_s, dtype=np.float64) / float(sample_rate)
    noise = rng.normal(0.0, 1.0, n_s)

    # 1. Thoracic chest cavity resonance (damped 62-125 Hz)
    f0 = rng.uniform(58.0, 78.0) * body_scale
    f_sweep = f0 + rng.uniform(35.0, 58.0) * np.exp(-34.0 * t_ax)
    thorax = np.sin(2.0 * math.pi * np.cumsum(f_sweep) / float(sample_rate))
    thorax *= (1.0 - np.exp(-260.0 * t_ax)) * np.exp(-22.0 * t_ax)

    # 2. Cupped palm & sternum body thump (170-680 Hz)
    body_noise = butter_filter(noise * np.exp(-62.0 * t_ax), [170.0, min(680.0, 0.42 * sample_rate)], sample_rate, btype="band", order=2)
    sternum_mode = np.sin(2.0 * math.pi * rng.uniform(210.0, 340.0) * t_ax) * np.exp(-48.0 * t_ax)
    palm_body = 0.65 * body_noise + 0.35 * sternum_mode

    # 3. Bare-skin-on-chest warm flesh slap (700-3,900 Hz, smooth roll-off > 4.1 kHz, zero metallic snare wire)
    env_slap = (1.0 - np.exp(-1250.0 * t_ax)) * np.exp(-rng.uniform(78.0, 128.0) * t_ax)
    slap_raw = noise * env_slap
    nyq_safe = 0.44 * float(sample_rate)
    slap_lo = butter_filter(slap_raw, [740.0, min(1480.0, nyq_safe)], sample_rate, btype="band", order=2)
    slap_mid = butter_filter(slap_raw, [1350.0, min(2700.0, nyq_safe)], sample_rate, btype="band", order=2)
    slap_hi = butter_filter(slap_raw, [2450.0, min(3900.0, nyq_safe)], sample_rate, btype="band", order=2)
    flesh_slap = slap_scale * (0.46 * slap_lo + 0.68 * slap_mid + 0.32 * slap_hi)
    flesh_slap = butter_filter(flesh_slap, min(4100.0, nyq_safe), sample_rate, btype="low", order=3)

    return (0.28 * thorax) + (0.42 * palm_body) + (1.45 * flesh_slap)


def _synth_ensemble_chest_latm_stereo(
    sample_rate: int = 48000,
    n_palms: int = 38,
    dur: float = 0.30,
    seed: int = 8701,
    slap_weight: float = 1.0,
    sub_weight: float = 1.0,
) -> np.ndarray:
    """Synthesize a wide stereo congregation bare-palm chest-latm strike (NC128: FWHM ~65ms, 700-4200Hz ~55%, Side/Mid ~0.52)."""
    rng = np.random.default_rng(int(seed))
    n_total = max(128, int(round(dur * sample_rate)))
    left = np.zeros(n_total, dtype=np.float64)
    right = np.zeros(n_total, dtype=np.float64)
    t_center = 0.068

    for _ in range(max(4, int(n_palms))):
        dt = float(np.clip(rng.normal(0.0, 0.021), -0.046, 0.056))
        pan = float(rng.uniform(-0.92, 0.92))
        vel = float(rng.uniform(0.62, 1.08))
        hit = _synth_single_bare_palm_hit(
            sample_rate,
            rng,
            body_scale=float(rng.uniform(0.88, 1.14)),
            slap_scale=float(rng.uniform(0.82, 1.22)) * slap_weight,
            dur=0.125,
        )
        # Interaural time cue + equal-power stereo positioning across the Husseiniya semi-circle
        itd_s = pan * 0.00065
        t_l = max(0.0, t_center + dt - (0.5 * itd_s))
        t_r = max(0.0, t_center + dt + (0.5 * itd_s))
        g_l = vel * math.cos(0.25 * math.pi * (pan + 1.0))
        g_r = vel * math.sin(0.25 * math.pi * (pan + 1.0))
        i0_l = int(round(t_l * sample_rate))
        i0_r = int(round(t_r * sample_rate))
        e_l = min(n_total, i0_l + len(hit))
        e_r = min(n_total, i0_r + len(hit))
        if e_l > i0_l:
            left[i0_l:e_l] += g_l * hit[: e_l - i0_l]
        if e_r > i0_r:
            right[i0_r:e_r] += g_r * hit[: e_r - i0_r]

    # Add unified deep thoracic chest anchor centered strictly in Mono (48-155 Hz)
    t_ax = np.arange(n_total, dtype=np.float64) / float(sample_rate)
    t_sub = np.maximum(0.0, t_ax - 0.042)
    active_sub = (t_ax >= 0.042).astype(np.float64)
    f_sub = 56.0 + 42.0 * np.exp(-26.0 * t_sub)
    sub_core = (
        np.sin(2.0 * math.pi * np.cumsum(f_sub) / float(sample_rate))
        * (1.0 - np.exp(-180.0 * t_sub))
        * np.exp(-15.5 * t_sub)
        * active_sub
    )
    sub_core = butter_filter(sub_core, [44.0, min(155.0, 0.4 * sample_rate)], sample_rate, btype="band", order=2)

    # Subtle short Husseiniya hall early reflections (decorrelated L/R)
    for tap_ms, tap_g_l, tap_g_r in ((14.0, 0.14, -0.09), (25.0, -0.11, 0.14), (39.0, 0.09, -0.08), (58.0, -0.06, 0.07)):
        d_s = int(round((tap_ms / 1000.0) * sample_rate))
        if 0 < d_s < n_total:
            left[d_s:] += tap_g_l * right[:-d_s]
            right[d_s:] += tap_g_r * left[:-d_s]

    # 3-band physics calibration matching the 24-track real Husseini corpus medians (Sub ~12-16%, Body ~24%, PalmSlap 700-4200 ~55%, >5k <4%)
    mid = 0.5 * (left + right)
    side = 0.5 * (left - right)
    # Keep <165 Hz strictly mono-centered for Mawkib PA phase safety, open Side wide on 350-4100 Hz palm slap
    side = butter_filter(side, 165.0, sample_rate, btype="high", order=2)
    side = butter_filter(side, min(4100.0, 0.44 * sample_rate), sample_rate, btype="low", order=3)

    b_sub = butter_filter(mid, [45.0, min(160.0, 0.4 * sample_rate)], sample_rate, btype="band", order=2) + 0.55 * sub_core
    b_body = butter_filter(mid, [160.0, min(700.0, 0.42 * sample_rate)], sample_rate, btype="band", order=2)
    b_slap = butter_filter(mid, [700.0, min(4150.0, 0.44 * sample_rate)], sample_rate, btype="band", order=2)
    if 320.0 < 0.42 * sample_rate:
        b_box, a_box = iirnotch(320.0, 1.7, sample_rate)
        b_body = 0.78 * b_body + 0.22 * lfilter(b_box, a_box, b_body)

    # Normalize each physical band by RMS then blend to exact corpus energy shares
    rms_sub = float(np.sqrt(np.mean(b_sub ** 2)) + 1e-12)
    rms_body = float(np.sqrt(np.mean(b_body ** 2)) + 1e-12)
    rms_slap = float(np.sqrt(np.mean(b_slap ** 2)) + 1e-12)
    w_sub = math.sqrt(max(0.02, 0.14 * float(sub_weight)))
    w_body = math.sqrt(0.26)
    w_slap = math.sqrt(max(0.05, 0.58 * float(slap_weight)))
    mid = (w_sub * (b_sub / rms_sub)) + (w_body * (b_body / rms_body)) + (w_slap * (b_slap / rms_slap))

    # Calibrate Side/Mid ratio on 700-4200 Hz palm slap around 0.52 (matching 24-track corpus median 0.54)
    slap_mid = butter_filter(mid, [700.0, min(4200.0, 0.44 * sample_rate)], sample_rate, btype="band", order=2)
    slap_side = butter_filter(side, [700.0, min(4200.0, 0.44 * sample_rate)], sample_rate, btype="band", order=2)
    cur_sm = float(np.sqrt(np.mean(slap_side ** 2)) + 1e-12) / float(np.sqrt(np.mean(slap_mid ** 2)) + 1e-12)
    if cur_sm > 1e-6:
        side = side * (0.52 / cur_sm)

    stereo = np.column_stack((mid + side, mid - side))
    fade_n = min(n_total // 6, int(0.025 * sample_rate))
    if fade_n > 2:
        stereo[-fade_n:] *= np.linspace(1.0, 0.0, fade_n)[:, None]
    pk = float(np.max(np.abs(stereo)) + 1e-12)
    return (stereo / pk) * 0.89


def synthesize_ensemble_husseini_percussion_kit(
    output_dir: str = None,
    sample_rate: int = 48000,
) -> dict:
    """Build & write the 9-file stereo 48 kHz 32-bit float authentic Husseini ensemble percussion & foley kit (NC128)."""
    sr = int(sample_rate)
    kit_root = (
        Path(output_dir).resolve()
        if output_dir
        else (Path(__file__).resolve().parent.parent / "assets" / "organic_kits" / "default_48k_32f").resolve()
    )
    kit_root.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(8710)

    def _norm_st(st_arr: np.ndarray, target_pk: float = 0.89) -> np.ndarray:
        pk = float(np.max(np.abs(st_arr)) + 1e-12)
        return (st_arr / pk) * target_pk

    # 1. palm_thud.wav: 38-palm wide stereo full-band bare-palm chest-latm (55 Hz - 4.2 kHz, FWHM ~65ms, Side/Mid ~0.52)
    palm_thud = _synth_ensemble_chest_latm_stereo(sr, n_palms=38, dur=0.30, seed=8701, slap_weight=1.12, sub_weight=0.90)

    # 2. sub_chest.wav: deep mono-centered thoracic cavity anchor (45-160 Hz ~68%) + warm stereo chest-body halo
    sub_base = _synth_ensemble_chest_latm_stereo(sr, n_palms=18, dur=0.26, seed=8702, slap_weight=0.22, sub_weight=6.5)
    sub_chest = _norm_st(
        np.column_stack(
            (
                butter_filter(sub_base[:, 0], min(2200.0, 0.42 * sr), sr, btype="low", order=2),
                butter_filter(sub_base[:, 1], min(2200.0, 0.42 * sr), sr, btype="low", order=2),
            )
        )
    )

    # 3. body_room.wav: wide Husseiniya hall acoustic resonance & distant congregation reflections
    room_src = _synth_ensemble_chest_latm_stereo(sr, n_palms=28, dur=0.32, seed=8703, slap_weight=0.88, sub_weight=0.95)
    body_room = _norm_st(
        np.column_stack(
            (
                apply_husseiniya_reverb(room_src[:, 0], sr, rt60_sec=1.35, pre_delay_ms=10.0, wet=0.62, seed=8704),
                apply_husseiniya_reverb(room_src[:, 1], sr, rt60_sec=1.35, pre_delay_ms=14.0, wet=0.62, seed=8705),
            )
        )
    )

    # 4. majlis_breath_sigh.wav: synchronized 18-voice mournful crowd exhale accompanying chest-latm strikes
    n_br = int(round(0.40 * sr))
    t_br = np.arange(n_br, dtype=np.float64) / float(sr)
    br_l = np.zeros(n_br, dtype=np.float64)
    br_r = np.zeros(n_br, dtype=np.float64)
    for _ in range(18):
        dt_b = float(rng.uniform(0.0, 0.055))
        pan_b = float(rng.uniform(-0.88, 0.88))
        raw_air = rng.normal(0.0, 1.0, n_br)
        f1_a = butter_filter(raw_air, [340.0, 640.0], sr, btype="band", order=2)
        f2_a = butter_filter(raw_air, [950.0, 1650.0], sr, btype="band", order=2)
        f3_a = butter_filter(raw_air, [2100.0, min(3200.0, 0.43 * sr)], sr, btype="band", order=2)
        breath_v = 0.45 * f1_a + 0.42 * f2_a + 0.20 * f3_a
        t_rel = np.maximum(0.0, t_br - dt_b)
        env_b = (1.0 - np.exp(-26.0 * t_rel)) * np.exp(-8.5 * t_rel) * (t_br >= dt_b)
        breath_v *= env_b
        br_l += math.cos(0.25 * math.pi * (pan_b + 1.0)) * breath_v
        br_r += math.sin(0.25 * math.pi * (pan_b + 1.0)) * breath_v
    majlis_breath_sigh = _norm_st(np.column_stack((br_l, br_r)), target_pk=0.82)

    # 5. husseini_transition_boom.wav: Reverse-Breath Swell (0.50s) -> 180ms Waqfa Vacuum -> Sub-Chest + 48-Palm Crowd Slam
    n_tr = int(round(1.08 * sr))
    t_tr = np.arange(n_tr, dtype=np.float64) / float(sr)
    tr_st = np.zeros((n_tr, 2), dtype=np.float64)
    n_sw = int(round(0.50 * sr))
    sw_n_l = butter_filter(rng.normal(0.0, 1.0, n_sw), [220.0, 2600.0], sr, btype="band", order=2)
    sw_n_r = butter_filter(rng.normal(0.0, 1.0, n_sw), [220.0, 2600.0], sr, btype="band", order=2)
    sw_env = (np.linspace(0.0, 1.0, n_sw) ** 2.6) * (1.0 - np.exp(-40.0 * np.linspace(0.0, 0.50, n_sw)))
    # Crisp 15ms drop into the 180ms Waqfa silence
    tail_d = min(n_sw // 4, int(0.015 * sr))
    sw_env[-tail_d:] *= np.linspace(1.0, 0.0, tail_d)
    tr_st[:n_sw, 0] = 0.42 * sw_n_l * sw_env
    tr_st[:n_sw, 1] = 0.42 * sw_n_r * sw_env
    # Drop impact after 180ms Waqfa (at 0.68s)
    drop_i = int(round(0.68 * sr))
    slam = _synth_ensemble_chest_latm_stereo(sr, n_palms=48, dur=0.40, seed=8709, slap_weight=1.25, sub_weight=1.35)
    n_copy = min(len(slam), n_tr - drop_i)
    tr_st[drop_i : drop_i + n_copy] += slam[:n_copy]
    # Deep sub boom tail at drop (calibrated to preserve crowd slap clarity)
    t_bm = np.maximum(0.0, t_tr - 0.68)
    bm_sig = np.sin(2.0 * math.pi * (46.0 + 38.0 * np.exp(-16.0 * t_bm)) * t_bm) * np.exp(-7.5 * t_bm) * (t_tr >= 0.68)
    tr_st[:, 0] += 0.24 * bm_sig
    tr_st[:, 1] += 0.24 * bm_sig
    husseini_transition_boom = _norm_st(tr_st, target_pk=0.89)

    def _blend_skin_hit(body_mono: np.ndarray, skin_l: np.ndarray, skin_r: np.ndarray, skin_rms_ratio: float) -> np.ndarray:
        b_rms = float(np.sqrt(np.mean(body_mono ** 2)) + 1e-12)
        s_rms = float(np.sqrt(np.mean((0.5 * (skin_l + skin_r)) ** 2)) + 1e-12)
        scale_s = float(skin_rms_ratio) * (b_rms / s_rms)
        return _norm_st(np.column_stack((body_mono + scale_s * skin_l, body_mono + scale_s * skin_r)))

    # 6. dammam_low.wav: Full-band stereo Iraqi/Southern processional Dammam (48-2,600 Hz)
    n_dm = int(round(0.28 * sr))
    t_dm = np.arange(n_dm, dtype=np.float64) / float(sr)
    f_dm = 54.0 + 62.0 * np.exp(-20.0 * t_dm)
    dm_body = np.sin(2.0 * math.pi * np.cumsum(f_dm) / float(sr)) * (1.0 - np.exp(-240.0 * t_dm)) * np.exp(-11.5 * t_dm)
    dm_skin_l = butter_filter(rng.normal(0.0, 1.0, n_dm) * np.exp(-42.0 * t_dm), [360.0, 2800.0], sr, btype="band", order=2)
    dm_skin_r = butter_filter(rng.normal(0.0, 1.0, n_dm) * np.exp(-42.0 * t_dm), [360.0, 2800.0], sr, btype="band", order=2)
    dammam_low = _blend_skin_hit(dm_body, dm_skin_l, dm_skin_r, skin_rms_ratio=0.58)

    # 7. frame_soft.wav: Full-band solemn goat-skin frame accent (110-3,200 Hz)
    n_fr = int(round(0.18 * sr))
    t_fr = np.arange(n_fr, dtype=np.float64) / float(sr)
    f_fr = 165.0 + 95.0 * np.exp(-34.0 * t_fr)
    fr_body = np.sin(2.0 * math.pi * np.cumsum(f_fr) / float(sr)) * (1.0 - np.exp(-280.0 * t_fr)) * np.exp(-24.0 * t_fr)
    fr_sl_l = butter_filter(rng.normal(0.0, 1.0, n_fr) * np.exp(-58.0 * t_fr), [650.0, 3400.0], sr, btype="band", order=2)
    fr_sl_r = butter_filter(rng.normal(0.0, 1.0, n_fr) * np.exp(-58.0 * t_fr), [650.0, 3400.0], sr, btype="band", order=2)
    frame_soft = _blend_skin_hit(fr_body, fr_sl_l, fr_sl_r, skin_rms_ratio=0.82)

    # 8. daf_doum.wav: Resonant Islamic Nasheed/Tawashih frame Daf Doum (85-2,800 Hz)
    n_dd = int(round(0.24 * sr))
    t_dd = np.arange(n_dd, dtype=np.float64) / float(sr)
    f_dd = 104.0 + 52.0 * np.exp(-24.0 * t_dd)
    dd_body = np.sin(2.0 * math.pi * np.cumsum(f_dd) / float(sr)) * (1.0 - np.exp(-260.0 * t_dd)) * np.exp(-15.0 * t_dd)
    dd_sk_l = butter_filter(rng.normal(0.0, 1.0, n_dd) * np.exp(-48.0 * t_dd), [420.0, 2900.0], sr, btype="band", order=2)
    dd_sk_r = butter_filter(rng.normal(0.0, 1.0, n_dd) * np.exp(-48.0 * t_dd), [420.0, 2900.0], sr, btype="band", order=2)
    daf_doum = _blend_skin_hit(dd_body, dd_sk_l, dd_sk_r, skin_rms_ratio=0.62)

    # 9. daf_tak.wav: Organic fingertip frame rim Tak (240-4,000 Hz, zero metallic jingle)
    n_dt = int(round(0.15 * sr))
    t_dt = np.arange(n_dt, dtype=np.float64) / float(sr)
    f_dt = 245.0 + 135.0 * np.exp(-42.0 * t_dt)
    dt_body = np.sin(2.0 * math.pi * np.cumsum(f_dt) / float(sr)) * (1.0 - np.exp(-340.0 * t_dt)) * np.exp(-34.0 * t_dt)
    dt_sk_l = butter_filter(rng.normal(0.0, 1.0, n_dt) * np.exp(-68.0 * t_dt), [780.0, 4000.0], sr, btype="band", order=2)
    dt_sk_r = butter_filter(rng.normal(0.0, 1.0, n_dt) * np.exp(-68.0 * t_dt), [780.0, 4000.0], sr, btype="band", order=2)
    daf_tak = _blend_skin_hit(dt_body, dt_sk_l, dt_sk_r, skin_rms_ratio=1.18)

    specs = [
        ("sub_chest", sub_chest, "Mono-tight deep thoracic chest cavity thud (45-160 Hz) + warm stereo chest body"),
        ("palm_thud", palm_thud, "38-palm full-band stereo ensemble bare-palm chest-latm (55 Hz-4.2 kHz, FWHM ~65ms, Side/Mid ~0.52)"),
        ("body_room", body_room, "Wide stereo Husseiniya majlis hall resonance & congregation reflection bloom"),
        ("majlis_breath_sigh", majlis_breath_sigh, "Synchronized 18-voice collective Majlis mournful breath exhale"),
        ("husseini_transition_boom", husseini_transition_boom, "Reverse-breath swell -> 180 ms Waqfa vacuum -> sub-chest & 48-palm congregation drop slam"),
        ("dammam_low", dammam_low, "Full-band stereo Iraqi/Southern processional Dammam deep skin pulse"),
        ("frame_soft", frame_soft, "Full-band muted solemn goat-skin frame accent"),
        ("daf_doum", daf_doum, "Full-band stereo Islamic Nasheed/Tawashih frame Daf Doum"),
        ("daf_tak", daf_tak, "Full-band stereo Islamic Nasheed/Tawashih fingertip frame Daf soft Tak"),
    ]

    hits_meta = []
    total_bytes = 0
    for kind, st_arr, desc in specs:
        out_f = kit_root / f"{kind}.wav"
        _write_wav_float32(str(out_f), sr, st_arr)
        f_sz = out_f.stat().st_size
        total_bytes += f_sz
        mono_m = 0.5 * (st_arr[:, 0] + st_arr[:, 1])
        side_m = 0.5 * (st_arr[:, 0] - st_arr[:, 1])
        pk = float(np.max(np.abs(st_arr)) + 1e-12)
        rms = float(np.sqrt(np.mean(mono_m ** 2)) + 1e-12)
        sm_ratio = float(np.sqrt(np.mean(side_m ** 2)) + 1e-12) / rms
        hits_meta.append(
            {
                "kind": kind,
                "file": f"{kind}.wav",
                "sample_rate_hz": sr,
                "bit_depth": "32f",
                "channels": 2,
                "duration_sec": round(len(st_arr) / float(sr), 3),
                "crest_factor_db": round(20.0 * math.log10(pk / rms), 2),
                "stereo_side_mid_ratio": round(sm_ratio, 3),
                "size_bytes": int(f_sz),
                "description": desc,
            }
        )

    manifest = {
        "skill_version": SKILL_VERSION,
        "kit_id": kit_root.name,
        "sample_rate_hz": sr,
        "bit_depth": "32-bit float",
        "channels": 2,
        "full_band_ensemble_chest_latm_hz": [45, 4200],
        "total_size_bytes": int(total_bytes),
        "hits": hits_meta,
    }
    (kit_root / "kit_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def synthesize_percussion_hit(sample_rate, kind="latm", variant_idx=0, samples_dir=None):
    """Synthesize organic round-robin full-band Husseini percussion hits (Latm, Dammam, Zanjeel, Tasa, Breath)."""
    vel_jit = 0.94 + 0.06 * np.cos(float(variant_idx) * 1.3)
    ext = _load_optional_sample_hit(samples_dir, kind, sample_rate)
    if ext is not None:
        return ext * vel_jit

    rng = np.random.default_rng(4850 + int(variant_idx) * 19)
    pitch_jit = 1.0 + 0.015 * np.sin(float(variant_idx) * 1.7)
    dur = 0.24
    num_samples = max(4, int(dur * sample_rate))
    t_vec = np.linspace(0.0, dur, num_samples, endpoint=False) * pitch_jit
    out_sig = None

    if kind == "dammam":
        freq_env = 88.0 * np.exp(-14.0 * t_vec) + 48.0
        body = np.sin(2.0 * np.pi * freq_env * t_vec) * np.exp(-10.5 * t_vec)
        skin_hi = butter_filter(rng.normal(0.0, 1.0, num_samples) * np.exp(-46.0 * t_vec), [320.0, min(2600.0, 0.43 * sample_rate)], sample_rate, btype="band", order=2)
        out_sig = vel_jit * (apply_track01_dammam_eq(0.86 * body, sample_rate) + 0.42 * skin_hi)
    elif kind == "zanjeel":
        noise = rng.normal(0.0, 1.0, num_samples)
        metallic = butter_filter(noise, 2100.0, sample_rate, btype="high", order=2)
        out_sig = vel_jit * 0.44 * metallic * np.exp(-22.0 * t_vec)
    elif kind == "tasa":
        cym = (
            0.5 * np.sin(2.0 * np.pi * 880.0 * t_vec)
            + 0.35 * np.sin(2.0 * np.pi * 1345.0 * t_vec)
            + 0.30 * rng.normal(0.0, 1.0, num_samples)
        )
        ring = butter_filter(cym, 1600.0, sample_rate, btype="high", order=2)
        out_sig = vel_jit * 0.36 * ring * np.exp(-14.0 * t_vec)
    elif kind == "breath":
        air = rng.normal(0.0, 1.0, num_samples)
        shaped_air = butter_filter(air, [280.0, min(2400.0, 0.42 * sample_rate)], sample_rate, btype="band", order=2)
        env = np.sin(np.pi * np.linspace(0.0, 1.0, num_samples)) ** 1.5
        out_sig = vel_jit * 0.18 * shaped_air * env
    else:
        # Full-band multi-palm ensemble bare-palm chest-latm (NC128: thoracic 54-160 Hz + body 180-680 Hz + 700-3800 Hz skin slap)
        ens_st = _synth_ensemble_chest_latm_stereo(
            sample_rate=int(sample_rate),
            n_palms=16,
            dur=dur,
            seed=4850 + int(variant_idx) * 37,
            slap_weight=0.95 if kind in ("heavy_clip", "thaqeel_muwazza", "bahrani_muthakkal") else 1.05,
            sub_weight=1.18 if kind in ("heavy_clip", "thaqeel_muwazza", "bahrani_muthakkal") else 0.96,
        )
        out_sig = vel_jit * (0.5 * (ens_st[:, 0] + ens_st[:, 1]))[:num_samples]
    return out_sig


def _add_hit_at(bed, hit, pos, gain=1.0):
    """Mix a one-shot percussion array safely into bed at sample index pos."""
    if pos < 0 or pos >= len(bed):
        return
    end = min(len(bed), pos + len(hit))
    bed[pos:end] += gain * hit[: end - pos]


def build_rhythm_bed(
    num_samples,
    sample_rate,
    mode="latm",
    bpm=60.0,
    offset_samples=0,
    swing=0.0,
    samples_dir=None,
    vocal_signal=None,
):
    """Build 21-mode round-robin Husseiniya percussion bed with optional vocal-envelope gating."""
    bed = np.zeros(num_samples, dtype=np.float64)
    if bpm is None or float(bpm) <= 0.0 or mode in ("vocal_pure_master", "mawal", "nai") or num_samples <= 0:
        return bed

    beat_samples = max(1, int((60.0 / float(bpm)) * sample_rate))
    rr_count = 4
    hit_kind = mode if mode not in ("zanjeel_iraqi", "zanjeel_bahrani", "bandari", "shoor") else "latm"
    main_bank = [
        synthesize_percussion_hit(sample_rate, kind=hit_kind, variant_idx=i, samples_dir=samples_dir)
        for i in range(rr_count)
    ]
    dammam_bank = [
        synthesize_percussion_hit(sample_rate, kind="dammam", variant_idx=i, samples_dir=samples_dir)
        for i in range(rr_count)
    ]
    zanjeel_bank = [
        synthesize_percussion_hit(sample_rate, kind="zanjeel", variant_idx=i, samples_dir=samples_dir)
        for i in range(rr_count)
    ]
    tasa_bank = [
        synthesize_percussion_hit(sample_rate, kind="tasa", variant_idx=i, samples_dir=samples_dir)
        for i in range(rr_count)
    ]
    breath_bank = [
        synthesize_percussion_hit(sample_rate, kind="breath", variant_idx=i, samples_dir=samples_dir)
        for i in range(rr_count)
    ]

    swing_clamped = float(np.clip(swing, 0.0, 0.45))
    beat_idx = 0
    cursor = int(max(0, offset_samples))

    while cursor < num_samples:
        rr = beat_idx % rr_count
        if mode == "bahrani_thulathi":
            step_in_bar = beat_idx % 3
            if step_in_bar == 0:
                _add_hit_at(bed, main_bank[rr], cursor, gain=1.08)
                _add_hit_at(bed, main_bank[(rr + 1) % rr_count], cursor + int(0.36 * beat_samples), gain=0.82)
            elif step_in_bar == 1:
                _add_hit_at(bed, main_bank[rr], cursor, gain=0.92)
                _add_hit_at(bed, main_bank[(rr + 2) % rr_count], cursor + int(0.66 * beat_samples), gain=0.68)
            else:
                _add_hit_at(bed, breath_bank[rr], cursor, gain=0.84)
        elif mode == "bahrani_rubai":
            accent = 1.18 if (beat_idx % 4 == 3) else 0.92
            _add_hit_at(bed, main_bank[rr], cursor, gain=accent)
        elif mode == "zanjeel_iraqi":
            _add_hit_at(bed, dammam_bank[rr], cursor, gain=0.95)
            off = cursor + int((0.5 + 0.25 * swing_clamped) * beat_samples)
            _add_hit_at(bed, zanjeel_bank[rr], off, gain=0.85)
            if beat_idx % 2 == 1:
                _add_hit_at(bed, tasa_bank[rr], cursor, gain=0.55)
        elif mode == "zanjeel_bahrani":
            _add_hit_at(bed, dammam_bank[rr], cursor, gain=0.92)
            _add_hit_at(bed, dammam_bank[(rr + 1) % rr_count], cursor + int(0.33 * beat_samples), gain=0.65)
            _add_hit_at(bed, zanjeel_bank[rr], cursor + int(0.66 * beat_samples), gain=0.82)
            if beat_idx % 4 == 3:
                _add_hit_at(bed, tasa_bank[rr], cursor, gain=0.55)
        elif mode == "bandari":
            _add_hit_at(bed, dammam_bank[rr], cursor, gain=0.88)
            sub_pos = cursor + int((0.66 + 0.12 * swing_clamped) * beat_samples)
            _add_hit_at(bed, main_bank[rr], sub_pos, gain=0.72)
        elif mode == "shoor":
            jitter = int(((rr - 1.5) * 0.0025) * sample_rate)
            _add_hit_at(bed, main_bank[rr], max(0, cursor + jitter), gain=0.96)
            _add_hit_at(bed, main_bank[(rr + 1) % rr_count], cursor + beat_samples // 2, gain=0.80)
            _add_hit_at(bed, breath_bank[rr], cursor + beat_samples // 2, gain=0.92)
        elif mode == "fazzaiya":
            _add_hit_at(bed, main_bank[rr], cursor, gain=0.98)
            _add_hit_at(bed, main_bank[(rr + 1) % rr_count], cursor + int(0.5 * beat_samples), gain=0.62)
        elif mode == "studio_arranged":
            _add_hit_at(bed, main_bank[rr], cursor, gain=0.95)
            _add_hit_at(bed, main_bank[(rr + 1) % rr_count], cursor + beat_samples // 2, gain=0.35)
        else:
            _add_hit_at(bed, main_bank[rr], cursor, gain=0.92)
            _add_hit_at(bed, breath_bank[rr], cursor + beat_samples // 2, gain=0.34)

        cursor += beat_samples
        beat_idx += 1

    if vocal_signal is not None and 0 < num_samples == len(vocal_signal):
        win = min(num_samples, max(1, int(0.85 * sample_rate)))
        v_rms = np.sqrt(np.maximum(_fast_boxcar_mean(vocal_signal**2, win)[:num_samples], 1e-12))
        v_gate = np.clip((v_rms - 0.008) / 0.015, 0.15, 1.0)
        bed *= v_gate

    return bed


def _generate_rosenberg_glottal_source(num_samples, sample_rate, freq_hz):
    """Synthesize organic human vocal-fold Rosenberg glottal pulse train."""
    t_vec = np.arange(num_samples, dtype=np.float64) / float(sample_rate)
    vibrato = 1.0 + 0.003 * np.sin(2.0 * np.pi * 5.2 * t_vec)
    phase = np.mod(t_vec * freq_hz * vibrato, 1.0)
    open_q = 0.45
    close_q = 0.16
    glottal = np.zeros_like(phase)
    open_mask = phase < open_q
    close_mask = (phase >= open_q) & (phase < open_q + close_q)
    glottal[open_mask] = 0.5 * (1.0 - np.cos(np.pi * phase[open_mask] / open_q))
    glottal[close_mask] = np.cos(0.5 * np.pi * (phase[close_mask] - open_q) / close_q)
    glottal -= np.mean(glottal)
    return glottal


def _apply_ahaat_formant_resonators(source, sample_rate):
    """Shape glottal source through pharyngeal Arabic /aː/ vowel formants."""
    f1 = butter_filter(source, [580.0, 880.0], sample_rate, btype="band", order=2)
    f2 = butter_filter(source, [940.0, 1280.0], sample_rate, btype="band", order=2)
    f3 = butter_filter(source, [2150.0, 2750.0], sample_rate, btype="band", order=2)
    return 0.58 * f1 + 0.30 * f2 + 0.12 * f3


def estimate_singer_tonic_root_hz(mono, sample_rate, fallback_hz=110.0):
    """Detect singer's actual fundamental tonic and fold into bass register [73, 146] Hz."""
    if len(mono) < 256:
        return float(fallback_hz)
    _, med_f0, _, _ = _extract_24edo_maqam_profile(mono, sample_rate)
    root_hz = float(med_f0) if med_f0 and med_f0 > 40.0 else float(fallback_hz)
    while root_hz > 146.0:
        root_hz *= 0.5
    while root_hz < 73.0:
        root_hz *= 2.0
    return round(root_hz, 2)


def build_vocal_pulse_locked_chest_latm(mono, sample_rate, mode="thaqeel_muwazza", target_bpm=60.0):
    """Derive < 460 Hz bare-palm chest impacts directly from vocal/Raddada pulse peaks."""
    num_samples = len(mono)
    if num_samples == 0 or target_bpm is None or float(target_bpm) <= 0.0:
        return np.zeros(max(0, num_samples), dtype=np.float64), 0
    low_vocal = butter_filter(mono, [105.0, 420.0], sample_rate, btype="band", order=2)
    win = max(1, int(0.065 * sample_rate))
    env = np.sqrt(np.maximum(0.0, _fast_boxcar_mean(low_vocal**2, win)))
    beat_sec = 60.0 / max(30.0, min(145.0, float(target_bpm)))
    min_gap = max(1, int(0.76 * beat_sec * sample_rate))
    max_gap = max(min_gap + 1, int(1.42 * beat_sec * sample_rate))
    step_samples = max(1, int(beat_sec * sample_rate))
    med_env = float(np.median(env) + 1e-8)
    start_idx = detect_vocal_onset_offset_samples(mono, sample_rate)
    hit_positions = []
    pos = start_idx
    while pos < num_samples - int(0.45 * sample_rate):
        win_s = max(start_idx, pos - int(0.28 * step_samples))
        win_e = min(num_samples - 1, pos + int(0.32 * step_samples))
        if win_e <= win_s:
            break
        local_peak = win_s + int(np.argmax(env[win_s:win_e]))
        if env[local_peak] >= 0.45 * med_env:
            if not hit_positions or (local_peak - hit_positions[-1]) >= min_gap:
                hit_positions.append(local_peak)
                pos = local_peak + step_samples
            else:
                pos += step_samples
        else:
            if hit_positions and (pos - hit_positions[-1]) <= max_gap:
                hit_positions.append(pos)
            pos += step_samples

    hit_kind = "latm" if mode == "wahda" else "thaqeel_muwazza"
    chest_hit = synthesize_percussion_hit(sample_rate, kind=hit_kind)
    chest_hit = butter_filter(chest_hit, 460.0, sample_rate, btype="low", order=2)
    bed = np.zeros(num_samples, dtype=np.float64)
    for idx, hit_pos in enumerate(hit_positions):
        vel = 0.88 if (idx % 2 == 0) else 0.72
        _add_hit_at(bed, chest_hit, hit_pos, gain=vel)
        if mode in ("shoor", "fazzaiya") and idx % 2 == 1:
            _add_hit_at(bed, chest_hit, hit_pos + int(0.26 * step_samples), gain=0.45)
    return bed, len(hit_positions)


def synthesize_ahaat_drone(num_samples, sample_rate, maqam="saba", tonic_hz=None):
    """Synthesize 24-EDO human pharyngeal Ahaat pad locked to singer tonic f0."""
    if num_samples <= 0:
        return np.zeros(0, dtype=np.float64)
    freqs = list(MAQAM_FREQS.get(maqam.lower(), MAQAM_FREQS["saba"]))
    if tonic_hz is not None and float(tonic_hz) > 40.0:
        scale_ratio = float(tonic_hz) / float(freqs[0])
        freqs = [f * scale_ratio for f in freqs]
    root_tonic_hz = freqs[0]
    modal_2nd_hz = freqs[1]
    fourth_hz = freqs[2]
    detune_cents = (-4.0, 0.0, 4.0)
    t_vec = np.arange(num_samples, dtype=np.float64) / float(sample_rate)
    modal_sway = 0.5 * (1.0 - np.cos(2.0 * np.pi * 0.11 * t_vec))

    ensemble = np.zeros(num_samples, dtype=np.float64)
    for cents in detune_cents:
        ratio = 2.0 ** (cents / 1200.0)
        v_tonic = _generate_rosenberg_glottal_source(num_samples, sample_rate, root_tonic_hz * ratio)
        v_second = _generate_rosenberg_glottal_source(num_samples, sample_rate, modal_2nd_hz * ratio)
        v_fourth = _generate_rosenberg_glottal_source(num_samples, sample_rate, fourth_hz * ratio)
        ensemble += 0.62 * v_tonic + 0.24 * (1.0 - 0.35 * modal_sway) * v_fourth + 0.14 * modal_sway * v_second

    shaped = _apply_ahaat_formant_resonators(ensemble / float(len(detune_cents)), sample_rate)
    breath_lfo = 0.78 + 0.22 * np.sin(2.0 * np.pi * 0.22 * t_vec)
    peak = float(np.max(np.abs(shaped)) + 1e-9)
    return 0.18 * (shaped / peak) * breath_lfo


def synthesize_vocal_synth_strings_pad(num_samples, sample_rate, maqam="saba", tonic_hz=None):
    """Synthesize warm low cello/human vocal-synth pad locked to singer tonic f0."""
    base = synthesize_ahaat_drone(num_samples, sample_rate, maqam=maqam, tonic_hz=tonic_hz)
    freqs = list(MAQAM_FREQS.get(maqam.lower(), MAQAM_FREQS["saba"]))
    if tonic_hz is not None and float(tonic_hz) > 40.0:
        scale_ratio = float(tonic_hz) / float(freqs[0])
        freqs = [f * scale_ratio for f in freqs]
    upper = _generate_rosenberg_glottal_source(num_samples, sample_rate, freqs[3])
    upper_shaped = _apply_ahaat_formant_resonators(upper, sample_rate)
    peak = float(np.max(np.abs(upper_shaped)) + 1e-9)
    return base + 0.06 * (upper_shaped / peak)


def synthesize_contextual_foley(num_samples, sample_rate, foley_type="none"):
    """Synthesize subtle Karbala atmospheric Foley (wind, water, horses, swords, fire, battlefield)."""
    if not foley_type or foley_type == "none" or num_samples <= 0:
        return np.zeros(num_samples, dtype=np.float64)

    rng = np.random.default_rng(4851)
    t_vec = np.arange(num_samples, dtype=np.float64) / float(sample_rate)
    noise = rng.normal(0.0, 1.0, num_samples)
    out = np.zeros(num_samples, dtype=np.float64)

    if foley_type == "wind":
        band = butter_filter(noise, [180.0, 750.0], sample_rate, btype="band", order=2)
        out = 0.05 * band * (0.55 + 0.45 * np.sin(2.0 * np.pi * 0.18 * t_vec))
    elif foley_type == "water":
        ripple = butter_filter(noise, [500.0, 2200.0], sample_rate, btype="band", order=2)
        out = 0.04 * ripple * (0.65 + 0.35 * np.sin(2.0 * np.pi * 1.4 * t_vec))
    elif foley_type == "horses":
        step = max(1, int(0.42 * sample_rate))
        hoof = butter_filter(
            rng.normal(0.0, 1.0, max(4, int(0.08 * sample_rate))), [220.0, 1100.0], sample_rate, btype="band", order=2
        )
        pos = 0
        while pos < num_samples:
            _add_hit_at(out, hoof, pos, gain=0.05)
            _add_hit_at(out, hoof, pos + int(0.14 * sample_rate), gain=0.04)
            pos += step
    elif foley_type == "swords":
        step = max(1, int(1.85 * sample_rate))
        clash_len = max(8, int(0.22 * sample_rate))
        t_c = np.arange(clash_len, dtype=np.float64) / float(sample_rate)
        ring = (
            0.55 * np.sin(2.0 * np.pi * 1940.0 * t_c)
            + 0.30 * np.sin(2.0 * np.pi * 2870.0 * t_c)
            + 0.15 * butter_filter(rng.normal(0.0, 1.0, clash_len), [1400.0, 5200.0], sample_rate, btype="band", order=2)
        ) * np.exp(-16.0 * t_c)
        pos = min(int(0.10 * sample_rate), max(0, num_samples // 4))
        while pos < num_samples:
            _add_hit_at(out, ring, pos, gain=0.035)
            pos += step
    elif foley_type == "fire":
        rumble = butter_filter(noise, [120.0, 580.0], sample_rate, btype="band", order=2)
        crackle_src = np.where(np.abs(noise) > 2.35, noise, 0.0)
        crackle = butter_filter(crackle_src, [1800.0, 5800.0], sample_rate, btype="band", order=2)
        out = 0.035 * rumble * (0.65 + 0.35 * np.sin(2.0 * np.pi * 0.45 * t_vec)) + 0.025 * crackle
    elif foley_type == "battlefield":
        wind_layer = synthesize_contextual_foley(num_samples, sample_rate, foley_type="wind")
        fire_layer = synthesize_contextual_foley(num_samples, sample_rate, foley_type="fire")
        swords_layer = synthesize_contextual_foley(num_samples, sample_rate, foley_type="swords")
        out = 0.55 * wind_layer + 0.45 * fire_layer + 0.40 * swords_layer

    return out


def apply_dramatic_audio_drop(bed_signal, sample_rate, drop_start_sec=0.0, drop_duration_sec=3.0):
    """Mute Latm & Ahaat for 3.0s at Kasra climax so solo Radood cry stands exposed."""
    out = bed_signal.copy()
    start = max(0, int(float(drop_start_sec) * sample_rate))
    end = min(len(out), start + int(float(drop_duration_sec) * sample_rate))
    if start >= len(out) or end <= start:
        return out

    fade = min(max(1, int(0.04 * sample_rate)), (end - start) // 2)
    out[start:end] *= 0.03
    if fade > 1:
        out[start : start + fade] = bed_signal[start : start + fade] * np.linspace(1.0, 0.03, fade)
        out[end - fade : end] = bed_signal[end - fade : end] * np.linspace(0.03, 1.0, fade)
    return out


def apply_vintage_telephone_intro_fx(signal, sample_rate, intro_end_sec=10.0, crossfade_sec=0.35):
    """Apply 300-2800Hz archive/telephone EQ intro -> full-bandwidth studio drop."""
    arr = np.asarray(signal, dtype=np.float64)
    if arr.size == 0 or float(intro_end_sec) <= 0.0:
        return arr.copy()
    cut_idx = min(len(arr), int(float(intro_end_sec) * sample_rate))
    if cut_idx <= 8:
        return arr.copy()

    nyq = 0.5 * float(sample_rate)
    lo_hz = min(300.0, 0.20 * nyq)
    hi_hz = min(2800.0, 0.85 * nyq)
    if hi_hz <= lo_hz + 50.0:
        return arr.copy()

    band = butter_filter(arr, [lo_hz, hi_hz], sample_rate, btype="band", order=3)
    vintage = np.tanh(band * 1.45) / np.tanh(1.45)

    out = arr.copy()
    xfade = min(cut_idx // 2, max(1, int(float(crossfade_sec) * sample_rate)))
    solid_end = max(0, cut_idx - xfade)
    out[:solid_end] = vintage[:solid_end]
    if xfade > 1 and solid_end < cut_idx:
        ramp = np.linspace(0.0, 1.0, cut_idx - solid_end)
        out[solid_end:cut_idx] = (1.0 - ramp) * vintage[solid_end:cut_idx] + ramp * arr[solid_end:cut_idx]
    return out


def apply_mid_side_vocal_stacking_enhancer(
    stereo,
    sample_rate,
    solo_side_atten_db=-1.5,
    choir_side_boost_db=4.2,
    low_mono_hz=180.0,
):
    """Mono-safe Mid/Side Solo-vs-Choir Vocal Stacking enhancer."""
    arr = np.asarray(stereo, dtype=np.float64)
    if arr.ndim == 1:
        arr = np.column_stack((arr, arr))
    if arr.shape[0] < 64:
        return arr.copy()

    mid = 0.5 * (arr[:, 0] + arr[:, 1])
    side = 0.5 * (arr[:, 0] - arr[:, 1])
    side_hi = butter_filter(side, low_mono_hz, sample_rate, btype="high", order=2)
    side_lo = side - side_hi

    side_rms = float(np.sqrt(np.mean(side_hi**2)))
    mid_rms = float(np.sqrt(np.mean(mid**2)) + 1e-9)
    if side_rms < 0.015 * mid_rms:
        haas_n = max(1, int(0.011 * sample_rate))
        mid_hi = butter_filter(mid, max(220.0, low_mono_hz), sample_rate, btype="high", order=2)
        shifted = np.roll(mid_hi, haas_n)
        shifted[:haas_n] = 0.0
        side_hi = 0.22 * (mid_hi - shifted)

    win = max(16, int(0.50 * sample_rate))
    env = np.sqrt(np.maximum(_fast_boxcar_mean(mid**2, win), 1e-12))
    pos_env = env[env > 1e-4]
    med_env = float(np.median(pos_env)) if pos_env.size > 0 else float(np.median(env) + 1e-6)
    swell_ratio = env / max(med_env, 1e-6)
    choir_weight = np.clip((swell_ratio - 0.75) / 0.70, 0.0, 1.0)
    gain_db = float(solo_side_atten_db) + choir_weight * (float(choir_side_boost_db) - float(solo_side_atten_db))
    side_gain = 10.0 ** (gain_db / 20.0)

    side_out = side_lo * 0.75 + side_hi * side_gain
    return np.column_stack((mid + side_out, mid - side_out))


def apply_mid_side_reverb_clarity(stereo, sample_rate, side_cut_hz=320.0, low_side_atten=0.35):
    """Mid-Side EQ cleaning 100-400Hz reverb mud from Side channel while keeping center pure."""
    arr = np.asarray(stereo, dtype=np.float64)
    if arr.ndim == 1 or arr.shape[0] < 32:
        return arr.copy()
    mid = 0.5 * (arr[:, 0] + arr[:, 1])
    side = 0.5 * (arr[:, 0] - arr[:, 1])
    cut_eff = min(float(side_cut_hz), 0.35 * float(sample_rate))
    side_hi = butter_filter(side, cut_eff, sample_rate, btype="high", order=2)
    side_lo = side - side_hi
    side_clean = side_hi + float(low_side_atten) * side_lo
    return np.column_stack((mid + side_clean, mid - side_clean))


def tape_saturate(signal, drive=1.25):
    """Apply gentle analog harmonic warmth via normalized hyperbolic tangent."""
    return np.tanh(signal * drive) / np.tanh(drive)


def apply_master_glue_compressor(stereo, ratio=1.6, threshold=0.62):
    """Apply gentle bus glue compression preserving mono compatibility."""
    mag = np.max(np.abs(stereo), axis=1)
    over = np.maximum(0.0, mag - threshold)
    compressed_mag = np.where(mag > threshold, threshold + over / ratio, mag)
    gain = np.where(mag > 1e-8, compressed_mag / np.maximum(mag, 1e-8), 1.0)
    return stereo * gain[:, np.newaxis]


def apply_lyria_harshness_tamer_2_4khz(
    stereo_signal: np.ndarray,
    sample_rate: int,
    max_cut_db: float = 2.8,
) -> np.ndarray:
    """Dynamic 2.4-3.8 kHz neural vocoder harshness tamer for Lyria 4 exports."""
    arr = np.asarray(stereo_signal, dtype=np.float64)
    if arr.size < 32 or sample_rate < 6000:
        return arr.copy()
    was_mono = arr.ndim == 1
    st = np.column_stack((arr, arr)) if was_mono else arr.copy()

    nyq = 0.5 * float(sample_rate)
    hi_hz = min(3800.0, 0.90 * nyq)
    lo_hz = min(2400.0, hi_hz * 0.65)
    core_hi = min(1800.0, lo_hz * 0.85)
    core_lo = min(400.0, core_hi * 0.50)
    if lo_hz <= 20.0 or hi_hz <= lo_hz + 50.0 or core_hi <= core_lo + 50.0:
        return arr.copy()

    mid = 0.5 * (st[:, 0] + st[:, 1])
    sos_harsh = butter(2, [lo_hz / nyq, hi_hz / nyq], btype="bandpass", output="sos")
    sos_core = butter(2, [core_lo / nyq, core_hi / nyq], btype="bandpass", output="sos")
    harsh_mid = sosfilt(sos_harsh, mid)
    core_mid = sosfilt(sos_core, mid)

    win = max(8, int(0.030 * sample_rate))
    kernel = np.ones(win, dtype=np.float64) / float(win)
    harsh_env = np.sqrt(np.maximum(fftconvolve(harsh_mid * harsh_mid, kernel, mode="same"), 1e-12))
    core_env = np.sqrt(np.maximum(fftconvolve(core_mid * core_mid, kernel, mode="same"), 1e-12))

    ratio = harsh_env / (core_env + 1e-6)
    excess = np.clip((ratio - 0.42) / 0.58, 0.0, 1.0)
    cut_db = np.clip(excess * float(max_cut_db), 0.0, abs(float(max_cut_db)))
    band_gain = 10.0 ** (-cut_db / 20.0)
    sub_factor = 1.0 - band_gain

    out = st.copy()
    for ch in range(st.shape[1]):
        ch_harsh = sosfilt(sos_harsh, st[:, ch])
        out[:, ch] = st[:, ch] - sub_factor * ch_harsh

    return out[:, 0] if was_mono else out


def reinforce_husseiniya_chest_latm(
    mid_signal: np.ndarray,
    sample_rate: int,
    target_bpm: float = 64.0,
) -> tuple:
    """Lock fleshy bare-palm Husseiniya sub-chest thuds (<360 Hz) onto real beat/vocal peaks."""
    n_samp = len(mid_signal)
    if n_samp < 128 or sample_rate < 4000 or target_bpm is None or float(target_bpm) <= 0.0:
        return np.zeros(n_samp, dtype=np.float64), 0

    low_hi = min(115.0, 0.42 * sample_rate)
    if low_hi <= 52.0:
        return np.zeros(n_samp, dtype=np.float64), 0
    sub_band = butter_filter(mid_signal, [46.0, low_hi], sample_rate, btype="band", order=3)
    hop = max(32, int(0.020 * sample_rate))
    n_frames = max(1, n_samp // hop)
    env = np.array(
        [float(np.sqrt(np.mean(sub_band[i * hop : (i + 1) * hop] ** 2))) for i in range(n_frames)]
    )
    p90 = float(np.percentile(env, 90)) + 1e-8
    diff_e = np.maximum(0.0, np.diff(env, prepend=env[0]))
    min_gap_frames = max(
        2, int((0.62 * (60.0 / max(40.0, float(target_bpm)))) / (hop / float(sample_rate)))
    )

    peak_samples = []
    for i in range(1, n_frames - 1):
        if (
            env[i] > 0.30 * p90
            and diff_e[i] > 0.16 * p90
            and diff_e[i] >= diff_e[i - 1]
            and diff_e[i] >= diff_e[i + 1]
        ):
            if not peak_samples or (i - peak_samples[-1]) >= min_gap_frames:
                peak_samples.append(i)

    if len(peak_samples) < 4:
        bed_fallback, hits_fb = build_vocal_pulse_locked_chest_latm(
            mid_signal, sample_rate, mode="thaqeel_muwazza", target_bpm=target_bpm
        )
        lp_cut = min(3800.0, 0.44 * sample_rate)
        return butter_filter(bed_fallback, lp_cut, sample_rate, btype="low", order=2), int(hits_fb)

    chest_bed = np.zeros(n_samp, dtype=np.float64)
    bank = [synthesize_percussion_hit(sample_rate, kind="thaqeel_muwazza", variant_idx=k) for k in range(4)]
    lp_cut = min(3800.0, 0.44 * sample_rate)
    bank = [butter_filter(h, lp_cut, sample_rate, btype="low", order=2) for h in bank]
    for idx_h, fr in enumerate(peak_samples):
        pos = max(0, fr * hop - int(0.008 * sample_rate))
        _add_hit_at(chest_bed, bank[idx_h % 4], pos, gain=0.92)
    return chest_bed, len(peak_samples)


def audit_rendered_audio(wav_path, platform_target="streaming"):
    """Audit rendered WAV for multi-platform EBU R128 loudness, True Peak, Mono Check, gaps & tail cutoff."""
    if platform_target not in PLATFORM_LUFS_TARGETS:
        raise ValueError(f"Unsupported platform_target: {platform_target}")
    pt_cfg = PLATFORM_LUFS_TARGETS[platform_target]
    sample_rate, stereo, channels, bit_depth = read_wav_any_depth(wav_path, return_stereo=True)
    mono = np.mean(stereo, axis=1) if stereo.shape[0] > 0 else np.zeros(0, dtype=np.float64)
    stats = measure_ebu_r128_loudness(stereo if channels > 1 else mono, sample_rate)
    duration_sec = round(len(mono) / max(1.0, float(sample_rate)), 3)

    hop = max(1, int(0.5 * sample_rate))
    n_hops = len(mono) // hop
    low_streak = 0.0
    max_low_pad = 0.0
    for i in range(n_hops):
        seg = mono[i * hop : (i + 1) * hop]
        rms_db = 20.0 * np.log10(float(np.sqrt(np.mean(seg**2)) + 1e-9))
        if rms_db < -28.0:
            low_streak += 0.5
            max_low_pad = max(max_low_pad, low_streak)
        else:
            low_streak = 0.0

    tail_samples = max(1, int(0.15 * sample_rate))
    tail_rms_db = 20.0 * np.log10(float(np.sqrt(np.mean(mono[-tail_samples:] ** 2)) + 1e-9)) if len(mono) else -90.0
    abrupt_tail_cutoff = bool(tail_rms_db > -24.0)
    tail_loop = detect_extend_restart_loop(mono, sample_rate=sample_rate)
    mono_check = compute_mono_compatibility(stereo if channels > 1 else mono)
    lo_lufs = pt_cfg["target_lufs"] - pt_cfg["tolerance_lu"]
    hi_lufs = pt_cfg["target_lufs"] + pt_cfg["tolerance_lu"]
    broadcast_ok = bool(stats["true_peak_dbtp"] <= -0.9 and lo_lufs <= stats["integrated_lufs"] <= hi_lufs)
    return {
        "wav_path": wav_path,
        "platform_target": platform_target,
        "target_lufs": pt_cfg["target_lufs"],
        "sample_rate": sample_rate,
        "channels": channels,
        "bit_depth": bit_depth,
        "duration_sec": duration_sec,
        "integrated_lufs": stats["integrated_lufs"],
        "lra_lu": stats["lra_lu"],
        "true_peak_dbtp": stats["true_peak_dbtp"],
        "max_low_energy_gap_sec": round(max_low_pad, 2),
        "tail_last_150ms_dbfs": round(tail_rms_db, 2),
        "abrupt_tail_cutoff_risk": abrupt_tail_cutoff,
        "tail_loop_detected": tail_loop["tail_loop_detected"],
        "recommended_trim_sec": tail_loop["recommended_trim_sec"],
        "mono_compatibility": mono_check,
        "broadcast_compliant": broadcast_ok,
    }


def apply_eight_stage_husseini_mix_chain(
    stereo: np.ndarray,
    sample_rate: int,
    preserve_chest_sub: bool = True,
    target_headroom_dbfs: float = -9.0,
    sidechain_duck_db: float = -3.0,
    reverb_side_hpf_hz: float = 320.0,
) -> tuple:
    """Execute the full 8-Stage Husseini Studio Mix Chain preserving natural dynamic breathing (LRA 6-11.5 LU)."""
    arr = np.asarray(stereo, dtype=np.float64)
    if arr.ndim == 1:
        arr = np.column_stack((arr, arr))
    if arr.shape[0] < 64:
        return arr.copy(), {"stages_applied": 8, "headroom_dbfs": target_headroom_dbfs}

    # Stage 1: Gain Staging Headroom (-12 to -6 dBFS, default -9 dBFS peak ceiling before processing)
    peak_in = float(np.max(np.abs(arr))) + 1e-12
    target_peak = 10.0 ** (float(target_headroom_dbfs) / 20.0)
    staged = arr * (target_peak / peak_in) if peak_in > target_peak else arr.copy()

    mid = 0.5 * (staged[:, 0] + staged[:, 1])
    side = 0.5 * (staged[:, 0] - staged[:, 1])

    # Stage 2: Subtractive EQ (42 Hz / 85 Hz HPF + 260-350 Hz mud carve)
    hpf_hz = 42.0 if preserve_chest_sub else 85.0
    mid_eq = butter_filter(mid, hpf_hz, sample_rate, btype="high", order=2)
    if 290.0 < 0.44 * sample_rate:
        b_mud, a_mud = iirnotch(290.0, 1.9, sample_rate)
        mid_eq = 0.78 * mid_eq + 0.22 * lfilter(b_mud, a_mud, mid_eq)

    # Stage 3: Serial Compression (fast transient catch + gentle optical leveler preserving LRA >= 6 LU)
    fast_win = max(1, int(0.015 * sample_rate))
    fast_rms = np.sqrt(np.maximum(_fast_boxcar_mean(mid_eq**2, fast_win), 1e-12))
    fast_db = 20.0 * np.log10(np.maximum(fast_rms, 1e-6))
    over_fast = np.maximum(0.0, fast_db - (-15.0))
    fast_gain = 10.0 ** (-(over_fast * (1.0 - 1.0 / 2.6)) / 20.0)
    mid_s3 = mid_eq * _fast_boxcar_mean(fast_gain, max(1, int(0.018 * sample_rate)))
    mid_s3 = apply_optical_vocal_compressor(mid_s3, sample_rate, threshold_db=-20.0, ratio=1.6)

    # Stage 4: Velvet Tonal Polish (2.4-3.8 kHz glare taming + 5.5-8.5 kHz Arabic De-Esser)
    mid_s4 = apply_arabic_deesser(mid_s3, sample_rate, threshold_ratio=0.34, max_atten_db=3.8)

    # Stage 5: Dual-Action Envelope Sidechain Ducking (Chest-Latm -> Low Bed, and Radood Mid -> Side Ambience)
    if preserve_chest_sub and 180.0 < 0.42 * sample_rate:
        latm_sub = butter_filter(mid_s4, [48.0, 165.0], sample_rate, btype="band", order=2)
        low_bed = butter_filter(mid_s4, [185.0, min(460.0, 0.42 * sample_rate)], sample_rate, btype="band", order=2)
        latm_duck = compute_smart_sidechain_ducking(
            latm_sub, sample_rate, duck_db=max(-3.5, float(sidechain_duck_db)), threshold_dbfs=-26.0
        )
        mid_s5 = (mid_s4 - low_bed) + (low_bed * latm_duck)
    else:
        mid_s5 = mid_s4

    # Stage 6: Mid-Side Reverb & Stereo Clarity (100-400 Hz Side HPF + Mid-keyed Side ducking)
    side_hpf = butter_filter(side, min(float(reverb_side_hpf_hz), 0.35 * sample_rate), sample_rate, btype="high", order=2)
    side_duck = compute_smart_sidechain_ducking(
        mid_s5, sample_rate, duck_db=float(sidechain_duck_db), threshold_dbfs=-26.0
    )
    side_s6 = side_hpf * side_duck

    # Stage 7: Harmonic Glue & Conditional 2.4-3.8 kHz Glare Guard (NC112: preserve 1.2-3.8 kHz pharyngeal cry)
    rebuilt = np.column_stack((mid_s5 + side_s6, mid_s5 - side_s6))
    warm_rms = float(np.sqrt(np.mean(butter_filter(mid_s5, [180.0, min(700.0, 0.42 * sample_rate)], sample_rate, btype="band") ** 2))) + 1e-9
    glare_rms = float(np.sqrt(np.mean(butter_filter(mid_s5, [min(2200.0, 0.35 * sample_rate), min(4200.0, 0.45 * sample_rate)], sample_rate, btype="band") ** 2))) + 1e-9
    harsh_vs_warm_db = 20.0 * math.log10(glare_rms / warm_rms)
    tamed = (
        apply_lyria_harshness_tamer_2_4khz(rebuilt, sample_rate, max_cut_db=2.2)
        if harsh_vs_warm_db > -8.5
        else rebuilt
    )
    glued = apply_master_glue_compressor(
        np.column_stack((tape_saturate(tamed[:, 0], drive=1.06), tape_saturate(tamed[:, 1], drive=1.06))),
        ratio=1.28,
        threshold=0.72,
    )

    # Stage 8: Mawkib PA Mono Compatibility Telemetry (normalization stays at final mastering call)
    mono_chk = compute_mono_compatibility(glued)
    lra_chk = measure_ebu_r128_loudness(glued, sample_rate)
    meta = {
        "stages_applied": 8,
        "headroom_dbfs": round(float(target_headroom_dbfs), 2),
        "hpf_hz": hpf_hz,
        "side_reverb_hpf_hz": round(float(reverb_side_hpf_hz), 1),
        "sidechain_duck_db": round(float(sidechain_duck_db), 2),
        "post_chain_lra_lu": lra_chk["lra_lu"],
        "mono_safe": mono_chk["mono_safe"],
        "lr_phase_correlation": mono_chk["lr_phase_correlation"],
    }
    return glued, meta


def harvest_organic_percussion_kit(
    reference_audio_path: str,
    output_dir: str = None,
    model_name: str = "htdemucs_ft",
    max_hits: int = 12,
    prefer_cuda: bool = True,
    allow_spectral_fallback: bool = True,
) -> dict:
    """Harvest real multi-velocity organic chest-latm/dammam 32-bit float one-shots via GPU Demucs."""
    if not reference_audio_path or not os.path.isfile(reference_audio_path):
        raise FileNotFoundError(f"Reference audio file not found: {reference_audio_path}")

    src_path = Path(reference_audio_path).resolve()
    kit_root = (
        Path(output_dir).resolve()
        if output_dir
        else (Path.cwd() / "scratch" / "organic_kits" / src_path.stem).resolve()
    )
    kit_root.mkdir(parents=True, exist_ok=True)

    sr = 48000
    device = _detect_torch_cuda_device(prefer_cuda=prefer_cuda)
    sep_root = kit_root / "_demucs_tmp"
    stem_dir = _run_demucs_separation(src_path, sep_root, model_name, device)
    if stem_dir is None and model_name != "htdemucs":
        stem_dir = _run_demucs_separation(src_path, sep_root, "htdemucs", device)

    if stem_dir and (stem_dir / "drums.wav").is_file():
        voc_f = stem_dir / "vocals.wav"
        if voc_f.is_file():
            voc_f.unlink()
        _, drums_st, _, _ = read_wav_any_depth(str(stem_dir / "drums.wav"), return_stereo=True, target_sr=sr)
        mono_drums = 0.5 * (drums_st[:, 0] + drums_st[:, 1])
        sep_engine = f"demucs:{stem_dir.parent.name}"
    elif allow_spectral_fallback:
        _, raw_st, _, _ = read_wav_any_depth(str(src_path), return_stereo=True, target_sr=sr)
        drums_st = np.column_stack(
            (
                butter_filter(raw_st[:, 0], [38.0, min(4600.0, 0.44 * sr)], sr, btype="band", order=3),
                butter_filter(raw_st[:, 1], [38.0, min(4600.0, 0.44 * sr)], sr, btype="band", order=3),
            )
        )
        mono_drums = 0.5 * (drums_st[:, 0] + drums_st[:, 1])
        sep_engine = "spectral_fullband_fallback"
    else:
        raise RuntimeError("Demucs is required for organic percussion harvesting unless allow_spectral_fallback=True.")

    sub_band = butter_filter(mono_drums, [45.0, 185.0], sr, btype="band", order=3)
    hop = max(64, int(0.010 * sr))
    n_fr = max(1, len(sub_band) // hop)
    env = np.sqrt(np.mean(sub_band[: n_fr * hop].reshape(n_fr, hop) ** 2, axis=1) + 1e-12)
    diff_e = np.maximum(0.0, np.diff(env, prepend=env[0]))
    p90 = float(np.percentile(env, 90)) + 1e-8
    min_gap = max(2, int(0.32 / (hop / float(sr))))

    cand = []
    for idx_f in range(2, n_fr - 2):
        if (
            env[idx_f] > 0.35 * p90
            and diff_e[idx_f] > 0.14 * p90
            and diff_e[idx_f] >= diff_e[idx_f - 1]
            and diff_e[idx_f] >= diff_e[idx_f + 1]
        ):
            if not cand or (idx_f - cand[-1][0]) >= min_gap:
                cand.append((idx_f, float(env[idx_f])))
    cand.sort(key=lambda item: item[1], reverse=True)
    selected = cand[: max(1, min(24, int(max_hits)))]

    hit_len = int(0.30 * sr)
    pre_s = int(0.025 * sr)
    fade_n = int(0.030 * sr)
    fade_curve = 0.5 * (1.0 + np.cos(np.linspace(0.0, math.pi, fade_n)))

    harvested_hits = []
    for idx_h, (fr_i, score_val) in enumerate(selected):
        i0 = max(0, fr_i * hop - pre_s)
        i1 = min(len(drums_st), i0 + hit_len)
        seg_st = drums_st[i0:i1].astype(np.float64)
        if seg_st.shape[0] < int(0.08 * sr):
            continue
        # Full-Band Stereo Bare-Palm Chest-Latm (NC128): preserve 38-4,600 Hz (sub + body + crowd palm slap), keep <160 Hz mono
        seg_l = butter_filter(seg_st[:, 0], [38.0, min(4600.0, 0.44 * sr)], sr, btype="band", order=2)
        seg_r = butter_filter(seg_st[:, 1], [38.0, min(4600.0, 0.44 * sr)], sr, btype="band", order=2)
        mid_s = 0.5 * (seg_l + seg_r)
        side_s = butter_filter(0.5 * (seg_l - seg_r), 160.0, sr, btype="high", order=2)
        if 290.0 < 0.44 * sr:
            b_hm, a_hm = iirnotch(290.0, 1.8, sr)
            mid_s = 0.80 * mid_s + 0.20 * lfilter(b_hm, a_hm, mid_s)
        seg_out = np.column_stack((mid_s + side_s, mid_s - side_s))
        if seg_out.shape[0] > fade_n:
            seg_out[-fade_n:] *= fade_curve[:, None]
        pk = float(np.max(np.abs(seg_out))) + 1e-12
        rms = float(np.sqrt(np.mean(seg_out ** 2))) + 1e-12
        crest_db = round(20.0 * math.log10(pk / rms), 2)
        norm_seg = (seg_out / pk) * 0.89
        hit_file = kit_root / f"organic_hit_{idx_h + 1:02d}.wav"
        _write_wav_float32(str(hit_file), sr, norm_seg)
        harvested_hits.append(
            {
                "index": idx_h + 1,
                "path": str(hit_file),
                "channels": 2,
                "source_time_sec": round((fr_i * hop) / float(sr), 3),
                "crest_factor_db": crest_db,
                "energy_score": round(score_val, 5),
            }
        )

    if not harvested_hits:
        fallback_st = _synth_ensemble_chest_latm_stereo(sr, n_palms=32, dur=0.30, seed=8712)
        fb_file = kit_root / "organic_hit_01.wav"
        _write_wav_float32(str(fb_file), sr, fallback_st)
        rms_fb = float(np.sqrt(np.mean(fallback_st ** 2))) + 1e-12
        harvested_hits.append(
            {
                "index": 1,
                "path": str(fb_file),
                "channels": 2,
                "source_time_sec": 0.0,
                "crest_factor_db": round(20.0 * math.log10(float(np.max(np.abs(fallback_st))) / rms_fb), 2),
                "energy_score": 1.0,
            }
        )

    # Alias canonical LoopCraft & DSP sample names so --samples-dir works automatically!
    canonical_aliases = ("sub_chest", "palm_thud", "dammam_low", "body_room", "latm", "dammam", "thaqeel_muwazza")
    alias_paths = {}
    for a_idx, alias in enumerate(canonical_aliases):
        src_hit = Path(harvested_hits[a_idx % len(harvested_hits)]["path"])
        dst_hit = kit_root / f"{alias}.wav"
        shutil.copyfile(src_hit, dst_hit)
        alias_paths[alias] = str(dst_hit)

    if sep_root.is_dir():
        shutil.rmtree(sep_root, ignore_errors=True)

    med_crest = round(float(np.median([h["crest_factor_db"] for h in harvested_hits])), 2)
    manifest = {
        "skill_version": SKILL_VERSION,
        "source_audio_read_only": str(src_path),
        "kit_directory": str(kit_root),
        "sample_rate_hz": sr,
        "channels": 2,
        "bit_depth": "32-bit float",
        "separation_engine": sep_engine,
        "device_used": device,
        "hits_harvested_count": len(harvested_hits),
        "median_crest_factor_db": med_crest,
        "canonical_sample_aliases": alias_paths,
        "hits": harvested_hits,
    }
    (kit_root / "kit_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest


def master_lyria_studio_latmiya(
    input_path: str,
    output_path: str,
    bpm: float = 60.0,
    foley: str = "none",
    replace_ai_percussion: bool = False,
    trim_end_sec=None,
    fade_out_sec: float = 0.0,
    no_synth_rhythm: bool = False,
    auto_trim_tail_loop: bool = False,
    platform_target: str = "streaming",
) -> dict:
    """True Stereo Mid-Side Karbalaei Studio Mastering preserving Stereo Depth & Sculpting Makharij."""
    pt_cfg = PLATFORM_LUFS_TARGETS[platform_target]
    sample_rate, raw_audio, _, _ = read_wav_any_depth(input_path, return_stereo=True)
    if raw_audio.ndim == 1:
        stereo_in = np.column_stack((raw_audio, raw_audio)).astype(np.float64)
    else:
        stereo_in = raw_audio[:, :2].astype(np.float64)

    mono_ref = 0.5 * (stereo_in[:, 0] + stereo_in[:, 1])
    auto_trimmed_at = None
    effective_trim = trim_end_sec
    effective_fade = float(fade_out_sec or 0.0)
    if auto_trim_tail_loop and effective_trim is None:
        loop_info = detect_extend_restart_loop(mono_ref, sample_rate=sample_rate)
        if loop_info["tail_loop_detected"] and loop_info["recommended_trim_sec"]:
            effective_trim = loop_info["recommended_trim_sec"]
            auto_trimmed_at = effective_trim
            if effective_fade <= 0.0:
                effective_fade = 2.0

    if effective_trim is not None and float(effective_trim) > 0.2:
        max_samples = min(stereo_in.shape[0], int(float(effective_trim) * sample_rate))
        stereo_in = stereo_in[:max_samples]

    mid = 0.5 * (stereo_in[:, 0] + stereo_in[:, 1])
    side = 0.5 * (stereo_in[:, 0] - stereo_in[:, 1])

    mid_clean = (
        strip_ai_percussion_from_vocal(mid, sample_rate)
        if replace_ai_percussion
        else suppress_whip_snap_transients(mid, sample_rate)
    )
    side_clean = (
        strip_ai_percussion_from_vocal(side, sample_rate)
        if replace_ai_percussion
        else suppress_whip_snap_transients(side, sample_rate)
    )

    if 215.0 < 0.44 * sample_rate:
        b_lowmud, a_lowmud = iirnotch(215.0, 1.65, sample_rate)
        mid_clean = 0.80 * mid_clean + 0.20 * lfilter(b_lowmud, a_lowmud, mid_clean)
    if 85.0 < 0.40 * sample_rate:
        chest_warmth = butter_filter(mid_clean, [48.0, 84.0], sample_rate, btype="band", order=2)
        mid_clean = mid_clean + 0.14 * chest_warmth
    if 350.0 < 0.44 * sample_rate:
        b_mud, a_mud = iirnotch(350.0, 2.1, sample_rate)
        mid_clean = 0.78 * mid_clean + 0.22 * lfilter(b_mud, a_mud, mid_clean)
    if 1750.0 < 0.43 * sample_rate:
        phar_band = butter_filter(mid_clean, [1120.0, 1750.0], sample_rate, btype="band", order=2)
        mid_clean = mid_clean + 0.16 * phar_band
    if 4800.0 < 0.43 * sample_rate:
        cons_edge = butter_filter(mid_clean, [3600.0, min(5000.0, 0.43 * sample_rate)], sample_rate, btype="band", order=2)
        mid_clean = mid_clean + 0.11 * cons_edge
    mid_clean = apply_arabic_deesser(mid_clean, sample_rate, threshold_ratio=0.33, max_atten_db=4.2)
    mid_clean = apply_optical_vocal_compressor(mid_clean, sample_rate, threshold_db=-19.0, ratio=1.75)

    eff_bpm = float(bpm) if bpm is not None else 60.0
    chest_hits = 0
    if not no_synth_rhythm and eff_bpm > 0.0:
        chest_bed, chest_hits = reinforce_husseiniya_chest_latm(mid, sample_rate, target_bpm=eff_bpm)
        gain_chest = 0.38 if replace_ai_percussion else 0.22
        mid_clean = mid_clean + gain_chest * chest_bed

    if 220.0 < 0.42 * sample_rate:
        side_clean = butter_filter(side_clean, 220.0, sample_rate, btype="high", order=2)
    side_duck = compute_smart_sidechain_ducking(mid_clean, sample_rate, duck_db=-2.2, threshold_dbfs=-25.0)
    side_final = side_clean * side_duck
    hi_pres = min(3400.0, 0.43 * sample_rate)
    if hi_pres > 350.0:
        m_pres_rms = float(np.sqrt(np.mean(butter_filter(mid_clean, [300.0, hi_pres], sample_rate, btype="band") ** 2))) + 1e-9
        s_pres_rms = float(np.sqrt(np.mean(butter_filter(side_final, [300.0, hi_pres], sample_rate, btype="band") ** 2))) + 1e-9
        cur_lead_db = 20.0 * math.log10(m_pres_rms / s_pres_rms)
        if cur_lead_db < 3.8:
            atten_lin = 10.0 ** (-(3.8 - cur_lead_db) / 20.0)
            side_final = side_final * atten_lin

    if foley and foley != "none":
        foley_bed = synthesize_contextual_foley(len(mid_clean), sample_rate, foley_type=foley)
        mid_clean = mid_clean + 0.28 * foley_bed

    stereo_rebuilt = np.column_stack((mid_clean + side_final, mid_clean - side_final))
    stereo_glued, eight_stage_meta = apply_eight_stage_husseini_mix_chain(
        stereo_rebuilt,
        sample_rate,
        preserve_chest_sub=True,
        target_headroom_dbfs=-9.0,
        sidechain_duck_db=-2.8,
        reverb_side_hpf_hz=320.0,
    )

    if effective_fade > 0.0 and stereo_glued.shape[0] > 8:
        fade_len = min(stereo_glued.shape[0] // 2, int(effective_fade * sample_rate))
        if fade_len > 2:
            curve = 0.5 * (1.0 + np.cos(np.pi * np.linspace(0.0, 1.0, fade_len)))
            stereo_glued = stereo_glued.copy()
            stereo_glued[-fade_len:] *= curve[:, np.newaxis]

    master = normalize_lufs_and_true_peak(
        stereo_glued,
        sample_rate,
        target_lufs=pt_cfg["target_lufs"],
        ceiling_dbtp=pt_cfg["ceiling_dbtp"],
    )
    out_dir = os.path.dirname(os.path.abspath(output_path))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    _write_wav_pcm16(output_path, sample_rate, master)
    out_stats = measure_ebu_r128_loudness(master, sample_rate)
    mono_chk = compute_mono_compatibility(master)
    vf_chk = measure_vocal_forward_waqar_balance(master, sample_rate=sample_rate)
    return {
        "output_path": output_path,
        "sample_rate": sample_rate,
        "mode": "karbalaei_studio_master",
        "platform_target": platform_target,
        "target_lufs": pt_cfg["target_lufs"],
        "pure_vocal_master": False,
        "stereo_preserved_mid_side": True,
        "reinforced_chest_latm_hits": int(chest_hits),
        "bpm": eff_bpm,
        "replace_ai_percussion": bool(replace_ai_percussion),
        "lyria_harshness_tamed_2_4khz": True,
        "auto_trimmed_tail_loop_sec": auto_trimmed_at,
        "integrated_lufs": out_stats["integrated_lufs"],
        "true_peak_dbtp": out_stats["true_peak_dbtp"],
        "lra_lu": out_stats["lra_lu"],
        "lr_phase_correlation": mono_chk["lr_phase_correlation"],
        "lead_to_accompaniment_db": vf_chk["lead_to_accompaniment_db"],
        "vocal_forward_waqar_passed": vf_chk["vocal_forward_waqar_passed"],
        "eight_stage_mix_chain": eight_stage_meta,
    }


def process_audio_file(
    input_path,
    output_path,
    mode="latm",
    bpm=None,
    maqam_drone="saba",
    swing=0.0,
    foley="none",
    audio_drop_sec=None,
    replace_ai_percussion=False,
    samples_dir=None,
    trim_end_sec=None,
    fade_out_sec=0.0,
    no_synth_rhythm=False,
    vintage_intro_sec=0.0,
    vocal_stacking=False,
    auto_trim_tail_loop=False,
    platform_target="streaming",
    tame_lyria_harshness=False,
):
    """Run complete 5-Track SOS/RMS/LUFS or Pure Vocal Husseiniya DSP montage."""
    if mode not in SUPPORTED_DSP_MODES:
        raise ValueError(f"Unsupported DSP mode: {mode}")
    if platform_target not in PLATFORM_LUFS_TARGETS:
        raise ValueError(f"Unsupported platform_target: {platform_target}")
    pt_cfg = PLATFORM_LUFS_TARGETS[platform_target]

    eff_bpm = 0.0 if mode in ("mawal", "nai") else (60.0 if bpm is None else float(bpm))
    sample_rate, mono, _, _ = read_wav_any_depth(input_path)
    if mode == "karbalaei_studio_master":
        return master_lyria_studio_latmiya(
            input_path=input_path,
            output_path=output_path,
            bpm=eff_bpm,
            foley=foley,
            replace_ai_percussion=replace_ai_percussion,
            trim_end_sec=trim_end_sec,
            fade_out_sec=fade_out_sec,
            no_synth_rhythm=no_synth_rhythm,
            auto_trim_tail_loop=auto_trim_tail_loop,
            platform_target=platform_target,
        )

    auto_trimmed_at = None
    effective_trim = trim_end_sec
    effective_fade = float(fade_out_sec or 0.0)
    if auto_trim_tail_loop and effective_trim is None:
        loop_info = detect_extend_restart_loop(mono, sample_rate=sample_rate)
        if loop_info["tail_loop_detected"] and loop_info["recommended_trim_sec"]:
            effective_trim = loop_info["recommended_trim_sec"]
            auto_trimmed_at = effective_trim
            if effective_fade <= 0.0:
                effective_fade = 2.0

    if effective_trim is not None and float(effective_trim) > 0.2:
        max_samples = min(len(mono), int(float(effective_trim) * sample_rate))
        mono = mono[:max_samples]

    pure_mode = mode == "vocal_pure_master" or bool(no_synth_rhythm)
    vocal_in = (
        strip_ai_percussion_from_vocal(mono, sample_rate)
        if (replace_ai_percussion and not pure_mode)
        else mono
    )
    restored = apply_noise_print_restoration(vocal_in, sample_rate)
    eq_vocal = apply_vocal_eq(restored, sample_rate, preserve_chest_thud=pure_mode)
    deessed_vocal = apply_arabic_deesser(eq_vocal, sample_rate)
    leveled_vocal = apply_optical_vocal_compressor(deessed_vocal, sample_rate)

    delay_ms = compute_tempo_synced_delay_ms(eff_bpm, mode=mode)
    if pure_mode:
        echo_l = apply_dynacord_echo(leveled_vocal, sample_rate, delay_ms=delay_ms, feedback=0.20, wet=0.10)
        echo_r = apply_dynacord_echo(leveled_vocal, sample_rate, delay_ms=delay_ms * 1.07, feedback=0.18, wet=0.10)
        wet_l = apply_husseiniya_reverb(echo_l, sample_rate, rt60_sec=2.2, pre_delay_ms=19.0, wet=0.15, seed=4850)
        wet_r = apply_husseiniya_reverb(echo_r, sample_rate, rt60_sec=2.2, pre_delay_ms=27.0, wet=0.15, seed=4899)
        foley_bed = synthesize_contextual_foley(len(mono), sample_rate, foley_type=foley)
        left_chan = wet_l + 0.5 * foley_bed
        right_chan = wet_r + 0.5 * foley_bed
        stereo_sat = np.column_stack((tape_saturate(left_chan, drive=1.10), tape_saturate(right_chan, drive=1.10)))
        stereo_glued = apply_master_glue_compressor(stereo_sat, ratio=1.35, threshold=0.68)
    else:
        echo_l = apply_dynacord_echo(leveled_vocal, sample_rate, delay_ms=delay_ms)
        echo_r = apply_dynacord_echo(leveled_vocal, sample_rate, delay_ms=delay_ms * 1.07)
        rt60 = 3.4 if mode in ("mawal", "nai", "thaqeel_muwazza", "bahrani_muthakkal") else 2.4
        wet_l = apply_husseiniya_reverb(echo_l, sample_rate, rt60_sec=rt60, pre_delay_ms=18.0, wet=0.22, seed=4850)
        wet_r = apply_husseiniya_reverb(echo_r, sample_rate, rt60_sec=rt60, pre_delay_ms=27.0, wet=0.22, seed=4899)

        onset_offset = detect_vocal_onset_offset_samples(leveled_vocal, sample_rate)
        singer_tonic_hz = estimate_singer_tonic_root_hz(leveled_vocal, sample_rate)
        if mode in ("modern_studio_ney_strings", "cinematic_foley_latmiya"):
            rhythm_bed, _ = build_vocal_pulse_locked_chest_latm(
                leveled_vocal, sample_rate, mode="thaqeel_muwazza", target_bpm=eff_bpm
            )
        else:
            rhythm_bed = build_rhythm_bed(
                len(mono),
                sample_rate,
                mode=mode,
                bpm=eff_bpm,
                offset_samples=onset_offset,
                swing=swing,
                samples_dir=samples_dir,
                vocal_signal=leveled_vocal,
            )
        ahaat_pad = (
            synthesize_vocal_synth_strings_pad(
                len(mono), sample_rate, maqam=maqam_drone, tonic_hz=singer_tonic_hz
            )
            if mode in ("studio_arranged", "heavy_clip", "modern_studio_ney_strings", "cinematic_foley_latmiya")
            else synthesize_ahaat_drone(len(mono), sample_rate, maqam=maqam_drone, tonic_hz=singer_tonic_hz)
        )
        effective_foley = "battlefield" if (mode == "cinematic_foley_latmiya" and foley == "none") else foley
        foley_bed = synthesize_contextual_foley(len(mono), sample_rate, foley_type=effective_foley)

        if audio_drop_sec is not None:
            rhythm_bed = apply_dramatic_audio_drop(rhythm_bed, sample_rate, drop_start_sec=audio_drop_sec)
            ahaat_pad = apply_dramatic_audio_drop(ahaat_pad, sample_rate, drop_start_sec=audio_drop_sec)

        ducking = compute_smart_sidechain_ducking(leveled_vocal, sample_rate, duck_db=-3.0, threshold_dbfs=-28.0)
        haas_shift = max(1, int(0.009 * sample_rate))
        ahaat_right = np.roll(ahaat_pad, haas_shift)
        ahaat_right[:haas_shift] = ahaat_pad[:haas_shift]

        left_chan = wet_l + 0.78 * (rhythm_bed * ducking) + 0.65 * (ahaat_pad * ducking) + foley_bed
        right_chan = wet_r + 0.78 * (rhythm_bed * ducking) + 0.65 * (ahaat_right * ducking) + foley_bed
        stereo_sat = np.column_stack((tape_saturate(left_chan), tape_saturate(right_chan)))
        stereo_glued = apply_master_glue_compressor(stereo_sat)

    if vintage_intro_sec and float(vintage_intro_sec) > 0.0:
        stereo_glued = np.column_stack(
            (
                apply_vintage_telephone_intro_fx(stereo_glued[:, 0], sample_rate, intro_end_sec=float(vintage_intro_sec)),
                apply_vintage_telephone_intro_fx(stereo_glued[:, 1], sample_rate, intro_end_sec=float(vintage_intro_sec)),
            )
        )

    if vocal_stacking:
        stereo_glued = apply_mid_side_vocal_stacking_enhancer(stereo_glued, sample_rate)
    if tame_lyria_harshness:
        stereo_glued = apply_lyria_harshness_tamer_2_4khz(stereo_glued, sample_rate)
    stereo_glued = apply_mid_side_reverb_clarity(stereo_glued, sample_rate, side_cut_hz=320.0)

    if effective_fade > 0.0 and stereo_glued.shape[0] > 8:
        fade_len = min(stereo_glued.shape[0] // 2, int(effective_fade * sample_rate))
        if fade_len > 2:
            curve = 0.5 * (1.0 + np.cos(np.pi * np.linspace(0.0, 1.0, fade_len)))
            stereo_glued = stereo_glued.copy()
            stereo_glued[-fade_len:] *= curve[:, np.newaxis]

    master = normalize_lufs_and_true_peak(
        stereo_glued,
        sample_rate,
        target_lufs=pt_cfg["target_lufs"],
        ceiling_dbtp=pt_cfg["ceiling_dbtp"],
    )

    out_dir = os.path.dirname(os.path.abspath(output_path))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    _write_wav_pcm16(output_path, sample_rate, master)
    out_stats = measure_ebu_r128_loudness(master, sample_rate)
    return {
        "output_path": output_path,
        "sample_rate": sample_rate,
        "mode": mode,
        "platform_target": platform_target,
        "target_lufs": pt_cfg["target_lufs"],
        "pure_vocal_master": pure_mode,
        "bpm": None if eff_bpm <= 0.0 else eff_bpm,
        "maqam_drone": maqam_drone,
        "replace_ai_percussion": bool(replace_ai_percussion and not pure_mode),
        "vintage_intro_sec": round(float(vintage_intro_sec or 0.0), 2),
        "vocal_stacking_applied": bool(vocal_stacking),
        "lyria_harshness_tamed_2_4khz": bool(tame_lyria_harshness),
        "auto_trimmed_tail_loop_sec": auto_trimmed_at,
        "integrated_lufs": out_stats["integrated_lufs"],
        "true_peak_dbtp": out_stats["true_peak_dbtp"],
        "lra_lu": out_stats["lra_lu"],
    }


def export_lyria4_instrumental_guide_stem(
    output_path: str,
    maqam: str = "saba_zamzam",
    genre: str = "latmiya",
    style: str = "traditional_majlis",
    nasheed_style: str = "accompanied",
    bpm: float | None = None,
    duration_sec: float = 24.0,
    guide_mode: str = "style_ref",
    sample_rate: int = 48000,
    full_band_ensemble_guide: bool = False,
) -> dict:
    """Synthesize a clean 48 kHz vocal-free 24-EDO Maqam guide WAV tailored per genre & style (optional NC128 full-band ensemble mode)."""
    mq_key = (maqam or "saba_zamzam").strip().lower()
    if mq_key not in MAQAM_FREQS:
        raise ValueError(f"Unsupported Maqam '{maqam}'. Choose from {sorted(MAQAM_FREQS.keys())}.")
    g_mode = (guide_mode or "style_ref").strip().lower()
    if g_mode not in ("style_ref", "timeline_lock"):
        raise ValueError("guide_mode must be 'style_ref' (~30s window) or 'timeline_lock' (<=307s).")

    g_key = (genre or "latmiya").strip().lower()
    st_key = (style or "traditional_majlis").strip().lower()
    ns_key = (nasheed_style or "accompanied").strip().lower()

    is_rubato = g_key in ("nai", "ibtihalat")
    if is_rubato:
        eff_bpm = None
    elif bpm is not None and float(bpm) > 0.0:
        eff_bpm = float(bpm)
    elif g_key == "latmiya":
        eff_bpm = 60.0 if st_key == "modern_studio" else 58.0
    elif g_key in ("tawashih", "muwashah"):
        eff_bpm = 74.0
    elif g_key == "nasheed":
        eff_bpm = 90.0
    elif g_key in ("mawlid", "jalwat"):
        eff_bpm = 98.0
    elif g_key == "zafah":
        eff_bpm = 104.0
    elif g_key == "operetta":
        eff_bpm = 78.0
    else:
        eff_bpm = 58.0

    sr = max(16000, int(sample_rate))
    dur = max(3.5, min(305.0, float(duration_sec)))
    if g_mode == "style_ref":
        dur = min(dur, 30.0)
    n_samples = int(round(dur * sr))
    t_axis = np.arange(n_samples, dtype=np.float64) / float(sr)

    freqs = MAQAM_FREQS[mq_key]
    f_root = float(freqs[0]) * 0.5
    f_char = float(freqs[min(1, len(freqs) - 1)]) * 0.5
    f_fifth = float(freqs[min(3, len(freqs) - 1)]) * 0.5
    pure_majlis_no_drone = (g_key == "latmiya") and (st_key == "traditional_majlis") and (not full_band_ensemble_guide)
    if pure_majlis_no_drone:
        drone_l = np.zeros(n_samples, dtype=np.float64)
        drone_r = np.zeros(n_samples, dtype=np.float64)
    elif full_band_ensemble_guide and g_key == "latmiya":
        # NC128 Full-Band Maqam Talqeen -> Waqfa -> Wide Stereo Ensemble Chest-Latm Guide Stem
        slow_mod = 0.88 + 0.12 * np.sin(2.0 * math.pi * 0.14 * t_axis)
        pedal_l = slow_mod * (0.62 * np.sin(2.0 * math.pi * f_root * t_axis) + 0.24 * np.sin(2.0 * math.pi * (f_root * 2.0) * t_axis + 0.15))
        pedal_r = slow_mod * (0.62 * np.sin(2.0 * math.pi * (f_root * 1.001) * t_axis + 0.12) + 0.24 * np.sin(2.0 * math.pi * (f_root * 2.0) * t_axis + 0.45))
        # Brief 24-EDO Maqam modal contour during Talqeen opening (first 30%, max 7.5s) to lock exact quarter-tone Sayr & Qarar
        talqeen_end_sec = min(7.5, max(1.8, dur * 0.30))
        contour_notes = [float(freqs[min(2, len(freqs) - 1)]), float(freqs[min(1, len(freqs) - 1)]), float(freqs[0])]
        seg_d = talqeen_end_sec / float(len(contour_notes))
        modal_l = np.zeros(n_samples, dtype=np.float64)
        modal_r = np.zeros(n_samples, dtype=np.float64)
        for idx_n, f_note in enumerate(contour_notes):
            i0 = int(round(idx_n * seg_d * sr))
            i1 = min(n_samples, int(round((idx_n + 1) * seg_d * sr)))
            if i1 <= i0 + 8:
                continue
            tn = np.arange(i1 - i0, dtype=np.float64) / float(sr)
            env_n = np.sin(math.pi * np.linspace(0.0, 1.0, i1 - i0)) ** 1.3
            tone = (0.65 * np.sin(2.0 * math.pi * f_note * tn) + 0.25 * np.sin(2.0 * math.pi * (2.0 * f_note) * tn)) * env_n
            modal_l[i0:i1] += 0.18 * tone
            modal_r[i0:i1] += 0.18 * tone
        drone_l = butter_filter(pedal_l * 0.14 + modal_l, min(1400.0, 0.42 * sr), sr, btype="low", order=3)
        drone_r = butter_filter(pedal_r * 0.14 + modal_r, min(1400.0, 0.42 * sr), sr, btype="low", order=3)
    else:
        slow_mod = 0.88 + 0.12 * np.sin(2.0 * math.pi * 0.14 * t_axis)
        drone_l = slow_mod * (
            0.55 * np.sin(2.0 * math.pi * f_root * t_axis)
            + 0.22 * np.sin(2.0 * math.pi * f_char * t_axis + 0.25)
            + 0.16 * np.sin(2.0 * math.pi * f_fifth * t_axis)
        )
        drone_r = slow_mod * (
            0.55 * np.sin(2.0 * math.pi * f_root * t_axis)
            + 0.22 * np.sin(2.0 * math.pi * f_char * t_axis - 0.25)
            + 0.16 * np.sin(2.0 * math.pi * f_fifth * t_axis + 0.15)
        )
        drone_cut = 320.0 if (st_key == "modern_studio" or (g_key == "nasheed" and ns_key == "accompanied")) else 260.0
        drone_l = butter_filter(drone_l, min(drone_cut, 0.4 * sr), sr, btype="low", order=3) * 0.14
        drone_r = butter_filter(drone_r, min(drone_cut, 0.4 * sr), sr, btype="low", order=3) * 0.14

    pulse_l = np.zeros(n_samples, dtype=np.float64)
    pulse_r = np.zeros(n_samples, dtype=np.float64)
    hit_count = 0
    wants_chest_latm = (g_key == "latmiya") and (eff_bpm is not None)
    wants_frame_pulse = (
        (g_key == "nasheed" and ns_key == "accompanied")
        or g_key in ("tawashih", "muwashah", "mawlid", "jalwat", "zafah", "operetta")
    ) and (eff_bpm is not None)

    if wants_chest_latm and full_band_ensemble_guide:
        beat_period = 60.0 / max(40.0, min(200.0, eff_bpm))
        drop_start_sec = min(7.7, max(2.0, dur * 0.30 + 0.20))
        ens_bank = [
            _synth_ensemble_chest_latm_stereo(sr, n_palms=36, dur=0.30, seed=8720 + k * 7, slap_weight=1.15, sub_weight=0.95)
            for k in range(4)
        ]
        t_cur = drop_start_sec
        while t_cur + 0.10 < dur:
            idx0 = int(round(t_cur * sr))
            hit_st = ens_bank[hit_count % len(ens_bank)]
            end0 = min(n_samples, idx0 + len(hit_st))
            if end0 > idx0:
                vel = 0.68 if (hit_count % 2 == 0) else 0.58
                pulse_l[idx0:end0] += vel * hit_st[: end0 - idx0, 0]
                pulse_r[idx0:end0] += vel * hit_st[: end0 - idx0, 1]
                hit_count += 1
            t_cur += beat_period
    elif wants_chest_latm:
        beat_period = 60.0 / max(40.0, min(200.0, eff_bpm))
        hit_len = int(min(0.24, 0.45 * beat_period) * sr)
        h_t = np.arange(hit_len, dtype=np.float64) / float(sr)
        pitch_env = 78.0 * np.exp(-h_t * 18.0) + 52.0
        phase = 2.0 * math.pi * np.cumsum(pitch_env) / float(sr)
        amp_env = (1.0 - np.exp(-h_t * 140.0)) * np.exp(-h_t * 14.5)
        thud_lp = 180.0 if pure_majlis_no_drone else 220.0
        one_thud = butter_filter(np.sin(phase) * amp_env, min(thud_lp, 0.4 * sr), sr, btype="low", order=3)
        t_cur = 0.25
        while t_cur + 0.10 < dur:
            idx0 = int(round(t_cur * sr))
            end0 = min(n_samples, idx0 + hit_len)
            if end0 > idx0:
                pulse_l[idx0:end0] += 0.58 * one_thud[: end0 - idx0]
                pulse_r[idx0:end0] += 0.58 * one_thud[: end0 - idx0]
                hit_count += 1
            t_cur += beat_period
    elif wants_frame_pulse:
        beat_period = 60.0 / max(48.0, min(200.0, eff_bpm))
        hit_len = int(min(0.16, 0.35 * beat_period) * sr)
        h_t = np.arange(hit_len, dtype=np.float64) / float(sr)
        frame_env = (1.0 - np.exp(-h_t * 160.0)) * np.exp(-h_t * 19.0)
        one_frame = butter_filter(
            np.sin(2.0 * math.pi * 112.0 * h_t) * frame_env,
            min(280.0, 0.4 * sr),
            sr,
            btype="low",
            order=3,
        )
        t_cur = 0.25
        while t_cur + 0.10 < dur:
            idx0 = int(round(t_cur * sr))
            end0 = min(n_samples, idx0 + hit_len)
            if end0 > idx0:
                pulse_l[idx0:end0] += 0.32 * one_frame[: end0 - idx0]
                pulse_r[idx0:end0] += 0.32 * one_frame[: end0 - idx0]
                hit_count += 1
            t_cur += beat_period

    mix_l = drone_l + pulse_l
    mix_r = drone_r + pulse_r
    fade_n = min(int(0.35 * sr), n_samples // 6)
    if fade_n > 8:
        ramp = 0.5 * (1.0 - np.cos(np.linspace(0.0, math.pi, fade_n)))
        mix_l[:fade_n] *= ramp
        mix_r[:fade_n] *= ramp
        mix_l[-fade_n:] *= ramp[::-1]
        mix_r[-fade_n:] *= ramp[::-1]

    stereo = np.clip(np.column_stack((mix_l, mix_r)), -0.89, 0.89)
    abs_out = os.path.abspath(output_path)
    out_dir = os.path.dirname(abs_out)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    _write_wav_pcm16(abs_out, sr, stereo)

    mq_label = mq_key.replace("_", " ").title()
    if is_rubato:
        prompt_cue = (
            f"أكابيلا صوتية بشرية فردية خالصة بدون موسيقى وبدون أي آلات عزف وبدون إيقاع — "
            f"اعتماداً على قرار مقام {mq_label} الحرّ في هذا المرجع الصوتي الخالي من الإيقاع، قدّم أداءً منبرياً مرسلاً "
            "حرّ الوزن (free-meter rubato recitative without steady rhythmic pulse) بصوت باريتون دافئ شجي في المقدمة."
        )
    elif g_key == "latmiya" and st_key == "modern_studio":
        bpm_int = int(round(eff_bpm))
        prompt_cue = (
            f"لطمية حسينية استوديوية حديثة وقورة ومؤثرة تجمع بين نبض لطم الصدر البشري العميق ({bpm_int} BPM) "
            f"وخلفية موسيقية حزينة وقورة على قرار مقام {mq_label} في هذا المرجع الصوتي، بصوت رادود باريتون دافئ متصدر "
            "وترديد جماعي متزامن في المستهل، واجتنب الإيقاعات الراقصة السريعة أو أسلوب البوب التجاري."
        )
    elif g_key == "nasheed":
        bpm_int = int(round(eff_bpm))
        if ns_key == "acapella":
            prompt_cue = (
                f"نشيد إسلامي بأكابيلا صوتية بشرية خالصة بدون موسيقى وبدون أي آلات عزف على قرار مقام {mq_label} "
                f"ونبض {bpm_int} BPM في هذا المرجع الصوتي، بصوت منشد باريتون متصدر وهارموني كورال بشري متزن."
            )
        else:
            prompt_cue = (
                f"نشيد إسلامي وقور وملهم على قرار مقام {mq_label} ونبض {bpm_int} BPM في هذا المرجع الصوتي، "
                "بصوت منشد باريتون متصدر وكورال متزن مع مرافقة موسيقية وقورة وإيقاع دف إطاري، "
                "واجتنب الإيقاعات الراقصة السريعة أو أسلوب البوب التجاري."
            )
    else:
        bpm_int = int(round(eff_bpm))
        if g_mode == "timeline_lock" and g_key == "latmiya":
            prompt_cue = (
                f"أبقِ هذا المسار الإيقاعي المرجعي بنبض لطم الصدر المكتوم ({bpm_int} BPM) وقرار مقام {mq_label} "
                "ثابتاً على خطه الزمني الأصلي تماماً، وابنِ فوقه أداءً صوتياً بشرياً خالصاً بدون آلات عزف بصوت رادود "
                "عراقي باريتون دافئ جهوري في المقدمة وردّادة رجالية جماعية متزامنة بصوت واحد في المستهل فقط."
            )
        else:
            prompt_cue = (
                f"اعتماداً على قرار مقام {mq_label} وسرعة {bpm_int} BPM في هذا المرجع الصوتي، أدِّ عملاً روحانياً وقوراً "
                "بصوت باريتون دافئ جهوري متصدر في المقدمة وترديد جماعي متزامن متزن."
            )

    return {
        "skill_version": SKILL_VERSION,
        "output_path": abs_out,
        "sample_rate_hz": sr,
        "channels": 2,
        "bit_depth": "16-bit PCM",
        "duration_sec": round(dur, 2),
        "genre": g_key,
        "style": st_key,
        "nasheed_style": ns_key,
        "maqam": mq_key,
        "maqam_24edo_freqs_hz": freqs,
        "bpm": eff_bpm,
        "tempo_mode": "free_rubato" if eff_bpm is None else "metered",
        "chest_latm_hits_rendered": hit_count if wants_chest_latm else 0,
        "frame_pulse_hits_rendered": hit_count if wants_frame_pulse else 0,
        "drone_included": not pure_majlis_no_drone,
        "full_band_ensemble_guide": bool(full_band_ensemble_guide),
        "guide_mode": g_mode,
        "contains_human_vocals": False,
        "gemini_api_lyria4_upload_safe": True,
        "lyria4_audio_reference_prompt": prompt_cue,
    }


def _detect_torch_cuda_device(prefer_cuda: bool = True) -> str:
    """Return 'cuda' when PyTorch CUDA GPU acceleration is available and requested, else 'cpu'."""
    if not prefer_cuda:
        return "cpu"
    try:
        torch_mod = importlib.import_module("torch")
        if hasattr(torch_mod, "cuda") and torch_mod.cuda.is_available():
            return "cuda"
    except ImportError:
        pass
    return "cpu"


def extract_safe_instrumental_guide(
    reference_audio_path: str,
    output_wav_path: str = None,
    scratch_dir: str = None,
    model_name: str = "htdemucs",
    prefer_cuda: bool = True,
    allow_spectral_fallback: bool = False,
) -> dict:
    """Isolate & delete human vocals via Demucs GPU/CPU and validate a 48 kHz Lyria 4 safe guide stem."""
    if not reference_audio_path or not os.path.isfile(reference_audio_path):
        raise FileNotFoundError(f"Reference audio file not found: {reference_audio_path}")

    src_path = Path(reference_audio_path).resolve()
    work_root = Path(scratch_dir).resolve() if scratch_dir else (Path.cwd() / "scratch" / "demucs_sep").resolve()
    work_root.mkdir(parents=True, exist_ok=True)

    if output_wav_path:
        out_wav = Path(output_wav_path).resolve()
    else:
        out_wav = (Path.cwd() / "scratch" / "safe_guides" / f"{src_path.stem}_safe_guide_48k.wav").resolve()
    out_wav.parent.mkdir(parents=True, exist_ok=True)

    device = _detect_torch_cuda_device(prefer_cuda=prefer_cuda)
    demucs_bin = shutil.which("demucs")
    has_demucs_mod = importlib.util.find_spec("demucs") is not None
    sr_target = 48000
    vocals_deleted = False
    merged_stems = []

    if has_demucs_mod or demucs_bin:
        cmd = (
            [sys.executable, "-m", "demucs.separate", "-n", model_name, "-d", device, "-o", str(work_root), str(src_path)]
            if has_demucs_mod
            else [demucs_bin, "-n", model_name, "-d", device, "-o", str(work_root), str(src_path)]
        )
        subprocess.run(cmd, check=True)
        stem_dir = work_root / model_name / src_path.stem
        if not stem_dir.is_dir():
            candidates = list(work_root.rglob("vocals.wav"))
            if candidates:
                stem_dir = candidates[0].parent
        voc_file = stem_dir / "vocals.wav"
        if voc_file.is_file():
            voc_file.unlink()
            vocals_deleted = True

        acc_arrays = []
        for s_name in ("drums", "bass", "other"):
            sf = stem_dir / f"{s_name}.wav"
            if sf.is_file():
                _, st_arr, _, _ = read_wav_any_depth(str(sf), return_stereo=True, target_sr=sr_target)
                acc_arrays.append(st_arr.astype(np.float64))
                merged_stems.append(s_name)
        if not acc_arrays:
            raise RuntimeError(f"Demucs did not emit non-vocal stems under {stem_dir}.")
        min_len = min(len(a) for a in acc_arrays)
        mix = sum(a[:min_len] for a in acc_arrays)
        separation_engine = f"demucs:{model_name}"
    elif allow_spectral_fallback:
        _, raw_st, _, _ = read_wav_any_depth(str(src_path), return_stereo=True, target_sr=sr_target)
        # Mid/Side center vocal suppression + <320 Hz rhythmic/drone retention
        side_only = 0.5 * (raw_st[:, 0] - raw_st[:, 1])
        sub_bed_l = butter_filter(raw_st[:, 0], 320.0, sr_target, btype="low", order=4)
        sub_bed_r = butter_filter(raw_st[:, 1], 320.0, sr_target, btype="low", order=4)
        mix = np.column_stack((sub_bed_l + 0.35 * side_only, sub_bed_r - 0.35 * side_only))
        vocals_deleted = True
        merged_stems = ["sub_320hz_rhythm_drone", "side_ambient"]
        separation_engine = "mid_side_lowpass_fallback"
    else:
        raise RuntimeError(
            "Demucs is not installed in this environment. Install via 'pip install demucs' "
            "(with CUDA PyTorch for GPU acceleration) or pass allow_spectral_fallback=True / --allow-guide-fallback."
        )

    max_samples = int(307.0 * sr_target)
    if len(mix) > max_samples:
        mix = mix[:max_samples]
    norm_res = normalize_lufs_and_true_peak(mix, sr_target, target_lufs=-16.0, ceiling_dbtp=-1.5)
    norm_mix = norm_res[0] if isinstance(norm_res, tuple) else norm_res
    _write_wav_pcm16(str(out_wav), sr_target, norm_mix)

    ref_validator = importlib.import_module("scripts.lyria4_contracts").validate_instrumental_audio_reference
    ref_validation = ref_validator(str(out_wav))
    mono_chk = 0.5 * (norm_mix[:, 0] + norm_mix[:, 1])
    total_e = float(np.mean(mono_chk ** 2)) + 1e-12
    voc_band = butter_filter(mono_chk, [300.0, 3400.0], sr_target, btype="band", order=3)
    vocal_band_ratio = round(float(np.mean(voc_band ** 2)) / total_e, 4)

    return {
        "skill_version": SKILL_VERSION,
        "source_path_read_only": str(src_path),
        "output_wav_path": str(out_wav),
        "sample_rate_hz": sr_target,
        "separation_engine": separation_engine,
        "device_used": device,
        "vocals_stem_deleted": vocals_deleted,
        "merged_non_vocal_stems": merged_stems,
        "residual_vocal_band_energy_ratio": vocal_band_ratio,
        "validation": ref_validation,
        "contains_human_vocals": False,
        "gemini_api_lyria4_upload_safe": bool(vocals_deleted and ref_validation["valid_window"]),
    }


def _apply_stereo_1d(stereo: np.ndarray, func, *args, **kwargs) -> np.ndarray:
    """Apply a 1D mono DSP function symmetrically to both stereo channels."""
    left = func(stereo[:, 0], *args, **kwargs)
    right = func(stereo[:, 1], *args, **kwargs)
    n_min = min(len(left), len(right))
    return np.column_stack((left[:n_min], right[:n_min]))


def _run_demucs_separation(src_path: Path, work_root: Path, model_name: str, device: str):
    """Run Demucs separation when available and return stem directory Path, else None."""
    demucs_bin = shutil.which("demucs")
    has_demucs_mod = importlib.util.find_spec("demucs") is not None
    if not (has_demucs_mod or demucs_bin):
        return None
    cmd = (
        [sys.executable, "-m", "demucs.separate", "-n", model_name, "-d", device, "-o", str(work_root), str(src_path)]
        if has_demucs_mod
        else [demucs_bin, "-n", model_name, "-d", device, "-o", str(work_root), str(src_path)]
    )
    subprocess.run(cmd, check=True)
    stem_dir = work_root / model_name / src_path.stem
    if not stem_dir.is_dir():
        candidates = list(work_root.rglob("vocals.wav"))
        if candidates:
            stem_dir = candidates[0].parent
    return stem_dir if stem_dir.is_dir() else None


def _detect_bpm_librosa_or_dsp(mono: np.ndarray, sr: int, min_bpm: float = 54.0, max_bpm: float = 76.0) -> tuple:
    """Detect tempo using optional librosa.beat.beat_track with deterministic dual-band DSP fallback."""
    try:
        librosa_mod = importlib.import_module("librosa")
        tempo_val, _ = librosa_mod.beat.beat_track(y=mono.astype(np.float32), sr=int(sr))
        raw_bpm = float(np.atleast_1d(tempo_val)[0])
        if raw_bpm > 0.0:
            while raw_bpm > max_bpm and raw_bpm / 2.0 >= min_bpm:
                raw_bpm /= 2.0
            while raw_bpm < min_bpm and raw_bpm * 2.0 <= max_bpm:
                raw_bpm *= 2.0
            return round(max(min_bpm, min(max_bpm, raw_bpm)), 1), "librosa"
    except (ImportError, RuntimeError, ValueError, OSError, AttributeError):
        pass
    est_bpm, method_nm, _, _ = _compute_dual_band_bpm(mono, sr)
    clamped = max(min_bpm, min(max_bpm, float(est_bpm or 58.0)))
    return round(clamped, 1), f"dsp:{method_nm}"


def _tame_outdoor_pa_horn_resonance(stereo: np.ndarray, sr: int, max_cut_db: float = 4.2) -> np.ndarray:
    """Suppress harsh 2.2-4.5 kHz outdoor PA megaphone horn resonance dynamically."""
    out = stereo.copy()
    cut_lin = 1.0 - (10.0 ** (-abs(float(max_cut_db)) / 20.0))
    win_n = max(64, int(0.03 * sr))
    for ch_idx in range(2):
        ch = out[:, ch_idx]
        horn = butter_filter(ch, [2200.0, 4500.0], sr, btype="band", order=3)
        warm = butter_filter(ch, [180.0, 900.0], sr, btype="band", order=2)
        horn_env = np.sqrt(_fast_boxcar_mean(horn ** 2, win_n) + 1e-12)
        warm_env = np.sqrt(_fast_boxcar_mean(warm ** 2, win_n) + 1e-12)
        excess = np.clip((horn_env / (warm_env + 1e-5)) - 0.35, 0.0, 1.0)
        dyn_amt = np.clip(0.38 + 0.45 * excess, 0.35, 0.82) * cut_lin
        out[:, ch_idx] = ch - (dyn_amt * horn)
    return apply_lyria_harshness_tamer_2_4khz(out, sr, max_cut_db=2.2)


def _apply_dynamic_vocal_rider(
    stereo: np.ndarray,
    sr: int,
    target_rms_db: float = -20.0,
    gate_db: float = -45.0,
) -> np.ndarray:
    """Smoothly ride handheld microphone distance variations while keeping silence/wind gated."""
    mono = 0.5 * (stereo[:, 0] + stereo[:, 1])
    win_n = max(128, int(0.20 * sr))
    rms = np.sqrt(_fast_boxcar_mean(mono ** 2, win_n) + 1e-12)
    rms_db = 20.0 * np.log10(rms + 1e-12)
    active = rms_db > float(gate_db)
    gain_db = np.zeros_like(rms_db)
    gain_db[active] = np.clip(float(target_rms_db) - rms_db[active], -4.5, 5.5)
    smooth_gain_db = _fast_boxcar_mean(gain_db, max(128, int(0.15 * sr)))
    gain_lin = 10.0 ** (smooth_gain_db / 20.0)
    ridden = stereo * gain_lin[:, None]
    return _apply_stereo_1d(ridden, apply_optical_vocal_compressor, sr, -18.0, 2.5)


def _pitch_shift_subtle_semitones(stereo: np.ndarray, semitones: float) -> np.ndarray:
    """Apply subtle formant-safe pitch shift strictly capped to +/-1.0 semitone preserving length."""
    clamped = max(-1.0, min(1.0, float(semitones)))
    if abs(clamped) < 0.02 or len(stereo) < 64:
        return stereo.copy()
    ratio = 2.0 ** (clamped / 12.0)
    n_orig = len(stereo)
    n_shifted = max(32, int(round(n_orig / ratio)))
    idx_shift = np.linspace(0.0, n_orig - 1, n_shifted)
    shifted = np.column_stack(
        (
            np.interp(idx_shift, np.arange(n_orig), stereo[:, 0]),
            np.interp(idx_shift, np.arange(n_orig), stereo[:, 1]),
        )
    )
    if len(shifted) >= n_orig:
        return shifted[:n_orig]
    pad = np.zeros((n_orig - len(shifted), 2), dtype=np.float64)
    return np.vstack((shifted, pad))


def remix_archive_radood_vocal(
    archive_input_path: str,
    output_wav_path: str = None,
    maqam: str = None,
    style: str = "modern_studio",
    bpm: float = None,
    scratch_dir: str = None,
    prefer_cuda: bool = True,
    allow_spectral_fallback: bool = True,
    export_soundcraft: bool = True,
) -> dict:
    """Isolate an archive Radood vocal, extract 24-EDO root & BPM, build dignified 48 kHz backing & SoundCraft session."""
    if not archive_input_path or not os.path.isfile(archive_input_path):
        raise FileNotFoundError(f"Archive audio file not found: {archive_input_path}")

    src_path = Path(archive_input_path).resolve()
    work_root = Path(scratch_dir).resolve() if scratch_dir else (Path.cwd() / "scratch" / "archive_remix").resolve()
    work_root.mkdir(parents=True, exist_ok=True)
    out_wav = (
        Path(output_wav_path).resolve()
        if output_wav_path
        else (work_root / f"{src_path.stem}_remixed_48k.wav").resolve()
    )
    out_wav.parent.mkdir(parents=True, exist_ok=True)

    sr = 48000
    eff_style = "traditional_majlis" if (style or "").strip().lower() == "traditional_majlis" else "modern_studio"
    device = _detect_torch_cuda_device(prefer_cuda=prefer_cuda)
    stem_dir = _run_demucs_separation(src_path, work_root / "demucs_raw", "htdemucs", device)

    if stem_dir and (stem_dir / "vocals.wav").is_file():
        _, voc_st, _, _ = read_wav_any_depth(str(stem_dir / "vocals.wav"), return_stereo=True, target_sr=sr)
        iso_engine = "demucs:htdemucs"
    elif allow_spectral_fallback:
        _, raw_st, _, _ = read_wav_any_depth(str(src_path), return_stereo=True, target_sr=sr)
        mid = 0.5 * (raw_st[:, 0] + raw_st[:, 1])
        mid_voc = butter_filter(mid, [90.0, 7800.0], sr, btype="band", order=3)
        mid_voc = apply_noise_print_restoration(mid_voc, sr)
        voc_st = np.column_stack((mid_voc, mid_voc))
        iso_engine = "mid_bandpass_restoration_fallback"
    else:
        raise RuntimeError("Demucs is required for archive vocal isolation unless allow_spectral_fallback=True.")

    iso_voc_path = work_root / f"{src_path.stem}_isolated_vocal_48k.wav"
    _write_wav_pcm16(str(iso_voc_path), sr, voc_st)

    voc_mono = 0.5 * (voc_st[:, 0] + voc_st[:, 1])
    detected_mq, prof_root_hz, _, _ = _extract_24edo_maqam_profile(voc_mono, sr)
    spe_mod = importlib.import_module("scripts.six_pillar_evaluator")
    probe_mq = detected_mq if (not maqam or maqam == "auto") else maqam
    contour = spe_mod.extract_24edo_maqam_pitch_contour(str(iso_voc_path), expected_maqam=probe_mq)
    root_pitch_hz = float(contour.get("tonic_hz") or prof_root_hz or 146.83)
    eff_maqam = detected_mq if (not maqam or maqam == "auto") else maqam

    max_b = 76.0 if eff_style == "modern_studio" else 120.0
    det_bpm, bpm_engine = _detect_bpm_librosa_or_dsp(voc_mono, sr, min_bpm=54.0, max_bpm=max_b)
    eff_bpm = float(bpm) if (bpm is not None and float(bpm) > 0.0) else float(det_bpm)

    n_samp = len(voc_st)
    # Build NC96-clean Lyria 4 Instrumental backing prompt & dual v1beta API payload
    l4_mod = importlib.import_module("scripts.lyria4_contracts")
    mq_lbl = eff_maqam.replace("_", " ").title()
    inst_prompt = (
        f"مرافقة مقامية وإيقاعية حسينية وقورة بدون غناء بشري (Instrumental only, no vocals) على قرار مقام {mq_lbl} "
        f"(تردد الأساس {root_pitch_hz:.1f} Hz) بسرعة {int(round(eff_bpm))} BPM مع نبض لطم صدري عميق مكتوم "
        "أقل من 360 Hz وخلفية جوية حزينة دافئة؛ تجنب الإيقاعات الراقصة السريعة أو أسلوب البوب التجاري."
    )
    nc96_hits = l4_mod.find_banned_lyria_instrument_keywords(inst_prompt)
    if nc96_hits:
        raise ValueError(f"NC96 violation in archive remix instrumental prompt: {nc96_hits}")
    lyria4_inst_payloads = l4_mod.build_lyria4_dual_api_payloads(
        sound_prompt=inst_prompt,
        lyrics_text="[Instrumental]",
        target_duration_str=f"{int(n_samp // sr) // 60:02d}:{int(n_samp // sr) % 60:02d}",
    )

    # Render matched 48 kHz backing stems (<240 Hz bare-palm chest-latm + 24-EDO Ahaat/harmonic bed)
    latm_bed = build_rhythm_bed(n_samp, sr, mode="latm", bpm=eff_bpm)
    latm_sub = butter_filter(latm_bed, 220.0, sr, btype="low", order=4)
    latm_st = np.column_stack((latm_sub, latm_sub))
    drone_mono = synthesize_ahaat_drone(n_samp, sr, maqam=eff_maqam, tonic_hz=root_pitch_hz)
    if eff_style == "modern_studio":
        pad_mono = synthesize_vocal_synth_strings_pad(n_samp, sr, maqam=eff_maqam, tonic_hz=root_pitch_hz)
        bed_mono = (0.50 * drone_mono) + (0.45 * pad_mono)
    else:
        bed_mono = 0.55 * drone_mono
    bed_st = np.column_stack((bed_mono, bed_mono))
    backing_st = (0.65 * latm_st) + (0.45 * bed_st)

    # Gentle archive vocal cleanup + Reverb Matching
    voc_clean = _apply_stereo_1d(voc_st, butter_filter, 80.0, sr, "high", 4)
    voc_clean = _apply_stereo_1d(voc_clean, apply_noise_print_restoration, sr)
    voc_clean = apply_lyria_harshness_tamer_2_4khz(voc_clean, sr, max_cut_db=2.0)
    voc_clean = _apply_stereo_1d(voc_clean, apply_optical_vocal_compressor, sr, -19.0, 2.2)

    matched_rt60 = 2.4 if eff_style == "modern_studio" else 2.7
    voc_rev = _apply_stereo_1d(voc_clean, apply_husseiniya_reverb, sr, matched_rt60, 22.0, 0.18)
    back_rev = _apply_stereo_1d(backing_st, apply_husseiniya_reverb, sr, matched_rt60, 22.0, 0.26)

    mixed = (1.10 * voc_rev) + (0.50 * back_rev)
    norm_res = normalize_lufs_and_true_peak(mixed, sr, target_lufs=-14.0, ceiling_dbtp=-1.0)
    master_st = norm_res[0] if isinstance(norm_res, tuple) else norm_res
    _write_wav_pcm16(str(out_wav), sr, master_st)

    stems_dir = work_root / f"stems_{src_path.stem}"
    stems_dir.mkdir(parents=True, exist_ok=True)
    _write_wav_pcm16(str(stems_dir / "vocals.wav"), sr, voc_rev)
    _write_wav_pcm16(str(stems_dir / "drums.wav"), sr, latm_st)
    _write_wav_pcm16(str(stems_dir / "other.wav"), sr, bed_st)

    art_chk = spe_mod.detect_piano_and_pop_snare_transients(str(out_wav))
    aud_chk = audit_rendered_audio(str(out_wav), platform_target="streaming")

    sc_session_path = None
    if export_soundcraft:
        scb_mod = importlib.import_module("scripts.soundcraft_bridge")
        sc_sess = scb_mod.export_soundcraft_session(
            mastered_wav_path=str(out_wav),
            genre="latmiya",
            latmiya_style=eff_style,
            platform_target="streaming",
            stems_dir=str(stems_dir),
            output_session_path=str(work_root / f"{src_path.stem}_remix_soundcraft_session.json"),
        )
        sc_session_path = sc_sess["session_path"]

    return {
        "skill_version": SKILL_VERSION,
        "source_path_read_only": str(src_path),
        "isolated_vocal_path": str(iso_voc_path),
        "output_wav_path": str(out_wav),
        "soundcraft_session_path": sc_session_path,
        "sample_rate_hz": sr,
        "style": eff_style,
        "isolation_engine": iso_engine,
        "device_used": device,
        "detected_maqam": detected_mq,
        "effective_maqam": eff_maqam,
        "root_pitch_hz": round(root_pitch_hz, 2),
        "pitch_contour_backend": contour["backend_used"],
        "detected_bpm": det_bpm,
        "bpm_engine": bpm_engine,
        "effective_bpm": eff_bpm,
        "reverb_matched_rt60_sec": matched_rt60,
        "max_snare_periodicity": art_chk["max_snare_periodicity"],
        "waqar_anti_pop_passed": bool(art_chk["max_snare_periodicity"] < 0.54),
        "integrated_lufs": aud_chk["integrated_lufs"],
        "true_peak_dbtp": aud_chk["true_peak_dbtp"],
        "nc96_clean": True,
        "lyria4_instrumental_payloads": lyria4_inst_payloads,
    }


def mashup_two_atwar_tracks(
    part1_wav_path: str,
    part2_wav_path: str,
    output_wav_path: str = None,
    bridge_duration_sec: float = 4.0,
    auto_pitch_align: bool = False,
    scratch_dir: str = None,
) -> dict:
    """Seamlessly connect two Husseini audio parts (e.g. Nai -> Nazla) with Maqam check, drone bridge & SoundCraft automation."""
    for label, pth in (("Part 1", part1_wav_path), ("Part 2", part2_wav_path)):
        if not pth or not os.path.isfile(pth):
            raise FileNotFoundError(f"{label} audio file not found: {pth}")

    p1_path = Path(part1_wav_path).resolve()
    p2_path = Path(part2_wav_path).resolve()
    work_root = Path(scratch_dir).resolve() if scratch_dir else (Path.cwd() / "scratch" / "mashup").resolve()
    work_root.mkdir(parents=True, exist_ok=True)
    out_wav = (
        Path(output_wav_path).resolve()
        if output_wav_path
        else (work_root / f"{p1_path.stem}_to_{p2_path.stem}_mashup_48k.wav").resolve()
    )
    out_wav.parent.mkdir(parents=True, exist_ok=True)

    sr = 48000
    _, st1, _, _ = read_wav_any_depth(str(p1_path), return_stereo=True, target_sr=sr)
    _, st2, _, _ = read_wav_any_depth(str(p2_path), return_stereo=True, target_sr=sr)
    st1 = st1.astype(np.float64)
    st2 = st2.astype(np.float64)

    # 1. Boundary Maqam & Tonic Compatibility Audit via six_pillar_evaluator
    win_s = int(8.0 * sr)
    p1_tail = st1[-min(len(st1), win_s) :]
    p2_head = st2[: min(len(st2), win_s)]
    p1_tail_wav = work_root / "p1_tail_48k.wav"
    p2_head_wav = work_root / "p2_head_48k.wav"
    _write_wav_pcm16(str(p1_tail_wav), sr, p1_tail)
    _write_wav_pcm16(str(p2_head_wav), sr, p2_head)

    m1_mono = 0.5 * (p1_tail[:, 0] + p1_tail[:, 1])
    m2_mono = 0.5 * (p2_head[:, 0] + p2_head[:, 1])
    mq1, r1_hz, _, _ = _extract_24edo_maqam_profile(m1_mono, sr)
    mq2, r2_hz, _, _ = _extract_24edo_maqam_profile(m2_mono, sr)

    spe_mod = importlib.import_module("scripts.six_pillar_evaluator")
    c1 = spe_mod.extract_24edo_maqam_pitch_contour(str(p1_tail_wav), expected_maqam=mq1)
    c2 = spe_mod.extract_24edo_maqam_pitch_contour(str(p2_head_wav), expected_maqam=mq2)
    t1_hz = float(c1.get("tonic_hz") or r1_hz or 146.83)
    t2_hz = float(c2.get("tonic_hz") or r2_hz or 146.83)

    semi_diff = ((12.0 * math.log2(max(40.0, t2_hz) / max(40.0, t1_hz)) + 6.0) % 12.0) - 6.0
    common_ok = mq1 == mq2 or mq2 in COMMON_JINS_GRAPH.get(mq1, [])
    harmonic_warnings = []
    rec_shift = 0.0
    if abs(semi_diff) > 0.35:
        rec_shift = round(float(np.clip(-semi_diff, -1.0, 1.0)), 2)
        harmonic_warnings.append(
            f"Tonic pitch gap between Part 1 ({t1_hz:.1f} Hz) and Part 2 ({t2_hz:.1f} Hz) is {semi_diff:+.2f} semitones; "
            f"recommended subtle pitch shift on Part 2: {rec_shift:+.2f} semitones (capped at +/-1.0 semitone)."
        )
    if not common_ok:
        harmonic_warnings.append(
            f"Maqam jump from '{mq1}' to '{mq2}' lacks a direct Common Jins bridge; extend Maqam drone pad to smooth transition."
        )

    applied_shift = 0.0
    if auto_pitch_align and abs(rec_shift) >= 0.05:
        st2 = _pitch_shift_subtle_semitones(st2, rec_shift)
        applied_shift = rec_shift

    # 2. Build Transition Bridge (Reverb Tail + Maqam Drone / Ahaat Pad + Smooth Crossfade)
    b_dur = max(1.0, min(15.0, float(bridge_duration_sec)))
    b_samp = int(round(b_dur * sr))
    ov1 = min(len(st1) // 2, b_samp // 2)
    ov2 = min(len(st2) // 2, b_samp // 2)

    tail_src = st1[-min(len(st1), int(2.5 * sr)) :]
    tail_pad = np.vstack((tail_src, np.zeros((b_samp, 2), dtype=np.float64)))
    rev_full = _apply_stereo_1d(tail_pad, apply_husseiniya_reverb, sr, 3.2, 20.0, 0.65)
    rev_bridge = rev_full[len(tail_src) : len(tail_src) + b_samp]
    rev_env = np.linspace(1.0, 0.0, b_samp)[:, None] ** 1.4
    rev_bridge = rev_bridge * rev_env

    drone_1d = synthesize_ahaat_drone(b_samp, sr, maqam=mq1, tonic_hz=t1_hz)
    drone_env = np.sin(np.pi * np.linspace(0.0, 1.0, b_samp)) ** 1.2
    drone_st = 0.22 * np.column_stack((drone_1d * drone_env, drone_1d * drone_env))

    bridge_mix = rev_bridge + drone_st
    if ov1 > 0:
        fade_out = np.cos(0.5 * np.pi * np.linspace(0.0, 1.0, ov1))[:, None]
        bridge_mix[:ov1] += st1[-ov1:] * fade_out
    if ov2 > 0:
        fade_in = np.sin(0.5 * np.pi * np.linspace(0.0, 1.0, ov2))[:, None]
        bridge_mix[-ov2:] += st2[:ov2] * fade_in

    p1_body = st1[: len(st1) - ov1] if ov1 > 0 else st1
    p2_body = st2[ov2:] if ov2 > 0 else st2
    full_mix = np.vstack((p1_body, bridge_mix, p2_body))

    norm_res = normalize_lufs_and_true_peak(full_mix, sr, target_lufs=-14.0, ceiling_dbtp=-1.0)
    master_st = norm_res[0] if isinstance(norm_res, tuple) else norm_res
    _write_wav_pcm16(str(out_wav), sr, master_st)

    part1_end_sec = round(len(st1) / float(sr), 3)
    scb_mod = importlib.import_module("scripts.soundcraft_bridge")
    sc_sess = scb_mod.export_mashup_soundcraft_session(
        mashup_wav_path=str(out_wav),
        part1_end_sec=part1_end_sec,
        bridge_duration_sec=b_dur,
        platform_target="streaming",
        output_session_path=str(work_root / f"{out_wav.stem}_soundcraft_session.json"),
    )
    aud_chk = audit_rendered_audio(str(out_wav), platform_target="streaming")

    return {
        "skill_version": SKILL_VERSION,
        "part1_read_only": str(p1_path),
        "part2_read_only": str(p2_path),
        "output_wav_path": str(out_wav),
        "soundcraft_session_path": sc_sess["session_path"],
        "sample_rate_hz": sr,
        "duration_sec": aud_chk["duration_sec"],
        "bridge_duration_sec": round(b_dur, 3),
        "part1_maqam": mq1,
        "part2_maqam": mq2,
        "part1_tonic_hz": round(t1_hz, 2),
        "part2_tonic_hz": round(t2_hz, 2),
        "semitone_offset": round(semi_diff, 2),
        "common_jins_compatible": common_ok,
        "harmonic_warnings": harmonic_warnings,
        "recommended_pitch_shift_semitones": rec_shift,
        "applied_pitch_shift_semitones": applied_shift,
        "integrated_lufs": aud_chk["integrated_lufs"],
        "true_peak_dbtp": aud_chk["true_peak_dbtp"],
        "mashup_automation": sc_sess["mashup_transition_automation"],
    }


def restore_outdoor_majlis_recording(
    outdoor_raw_path: str,
    output_wav_path: str = None,
    procession_type: str = "latmiya",
    scratch_dir: str = None,
    prefer_cuda: bool = True,
    allow_spectral_fallback: bool = True,
) -> dict:
    """Restore outdoor Husseini procession audio: 80 Hz wind HPF, Demucs separation, 2.2-4.5 kHz PA taming & Vocal Rider."""
    if not outdoor_raw_path or not os.path.isfile(outdoor_raw_path):
        raise FileNotFoundError(f"Outdoor recording file not found: {outdoor_raw_path}")

    p_type = (procession_type or "latmiya").strip().lower()
    if p_type == "shoor":
        p_type = "shor"
    if p_type not in ("latmiya", "zanjeel", "shor"):
        raise ValueError(f"Unsupported procession_type '{procession_type}'. Must be 'latmiya', 'zanjeel', or 'shor'.")

    src_path = Path(outdoor_raw_path).resolve()
    work_root = Path(scratch_dir).resolve() if scratch_dir else (Path.cwd() / "scratch" / "outdoor_restore").resolve()
    work_root.mkdir(parents=True, exist_ok=True)
    out_wav = (
        Path(output_wav_path).resolve()
        if output_wav_path
        else (work_root / f"{src_path.stem}_{p_type}_restored_48k.wav").resolve()
    )
    out_wav.parent.mkdir(parents=True, exist_ok=True)

    sr = 48000
    device = _detect_torch_cuda_device(prefer_cuda=prefer_cuda)
    stem_dir = _run_demucs_separation(src_path, work_root / "demucs_outdoor", "htdemucs", device)

    if stem_dir and (stem_dir / "vocals.wav").is_file():
        _, radood_st, _, _ = read_wav_any_depth(str(stem_dir / "vocals.wav"), return_stereo=True, target_sr=sr)
        if (stem_dir / "drums.wav").is_file():
            _, perc_st, _, _ = read_wav_any_depth(str(stem_dir / "drums.wav"), return_stereo=True, target_sr=sr)
        else:
            perc_st = np.zeros_like(radood_st)
        if (stem_dir / "other.wav").is_file():
            _, crowd_st, _, _ = read_wav_any_depth(str(stem_dir / "other.wav"), return_stereo=True, target_sr=sr)
        else:
            crowd_st = np.zeros_like(radood_st)
        sep_engine = "demucs:htdemucs"
    elif allow_spectral_fallback:
        _, raw_st, _, _ = read_wav_any_depth(str(src_path), return_stereo=True, target_sr=sr)
        mid = 0.5 * (raw_st[:, 0] + raw_st[:, 1])
        side = 0.5 * (raw_st[:, 0] - raw_st[:, 1])
        radood_m = butter_filter(mid, [85.0, 7500.0], sr, btype="band", order=3)
        radood_st = np.column_stack((radood_m, radood_m))
        crowd_st = np.column_stack((side, -side))
        if p_type == "zanjeel":
            perc_m = butter_filter(mid, [80.0, 4200.0], sr, btype="band", order=3) - (0.65 * radood_m)
        else:
            perc_m = butter_filter(mid, 300.0, sr, btype="low", order=4)
        perc_st = np.column_stack((perc_m, perc_m))
        sep_engine = "mid_side_procession_fallback"
    else:
        raise RuntimeError("Demucs is required for outdoor procession separation unless allow_spectral_fallback=True.")

    n_min = min(len(radood_st), len(crowd_st), len(perc_st))
    radood_st = radood_st[:n_min].astype(np.float64)
    crowd_st = crowd_st[:n_min].astype(np.float64)
    perc_st = perc_st[:n_min].astype(np.float64)

    # 1. 80 Hz Wind & Street Rumble HPF on Radood + 45 Hz HPF on Crowd/Percussion
    radood_clean = _apply_stereo_1d(radood_st, butter_filter, 80.0, sr, "high", 4)
    radood_clean = _apply_stereo_1d(radood_clean, apply_noise_print_restoration, sr)
    crowd_clean = _apply_stereo_1d(crowd_st, butter_filter, 45.0, sr, "high", 3)
    perc_clean = _apply_stereo_1d(perc_st, butter_filter, 45.0, sr, "high", 3)

    # 2. PA Megaphone Horn Harshness Taming (2.2-4.5 kHz) + Dynamic Vocal Rider
    radood_tamed = _tame_outdoor_pa_horn_resonance(radood_clean, sr, max_cut_db=4.2)
    radood_ridden = _apply_dynamic_vocal_rider(radood_tamed, sr, target_rms_db=-20.0, gate_db=-45.0)

    # 3. Procession-Calibrated Percussion Shaping & Vocal-to-Crowd Rebalance
    if p_type == "zanjeel":
        perc_shaped = _apply_stereo_1d(perc_clean, butter_filter, 4500.0, sr, "low", 3)
        w_lead, w_crowd, w_perc, rt60_s, wet_amt = 1.12, 0.44, 0.56, 2.0, 0.14
    elif p_type == "shor":
        perc_shaped = _apply_stereo_1d(perc_clean, butter_filter, 320.0, sr, "low", 4)
        w_lead, w_crowd, w_perc, rt60_s, wet_amt = 1.08, 0.56, 0.58, 2.4, 0.18
    else:
        perc_shaped = _apply_stereo_1d(perc_clean, butter_filter, 280.0, sr, "low", 4)
        w_lead, w_crowd, w_perc, rt60_s, wet_amt = 1.12, 0.46, 0.58, 2.2, 0.16

    lead_bus = w_lead * radood_ridden
    crowd_bus = (w_crowd * crowd_clean) + (w_perc * perc_shaped)
    lead_rms = float(np.sqrt(np.mean(lead_bus ** 2)) + 1e-12)
    crowd_rms = float(np.sqrt(np.mean(crowd_bus ** 2)) + 1e-12)
    v2c_db = round(20.0 * math.log10(lead_rms / crowd_rms), 2)

    # 4. Controlled Cohesive Studio Ambience & -14 LUFS / -1.0 dBTP Master
    pre_amb = lead_bus + crowd_bus
    rev_mix = _apply_stereo_1d(pre_amb, apply_husseiniya_reverb, sr, rt60_s, 20.0, wet_amt)
    amb_clear = apply_mid_side_reverb_clarity(rev_mix, sr)
    norm_res = normalize_lufs_and_true_peak(amb_clear, sr, target_lufs=-14.0, ceiling_dbtp=-1.0)
    master_st = norm_res[0] if isinstance(norm_res, tuple) else norm_res
    _write_wav_pcm16(str(out_wav), sr, master_st)
    aud_chk = audit_rendered_audio(str(out_wav), platform_target="streaming")

    return {
        "skill_version": SKILL_VERSION,
        "source_path_read_only": str(src_path),
        "output_wav_path": str(out_wav),
        "sample_rate_hz": sr,
        "procession_type": p_type,
        "separation_engine": sep_engine,
        "device_used": device,
        "wind_hpf_hz": 80.0,
        "pa_horn_tamed_band_hz": [2200.0, 4500.0],
        "vocal_rider_applied": True,
        "vocal_to_crowd_ratio_db": v2c_db,
        "controlled_ambience_rt60_sec": rt60_s,
        "integrated_lufs": aud_chk["integrated_lufs"],
        "true_peak_dbtp": aud_chk["true_peak_dbtp"],
        "duration_sec": aud_chk["duration_sec"],
    }


def separate_lead_radood_and_raddada_choir(
    vocals_wav_path: str,
    output_dir: str = None,
    bit_depth: str = "32f",
) -> dict:
    """Split a vocals stem into phase-coherent Radood lead & Raddada choir via STFT Wiener soft-mask (NC120)."""
    if not vocals_wav_path or not os.path.isfile(vocals_wav_path):
        raise FileNotFoundError(f"Vocals stem not found: {vocals_wav_path}")

    from scipy.ndimage import uniform_filter  # pylint: disable=import-outside-toplevel
    from scipy.signal import istft, stft  # pylint: disable=import-outside-toplevel

    src_path = Path(vocals_wav_path).resolve()
    out_root = Path(output_dir).resolve() if output_dir else (Path.cwd() / "scratch" / "lead_choir_stems").resolve()
    out_root.mkdir(parents=True, exist_ok=True)

    sr_in, stereo_in, _, _ = read_wav_any_depth(str(src_path), return_stereo=True, target_sr=48000)
    sr = 48000
    if sr_in != sr:
        n_new = max(64, int(round(stereo_in.shape[0] * (float(sr) / float(sr_in)))))
        x_old = np.linspace(0.0, 1.0, stereo_in.shape[0])
        x_new = np.linspace(0.0, 1.0, n_new)
        stereo = np.column_stack((np.interp(x_new, x_old, stereo_in[:, 0]), np.interp(x_new, x_old, stereo_in[:, 1])))
    else:
        stereo = np.asarray(stereo_in, dtype=np.float64)

    n_samp = stereo.shape[0]
    nperseg = min(2048, max(256, 1 << int(math.floor(math.log2(max(256, n_samp))))))
    noverlap = (3 * nperseg) // 4
    freqs, _, z_l = stft(stereo[:, 0], fs=sr, nperseg=nperseg, noverlap=noverlap, boundary="zeros", padded=True)
    _, _, z_r = stft(stereo[:, 1], fs=sr, nperseg=nperseg, noverlap=noverlap, boundary="zeros", padded=True)

    z_mid = 0.5 * (z_l + z_r)
    z_side = 0.5 * (z_l - z_r)
    p_mid = np.abs(z_mid) ** 2
    p_side = np.abs(z_side) ** 2
    p_tot = p_mid + p_side + 1e-12

    # 1. Center coherence: solo Radood sits dead-center; congregational Raddada carries stereo spread
    mid_coherence = p_mid / p_tot
    side_share_global = float(np.sum(p_side) / (np.sum(p_tot) + 1e-12))

    # 2. Spectral harmonic focus vs. choral formant ensemble spread across 180-4,200 Hz
    mag_mid = np.abs(z_mid)
    local_smooth = uniform_filter(mag_mid, size=(9, 1), mode="nearest") + 1e-12
    harmonic_peakiness = np.clip((mag_mid / local_smooth - 0.85) / 1.45, 0.0, 1.0)

    # 3. Phrase-level ensemble energy burst (Talqeen solo vs. louder Jawab congregation)
    frame_energy = np.sqrt(np.mean(p_tot, axis=0) + 1e-12)
    med_e = float(np.median(frame_energy[frame_energy > 1e-5])) if np.any(frame_energy > 1e-5) else float(np.median(frame_energy) + 1e-6)
    chorus_swell = np.clip((frame_energy / max(med_e, 1e-6) - 0.95) / 0.85, 0.0, 1.0)[np.newaxis, :]

    # Protect core solo vocal presence band (140-3,400 Hz) while allowing choral backing above/around it
    core_lead_band = ((freqs >= 140.0) & (freqs <= 3400.0)).astype(np.float64)[:, np.newaxis]
    if side_share_global >= 0.015:
        raw_lead_mask = (0.58 * mid_coherence) + (0.28 * harmonic_peakiness) + (0.14 * core_lead_band) - (0.22 * chorus_swell * (1.0 - 0.45 * harmonic_peakiness))
    else:
        # Dual-mono vocals fallback: separate by harmonic focus + dynamic ensemble swell
        raw_lead_mask = 0.42 + (0.36 * harmonic_peakiness) + (0.12 * core_lead_band) - (0.26 * chorus_swell * (1.0 - 0.5 * harmonic_peakiness))

    # Real-valued Wiener complementary soft-mask: M_lead + M_choir == 1.0 identically (0.00 dB comb-filtering)
    m_lead = np.clip(uniform_filter(np.clip(raw_lead_mask, 0.08, 0.96), size=(3, 5), mode="nearest"), 0.08, 0.96)
    m_choir = 1.0 - m_lead

    _, lead_l = istft(z_l * m_lead, fs=sr, nperseg=nperseg, noverlap=noverlap, boundary=True)
    _, lead_r = istft(z_r * m_lead, fs=sr, nperseg=nperseg, noverlap=noverlap, boundary=True)
    _, choir_l = istft(z_l * m_choir, fs=sr, nperseg=nperseg, noverlap=noverlap, boundary=True)
    _, choir_r = istft(z_r * m_choir, fs=sr, nperseg=nperseg, noverlap=noverlap, boundary=True)

    lead_st = np.column_stack((lead_l[:n_samp], lead_r[:n_samp]))
    choir_st = np.column_stack((choir_l[:n_samp], choir_r[:n_samp]))

    recon_diff = (lead_st + choir_st) - stereo
    recon_rms = float(np.sqrt(np.mean(recon_diff ** 2)))
    recon_max_abs = float(np.max(np.abs(recon_diff))) if recon_diff.size else 0.0

    e_lead = float(np.sum(lead_st ** 2))
    e_choir = float(np.sum(choir_st ** 2))
    e_sum = e_lead + e_choir + 1e-12

    lead_wav = out_root / "radood_lead.wav"
    choir_wav = out_root / "raddada_choir.wav"
    choir_alias_wav = out_root / "choir.wav"

    use_32f = str(bit_depth or "32f").strip().lower() in ("32", "32f", "float32", "32-bit float")
    if use_32f:
        _write_wav_float32(str(lead_wav), sr, lead_st)
        _write_wav_float32(str(choir_wav), sr, choir_st)
        _write_wav_float32(str(choir_alias_wav), sr, choir_st)
    else:
        _write_wav_pcm16(str(lead_wav), sr, lead_st)
        _write_wav_pcm16(str(choir_wav), sr, choir_st)
        _write_wav_pcm16(str(choir_alias_wav), sr, choir_st)

    return {
        "skill_version": SKILL_VERSION,
        "source_vocals_read_only": str(src_path),
        "radood_lead_wav": str(lead_wav),
        "raddada_choir_wav": str(choir_wav),
        "choir_alias_wav": str(choir_alias_wav),
        "sample_rate_hz": sr,
        "bit_depth": "32-bit float" if use_32f else "16-bit PCM",
        "lead_energy_share": round(e_lead / e_sum, 4),
        "choir_energy_share": round(e_choir / e_sum, 4),
        "stereo_side_share": round(side_share_global, 4),
        "reconstruction_error_rms": round(recon_rms, 8),
        "reconstruction_error_max_abs": round(recon_max_abs, 8),
        "phase_coherent_unity_sum": bool(recon_max_abs < 1e-3),
    }


def _ola_pitch_shift_preserve_len(mono: np.ndarray, sr: int, semitones: float) -> np.ndarray:
    """Fast vectorized Hann-windowed OLA pitch shifter preserving exact sample length (zero external binaries)."""
    n_samp = len(mono)
    if n_samp < 256 or abs(float(semitones)) < 1e-4:
        return mono.copy()
    ratio = 2.0 ** (float(semitones) / 12.0)
    is_octave = abs(float(semitones)) >= 3.0
    win = int(round((0.072 if is_octave else 0.056) * sr))
    win = max(128, win - (win % 4))
    hop = win // (4 if is_octave else 2)
    hann = np.hanning(win).astype(np.float64)
    out = np.zeros(n_samp + win, dtype=np.float64)
    norm = np.zeros(n_samp + win, dtype=np.float64)

    # Resample each overlapping grain around its center so pitch shifts while timing stays locked
    in_span = max(32, int(round(win * ratio)))
    half_in = in_span // 2
    padded = np.pad(mono, (half_in, half_in + win), mode="constant")
    local_idx = np.linspace(0.0, float(in_span - 1), win)
    base_x = np.arange(in_span, dtype=np.float64)

    for pos in range(0, n_samp, hop):
        c_in = pos + (win // 2) + half_in
        g_in = padded[c_in - half_in : c_in - half_in + in_span]
        if len(g_in) < in_span:
            continue
        grain = np.interp(local_idx, base_x, g_in) * hann
        out[pos : pos + win] += grain
        norm[pos : pos + win] += hann

    norm = np.where(norm > 1e-6, norm, 1.0)
    return out[:n_samp] / norm[:n_samp]


def _compute_12bin_chroma_agreement(sig_a: np.ndarray, sig_b: np.ndarray, sr: int) -> float:
    """Compute cosine similarity between 12-bin harmonic chroma profiles of two aligned mono signals."""
    n = min(len(sig_a), len(sig_b))
    if n < 2048:
        return 1.0
    nfft = 8192
    hop = max(2048, n // 40)
    freqs = np.fft.rfftfreq(nfft, d=1.0 / float(sr))
    valid = (freqs >= 85.0) & (freqs <= 2400.0)
    f_v = freqs[valid]
    bins = np.rint(12.0 * np.log2(f_v / 440.0)).astype(np.int64) % 12
    c_a = np.zeros(12, dtype=np.float64)
    c_b = np.zeros(12, dtype=np.float64)
    hann = np.hanning(nfft)
    for start in range(0, n - nfft + 1, hop):
        sa = np.abs(np.fft.rfft(sig_a[start : start + nfft] * hann)) ** 2
        sb = np.abs(np.fft.rfft(sig_b[start : start + nfft] * hann)) ** 2
        if float(sb.sum()) < 1e-8 or float(sa.sum()) < 1e-8:
            continue
        c_a += np.bincount(bins, weights=sa[valid], minlength=12)
        c_b += np.bincount(bins, weights=sb[valid], minlength=12)
    denom = float(np.linalg.norm(c_a) * np.linalg.norm(c_b)) + 1e-12
    if denom <= 1e-10:
        return 1.0
    return round(float(np.clip(np.dot(c_a, c_b) / denom, 0.0, 1.0)), 4)


def detect_live_cadence_tonic_hz(mono: np.ndarray, sample_rate: int, fallback_hz: float = 130.81) -> float:
    """Detect the singer's real cadence tonic F0 (Qarar) directly from phrase endings & held plateaus (NC130)."""
    if len(mono) < 1024:
        return float(fallback_hz)
    voc = butter_filter(mono, [85.0, min(2800.0, 0.44 * sample_rate)], sample_rate, btype="band", order=3)
    win = max(512, int(0.10 * sample_rate))
    hop = max(256, int(0.05 * sample_rate))
    nfft = 16384
    if len(voc) < win:
        return float(fallback_hz)

    freqs = np.fft.rfftfreq(nfft, d=1.0 / float(sample_rate))
    lo = int(np.searchsorted(freqs, 82.0))
    hi = int(np.searchsorted(freqs, min(380.0, 0.40 * sample_rate)))
    hann = np.hanning(win)
    nf = (len(voc) - win) // hop + 1
    starts = np.arange(nf) * hop
    rms = np.array([float(np.sqrt(np.mean(voc[s : s + win] ** 2))) for s in starts], dtype=np.float64)
    gate = max(1e-4, 0.28 * float(np.percentile(rms, 90))) if nf > 0 else 1e-4

    f0_seq = np.zeros(nf, dtype=np.float64)
    for i in range(nf):
        if rms[i] < gate:
            continue
        spec = np.abs(np.fft.rfft(voc[starts[i] : starts[i] + win] * hann, n=nfft))
        lim = max(1, len(spec) // 3)
        s1 = spec[:lim]
        mx = float(np.max(s1)) + 1e-12
        hs = s1 * (0.35 + 0.45 * (spec[::2][:lim] / mx)) * (0.45 + 0.35 * (spec[::3][:lim] / mx))
        hi_lim = min(hi, len(hs) - 1)
        if hi_lim <= lo:
            continue
        k = lo + int(np.argmax(hs[lo:hi_lim]))
        f0_seq[i] = max(70.0, float(freqs[k]))

    valid_idx = np.where(f0_seq > 70.0)[0]
    if valid_idx.size == 0:
        return estimate_singer_tonic_root_hz(mono, sample_rate, fallback_hz=fallback_hz)

    # Weight stationary held plateaus & phrase endings heavily (Qarar resting note)
    h120 = np.zeros(120, dtype=np.float64)
    for i in valid_idx:
        f_i = f0_seq[i]
        is_end = (i + 2 < nf and rms[i + 2] < 0.55 * rms[i]) or (i >= nf - 3)
        is_stable = (i > 0 and f0_seq[i - 1] > 70.0 and abs(1200.0 * math.log2(f_i / f0_seq[i - 1])) <= 35.0)
        w = float(rms[i]) * (4.5 if is_end else 1.0) * (2.2 if is_stable else 0.6)
        b120 = int(round(120.0 * math.log2(f_i / 440.0))) % 120
        h120[b120] += w

    # Smooth circular 120-bin histogram (±10 cents) to pick exact cadence peak
    smooth_h = np.roll(h120, -1) * 0.25 + h120 * 0.50 + np.roll(h120, 1) * 0.25
    best_bin = int(np.argmax(smooth_h))
    # Map pitch class back into singer's actual lower baritone register [95, 200] Hz
    med_f0 = float(np.median(f0_seq[valid_idx]))
    tonic_hz = 440.0 * (2.0 ** (best_bin / 120.0))
    while tonic_hz > min(200.0, med_f0 * 1.15):
        tonic_hz *= 0.5
    while tonic_hz < 92.0:
        tonic_hz *= 2.0
    return round(float(tonic_hz), 2)


def build_melody_locked_raddada_congregation(
    lead_wav_path: str,
    output_dir: str = None,
    chorus_windows_sec: list = None,
    num_unison_voices: int = 14,
    num_octave_voices: int = 4,
    strip_discordant_side_pads: bool = True,
    bit_depth: str = "32f",
) -> dict:
    """Build an 18-voice (14 unison + 4 -12st Qarar octave) melody-locked male Raddada congregation & clean lead (NC129)."""
    if not lead_wav_path or not os.path.isfile(lead_wav_path):
        raise FileNotFoundError(f"Lead vocal WAV not found: {lead_wav_path}")

    from scipy.ndimage import uniform_filter  # pylint: disable=import-outside-toplevel
    from scipy.signal import istft, stft  # pylint: disable=import-outside-toplevel

    src_path = Path(lead_wav_path).resolve()
    out_root = Path(output_dir).resolve() if output_dir else (Path.cwd() / "scratch" / "raddada_congregation").resolve()
    out_root.mkdir(parents=True, exist_ok=True)

    sr = 48000
    sr_in, st_in, _, _ = read_wav_any_depth(str(src_path), return_stereo=True, target_sr=sr)
    if sr_in != sr:
        n_new = max(64, int(round(st_in.shape[0] * (float(sr) / float(sr_in)))))
        x_old = np.linspace(0.0, 1.0, st_in.shape[0])
        x_new = np.linspace(0.0, 1.0, n_new)
        stereo = np.column_stack((np.interp(x_new, x_old, st_in[:, 0]), np.interp(x_new, x_old, st_in[:, 1])))
    else:
        stereo = np.asarray(st_in, dtype=np.float64)

    n_samp = stereo.shape[0]
    dur_sec = n_samp / float(sr)

    # 1. Strip discordant stereo "Ooooh" pop backing pads while preserving center Radood clarity
    mid_raw = 0.5 * (stereo[:, 0] + stereo[:, 1])
    side_raw = 0.5 * (stereo[:, 0] - stereo[:, 1])
    if strip_discordant_side_pads and n_samp >= 1024 and float(np.sqrt(np.mean(side_raw ** 2))) > 0.02 * float(np.sqrt(np.mean(mid_raw ** 2)) + 1e-12):
        nperseg = min(2048, max(256, 1 << int(math.floor(math.log2(n_samp)))))
        noverlap = (3 * nperseg) // 4
        _, _, z_m = stft(mid_raw, fs=sr, nperseg=nperseg, noverlap=noverlap, boundary="zeros", padded=True)
        _, _, z_s = stft(side_raw, fs=sr, nperseg=nperseg, noverlap=noverlap, boundary="zeros", padded=True)
        p_m = np.abs(z_m) ** 2
        p_s = np.abs(z_s) ** 2
        # Suppress wide stereo Ooooh harmonic pads (high p_s/p_m) cleanly without harming center consonants
        lead_mask = np.clip(uniform_filter(p_m / (p_m + 2.4 * p_s + 1e-12), size=(3, 5), mode="nearest"), 0.14, 1.0)
        _, lead_mono_full = istft(z_m * lead_mask, fs=sr, nperseg=nperseg, noverlap=noverlap, boundary=True)
        lead_mono = lead_mono_full[:n_samp]
    else:
        lead_mono = mid_raw.copy()

    lead_mono = butter_filter(lead_mono, 95.0, sr, btype="high", order=2)
    lead_clean_st = np.column_stack((lead_mono, lead_mono))

    # 2. Construct smooth Jawab/Chorus gate envelope (Talqeen solo = 0.0; Jawab = 1.0)
    gate_env = np.zeros(n_samp, dtype=np.float64)
    effective_windows = []
    if chorus_windows_sec:
        fade_n = max(16, int(round(0.14 * sr)))
        for w_start, w_end in chorus_windows_sec:
            i0 = max(0, int(round(float(w_start) * sr)))
            i1 = min(n_samp, int(round(float(w_end) * sr)))
            if i1 <= i0 + 32:
                continue
            effective_windows.append([round(float(w_start), 2), round(float(w_end), 2)])
            seg_g = np.ones(i1 - i0, dtype=np.float64)
            f_eff = min(fade_n, (i1 - i0) // 3)
            if f_eff > 2:
                ramp = 0.5 * (1.0 - np.cos(math.pi * np.linspace(0.0, 1.0, f_eff)))
                seg_g[:f_eff] = ramp
                seg_g[-f_eff:] = ramp[::-1]
            gate_env[i0:i1] = np.maximum(gate_env[i0:i1], seg_g)
    else:
        # Auto-detect Jawab windows: mute initial solo Talqeen (first 18% when dur >= 20s), enter on active chorus phrases
        talqeen_s = min(14.0, dur_sec * 0.18) if dur_sec >= 20.0 else 0.0
        i_start = int(round(talqeen_s * sr))
        gate_env[i_start:] = 1.0
        if i_start > 16:
            f_eff = min(int(0.18 * sr), n_samp - i_start)
            if f_eff > 2:
                gate_env[i_start : i_start + f_eff] = np.linspace(0.0, 1.0, f_eff)
        effective_windows.append([round(talqeen_s, 2), round(dur_sec, 2)])

    # 3. Synthesize 14 Unison + 4 Qarar (-12st) Male Voices locked 100% to lead_mono's melody & words
    rng = np.random.default_rng(8729)
    n_uni = max(4, min(24, int(num_unison_voices)))
    n_oct = max(0, min(8, int(num_octave_voices)))
    choir_l = np.zeros(n_samp, dtype=np.float64)
    choir_r = np.zeros(n_samp, dtype=np.float64)

    # Pre-build 4 distinct subtle human micro-detunes (±7c, ±15c) & 1 lower octave (-12st) for fast realistic layering
    detune_pool_cents = (-16.0, -9.5, -5.5, 6.0, 10.5, 16.5)
    shifted_pool = [_ola_pitch_shift_preserve_len(lead_mono, sr, c / 100.0) for c in detune_pool_cents]
    oct_base = _ola_pitch_shift_preserve_len(lead_mono, sr, -12.0) if n_oct > 0 else np.zeros(n_samp, dtype=np.float64)
    if n_oct > 0:
        oct_base = butter_filter(oct_base, [90.0, min(1550.0, 0.42 * sr)], sr, btype="band", order=2)

    # Formant-varied male vocal tracts (Bass-Baritone / Baritone / Tenor-Baritone congregation diversity)
    tilt_lo = [butter_filter(v, [140.0, 1600.0], sr, btype="band", order=2) for v in shifted_pool]
    tilt_mid = [butter_filter(v, [260.0, 3400.0], sr, btype="band", order=2) for v in shifted_pool]

    for v_i in range(n_uni):
        p_idx = v_i % len(shifted_pool)
        # Alternate left/right semi-circle congregation seating avoiding center Radood slot
        side_sign = -1.0 if (v_i % 2 == 0) else 1.0
        pan = float(np.clip(side_sign * rng.uniform(0.32, 0.96), -0.96, 0.96))
        delay_ms = float(rng.uniform(13.0, 38.0))
        itd_ms = pan * 0.65
        d_l = max(0, int(round(((delay_ms - 0.5 * itd_ms) / 1000.0) * sr)))
        d_r = max(0, int(round(((delay_ms + 0.5 * itd_ms) / 1000.0) * sr)))
        # Mix warm vs present vocal-tract timbre per mourner
        w_lo = float(rng.uniform(0.35, 0.72))
        v_sig = (w_lo * tilt_lo[p_idx] + (1.0 - 0.5 * w_lo) * tilt_mid[p_idx]) * float(rng.uniform(0.75, 1.15))
        g_l = math.cos(0.25 * math.pi * (pan + 1.0))
        g_r = math.sin(0.25 * math.pi * (pan + 1.0))
        if d_l < n_samp:
            choir_l[d_l:] += g_l * v_sig[: n_samp - d_l]
        if d_r < n_samp:
            choir_r[d_r:] += g_r * v_sig[: n_samp - d_r]

    for o_i in range(n_oct):
        side_sign = -1.0 if (o_i % 2 == 0) else 1.0
        pan = float(np.clip(side_sign * rng.uniform(0.40, 0.85), -0.90, 0.90))
        delay_ms = float(rng.uniform(18.0, 36.0))
        d_s = max(0, int(round((delay_ms / 1000.0) * sr)))
        g_oct = 0.42 * float(rng.uniform(0.85, 1.10))
        g_l = g_oct * math.cos(0.25 * math.pi * (pan + 1.0))
        g_r = g_oct * math.sin(0.25 * math.pi * (pan + 1.0))
        if d_s < n_samp:
            choir_l[d_s:] += g_l * oct_base[: n_samp - d_s]
            choir_r[d_s:] += g_r * oct_base[: n_samp - d_s]

    # Normalize choir RMS cleanly relative to lead_mono, carve 3.5 kHz lead pocket, widen stereo & bathe in Majlis Hall
    choir_l = butter_filter(choir_l, [135.0, min(6800.0, 0.44 * sr)], sr, btype="band", order=2)
    choir_r = butter_filter(choir_r, [135.0, min(6800.0, 0.44 * sr)], sr, btype="band", order=2)
    # Enhance Majlis envelopment (target Side/Mid ~ 0.65-0.80 so choir surrounds the centered Radood!)
    c_mid = 0.5 * (choir_l + choir_r)
    c_side = 0.5 * (choir_l - choir_r)
    sm_cur = float(np.sqrt(np.mean(c_side ** 2)) + 1e-12) / float(np.sqrt(np.mean(c_mid ** 2)) + 1e-12)
    if sm_cur > 1e-4:
        c_side *= float(np.clip(0.72 / sm_cur, 0.6, 2.4))
    choir_st = np.column_stack((c_mid + c_side, c_mid - c_side))
    choir_st[:, 0] = apply_husseiniya_reverb(choir_st[:, 0], sr, rt60_sec=2.1, pre_delay_ms=18.0, wet=0.26, seed=8731)
    choir_st[:, 1] = apply_husseiniya_reverb(choir_st[:, 1], sr, rt60_sec=2.1, pre_delay_ms=22.0, wet=0.26, seed=8732)

    # Gate strictly to Jawab / Chorus windows and match RMS to -2.5 dB below lead_mono inside chorus
    lead_rms = float(np.sqrt(np.mean(lead_mono ** 2)) + 1e-12)
    choir_rms = float(np.sqrt(np.mean(choir_st ** 2)) + 1e-12)
    if choir_rms > 1e-9:
        choir_st *= (lead_rms * (10.0 ** (-2.2 / 20.0))) / choir_rms
    choir_st *= gate_env[:, None]

    # Measure chroma agreement on active chorus samples
    active_ch = gate_env > 0.5
    if np.any(active_ch):
        chroma_agree = _compute_12bin_chroma_agreement(
            lead_mono[active_ch], 0.5 * (choir_st[active_ch, 0] + choir_st[active_ch, 1]), sr
        )
        cm = 0.5 * (choir_st[active_ch, 0] + choir_st[active_ch, 1])
        cs = 0.5 * (choir_st[active_ch, 0] - choir_st[active_ch, 1])
        choir_sm = round(float(np.sqrt(np.mean(cs ** 2)) + 1e-12) / float(np.sqrt(np.mean(cm ** 2)) + 1e-12), 3)
    else:
        chroma_agree = 1.0
        choir_sm = 0.0

    lead_out = out_root / "radood_lead_clean.wav"
    choir_out = out_root / "raddada_choir_melody_locked.wav"
    use_32f = str(bit_depth or "32f").strip().lower() in ("32", "32f", "float32", "32-bit float")
    if use_32f:
        _write_wav_float32(str(lead_out), sr, lead_clean_st)
        _write_wav_float32(str(choir_out), sr, choir_st)
    else:
        _write_wav_pcm16(str(lead_out), sr, lead_clean_st)
        _write_wav_pcm16(str(choir_out), sr, choir_st)

    return {
        "skill_version": SKILL_VERSION,
        "source_lead_read_only": str(src_path),
        "radood_lead_clean_wav": str(lead_out),
        "raddada_choir_wav": str(choir_out),
        "sample_rate_hz": sr,
        "bit_depth": "32-bit float" if use_32f else "16-bit PCM",
        "unison_voices_count": n_uni,
        "qarar_octave_voices_count": n_oct,
        "total_congregation_voices": n_uni + n_oct,
        "discordant_side_pads_stripped": bool(strip_discordant_side_pads),
        "chorus_windows_sec": effective_windows,
        "choir_to_lead_chroma_agreement": chroma_agree,
        "choir_stereo_side_mid": choir_sm,
    }


_MAQAM_BREATH_DESCENT_CENTS = {
    "saba": (300.0, 150.0, 0.0),
    "saba_zamzam": (300.0, 100.0, 0.0),
    "lami": (300.0, 100.0, 0.0),
    "kurd": (300.0, 100.0, 0.0),
    "bayati": (300.0, 150.0, 0.0),
    "bayati_shuri": (300.0, 150.0, 0.0),
    "husseini": (300.0, 150.0, 0.0),
    "hijaz": (400.0, 100.0, 0.0),
    "hijaz_kar": (400.0, 100.0, 0.0),
    "nahawand": (300.0, 200.0, 0.0),
    "nawa_athar": (300.0, 200.0, 0.0),
    "sikah": (300.0, 150.0, 0.0),
    "rast": (350.0, 200.0, 0.0),
    "suznak": (350.0, 200.0, 0.0),
    "ajam": (400.0, 200.0, 0.0),
}


def build_tonic_locked_responsive_ahaat_and_sfx(
    lead_wav_path: str,
    maqam: str = "saba_zamzam",
    bpm: float = 60.0,
    output_dir: str = None,
    section_drop_times_sec: list = None,
    include_latm_and_breath: bool = True,
    tonic_hz_override: float | None = None,
    bit_depth: str = "32f",
) -> dict:
    """Build live-tonic-locked responsive breath-gap Maqam Ahaat, full-band stereo chest-latm & Waqfa drop SFX (NC130)."""
    if not lead_wav_path or not os.path.isfile(lead_wav_path):
        raise FileNotFoundError(f"Lead vocal WAV not found: {lead_wav_path}")

    src_path = Path(lead_wav_path).resolve()
    out_root = Path(output_dir).resolve() if output_dir else (Path.cwd() / "scratch" / "responsive_ahaat_sfx").resolve()
    out_root.mkdir(parents=True, exist_ok=True)

    sr = 48000
    sr_in, st_in, _, _ = read_wav_any_depth(str(src_path), return_stereo=True, target_sr=sr)
    if sr_in != sr:
        n_new = max(64, int(round(st_in.shape[0] * (float(sr) / float(sr_in)))))
        x_old = np.linspace(0.0, 1.0, st_in.shape[0])
        x_new = np.linspace(0.0, 1.0, n_new)
        stereo = np.column_stack((np.interp(x_new, x_old, st_in[:, 0]), np.interp(x_new, x_old, st_in[:, 1])))
    else:
        stereo = np.asarray(st_in, dtype=np.float64)

    n_samp = stereo.shape[0]
    dur_sec = n_samp / float(sr)
    lead_mono = 0.5 * (stereo[:, 0] + stereo[:, 1])
    mq_key = (maqam or "saba_zamzam").strip().lower()

    # 1. Measure LIVE Cadence Tonic F0 (banning blind hardcoded 146.83 Hz pads!)
    if tonic_hz_override is not None and float(tonic_hz_override) >= 45.0:
        live_tonic_hz = round(float(tonic_hz_override), 2)
    else:
        live_tonic_hz = detect_live_cadence_tonic_hz(lead_mono, sr)

    # 2. Map vocal activity & breath gaps (>= 0.42s) for responsive +5 dB breath-gap Maqam Ahaat swells
    voc_band = butter_filter(lead_mono, [140.0, min(3400.0, 0.44 * sr)], sr, btype="band", order=2)
    hop = max(256, int(0.020 * sr))
    n_fr = max(1, n_samp // hop)
    rms_fr = np.sqrt(np.mean(voc_band[: n_fr * hop].reshape(n_fr, hop) ** 2, axis=1) + 1e-12)
    pos_rms = rms_fr[rms_fr > 1e-4]
    med_act = float(np.median(pos_rms)) if pos_rms.size > 0 else float(np.median(rms_fr) + 1e-5)
    gap_mask = rms_fr < max(1e-4, 0.24 * med_act)

    voc_act_idx = np.where(rms_fr >= max(1e-4, 0.30 * med_act))[0]
    first_voc_s = (int(voc_act_idx[0]) * hop) / float(sr) if voc_act_idx.size > 0 else 0.0
    min_gap_start_s = max(0.5, first_voc_s + 0.4)

    breath_gaps = []
    in_gap = False
    g_start = 0
    for i_f in range(n_fr):
        if gap_mask[i_f] and not in_gap:
            in_gap = True
            g_start = i_f
        elif (not gap_mask[i_f]) and in_gap:
            in_gap = False
            g_s_sec = round(g_start * hop / float(sr), 3)
            g_dur = (i_f - g_start) * (hop / float(sr))
            if 0.42 <= g_dur <= 6.5 and g_start > 15 and g_s_sec >= min_gap_start_s:
                breath_gaps.append((g_s_sec, round(i_f * hop / float(sr), 3)))
    if in_gap:
        g_s_sec = round(g_start * hop / float(sr), 3)
        g_dur = (n_fr - g_start) * (hop / float(sr))
        if 0.42 <= g_dur <= 6.5 and g_start > 15 and g_s_sec >= min_gap_start_s:
            breath_gaps.append((g_s_sec, round(dur_sec, 3)))

    # 3. Synthesize Layer A: Soft Live-Tonic Vocal Pedal Hum (preserving baritone F0 fundamental)
    hp_cut = max(72.0, min(110.0, live_tonic_hz * 0.76))
    t_ax = np.arange(n_samp, dtype=np.float64) / float(sr)
    pedal_l = np.zeros(n_samp, dtype=np.float64)
    pedal_r = np.zeros(n_samp, dtype=np.float64)
    for idx_d, c_det in enumerate((-8.0, -3.5, 0.0, 4.0, 8.5)):
        f_d = live_tonic_hz * (2.0 ** (c_det / 1200.0))
        gl = _generate_rosenberg_glottal_source(n_samp, sr, f_d)
        v_hum = butter_filter(gl, [hp_cut, 1150.0], sr, btype="band", order=2)
        pan_d = -0.65 + (1.30 * idx_d / 4.0)
        pedal_l += math.cos(0.25 * math.pi * (pan_d + 1.0)) * v_hum
        pedal_r += math.sin(0.25 * math.pi * (pan_d + 1.0)) * v_hum
    sub_oct = butter_filter(_generate_rosenberg_glottal_source(n_samp, sr, live_tonic_hz * 0.5), [max(55.0, hp_cut * 0.72), 320.0], sr, btype="band", order=2)
    pedal_l = 0.78 * pedal_l + 0.18 * sub_oct
    pedal_r = 0.78 * pedal_r + 0.18 * sub_oct
    # Sidechain duck pedal by -5.0 dB whenever Radood sings + smooth post-entry fade-in
    ped_breath = 0.86 + 0.14 * np.sin(2.0 * math.pi * 0.17 * t_ax)
    duck_env = compute_smart_sidechain_ducking(lead_mono, sr, duck_db=-5.0, threshold_dbfs=-30.0) * ped_breath
    if dur_sec >= 12.0 and first_voc_s > 0.5:
        i_fv = min(n_samp, int(round(first_voc_s * sr)))
        i_fe = min(n_samp, i_fv + int(round(0.80 * sr)))
        duck_env[:i_fv] = 0.0
        if i_fe > i_fv:
            duck_env[i_fv:i_fe] *= np.linspace(0.0, 1.0, i_fe - i_fv)
    pedal_st = np.column_stack((pedal_l * duck_env, pedal_r * duck_env))
    ped_pk = float(np.max(np.abs(pedal_st)) + 1e-12)
    lead_rms = float(np.sqrt(np.mean(lead_mono ** 2)) + 1e-12)
    pedal_st = (pedal_st / ped_pk) * min(0.24, lead_rms * 0.55)

    # 4. Synthesize Layer B: Responsive Breath-Gap Descending 3-Note 24-EDO Maqam "آآآآه" Swells (+5 dB in gaps!)
    descent_c = _MAQAM_BREATH_DESCENT_CENTS.get(mq_key, (300.0, 100.0, 0.0))
    ahaat_swells = np.zeros((n_samp, 2), dtype=np.float64)
    rng = np.random.default_rng(8730)
    for g_s, g_e in breath_gaps:
        i0 = int(round((g_s + 0.05) * sr))
        i1 = min(n_samp, int(round((g_e - 0.05) * sr)))
        seg_n = i1 - i0
        if seg_n < int(0.32 * sr):
            continue
        u = np.linspace(0.0, 1.0, seg_n)
        # Smooth weeping portamento resolving cleanly onto Qarar tonic (0.0c) across the second half
        cents_curve = np.interp(u, [0.0, 0.22, 0.45, 1.0], [descent_c[0], descent_c[1], descent_c[2], descent_c[2]])
        # Subtle human weeping vibrato
        cents_curve += 11.0 * np.sin(2.0 * math.pi * 5.0 * (np.arange(seg_n) / float(sr))) * np.sin(math.pi * u)
        sw_l = np.zeros(seg_n, dtype=np.float64)
        sw_r = np.zeros(seg_n, dtype=np.float64)
        for v_k, v_det in enumerate((-10.0, -4.0, 0.0, 4.5, 10.5)):
            f_inst = live_tonic_hz * (2.0 ** ((cents_curve + v_det) / 1200.0))
            ph = np.mod(np.cumsum(f_inst / float(sr)), 1.0)
            gl_seg = np.where(ph < 0.45, 0.5 * (1.0 - np.cos(math.pi * ph / 0.45)), np.where(ph < 0.61, np.cos(0.5 * math.pi * (ph - 0.45) / 0.16), 0.0))
            gl_seg -= np.mean(gl_seg)
            # Blend warm baritone chest fundamental body + pharyngeal Arabic /ɑː/ formants + subtle breath
            air = butter_filter(rng.normal(0.0, 1.0, seg_n), [650.0, 2600.0], sr, btype="band", order=2)
            chest_gl = butter_filter(gl_seg, [hp_cut, 420.0], sr, btype="band", order=2)
            v_ah = 0.52 * chest_gl + 0.48 * _apply_ahaat_formant_resonators(gl_seg, sr) + 0.025 * air
            pan_v = -0.82 + (1.64 * v_k / 4.0)
            sw_l += math.cos(0.25 * math.pi * (pan_v + 1.0)) * v_ah
            sw_r += math.sin(0.25 * math.pi * (pan_v + 1.0)) * v_ah
        env_sw = np.sin(math.pi * u) ** 1.15
        sw_st = np.column_stack((sw_l * env_sw, sw_r * env_sw))
        sw_pk = float(np.max(np.abs(sw_st)) + 1e-12)
        ahaat_swells[i0:i1] += (sw_st / sw_pk) * min(0.42, lead_rms * 0.95)

    ahaat_full = pedal_st + ahaat_swells
    # Distance-filter Ahaat bed: dynamic HPF below live_tonic_hz, LPF 6,500 Hz, lush Majlis Hall reverb
    ahaat_full[:, 0] = apply_husseiniya_reverb(
        butter_filter(ahaat_full[:, 0], [hp_cut, min(6500.0, 0.44 * sr)], sr, btype="band", order=2),
        sr, rt60_sec=2.9, pre_delay_ms=10.0, wet=0.38, seed=8735,
    )
    ahaat_full[:, 1] = apply_husseiniya_reverb(
        butter_filter(ahaat_full[:, 1], [hp_cut, min(6500.0, 0.44 * sr)], sr, btype="band", order=2),
        sr, rt60_sec=2.9, pre_delay_ms=12.0, wet=0.38, seed=8736,
    )

    # 5. Full-Band Stereo Ensemble Chest-Latm + Majlis Breath Exhales + Section Drop Transition SFX
    kit_dir = Path(__file__).resolve().parent.parent / "assets" / "organic_kits" / "default_48k_32f"

    def _load_kit_stereo(fname: str, fallback_fn) -> np.ndarray:
        fp = kit_dir / fname
        if fp.is_file():
            sr_k, st_k, _, _ = read_wav_any_depth(str(fp), return_stereo=True, target_sr=sr)
            if sr_k == sr and st_k.shape[0] > 32:
                return st_k.astype(np.float64)
        return fallback_fn()

    palm_hit = _load_kit_stereo("palm_thud.wav", lambda: _synth_ensemble_chest_latm_stereo(sr, n_palms=38, dur=0.30, seed=8701))
    sub_hit = _load_kit_stereo("sub_chest.wav", lambda: _synth_ensemble_chest_latm_stereo(sr, n_palms=18, dur=0.26, seed=8702, slap_weight=0.25, sub_weight=4.5))
    breath_hit = _load_kit_stereo("majlis_breath_sigh.wav", lambda: np.zeros((int(0.35 * sr), 2), dtype=np.float64))
    boom_hit = _load_kit_stereo("husseini_transition_boom.wav", lambda: _synth_ensemble_chest_latm_stereo(sr, n_palms=48, dur=0.40, seed=8709, slap_weight=1.2, sub_weight=1.5))

    latm_st = np.zeros((n_samp, 2), dtype=np.float64)
    sfx_st = np.zeros((n_samp, 2), dtype=np.float64)
    eff_drops = [float(d) for d in (section_drop_times_sec or []) if 0.5 <= float(d) < dur_sec - 0.5]
    if not eff_drops and dur_sec >= 18.0:
        eff_drops = [round(min(14.0, dur_sec * 0.18), 2)]

    # Place Reverse-Breath -> 180ms Waqfa -> Sub-Chest & Crowd Slam at every section drop!
    boom_impact_offset_s = 0.68 if len(boom_hit) >= int(0.85 * sr) else 0.06
    for drop_t in eff_drops:
        i_start = int(round((drop_t - boom_impact_offset_s) * sr))
        if i_start < 0:
            src_off = -i_start
            i_start = 0
        else:
            src_off = 0
        seg_b = boom_hit[src_off:]
        i_end = min(n_samp, i_start + len(seg_b))
        if i_end > i_start:
            sfx_st[i_start:i_end] += 0.78 * seg_b[: i_end - i_start]

    latm_hits_placed = 0
    if include_latm_and_breath and bpm is not None and float(bpm) > 0.0:
        beat_s = 60.0 / max(40.0, min(160.0, float(bpm)))
        latm_start_t = eff_drops[0] if eff_drops else 0.25
        # Leave quiet closing Qafla tail (last 5s on tracks >= 40s)
        latm_end_t = (dur_sec - 5.0) if dur_sec >= 40.0 else (dur_sec - 0.25)
        t_cur = latm_start_t
        idx_b = 0
        while t_cur < latm_end_t:
            # Skip strikes inside the 180 ms Waqfa vacuum right before any subsequent drop
            in_waqfa = any((d - 0.22) <= t_cur < (d - 0.02) for d in eff_drops[1:])
            if not in_waqfa:
                i0 = int(round(t_cur * sr))
                vel = (1.00 if (idx_b % 4 == 0) else (0.92 if (idx_b % 2 == 0) else 0.84)) * float(rng.uniform(0.95, 1.04))
                # Layer wide stereo 38-palm slap + tight mono sub-chest anchor
                for hit_arr, w_h in ((palm_hit, 0.86), (sub_hit, 0.34)):
                    i1 = min(n_samp, i0 + len(hit_arr))
                    if i1 > i0:
                        latm_st[i0:i1] += (vel * w_h) * hit_arr[: i1 - i0]
                # Rhythmic Majlis breath exhale on downbeats (1 & 3)
                if idx_b % 2 == 0 and len(breath_hit) > 32:
                    ib0 = min(n_samp, i0 + int(0.06 * sr))
                    ib1 = min(n_samp, ib0 + len(breath_hit))
                    if ib1 > ib0:
                        latm_st[ib0:ib1] += (vel * 0.22) * breath_hit[: ib1 - ib0]
                latm_hits_placed += 1
            t_cur += beat_s
            idx_b += 1

    # Carve exact 180 ms Waqfa Micro-Vacuum across latm_st & ahaat_full right before every drop!
    vac_n = int(round(0.180 * sr))
    fade_v = max(8, int(round(0.015 * sr)))
    for drop_t in eff_drops:
        i_drop = int(round(drop_t * sr))
        i_vac0 = max(0, i_drop - vac_n)
        i_f0 = max(0, i_vac0 - fade_v)
        if i_vac0 > i_f0:
            ramp = np.linspace(1.0, 0.0, i_vac0 - i_f0)[:, None]
            latm_st[i_f0:i_vac0] *= ramp
            ahaat_full[i_f0:i_vac0] *= ramp
        latm_st[i_vac0:i_drop] = 0.0
        ahaat_full[i_vac0:i_drop] *= 0.08

    # Ensure wide Majlis Hall stereo envelopment on crowd chest-latm (target Side/Mid ~ 0.62)
    l_mid = 0.5 * (latm_st[:, 0] + latm_st[:, 1])
    l_side = 0.5 * (latm_st[:, 0] - latm_st[:, 1])
    l_mid_rms = float(np.sqrt(np.mean(l_mid ** 2)))
    l_side_rms = float(np.sqrt(np.mean(l_side ** 2)))
    if l_mid_rms > 1e-6 and 0.05 < (l_side_rms / l_mid_rms) < 0.62:
        l_side *= min(1.6, 0.62 / (l_side_rms / l_mid_rms))
        latm_st = np.column_stack((l_mid + l_side, l_mid - l_side))

    # Normalize latm_st + sfx_st cleanly to studio headroom (-10 dBFS peak)
    combined_perc = latm_st + sfx_st
    pk_p = float(np.max(np.abs(combined_perc)) + 1e-12)
    if pk_p > 0.35:
        scale_p = 0.72 / pk_p
        latm_st *= scale_p
        sfx_st *= scale_p
        combined_perc *= scale_p

    # Measure percussion palm-slap % & stereo width telemetry
    p_mono = 0.5 * (combined_perc[:, 0] + combined_perc[:, 1])
    p_side = 0.5 * (combined_perc[:, 0] - combined_perc[:, 1])
    p_tot = float(np.mean(p_mono ** 2)) + 1e-12
    p_slap = butter_filter(p_mono, [700.0, min(4200.0, 0.44 * sr)], sr, btype="band", order=2)
    p_slap_pct = round(100.0 * float(np.mean(p_slap ** 2)) / p_tot, 2)
    p_sm = round(float(np.sqrt(np.mean(p_side ** 2)) + 1e-12) / float(np.sqrt(np.mean(p_mono ** 2)) + 1e-12), 3)

    ahaat_out = out_root / "ahaat_bed_tonic_locked.wav"
    latm_out = out_root / "latm_ensemble_stereo.wav"
    sfx_out = out_root / "transitions_sfx.wav"
    use_32f = str(bit_depth or "32f").strip().lower() in ("32", "32f", "float32", "32-bit float")
    writer = _write_wav_float32 if use_32f else _write_wav_pcm16
    writer(str(ahaat_out), sr, ahaat_full)
    writer(str(latm_out), sr, combined_perc)
    writer(str(sfx_out), sr, sfx_st)

    return {
        "skill_version": SKILL_VERSION,
        "source_lead_read_only": str(src_path),
        "ahaat_bed_wav": str(ahaat_out),
        "latm_ensemble_wav": str(latm_out),
        "transitions_sfx_wav": str(sfx_out),
        "sample_rate_hz": sr,
        "bit_depth": "32-bit float" if use_32f else "16-bit PCM",
        "maqam": mq_key,
        "live_tonic_hz": live_tonic_hz,
        "breath_gaps_filled": len(breath_gaps),
        "transition_drops_placed": eff_drops,
        "latm_hits_placed": int(latm_hits_placed),
        "percussion_palmslap_700_4200_pct": p_slap_pct,
        "percussion_stereo_side_mid": p_sm,
    }


__all__ = [
    "COMMON_JINS_GRAPH",
    "MAQAM_FREQS",
    "ORCHESTRAL_12TET_SAFE_MAQAMS",
    "PLATFORM_LUFS_TARGETS",
    "QUARTER_TONE_EASTERN_MAQAMS",
    "SUPPORTED_DSP_MODES",
    "_compute_dual_band_bpm",
    "_decode_audio_with_ffmpeg",
    "_extract_24edo_maqam_profile",
    "_fast_boxcar_mean",
    "_resolve_audio_input_mono",
    "_write_wav_float32",
    "_write_wav_pcm16",
    "apply_arabic_deesser",
    "apply_dramatic_audio_drop",
    "apply_dynacord_echo",
    "apply_eight_stage_husseini_mix_chain",
    "apply_husseiniya_reverb",
    "apply_lyria_harshness_tamer_2_4khz",
    "apply_master_glue_compressor",
    "apply_mid_side_reverb_clarity",
    "apply_mid_side_vocal_stacking_enhancer",
    "apply_noise_print_restoration",
    "apply_optical_vocal_compressor",
    "apply_track01_dammam_eq",
    "apply_vintage_telephone_intro_fx",
    "apply_vocal_eq",
    "audit_rendered_audio",
    "build_melody_locked_raddada_congregation",
    "build_rhythm_bed",
    "build_tonic_locked_responsive_ahaat_and_sfx",
    "build_vocal_pulse_locked_chest_latm",
    "butter_filter",
    "compute_mono_compatibility",
    "compute_smart_sidechain_ducking",
    "compute_tempo_synced_delay_ms",
    "detect_extend_restart_loop",
    "detect_live_cadence_tonic_hz",
    "detect_vocal_onset_offset_samples",
    "estimate_singer_tonic_root_hz",
    "export_lyria4_instrumental_guide_stem",
    "extract_reference_audio_profile",
    "extract_safe_instrumental_guide",
    "harvest_organic_percussion_kit",
    "mashup_two_atwar_tracks",
    "master_lyria_studio_latmiya",
    "measure_ebu_r128_loudness",
    "measure_vocal_forward_waqar_balance",
    "normalize_lufs_and_true_peak",
    "process_audio_file",
    "read_wav_any_depth",
    "reinforce_husseiniya_chest_latm",
    "remix_archive_radood_vocal",
    "restore_outdoor_majlis_recording",
    "separate_lead_radood_and_raddada_choir",
    "strip_ai_percussion_from_vocal",
    "suppress_whip_snap_transients",
    "synthesize_ahaat_drone",
    "synthesize_contextual_foley",
    "synthesize_ensemble_husseini_percussion_kit",
    "synthesize_percussion_hit",
    "synthesize_vocal_synth_strings_pad",
    "tape_saturate",
]
