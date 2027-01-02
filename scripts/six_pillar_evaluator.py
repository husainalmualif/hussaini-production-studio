#!/usr/bin/env python3
# pylint: disable=too-many-lines
"""Genre-Calibrated 6-Pillar Hussaini DSP Evaluator, 0.65x Microscope & 24-EDO Parselmouth Pitch Contour."""

import importlib
import math
import os
from pathlib import Path
import shutil
import subprocess

import numpy as np

from scripts.arabic_makharij import (
    audit_fusha_shadda_wasl_and_makharij, audit_iraqi_latmiya_preflight,
    validate_abudhiyah_jinas, validate_darmi_couplet, validate_faizi_stanza,
    validate_mimar_stanza, validate_zuhayri_mawal, verify_historical_narratives,
)
from scripts.dsp_mastering import (
    PLATFORM_LUFS_TARGETS, QUARTER_TONE_EASTERN_MAQAMS, _compute_12bin_chroma_agreement,
    _resolve_audio_input_mono, _write_wav_pcm16, audit_rendered_audio, butter_filter,
    detect_live_cadence_tonic_hz, estimate_singer_tonic_root_hz,
    extract_reference_audio_profile, measure_vocal_forward_waqar_balance,
    read_wav_any_depth,
)

_QUARTER_TONE_24EDO_CENT_CENTERS = (150.0, 350.0, 450.0, 650.0, 850.0, 1050.0)

GENRE_DSP_CALIBRATION_PROFILES = {
    "traditional_majlis": {
        "description": "100% unaccompanied vocals + bare-palm chest-latm (< 360 Hz)",
        "min_vocal_forward_db": 3.74, "max_held_note_wobble_cents": 35.0,
        "max_throat_harshness_db": -5.32, "min_quarter_tone_30_50c_pct_for_qt_maqams": 13.37,
        "max_within_20c_of_12tet_pct": 73.0, "min_sub_chest_strikes_per_min": 29.2,
        "min_sub_360hz_chest_latm_ratio": 0.16, "require_chest_latm": True,
        "allow_piano_or_keyboard": False, "max_chunk_piano_notes": 2,
        "max_opening_60s_piano_notes": 2, "max_snare_hits_per_min_for_pure_gate": 16.0,
        "max_snare_periodicity_for_pure_gate": 0.363, "max_18s_onsets_per_sec_slow_lament": 3.30,
        "min_lra_lu": 4.11, "min_lr_phase_correlation": 0.20,
    },
    "modern_studio": {
        "description": "Bare-palm/studio chest-latm + dignified solemn mournful instrumentation (anti-dance/backbeat gate)",
        "min_vocal_forward_db": 2.72,
        "min_vocal_forward_waqar_floor_db": 1.50,
        "max_held_note_wobble_cents": 35.0,
        "max_throat_harshness_db": -4.22,
        "min_quarter_tone_30_50c_pct_for_qt_maqams": 13.50,
        "max_within_20c_of_12tet_pct": 75.0,
        "min_sub_chest_strikes_per_min": 36.0,
        "min_sub_360hz_chest_latm_ratio": 0.14,
        "require_chest_latm": True,
        "allow_dignified_sustained_instrumentation": True,
        "penalize_sustained_bowed_as_piano": False,
        "block_pop_snare_backbeat": True,
        "max_snare_periodicity_gate": 0.54,
        "max_snare_hits_per_min_with_high_periodicity": 15.0,
        "min_lra_lu_when_fast_backbeat": 5.27,
        "max_18s_onsets_per_sec_slow_lament": 3.42,
        "min_lr_phase_correlation": 0.20,
    },
    "nai_rubato": {
        "description": "Solo free-meter rubato recitative (no chest-latm, no choir, no percussion, >= 45s)",
        "min_duration_sec": 45.0, "min_vocal_forward_db": 3.50,
        "max_held_note_wobble_cents": 38.0, "max_throat_harshness_db": -4.50,
        "min_quarter_tone_30_50c_pct_for_qt_maqams": 12.00, "require_chest_latm": False,
        "disable_bpm_drift_and_patter_rush": True, "allow_piano_or_keyboard": False,
        "max_chunk_piano_notes": 2, "max_snare_periodicity_for_pure_gate": 0.36,
        "min_lr_phase_correlation": 0.25,
    },
    "tawashih_ibtihalat": {
        "description": "Classical Fusha Tajweed/Makharij ([q] uvular) with Bitanah choir (Tawashih) or solo rubato (Ibtihalat)",
        "min_vocal_forward_db": 2.00, "max_held_note_wobble_cents": 38.0,
        "max_throat_harshness_db": -4.50, "require_chest_latm": False,
        "enforce_fusha_qaf_makhraj": True, "block_pop_snare_backbeat": True,
        "max_snare_periodicity_gate": 0.42, "min_duration_sec_ibtihalat": 45.0,
        "min_lr_phase_correlation": 0.20,
    },
    "nasheed_accompanied": {
        "description": "Dignified inspiring Islamic Nasheed with choir, Daf frame pulse & solemn accompaniment (zero chest-latm/grief checks)",
        "min_vocal_forward_db": 1.50, "max_held_note_wobble_cents": 35.0,
        "max_throat_harshness_db": -1.80, "require_chest_latm": False,
        "require_weeping_or_grief": False, "allow_dignified_sustained_instrumentation": True,
        "block_compressed_pop_wall": True, "min_lra_lu_when_pop_snare": 5.50,
        "max_snare_periodicity_gate": 0.50, "min_lr_phase_correlation": 0.20,
    },
    "nasheed_acapella": {
        "description": "100% pure human vocal harmonies Nasheed (zero melodic instruments, zero chest-latm)",
        "min_vocal_forward_db": 2.50, "max_held_note_wobble_cents": 35.0,
        "max_throat_harshness_db": -4.50, "require_chest_latm": False,
        "require_weeping_or_grief": False, "allow_piano_or_keyboard": False,
        "max_chunk_piano_notes": 2, "max_snare_hits_per_min_for_pure_gate": 10.0,
        "max_snare_periodicity_for_pure_gate": 0.36, "min_lr_phase_correlation": 0.20,
    },
}

SIX_PILLAR_HUSSAINI_EVALUATION_RUBRIC = {
    "pillar_1_poetry_and_doctrine": {
        "title_ar": "1. النص والشعر (الركيزة الأساسية)", "weight": 0.18,
        "criteria": [
            "المضمون والعقيدة: سلامة المعاني تاريخياً وعقائدياً وعمق الرسالة",
            "البناء الشعري: قوة السبك وسلامة الوزن والقافية وتجنب الحشو",
            "الصور الفنية والعاطفية: تحريك المشاعر عبر التشبيهات والصور البلاغية الحية",
            "الترابط الدرامي: تسلسل الأفكار من المستهل أو المطلع وحتى الخاتمة",
        ],
    },
    "pillar_2_melody_and_maqamat": {
        "title_ar": "2. اللحن والمقامات الموسيقية", "weight": 0.20,
        "criteria": [
            "ملاءمة المقام للنص: اختيار مقام مناسب لجو العمل وأصالة أرباع التون (24-EDO)",
            "الانتقالات المقامية (التصوير): سلاسة الانتقال بالجنس المشترك دون نشاز",
            "الابتكار والهوية: تجنب الاستهلاك وصناعة جملة لحنية مميزة (هوك)",
            "الطبقة الصوتية: توافق اللحن مع مساحة الصوت قراراً وجواباً دون إجهاد",
        ],
    },
    "pillar_3_radood_vocal_performance": {
        "title_ar": "3. الأداء الصوتي (الرادود / المنشد)", "weight": 0.22,
        "criteria": [
            "الإحساس والتقمص: صدق العاطفة والتفاعل الروحي الوقور",
            "مخارج الحروف والوضوح: نطق الكلمات بوضوح تام في كل الطبقات",
            "التحكم بالنفس والعُرب وثبات الصوت: ثبات واتزان دون اهتزاز مفرط (<= 35 سنت، و<= 38 سنت للنعي والتواشيح)",
        ],
    },
    "pillar_4_rhythm_and_latm": {
        "title_ar": "4. الإيقاع والهوية الأدائية", "weight": 0.14,
        "criteria": [
            "توظيف الإيقاع المناسب للجنس (لطم صدري / إرسال نعي حر / دف نشيد / بطانة توشيح)",
            "التناغم والانسيابية دون إيقاعات البوب أو الدانس المبتذلة",
            "التنويع والوقفات الدرامية بين المقاطع",
        ],
    },
    "pillar_5_choral_ahaat_and_sfx": {
        "title_ar": "5. التوزيع والمؤثرات الصوتية (الكورال والخلفية)", "weight": 0.13,
        "criteria": [
            "أداء الكورال (الردّادة / البطانة): قوة التناغم المتزامن ونظافة الطبقات",
            "الخلفية الصوتية أو الموسيقية الوقورة: توظيف متزن يخدم الجو العام ولا يطغى",
            "المؤثرات الدرامية (SFX): متزنة خادمة للنص",
        ],
    },
    "pillar_6_mixing_and_mastering": {
        "title_ar": "6. الهندسة الصوتية (المكساج والماسترينغ)", "weight": 0.13,
        "criteria": [
            "التوازن (Balance): وضوح الصوت البشري المتصدر فوق الخلفية (Vocal-Forward Waqar)",
            "نقاء الصوت (EQ & Compression): خلو التسجيل من الحدة والتشويش",
            "العمق المكاني والتوافق الأحادي (Mono Check & EBU R128)",
        ],
    },
}


def resolve_genre_calibration_key(
    genre: str = "latmiya",
    style: str = "traditional_majlis",
    nasheed_style: str = "accompanied",
    latmiya_style: str | None = None,
) -> str:
    """Map (genre, style, nasheed_style) into canonical M1 calibration profile key."""
    g_key = (genre or "latmiya").strip().lower()
    eff_style = latmiya_style if latmiya_style is not None else style
    st_key = (eff_style or "traditional_majlis").strip().lower()
    ns_key = (nasheed_style or "accompanied").strip().lower()
    if g_key == "latmiya":
        if st_key == "both":
            raise ValueError(
                "Specify style='traditional_majlis' or 'modern_studio' for DSP evaluation ('both' is ambiguous)."
            )
        return "modern_studio" if st_key == "modern_studio" else "traditional_majlis"
    if g_key == "nai":
        return "nai_rubato"
    if g_key in ("tawashih", "ibtihalat", "muwashah"):
        return "tawashih_ibtihalat"
    if g_key == "nasheed":
        return "nasheed_acapella" if ns_key == "acapella" else "nasheed_accompanied"
    if g_key == "zafah":
        return "nasheed_acapella"
    return "nasheed_accompanied"


def _resolve_default_target_bpm(
    genre: str,
    style: str,
    target_bpm,
) -> float | None:
    """Resolve effective BPM for DSP evaluation (None for free-meter rubato Nai & Ibtihalat)."""
    g_key = (genre or "latmiya").strip().lower()
    st_key = (style or "traditional_majlis").strip().lower()
    if g_key in ("nai", "ibtihalat"):
        return None
    if target_bpm is not None and float(target_bpm) > 0.0:
        return float(target_bpm)
    defaults = {
        "latmiya": 60.0 if st_key == "modern_studio" else 58.0,
        "tawashih": 74.0,
        "muwashah": 74.0,
        "nasheed": 90.0,
        "mawlid": 98.0,
        "jalwat": 98.0,
        "zafah": 104.0,
        "operetta": 78.0,
    }
    return float(defaults.get(g_key, 58.0))


def measure_vocal_stability_and_throat_quality(
    wav_path: str, max_wobble_cents: float = 28.0, max_throat_harshness_db: float = -4.5
) -> dict:
    """Linear-detrended held-note pitch stability, HNR clarity & laryngeal harshness (batched FFT)."""
    sr, stereo, _, _ = read_wav_any_depth(wav_path, return_stereo=True)
    mid = 0.5 * (stereo[:, 0] + stereo[:, 1]) if stereo.ndim == 2 else stereo.astype(np.float64)
    voc = butter_filter(mid, [110.0, min(3200.0, 0.44 * sr)], sr, btype="band", order=3)
    win = max(128, int(0.05 * sr))
    hop = max(64, int(0.02 * sr))
    nf = max(0, (len(voc) - win) // hop)
    rms = (
        np.array([float(np.sqrt(np.mean(voc[i * hop : i * hop + win] ** 2))) for i in range(nf)])
        if nf > 0
        else np.zeros(1)
    )
    gate = max(1e-5, 0.35 * float(np.percentile(rms, 90))) if nf > 0 else 1e-5

    f0s = np.full(nf, np.nan, dtype=np.float64)
    hnrs = []
    hann = np.hanning(win)
    lo_l = max(1, int(sr / 450.0))
    hi_l = max(lo_l + 1, int(sr / 95.0))
    if nf > 0 and win > hi_l:
        n_fft = 1 << ((2 * win - 1) - 1).bit_length()
        active_idx = [i for i in range(nf) if rms[i] >= gate]
        for b0 in range(0, len(active_idx), 512):
            batch_ids = active_idx[b0 : b0 + 512]
            frames = np.vstack([voc[idx_f * hop : idx_f * hop + win] * hann for idx_f in batch_ids])
            spec_b = np.fft.rfft(frames, n=n_fft, axis=1)
            ac_b = np.fft.irfft(spec_b * np.conj(spec_b), n=n_fft, axis=1)[:, : hi_l + 1]
            for row_i, idx_f in enumerate(batch_ids):
                ac0 = float(ac_b[row_i, 0])
                if ac0 <= 1e-9:
                    continue
                ac_norm = ac_b[row_i] / ac0
                pk = lo_l + int(np.argmax(ac_norm[lo_l:hi_l]))
                r_pk = float(ac_norm[pk])
                if r_pk < 0.45:
                    continue
                f0s[idx_f] = sr / float(pk)
                hnrs.append(10.0 * math.log10(max(r_pk, 1e-4) / max(1.0 - r_pk, 1e-4)))

    raw_stds = []
    detrended_stds = []
    x_ax = np.arange(12, dtype=np.float64)
    for i in range(0, max(0, len(f0s) - 12), 6):
        seg = f0s[i : i + 12]
        if np.all(np.isfinite(seg)):
            med = float(np.median(seg))
            if med > 0.0:
                cents = 1200.0 * np.log2(seg / med)
                if float(np.max(np.abs(cents))) < 180.0:
                    raw_stds.append(float(np.std(cents)))
                    slope_p = np.polyfit(x_ax, cents, 1)
                    detrended_stds.append(float(np.std(cents - (slope_p[0] * x_ax + slope_p[1]))))

    raw_wobble_c = round(float(np.median(raw_stds)), 2) if raw_stds else 0.0
    wobble_c = round(float(np.median(detrended_stds)), 2) if detrended_stds else 0.0
    hnr_db = round(float(np.median(hnrs)), 2) if hnrs else 0.0
    finite_f0 = f0s[np.isfinite(f0s)]
    med_f0_hz = round(float(np.median(finite_f0)), 2) if finite_f0.size > 0 else 0.0
    p90_f0_hz = round(float(np.percentile(finite_f0, 90)), 2) if finite_f0.size > 0 else 0.0
    warm_rms = (
        float(np.sqrt(np.mean(butter_filter(mid, [180.0, min(700.0, 0.42 * sr)], sr, btype="band") ** 2))) + 1e-9
    )
    harsh_rms = (
        float(
            np.sqrt(
                np.mean(
                    butter_filter(mid, [min(2200.0, 0.35 * sr), min(4200.0, 0.45 * sr)], sr, btype="band") ** 2
                )
            )
        )
        + 1e-9
    )
    harsh_db = round(20.0 * math.log10(harsh_rms / warm_rms), 2)

    unstable = wobble_c > float(max_wobble_cents)
    thr_harsh = float(max_throat_harshness_db)
    strained = (harsh_db > thr_harsh) or (med_f0_hz > 285.0 and harsh_db > thr_harsh - 2.0) or (med_f0_hz > 315.0) or (p90_f0_hz > 400.0)
    ceiling = 9.8
    if unstable:
        ceiling = min(ceiling, 3.5)
    if strained:
        ceiling = min(ceiling, 4.0)
    return {
        "held_note_wobble_cents": wobble_c,
        "raw_held_note_wobble_cents": raw_wobble_c,
        "median_vocal_f0_hz": med_f0_hz,
        "p90_vocal_f0_hz": p90_f0_hz,
        "hnr_clarity_db": hnr_db,
        "throat_harshness_vs_warmth_db": harsh_db,
        "vocal_pitch_unstable": unstable,
        "strained_throat_harshness": strained,
        "vocal_performance_ceiling_10": round(ceiling, 2),
        "stability_passed": (not unstable) and (not strained),
    }


def detect_piano_and_pop_snare_transients(audio_path_or_mono, sample_rate=None, chunk_sec=20.0):
    """Calibrated Zero-Vibrato Piano Hammer & Dual-Band Pop-Snare Forensic Detector."""
    sr, mono = _resolve_audio_input_mono(audio_path_or_mono, sample_rate=sample_rate)
    if mono.size < 256:
        return {
            "piano_leakage_detected": False,
            "pop_snare_detected": False,
            "sharp_whip_or_clap_transient_detected": False,
            "passed_nc33_zero_artifact_gate": True,
            "total_rigid_decay_notes": 0,
            "opening_60s_piano_notes": 0,
            "max_chunk_piano_notes": 0,
            "total_snare_hits": 0,
            "snare_hits_per_min": 0.0,
            "max_snare_periodicity": 0.0,
            "flagged_chunks": [],
            "chunks": [],
        }

    dur_min = max(0.5, (len(mono) / max(1.0, float(sr))) / 60.0)
    work_sr = sr
    work_mono = mono
    if sr >= 28000:
        decim = max(2, int(round(sr / 16000.0)))
        work_mono = butter_filter(mono, 0.44 * (sr / float(decim)), sr, btype="low", order=4)[::decim]
        work_sr = int(round(sr / float(decim)))

    c_len = max(1024, int(float(chunk_sec) * work_sr))
    n_chunks = max(1, int(math.ceil(len(work_mono) / float(c_len))))

    nfft = 4096
    frame = max(256, int(0.064 * work_sr))
    hop = max(64, int(0.015 * work_sr))
    win = np.hanning(frame)
    freqs = np.fft.rfftfreq(nfft, d=1.0 / float(work_sr))
    k_lo = int(np.searchsorted(freqs, 240.0))
    k_hi = int(np.searchsorted(freqs, min(1800.0, 0.44 * work_sr)))

    s_wire = (freqs >= 2400.0) & (freqs <= min(7200.0, 0.46 * work_sr))
    s_metallic = (freqs >= 4300.0) & (freqs <= min(7500.0, 0.46 * work_sr))
    s_flesh = (freqs >= 800.0) & (freqs <= 2600.0)
    s_body = (freqs >= 170.0) & (freqs <= 520.0)
    s_sub = (freqs >= 45.0) & (freqs <= 155.0)

    n_track = 16
    t_ax = np.arange(n_track, dtype=np.float64) * (hop / float(work_sr))
    t_mean = float(np.mean(t_ax))
    t_var = float(np.sum((t_ax - t_mean) ** 2)) + 1e-12
    backbeat_lo = max(4, int(0.36 * work_sr / float(hop)))
    backbeat_hi = max(backbeat_lo + 2, int(1.20 * work_sr / float(hop)))

    chunks = []
    flagged_chunks = []
    for ci in range(n_chunks):
        seg = work_mono[ci * c_len : min(len(work_mono), (ci + 1) * c_len)]
        nf = (len(seg) - frame) // hop
        if nf < n_track + 4:
            continue
        idx = np.arange(frame)[None, :] + (np.arange(nf) * hop)[:, None]
        mag = np.abs(np.fft.rfft(seg[idx] * win[None, :], n=nfft, axis=1)) + 1e-12
        log_m = 20.0 * np.log10(mag)

        hit_frames = set()
        for t_idx in range(2, nf - n_track - 1):
            sl = log_m[t_idx, k_lo:k_hi]
            if sl.size < 6:
                continue
            floor = float(np.median(sl))
            for j in range(2, sl.size - 2):
                if sl[j] < floor + 17.0 or not (sl[j] > sl[j - 1] and sl[j] >= sl[j + 1]):
                    continue
                k = k_lo + j
                if sl[j] - float(np.mean(log_m[t_idx - 2 : t_idx, k])) < 11.0:
                    continue
                f_track = []
                a_track = []
                for dt in range(n_track):
                    sub = log_m[t_idx + dt, k - 1 : k + 2]
                    kk = k + int(np.argmax(sub)) - 1
                    kk = max(1, min(log_m.shape[1] - 2, kk))
                    y0, y1, y2 = log_m[t_idx + dt, kk - 1], log_m[t_idx + dt, kk], log_m[t_idx + dt, kk + 1]
                    den = y0 - 2.0 * y1 + y2
                    delta = float(np.clip(0.5 * (y0 - y2) / den, -0.5, 0.5)) if abs(den) > 1e-9 else 0.0
                    f_track.append((kk + delta) * (work_sr / float(nfft)))
                    a_track.append(y1)
                f_arr = np.asarray(f_track, dtype=np.float64)
                a_arr = np.asarray(a_track, dtype=np.float64)
                if f_arr[0] <= 1.0:
                    continue
                f_std_cents = float(np.std(1200.0 * np.log2(np.maximum(f_arr, 1.0) / f_arr[0])))
                med_hz = float(np.median(f_arr))
                midi_f = 69.0 + 12.0 * math.log2(max(med_hz, 20.0) / 440.0)
                tet_err_cents = abs(midi_f - round(midi_f)) * 100.0
                a_mean = float(np.mean(a_arr))
                slope = float(np.sum((t_ax - t_mean) * (a_arr - a_mean)) / t_var)
                ss_tot = float(np.sum((a_arr - a_mean) ** 2)) + 1e-9
                ss_res = float(np.sum((a_arr - (a_mean + slope * (t_ax - t_mean))) ** 2))
                r2_val = 1.0 - ss_res / ss_tot
                if f_std_cents < 5.0 and tet_err_cents < 20.0 and -75.0 <= slope <= -10.0 and r2_val >= 0.80:
                    hit_frames.add(t_idx)
                    break

        clustered = []
        for f_i in sorted(hit_frames):
            if not clustered or (f_i - clustered[-1]) >= 10:
                clustered.append(f_i)
        rigid_notes = len(clustered)

        snare_hits = 0
        snare_ac = 0.0
        if np.any(s_wire) and np.any(s_body):
            sw = mag[:, s_wire]
            sb = mag[:, s_body]
            sm = mag[:, s_sub] if np.any(s_sub) else sb
            ew = np.sqrt(np.mean(sw**2, axis=1))
            eb = np.sqrt(np.mean(sb**2, axis=1))
            es = np.sqrt(np.mean(sm**2, axis=1)) + 1e-10
            # NC132: Distinguish metallic snare wire (>4.3 kHz) from warm crowd bare-palm chest-latm flesh (800-2,600 Hz)
            if np.any(s_metallic) and np.any(s_flesh):
                em_met = np.sqrt(np.mean(mag[:, s_metallic] ** 2, axis=1))
                ef_fl = np.sqrt(np.mean(mag[:, s_flesh] ** 2, axis=1)) + 1e-10
                metallic_mask = (em_met / ef_fl) >= 0.48
            else:
                metallic_mask = np.ones(len(ew), dtype=bool)
            flat_w = np.exp(np.mean(np.log(sw), axis=1)) / (np.mean(sw, axis=1) + 1e-10)
            dw = np.maximum(0.0, np.diff(ew, prepend=ew[0]))
            db = np.maximum(0.0, np.diff(eb, prepend=eb[0]))
            dw_thr = float(np.median(dw)) + 2.8 * float(np.std(dw))
            db_thr = float(np.median(db)) + 1.8 * float(np.std(db))
            coinc = np.where((dw > dw_thr) & (db > db_thr) & (flat_w > 0.30) & (ew > 0.10 * es) & metallic_mask)[0]
            deb = []
            for si in coinc:
                if not deb or (si - deb[-1]) >= 10:
                    deb.append(si)
            snare_hits = len(deb)
            sn_env = dw * np.where((flat_w > 0.28) & metallic_mask, 1.0, 0.0)
            sn_env -= np.mean(sn_env)
            if float(np.std(sn_env)) > 1e-8 and len(sn_env) > backbeat_lo + 2:
                ac = np.correlate(sn_env, sn_env, mode="full")[len(sn_env) - 1 :]
                ac /= max(float(ac[0]), 1e-12)
                hi_cap = min(backbeat_hi, len(ac) - 1)
                if hi_cap > backbeat_lo:
                    snare_ac = round(float(np.max(ac[backbeat_lo:hi_cap])), 3)

        p_flag = rigid_notes >= 3
        s_flag = (snare_hits >= 10) or (snare_hits >= 6 and snare_ac >= 0.32)
        chunk_rec = {
            "chunk_index": ci,
            "start_sec": round(ci * float(chunk_sec), 1),
            "rigid_decay_piano_notes": rigid_notes,
            "coincident_snare_hits": snare_hits,
            "snare_backbeat_periodicity": snare_ac,
            "piano_flagged": p_flag,
            "snare_flagged": s_flag,
        }
        chunks.append(chunk_rec)
        if p_flag or s_flag:
            flagged_chunks.append(chunk_rec)

    tot_p = sum(c["rigid_decay_piano_notes"] for c in chunks)
    max_p = max((c["rigid_decay_piano_notes"] for c in chunks), default=0)
    opening_p = sum(c["rigid_decay_piano_notes"] for c in chunks[:3])
    tot_s = sum(c["coincident_snare_hits"] for c in chunks)
    sn_per_min = round(float(tot_s) / dur_min, 2)
    max_ac = max((c["snare_backbeat_periodicity"] for c in chunks), default=0.0)
    multi_chunk_p_thr = max(6, int(math.ceil(0.85 * max(1, len(chunks)))))
    piano_det = (max_p >= 3) or (tot_p >= multi_chunk_p_thr) or (opening_p > 2)
    snare_det = (max_ac >= 0.363) or (sn_per_min > 16.0 and max_ac >= 0.30)
    return {
        "piano_leakage_detected": bool(piano_det),
        "pop_snare_detected": bool(snare_det),
        "sharp_whip_or_clap_transient_detected": bool(snare_det),
        "passed_nc33_zero_artifact_gate": bool(not piano_det and not snare_det),
        "total_rigid_decay_notes": int(tot_p),
        "opening_60s_piano_notes": int(opening_p),
        "max_chunk_piano_notes": int(max_p),
        "total_snare_hits": int(tot_s),
        "snare_hits_per_min": sn_per_min,
        "max_snare_periodicity": round(float(max_ac), 3),
        "flagged_chunks": flagged_chunks,
        "chunks": chunks,
    }


def detect_sustained_synth_pad_and_rush(
    wav_path: str,
    target_bpm: float | None = 60.0,
    aud_report=None,
    est_bpm_override=None,
    art_report=None,
) -> dict:
    """Detect compressed continuous synth-pad walls & double-time pop rush."""
    aud = aud_report if aud_report is not None else audit_rendered_audio(wav_path)
    art = art_report if art_report is not None else detect_piano_and_pop_snare_transients(wav_path)
    if est_bpm_override is not None:
        est_bpm = float(est_bpm_override)
    else:
        prof = extract_reference_audio_profile(wav_path)
        est_bpm = float(prof.get("estimated_bpm") or (target_bpm or 60.0))
    dur_s = float(aud.get("duration_sec") or 0.0)
    lra = float(aud.get("lra_lu") or 12.0)
    s_hits = int(art.get("total_snare_hits") or 0)
    s_per = float(art.get("max_snare_periodicity") or 0.0)
    sn_pm = float(art.get("snare_hits_per_min") or 0.0)
    fast_tempo = bool(target_bpm and float(target_bpm) > 0.0 and est_bpm >= 1.75 * float(target_bpm))
    fast_pop_rush = bool(fast_tempo and (s_per >= 0.36 or sn_pm >= 10.0 or lra < 4.2))
    compressed_synth_wall = bool(
        dur_s >= 30.0
        and lra < 5.27
        and (fast_pop_rush or s_per >= 0.48 or (sn_pm > 15.0 and s_per >= 0.38))
    )
    return {
        "synth_pad_or_pop_wall_detected": compressed_synth_wall,
        "duration_sec": round(dur_s, 2),
        "lra_lu": round(lra, 2),
        "estimated_bpm": round(est_bpm, 2),
        "total_snare_hits": s_hits,
        "snare_hits_per_min": sn_pm,
        "max_snare_periodicity": s_per,
    }


def audit_latmiya_audio_ground_truth(
    wav_path: str,
    expected_maqam: str = "lami",
    target_bpm: float | None = None,
    genre: str = "latmiya",
    style: str = "traditional_majlis",
    nasheed_style: str = "accompanied",
    precomputed_stability: dict = None,
    latmiya_style: str | None = None,
) -> dict:
    """Genre-Calibrated Audio-Driven Ground-Truth Gate (24-EDO Maqam, Chest-Latm, Onsets & Stability)."""
    eff_style = latmiya_style if latmiya_style is not None else style
    cal_key = resolve_genre_calibration_key(genre, eff_style, nasheed_style)
    cal = GENRE_DSP_CALIBRATION_PROFILES[cal_key]
    eff_bpm = _resolve_default_target_bpm(genre, eff_style, target_bpm)

    sr, stereo, _, _ = read_wav_any_depth(wav_path, return_stereo=True)
    mono = np.mean(stereo, axis=1) if stereo.ndim == 2 else stereo.astype(np.float64)
    dur_sec = len(mono) / max(1.0, float(sr))
    prof = extract_reference_audio_profile(wav_path)
    detected_mq = prof["closest_maqam"]
    top3 = prof.get("maqam_top3_candidates", [])
    est_bpm = float(prof.get("estimated_bpm") or 0.0)

    sub360 = butter_filter(mono, [45.0, min(360.0, 0.44 * sr)], sr, btype="band", order=3)
    full_e = float(np.mean(mono * mono)) + 1e-12
    sub360_e = float(np.mean(sub360 * sub360))
    sub_360hz_ratio = round(min(1.0, sub360_e / full_e), 4)

    voc = butter_filter(mono, [95.0, min(3000.0, 0.45 * sr)], sr, btype="band", order=3)
    win = max(256, int(0.08 * sr))
    hop = max(128, int(0.04 * sr))
    nfft = 8192
    freqs = np.fft.rfftfreq(nfft, d=1.0 / sr)
    lo_k = int(np.searchsorted(freqs, 95.0))
    hi_k = int(np.searchsorted(freqs, min(420.0, 0.42 * sr)))
    hann = np.hanning(win)
    nf = max(0, (len(voc) - win) // hop + 1)
    cents_devs = []
    if nf > 0 and hi_k > lo_k:
        starts = np.arange(nf) * hop
        win_off = np.arange(win)[None, :]
        rms = np.empty(nf, dtype=np.float64)
        for b0 in range(0, nf, 512):
            b1 = min(nf, b0 + 512)
            fr = voc[starts[b0:b1, None] + win_off]
            rms[b0:b1] = np.sqrt(np.mean(fr * fr, axis=1))
        gate = max(1e-4, 0.28 * float(np.percentile(rms, 90)))
        act = np.where(rms >= gate)[0]
        for b0 in range(0, act.size, 256):
            batch = act[b0 : b0 + 256]
            fr = voc[starts[batch, None] + win_off] * hann[None, :]
            specs = np.abs(np.fft.rfft(fr, n=nfft, axis=1))
            ks = lo_k + np.argmax(specs[:, lo_k:hi_k], axis=1)
            f0s = np.maximum(65.0, freqs[ks])
            semi = 12.0 * np.log2(f0s / 440.0)
            c_dev = np.abs(semi - np.rint(semi)) * 100.0
            cents_devs.extend(c_dev.tolist())

    within_20c_pct = round(100.0 * sum(1 for c in cents_devs if c <= 20.0) / max(1, len(cents_devs)), 2)
    qt_30_50c_pct = round(100.0 * sum(1 for c in cents_devs if 30.0 <= c <= 50.0) / max(1, len(cents_devs)), 2)

    vow_band = butter_filter(mono, [240.0, min(1350.0, 0.42 * sr)], sr, btype="band", order=3)
    env_hop = max(64, int(0.025 * sr))
    n_env = max(1, len(vow_band) // env_hop)
    env_mat = vow_band[: n_env * env_hop].reshape(n_env, env_hop)
    env = np.sqrt(np.mean(env_mat * env_mat, axis=1))
    env_p90 = float(np.percentile(env, 90)) if len(env) > 0 else 1e-4
    diff_env = np.maximum(0.0, np.diff(env, prepend=env[0]))
    onset_thr = max(1e-4, 0.22 * env_p90)
    onset_idx = []
    min_gap = max(1, int(0.18 / 0.025))
    if len(env) >= 3:
        cand = (
            np.where(
                (env[1:-1] > 0.25 * env_p90)
                & (diff_env[1:-1] > onset_thr)
                & (diff_env[1:-1] >= diff_env[:-2])
                & (diff_env[1:-1] >= diff_env[2:])
            )[0]
            + 1
        )
        for i in cand.tolist():
            if not onset_idx or (i - onset_idx[-1]) >= min_gap:
                onset_idx.append(i)
    onset_times = np.array(onset_idx, dtype=np.float64) * (env_hop / float(sr))
    max_win_onsets_per_sec = 0.0
    w_sec = min(18.0, max(4.0, dur_sec))
    t_cur = 0.0
    while t_cur + w_sec <= dur_sec + 0.01:
        cnt = int(np.sum((onset_times >= t_cur) & (onset_times < t_cur + w_sec)))
        max_win_onsets_per_sec = max(max_win_onsets_per_sec, cnt / w_sec)
        t_cur += 5.0
    max_win_onsets_per_sec = round(max_win_onsets_per_sec, 2)

    sub_band = butter_filter(mono, [45.0, 105.0], sr, btype="band", order=3)
    sub_hop = max(64, int(0.04 * sr))
    n_sub = max(1, len(sub_band) // sub_hop)
    sub_mat = sub_band[: n_sub * sub_hop].reshape(n_sub, sub_hop)
    sub_env = np.sqrt(np.mean(sub_mat * sub_mat, axis=1))
    sub_p90 = float(np.percentile(sub_env, 90)) + 1e-8
    sub_diff = np.maximum(0.0, np.diff(sub_env, prepend=sub_env[0]))
    sub_min_gap = max(1, int(0.42 / 0.04))
    sub_hits = []
    if n_sub >= 3:
        sub_cand = (
            np.where(
                (sub_env[1:-1] > 0.35 * sub_p90)
                & (sub_diff[1:-1] > 0.20 * sub_p90)
                & (sub_diff[1:-1] >= sub_diff[:-2])
                & (sub_diff[1:-1] >= sub_diff[2:])
            )[0]
            + 1
        )
        for i in sub_cand.tolist():
            if not sub_hits or (i - sub_hits[-1]) >= sub_min_gap:
                sub_hits.append(i)
    sub_chest_strikes_per_min = round(len(sub_hits) * 60.0 / max(1.0, dur_sec), 1)

    exp_mq = (expected_maqam or "lami").strip().lower()
    top3_dict = {item[0]: float(item[1]) for item in top3}
    top_sc = float(top3[0][1]) if top3 else 0.0
    min_qt_pct = float(cal.get("min_quarter_tone_30_50c_pct_for_qt_maqams", 13.37))
    max_12tet_pct = float(cal.get("max_within_20c_of_12tet_pct", 75.0))
    ajam_near_tie = (
        ("ajam" in top3_dict)
        and (top3_dict["ajam"] >= top_sc - 0.05)
        and (top3_dict["ajam"] >= 0.95)
        and (within_20c_pct >= max_12tet_pct or qt_30_50c_pct < min_qt_pct)
    )
    minor_12tet_drift = (
        exp_mq in ("saba", "bayati", "bayati_shuri", "husseini", "sikah")
        and detected_mq in ("ajam", "kurd", "nahawand")
        and exp_mq not in top3_dict
        and qt_30_50c_pct < min_qt_pct
    )
    western_12tet_collapse = bool(
        (genre or "latmiya").strip().lower() in ("latmiya", "nai")
        and exp_mq in ("lami", "saba", "saba_zamzam", "bayati", "bayati_shuri", "husseini", "sikah")
        and (ajam_near_tie or minor_12tet_drift or (within_20c_pct >= max_12tet_pct and detected_mq == "ajam"))
    )
    missing_quarter_tone = bool(
        (genre or "latmiya").strip().lower() in ("latmiya", "nai")
        and exp_mq in QUARTER_TONE_EASTERN_MAQAMS
        and qt_30_50c_pct < min_qt_pct
    )

    is_rubato_mode = bool(cal.get("disable_bpm_drift_and_patter_rush")) or (eff_bpm is None)
    max_onset_cap = float(cal.get("max_18s_onsets_per_sec_slow_lament", 3.35))
    patter_rush = bool((not is_rubato_mode) and eff_bpm <= 72.0 and max_win_onsets_per_sec > max_onset_cap)
    double_time_drift = bool(
        (not is_rubato_mode)
        and 0.0 < eff_bpm <= 72.0
        and est_bpm > 1.55 * eff_bpm
        and (sub_chest_strikes_per_min > 1.48 * eff_bpm or max_win_onsets_per_sec > 3.10)
    )

    ceiling = 9.8
    reasons = []
    max_wobble = float(cal.get("max_held_note_wobble_cents", 28.0))
    max_harsh = float(cal.get("max_throat_harshness_db", -4.5))
    stab = precomputed_stability or measure_vocal_stability_and_throat_quality(
        wav_path, max_wobble_cents=max_wobble, max_throat_harshness_db=max_harsh
    )
    wobble_cents = float(stab["held_note_wobble_cents"])
    weeping_wannah_ok = bool(
        wobble_cents <= 29.5
        and qt_30_50c_pct >= 24.0
        and detected_mq in ("saba", "saba_zamzam", "bayati", "bayati_shuri", "husseini", "lami")
        and not western_12tet_collapse
        and float(stab["throat_harshness_vs_warmth_db"]) <= max_harsh
    )
    vocal_wobble_unstable = bool(wobble_cents > max_wobble and not weeping_wannah_ok)
    strained_throat = bool(
        float(stab["throat_harshness_vs_warmth_db"]) > max_harsh or stab["strained_throat_harshness"]
    )
    if vocal_wobble_unstable:
        ceiling = min(ceiling, 3.5)
        reasons.append(f"unstable_vocal_pitch_wobble ({wobble_cents}c > {max_wobble}c)")
    if strained_throat:
        ceiling = min(ceiling, 4.0)
        reasons.append(
            f"strained_harsh_throat_timbre (harsh_vs_warm_db={stab['throat_harshness_vs_warmth_db']} dB > {max_harsh} dB)"
        )
    if western_12tet_collapse:
        ceiling = min(ceiling, 4.2)
        reasons.append(f"western_12tet_diatonic_collapse (detected={detected_mq}, within_20c={within_20c_pct}%)")
    if missing_quarter_tone:
        ceiling = min(ceiling, 5.0)
        reasons.append(f"missing_quarter_tone_microtonality (qt_30_50c={qt_30_50c_pct}% < {min_qt_pct}% for {exp_mq})")
    if patter_rush:
        ceiling = min(ceiling, 4.5)
        reasons.append(f"syllabic_patter_rush (max_18s_onsets_per_sec={max_win_onsets_per_sec} > {max_onset_cap})")
    if double_time_drift:
        ceiling = min(ceiling, 5.2)
        reasons.append(
            f"double_time_tempo_drift (estimated_bpm={est_bpm}, chest_strikes_per_min={sub_chest_strikes_per_min} vs target={eff_bpm})"
        )

    return {
        "wav_path": wav_path,
        "calibration_profile": cal_key,
        "expected_maqam": exp_mq,
        "detected_maqam_cadence_locked": detected_mq,
        "maqam_top3_candidates": top3,
        "within_20c_of_12tet_pct": within_20c_pct,
        "quarter_tone_30_to_50c_pct": qt_30_50c_pct,
        "held_note_wobble_cents": wobble_cents,
        "vocal_pitch_unstable_detected": vocal_wobble_unstable,
        "throat_harshness_vs_warmth_db": stab["throat_harshness_vs_warmth_db"],
        "max_18s_onsets_per_sec": max_win_onsets_per_sec,
        "sub_360hz_chest_latm_ratio": sub_360hz_ratio,
        "sub_chest_strikes_per_min": sub_chest_strikes_per_min,
        "estimated_bpm": None if is_rubato_mode else est_bpm,
        "target_bpm": eff_bpm,
        "western_12tet_collapse_detected": western_12tet_collapse,
        "missing_quarter_tone_detected": missing_quarter_tone,
        "patter_rush_detected": patter_rush,
        "double_time_tempo_drift_detected": double_time_drift,
        "audio_music_ceiling_10": round(ceiling, 2),
        "ground_truth_gate_passed": len(reasons) == 0,
        "failure_reasons": reasons,
    }


def measure_husseini_dramatic_and_spectral_authenticity(
    wav_path: str,
    platform_target: str = "streaming",
    aud_report: dict = None,
) -> dict:
    """Measure reference-calibrated LUFS accuracy, intro-to-climax lift, breath rests & 1.2-3.8 kHz presence (NC115)."""
    p_key = (platform_target or "streaming").strip().lower()
    if p_key not in PLATFORM_LUFS_TARGETS:
        p_key = "streaming"
    aud = aud_report if aud_report is not None else audit_rendered_audio(wav_path, platform_target=p_key)
    target_lufs = float(PLATFORM_LUFS_TARGETS[p_key]["target_lufs"])
    sr, stereo, _, _ = read_wav_any_depth(wav_path, return_stereo=True)
    mono = np.mean(stereo, axis=1) if stereo.ndim == 2 else stereo.astype(np.float64)
    dur_sec = float(len(mono)) / max(1.0, float(sr))

    win_1s = max(64, int(sr))
    n_w = max(1, len(mono) // win_1s)
    rms_1s = []
    for i_w in range(n_w):
        seg = mono[i_w * win_1s : (i_w + 1) * win_1s]
        val = float(np.sqrt(np.mean(seg ** 2) + 1e-12))
        if val > 1e-5:
            rms_1s.append(20.0 * math.log10(val))
    rms_arr = np.asarray(rms_1s, dtype=np.float64) if rms_1s else np.asarray([-60.0], dtype=np.float64)
    dyn_p95_p15 = round(float(np.percentile(rms_arr, 95) - np.percentile(rms_arr, 15)), 2)
    if dur_sec >= 40.0 and len(rms_arr) >= 30:
        open_rms = float(np.mean(rms_arr[:25]))
        body_rms = float(np.percentile(rms_arr[25:], 85))
        intro_lift_db = round(body_rms - open_rms, 2)
    else:
        intro_lift_db = 0.0

    f_len = max(64, int(0.2 * sr))
    n_fr = max(1, len(mono) // f_len)
    f_rms = np.asarray(
        [20.0 * math.log10(float(np.sqrt(np.mean(mono[j * f_len : (j + 1) * f_len] ** 2) + 1e-12))) for j in range(n_fr)],
        dtype=np.float64,
    )
    active_med = float(np.percentile(f_rms, 65))
    breath_pause_pct = round(float(np.mean((f_rms < (active_med - 9.0)) & (f_rms > -65.0)) * 100.0), 2)

    spec_len = min(len(mono), int(90 * sr))
    spec = np.abs(np.fft.rfft(mono[:spec_len])) ** 2 if spec_len >= 64 else np.ones(2, dtype=np.float64)
    freqs = np.fft.rfftfreq(max(2, spec_len), d=1.0 / max(1.0, float(sr)))
    tot_e = float(np.sum(spec[(freqs >= 35.0) & (freqs <= min(12000.0, 0.48 * sr))])) + 1e-12

    def _band_pct(f1: float, f2: float) -> float:
        hi_f = min(f2, 0.48 * sr)
        if hi_f <= f1:
            return 0.0
        return round(100.0 * float(np.sum(spec[(freqs >= f1) & (freqs < hi_f)])) / tot_e, 2)

    return {
        "platform_target": p_key,
        "target_lufs": target_lufs,
        "integrated_lufs": float(aud["integrated_lufs"]),
        "lufs_deviation_lu": round(float(aud["integrated_lufs"]) - target_lufs, 2),
        "lra_lu": float(aud["lra_lu"]),
        "duration_sec": round(dur_sec, 3),
        "dyn_p95_p15_db": dyn_p95_p15,
        "intro_to_climax_lift_db": intro_lift_db,
        "breath_pause_pct": breath_pause_pct,
        "band_40_160_sub_pct": _band_pct(40.0, 160.0),
        "band_160_400_body_pct": _band_pct(160.0, 400.0),
        "band_400_1200_warmth_pct": _band_pct(400.0, 1200.0),
        "band_1200_3800_pharyngeal_cry_pct": _band_pct(1200.0, 3800.0),
        "band_900_10000_broadband_pct": _band_pct(900.0, 10000.0),
    }


def audit_husseini_latm_choir_and_ahaat_authenticity(
    wav_path: str,
    genre: str = "latmiya",
    style: str = "traditional_majlis",
    stems_dir: str | None = None,
) -> dict:
    """Measure real bare-palm chest-latm spectrum, stereo congregation width, choir melody-lock & live-tonic alignment (NC132)."""
    from scipy.ndimage import median_filter  # pylint: disable=import-outside-toplevel
    from scipy.signal import stft  # pylint: disable=import-outside-toplevel

    sr, stereo, _, _ = read_wav_any_depth(wav_path, return_stereo=True)
    if stereo.ndim == 1:
        stereo = np.column_stack((stereo, stereo))
    n_samp = stereo.shape[0]
    dur_sec = n_samp / max(1.0, float(sr))
    mono = 0.5 * (stereo[:, 0] + stereo[:, 1])
    side = 0.5 * (stereo[:, 0] - stereo[:, 1])

    # Analyze active body (20%-82%, capped at 55s for speed) skipping solo Talqeen intro
    i0 = int(round(0.20 * n_samp)) if dur_sec >= 30.0 else 0
    i1 = min(n_samp, i0 + int(round(55.0 * sr)), int(round(0.88 * n_samp)) if dur_sec >= 30.0 else n_samp)
    seg_m = mono[i0:i1]
    seg_s = side[i0:i1]

    # 1. Fast STFT HPSS separation to isolate percussive chest-latm spectrum (45-160 / 160-700 / 700-4200 / >5000 Hz)
    decim = max(1, int(round(sr / 16000.0))) if sr >= 28000 else 1
    w_sr = int(round(sr / float(decim)))
    w_seg = butter_filter(seg_m, 0.44 * w_sr, sr, btype="low", order=4)[::decim] if decim > 1 else seg_m

    perc_sub_pct, perc_body_pct, perc_slap_pct, perc_hi_pct = 0.0, 0.0, 0.0, 0.0
    if len(w_seg) >= 2048:
        nperseg = 1024
        freqs, _, z_st = stft(w_seg, fs=w_sr, nperseg=nperseg, noverlap=768)
        mag = np.abs(z_st)
        h_filt = median_filter(mag, size=(1, 17))
        p_filt = median_filter(mag, size=(17, 1))
        p_mask = (p_filt ** 2) / ((p_filt ** 2) + (h_filt ** 2) + 1e-12)
        p_pow = np.mean((mag * p_mask) ** 2, axis=1)
        tot_p = float(np.sum(p_pow[(freqs >= 40.0) & (freqs <= min(7500.0, 0.47 * w_sr))])) + 1e-12
        perc_sub_pct = round(100.0 * float(np.sum(p_pow[(freqs >= 45.0) & (freqs < 160.0)])) / tot_p, 2)
        perc_body_pct = round(100.0 * float(np.sum(p_pow[(freqs >= 160.0) & (freqs < 700.0)])) / tot_p, 2)
        perc_slap_pct = round(100.0 * float(np.sum(p_pow[(freqs >= 700.0) & (freqs <= 4200.0)])) / tot_p, 2)
        perc_hi_pct = round(100.0 * float(np.sum(p_pow[freqs > 5000.0])) / tot_p, 2)

    # 2. Stereo congregation & palm-slap envelopment ratio (700-4,200 Hz Side/Mid; corpus median 0.54)
    if len(seg_m) >= 512 and sr >= 10000:
        sm_band = butter_filter(seg_m, [700.0, min(4200.0, 0.44 * sr)], sr, btype="band", order=2)
        ss_band = butter_filter(seg_s, [700.0, min(4200.0, 0.44 * sr)], sr, btype="band", order=2)
        stereo_sm = round(
            float(np.sqrt(np.mean(ss_band ** 2)) + 1e-12) / float(np.sqrt(np.mean(sm_band ** 2)) + 1e-12),
            3,
        )
        overall_sm = round(
            float(np.sqrt(np.mean(seg_s ** 2)) + 1e-12) / float(np.sqrt(np.mean(seg_m ** 2)) + 1e-12),
            3,
        )
    else:
        stereo_sm, overall_sm = 0.0, 0.0

    # 3. Optional stem-level Choir melody-lock & Ahaat live-tonic alignment checks
    choir_chroma_agree = None
    ahaat_tonic_err_cents = None
    stems_audited = False
    if stems_dir and os.path.isdir(stems_dir):
        s_root = Path(stems_dir)
        lead_f = next((s_root / c for c in ("radood_lead_clean.wav", "radood_lead.wav", "vocals.wav") if (s_root / c).is_file()), None)
        choir_f = next((s_root / c for c in ("raddada_choir_melody_locked.wav", "raddada_choir.wav", "choir.wav") if (s_root / c).is_file()), None)
        bed_f = next((s_root / c for c in ("ahaat_bed_tonic_locked.wav", "ahaat_bed.wav", "other.wav") if (s_root / c).is_file()), None)
        if lead_f is not None:
            sr_l, l_m, _, _ = read_wav_any_depth(str(lead_f), return_stereo=False, target_sr=48000)
            stems_audited = True
            if choir_f is not None:
                _, c_m, _, _ = read_wav_any_depth(str(choir_f), return_stereo=False, target_sr=sr_l)
                n_lc = min(len(l_m), len(c_m))
                if n_lc >= 4096 and float(np.sqrt(np.mean(c_m[:n_lc] ** 2))) > 1e-4:
                    choir_chroma_agree = _compute_12bin_chroma_agreement(l_m[:n_lc], c_m[:n_lc], sr_l)
            if bed_f is not None:
                _, b_m, _, _ = read_wav_any_depth(str(bed_f), return_stereo=False, target_sr=sr_l)
                if len(b_m) >= 4096 and float(np.sqrt(np.mean(b_m ** 2))) > 1e-4:
                    lead_t = detect_live_cadence_tonic_hz(l_m, sr_l)
                    bed_t = detect_live_cadence_tonic_hz(b_m, sr_l)
                    raw_c = abs(1200.0 * math.log2(max(40.0, bed_t) / max(40.0, lead_t))) % 1200.0
                    ahaat_tonic_err_cents = round(min(raw_c, 1200.0 - raw_c), 2)

    sub_to_slap_ratio = round(perc_sub_pct / max(perc_slap_pct, 1.0), 3)
    muffled_sub_latm = bool(
        (genre or "latmiya").strip().lower() == "latmiya"
        and (
            perc_slap_pct < 28.0
            or (perc_sub_pct > 26.0 and perc_slap_pct < 48.0)
            or sub_to_slap_ratio > 0.58
        )
    )
    narrow_mono_collapse = bool(
        (genre or "latmiya").strip().lower() == "latmiya"
        and 0.04 <= overall_sm < 0.29
        and stereo_sm < 0.29
    )
    choir_mismatch = bool(choir_chroma_agree is not None and choir_chroma_agree < 0.72)
    ahaat_off_tonic = bool(ahaat_tonic_err_cents is not None and ahaat_tonic_err_cents > 42.0)

    return {
        "genre": genre,
        "style": style,
        "perc_sub_45_160_pct": perc_sub_pct,
        "perc_body_160_700_pct": perc_body_pct,
        "perc_palmslap_700_4200_pct": perc_slap_pct,
        "perc_sub_to_slap_ratio": sub_to_slap_ratio,
        "perc_above_5k_pct": perc_hi_pct,
        "stereo_palmslap_side_mid": stereo_sm,
        "stereo_overall_side_mid": overall_sm,
        "stems_audited": stems_audited,
        "choir_to_lead_chroma_agreement": choir_chroma_agree,
        "ahaat_tonic_error_cents": ahaat_tonic_err_cents,
        "muffled_sub_sine_latm_detected": muffled_sub_latm,
        "narrow_mono_collapsed_detected": narrow_mono_collapse,
        "discordant_choir_melody_mismatch": choir_mismatch,
        "ahaat_bed_off_tonic_clash": ahaat_off_tonic,
    }


def evaluate_six_pillars_hussaini_work(
    wav_path: str,
    poem_text: str = "",
    genre: str = "latmiya",
    style: str = "traditional_majlis",
    nasheed_style: str = "accompanied",
    expected_maqam: str = "saba",
    target_bpm: float | None = None,
    pillar_ear_scores=None,
    latmiya_style: str | None = None,
    auto_microscope_065x: bool = True,
    microscope_output_dir: str | None = None,
    platform_target: str = "streaming",
    stems_dir: str | None = None,
) -> dict:
    """Genre-Calibrated Reference-Grounded Zero-Flattery 6-Pillar Evaluation across all 5 Sacred Genres (NC115)."""
    g_key = (genre or "latmiya").strip().lower()
    eff_style = latmiya_style if latmiya_style is not None else style
    st_key = (eff_style or "traditional_majlis").strip().lower()
    ns_key = (nasheed_style or "accompanied").strip().lower()
    cal_key = resolve_genre_calibration_key(g_key, st_key, ns_key)
    cal = GENRE_DSP_CALIBRATION_PROFILES[cal_key]
    eff_bpm = _resolve_default_target_bpm(g_key, st_key, target_bpm)

    aud = audit_rendered_audio(wav_path, platform_target=platform_target)
    auth = measure_husseini_dramatic_and_spectral_authenticity(
        wav_path, platform_target=platform_target, aud_report=aud
    )
    stab = measure_vocal_stability_and_throat_quality(
        wav_path,
        max_wobble_cents=float(cal.get("max_held_note_wobble_cents", 28.0)),
        max_throat_harshness_db=float(cal.get("max_throat_harshness_db", -4.5)),
    )
    gt = audit_latmiya_audio_ground_truth(
        wav_path,
        expected_maqam=expected_maqam,
        target_bpm=eff_bpm,
        genre=g_key,
        style=st_key,
        nasheed_style=ns_key,
        precomputed_stability=stab,
    )
    art = detect_piano_and_pop_snare_transients(wav_path)
    vf = measure_vocal_forward_waqar_balance(wav_path)
    synth_wall = detect_sustained_synth_pad_and_rush(
        wav_path,
        target_bpm=eff_bpm,
        aud_report=aud,
        est_bpm_override=gt.get("estimated_bpm"),
        art_report=art,
    )

    dur_sec = float(aud.get("duration_sec") or 0.0)
    sn_pm = float(art.get("snare_hits_per_min") or 0.0)
    max_sn_per = float(art.get("max_snare_periodicity") or 0.0)
    max_p_chunk = int(art.get("max_chunk_piano_notes") or 0)
    open_p = int(art.get("opening_60s_piano_notes") or 0)
    lra = float(aud.get("lra_lu") or 0.0)
    vf_db = float(vf.get("lead_to_accompaniment_db") or 0.0)
    lr_corr = float(aud["mono_compatibility"]["lr_phase_correlation"])

    gate_findings = list(gt["failure_reasons"])

    # Pillar 1: Poetry, Historical & Makharij / Fusha [q] / Nai Form validation
    p1_ceil = 9.8
    nai_form_detected = None
    if poem_text and poem_text.strip():
        if g_key in ("latmiya", "nai", "operetta"):
            hist = verify_historical_narratives(poem_text)
            if not hist["is_historically_clean"]:
                p1_ceil = min(p1_ceil, 4.5)
                gate_findings.append("historical_narrative_warning")
        if g_key == "latmiya":
            iq_pf = audit_iraqi_latmiya_preflight(
                poem_text,
                target_bpm=eff_bpm or 58.0,
                allow_unwrapped_mustahal=True,
            )
            if not iq_pf["v64_iraqi_preflight_passed"] or iq_pf["nc63_prefix_glottal_warnings"]:
                p1_ceil = min(p1_ceil, 5.5)
                gate_findings.append("iraqi_preflight_orthoepy_warning")
        elif g_key in ("tawashih", "ibtihalat", "muwashah"):
            fusha_pf = audit_fusha_shadda_wasl_and_makharij(poem_text)
            if not fusha_pf["fusha_qaf_makhraj_protected"] or not fusha_pf["nc37_preflight_passed"]:
                p1_ceil = min(p1_ceil, 5.5)
                gate_findings.append("fusha_tajweed_or_qaf_makhraj_violation")
        elif g_key == "nai":
            if validate_abudhiyah_jinas(poem_text)["is_valid_abudhiyah"]:
                nai_form_detected = "abudhiyah"
            elif validate_darmi_couplet(poem_text)["is_valid_darmi"]:
                nai_form_detected = "darmi"
            elif validate_mimar_stanza(poem_text)["is_valid_mimar"]:
                nai_form_detected = "mimar"
            elif validate_zuhayri_mawal(poem_text)["is_valid_zuhayri"]:
                nai_form_detected = "zuhayri"
            elif validate_faizi_stanza(poem_text)["is_valid_faizi"]:
                nai_form_detected = "faizi"
            else:
                nai_form_detected = "free_minbar_nai"

    # Pillar 2: Melody, Maqam & Instrumentation Purity
    p2_ceil = float(gt["audio_music_ceiling_10"])
    if cal_key in ("traditional_majlis", "nai_rubato", "nasheed_acapella"):
        max_p_allowed = int(cal.get("max_chunk_piano_notes", 2))
        max_open_allowed = int(cal.get("max_opening_60s_piano_notes", 2))
        if max_p_chunk > max_p_allowed or open_p > max_open_allowed or art["piano_leakage_detected"]:
            p2_ceil = min(p2_ceil, 4.0)
            gate_findings.append(f"piano_leakage_chunk={max_p_chunk} (opening_60s={open_p})")

    # Pillar 3: Vocal Performance, Stability & Minimum Rubato Duration Floor (>= 45s)
    p3_ceil = 9.5 if (stab["vocal_pitch_unstable"] and not gt["vocal_pitch_unstable_detected"]) else float(
        stab["vocal_performance_ceiling_10"]
    )
    if g_key in ("nai", "ibtihalat") and dur_sec < 45.0:
        p3_ceil = min(p3_ceil, 4.5)
        gate_findings.append(f"rubato_duration_below_45s_floor ({dur_sec:.1f}s < 45.0s)")

    # Pillar 4: Genre-Calibrated Rhythm, Chest-Latm & Anti-Pop-Backbeat Gate
    p4_ceil = 9.6
    if cal_key == "traditional_majlis":
        if max_sn_per >= cal["max_snare_periodicity_for_pure_gate"] or (
            sn_pm > cal["max_snare_hits_per_min_for_pure_gate"] and max_sn_per >= 0.30
        ):
            p4_ceil = min(p4_ceil, 4.0)
            gate_findings.append(f"backbeat_snare_periodicity={max_sn_per} (hits_per_min={sn_pm:.1f})")
        if max_p_chunk > cal["max_chunk_piano_notes"] or open_p > cal["max_opening_60s_piano_notes"] or art["piano_leakage_detected"]:
            p4_ceil = min(p4_ceil, 4.0)
        if dur_sec >= 15.0:
            has_chest = (
                gt["sub_chest_strikes_per_min"] >= cal["min_sub_chest_strikes_per_min"]
                or gt["sub_360hz_chest_latm_ratio"] >= cal["min_sub_360hz_chest_latm_ratio"]
            )
            if not has_chest:
                p4_ceil = min(p4_ceil, 5.0)
                gate_findings.append(
                    f"missing_chest_latm (strikes/min={gt['sub_chest_strikes_per_min']}, sub360={gt['sub_360hz_chest_latm_ratio']})"
                )
        if gt["patter_rush_detected"] or gt["double_time_tempo_drift_detected"]:
            p4_ceil = min(p4_ceil, 4.5)
    elif cal_key == "modern_studio":
        high_per = max_sn_per >= cal["max_snare_periodicity_gate"]
        dense_per = sn_pm > cal["max_snare_hits_per_min_with_high_periodicity"] and max_sn_per >= 0.42
        if high_per or dense_per:
            p4_ceil = min(p4_ceil, 4.0)
            msg = (
                f"pop_backbeat_periodicity={max_sn_per:.3f} >= {cal['max_snare_periodicity_gate']} (hits_per_min={sn_pm:.1f})"
                if high_per
                else f"pop_backbeat_periodicity={max_sn_per:.3f} >= 0.42 (hits_per_min={sn_pm:.1f} > 15.0)"
            )
            gate_findings.append(msg)
        if synth_wall["synth_pad_or_pop_wall_detected"]:
            p4_ceil = min(p4_ceil, 4.0)
            gate_findings.append(f"compressed_pop_wall (LRA={lra:.2f} < {cal['min_lra_lu_when_fast_backbeat']})")
        if dur_sec >= 15.0:
            has_chest = (
                gt["sub_chest_strikes_per_min"] >= cal["min_sub_chest_strikes_per_min"]
                or gt["sub_360hz_chest_latm_ratio"] >= cal["min_sub_360hz_chest_latm_ratio"]
            )
            if not has_chest:
                p4_ceil = min(p4_ceil, 5.0)
                gate_findings.append(
                    f"missing_chest_latm (strikes/min={gt['sub_chest_strikes_per_min']}, sub360={gt['sub_360hz_chest_latm_ratio']})"
                )
        if gt["patter_rush_detected"] or gt["double_time_tempo_drift_detected"]:
            p4_ceil = min(p4_ceil, 4.5)
    elif cal_key == "nai_rubato":
        if max_sn_per > cal["max_snare_periodicity_for_pure_gate"] or max_p_chunk > cal["max_chunk_piano_notes"]:
            p4_ceil = min(p4_ceil, 4.0)
            gate_findings.append(f"unwanted_percussion_or_instrument_in_nai (snare_per={max_sn_per}, piano={max_p_chunk})")
        if dur_sec < cal["min_duration_sec"]:
            p4_ceil = min(p4_ceil, 4.5)
    elif cal_key == "tawashih_ibtihalat":
        if max_sn_per > cal["max_snare_periodicity_gate"]:
            p4_ceil = min(p4_ceil, 4.0)
            gate_findings.append(f"pop_snare_backbeat_in_tawashih (periodicity={max_sn_per})")
        if g_key == "ibtihalat" and dur_sec < cal["min_duration_sec_ibtihalat"]:
            p4_ceil = min(p4_ceil, 4.5)
    elif cal_key == "nasheed_acapella":
        if max_p_chunk > cal["max_chunk_piano_notes"] or max_sn_per > cal["max_snare_periodicity_for_pure_gate"] or (
            sn_pm > cal["max_snare_hits_per_min_for_pure_gate"] and max_sn_per >= 0.30
        ):
            p4_ceil = min(p4_ceil, 4.0)
            gate_findings.append(f"instrument_or_snare_in_acapella_nasheed (piano={max_p_chunk}, snare_per={max_sn_per})")
    else:  # nasheed_accompanied & celebratory
        if max_sn_per > cal["max_snare_periodicity_gate"]:
            p4_ceil = min(p4_ceil, 4.0)
            gate_findings.append(f"pop_backbeat_in_nasheed (periodicity={max_sn_per} > {cal['max_snare_periodicity_gate']})")
        if lra < cal["min_lra_lu_when_pop_snare"] and max_sn_per >= 0.42:
            p4_ceil = min(p4_ceil, 4.5)
            gate_findings.append(f"compressed_pop_wall_in_nasheed (LRA={lra:.2f} < {cal['min_lra_lu_when_pop_snare']})")

    # Pillar 5: Choral / Accompaniment, Stereo Majlis Envelopment, Melody-Lock & Tonic-Lock (NC132)
    majlis_auth = audit_husseini_latm_choir_and_ahaat_authenticity(
        wav_path, genre=g_key, style=st_key, stems_dir=stems_dir
    )
    p5_ceil = 9.6
    if p4_ceil <= 4.0:
        p5_ceil = min(p5_ceil, 4.5)
    if p2_ceil <= 4.0:
        p5_ceil = min(p5_ceil, 4.5)

    is_broadband_chk = auth["band_900_10000_broadband_pct"] >= 1.5
    if ((dur_sec >= 45.0 and is_broadband_chk) or stems_dir is not None) and g_key == "latmiya":
        if majlis_auth["muffled_sub_sine_latm_detected"]:
            p4_ceil = min(p4_ceil, 4.8)
            p5_ceil = min(p5_ceil, 5.2)
            gate_findings.append(
                f"muffled_sub_sine_latm_missing_palm_slap_700_4200hz "
                f"(slap={majlis_auth['perc_palmslap_700_4200_pct']:.1f}%, sub={majlis_auth['perc_sub_45_160_pct']:.1f}%)"
            )
        if majlis_auth["narrow_mono_collapsed_detected"]:
            p5_ceil = min(p5_ceil, 5.0)
            gate_findings.append(
                f"narrow_mono_collapsed_congregation_and_latm (side_mid={majlis_auth['stereo_palmslap_side_mid']:.3f} < 0.29)"
            )
        if majlis_auth["discordant_choir_melody_mismatch"]:
            p5_ceil = min(p5_ceil, 4.8)
            gate_findings.append(
                f"discordant_choir_melody_mismatch (chroma_agree={majlis_auth['choir_to_lead_chroma_agreement']:.3f} < 0.72)"
            )
        if majlis_auth["ahaat_bed_off_tonic_clash"]:
            p5_ceil = min(p5_ceil, 5.2)
            gate_findings.append(
                f"ahaat_bed_off_tonic_clash (err={majlis_auth['ahaat_tonic_error_cents']:.1f}c > 42.0c)"
            )

    # Pillar 6: Mixing, Mastering, LRA & Vocal-Forward Sovereignty
    p6_ceil = 9.8
    min_vf = float(cal.get("min_vocal_forward_db", 1.5))
    waqar_floor = float(cal.get("min_vocal_forward_waqar_floor_db", min_vf))
    min_lr = float(cal.get("min_lr_phase_correlation", 0.20))
    if vf_db < waqar_floor:
        p6_ceil = min(p6_ceil, 5.5)
        gate_findings.append(f"vocal_forward={vf_db:.2f} dB < {waqar_floor:.2f} dB")
    elif vf_db < min_vf:
        p6_ceil = min(p6_ceil, 7.4)
        gate_findings.append(f"vocal_forward_below_target={vf_db:.2f} dB < {min_vf:.2f} dB")
    if cal_key == "traditional_majlis" and dur_sec >= 30.0 and lra < float(cal.get("min_lra_lu", 4.11)):
        p6_ceil = min(p6_ceil, 5.5)
        gate_findings.append(f"low_dynamic_range_in_traditional (LRA={lra:.2f} < {cal['min_lra_lu']})")
    # Anti-Brickwall LRA Gate (NC109): full-length productions must breathe (6.0-11.5 LU target, >= 4.0 LU floor)
    if dur_sec >= 30.0:
        if lra < 2.5:
            p6_ceil = min(p6_ceil, 5.5)
            gate_findings.append(f"crushed_brickwall_lra (LRA={lra:.2f} LU < 2.50 LU)")
        elif lra < 4.0:
            p6_ceil = min(p6_ceil, 7.6)
            gate_findings.append(f"low_dynamic_breathing_lra (LRA={lra:.2f} LU < 4.00 LU)")
    if lr_corr < min_lr or aud["mono_compatibility"]["mono_energy_retention_db"] < -5.0 or aud["true_peak_dbtp"] > 0.3:
        p6_ceil = min(p6_ceil, 5.5)
        gate_findings.append(f"mono_or_true_peak_issue (corr={lr_corr}, tp={aud['true_peak_dbtp']})")

    # NC115: Reference-Calibrated Zero-Flattery Authenticity Gates (active on full >=60s real productions)
    is_broadband = auth["band_900_10000_broadband_pct"] >= 1.5
    if dur_sec >= 60.0 and is_broadband:
        tgt_lufs = auth["target_lufs"]
        meas_lufs = auth["integrated_lufs"]
        if meas_lufs < tgt_lufs - 2.5 or meas_lufs > tgt_lufs + 4.8:
            p6_ceil = min(p6_ceil, 6.4)
            gate_findings.append(
                f"loudness_outside_release_window (LUFS={meas_lufs:.2f} vs target={tgt_lufs:.1f})"
            )
        if g_key in ("latmiya", "nai", "tawashih", "ibtihalat", "muwashah") and auth["band_1200_3800_pharyngeal_cry_pct"] < 11.5:
            p3_ceil = min(p3_ceil, 6.6)
            p6_ceil = min(p6_ceil, 6.6)
            gate_findings.append(
                f"muffled_pharyngeal_presence_1_2_to_3_8khz ({auth['band_1200_3800_pharyngeal_cry_pct']:.1f}% < 11.5%)"
            )
        if g_key == "latmiya" and (eff_bpm or 60.0) <= 95.0 and auth["band_40_160_sub_pct"] > 36.0:
            p6_ceil = min(p6_ceil, 6.6)
            gate_findings.append(
                f"excessive_sub_bass_swamp_40_160hz ({auth['band_40_160_sub_pct']:.1f}% > 36.0%)"
            )
        if dur_sec >= 90.0 and g_key == "latmiya":
            if auth["breath_pause_pct"] < 1.6 and lra < 5.2:
                p3_ceil = min(p3_ceil, 6.5)
                p4_ceil = min(p4_ceil, 6.5)
                gate_findings.append(
                    f"robotic_nonstop_pacing_crushed_breath_pauses (pause={auth['breath_pause_pct']:.1f}%, LRA={lra:.2f})"
                )
            if auth["intro_to_climax_lift_db"] < 2.0:
                p2_ceil = min(p2_ceil, 6.6)
                gate_findings.append(
                    f"flat_opening_missing_talqeen_to_jawab_lift (lift={auth['intro_to_climax_lift_db']:+.2f} dB < +2.0 dB)"
                )
        # Earned continuous nuance scoring (eliminates automatic 9.75/10 ceiling inflation on mediocre tracks)
        if abs(meas_lufs - tgt_lufs) > 1.3 and p6_ceil >= 7.0:
            p6_ceil = max(7.0, p6_ceil - 0.35)
        if lra < 5.8 and p6_ceil >= 7.0:
            p6_ceil = max(7.0, p6_ceil - 0.30)
        if dur_sec >= 90.0 and g_key == "latmiya" and auth["intro_to_climax_lift_db"] < 4.5 and p2_ceil >= 7.0:
            p2_ceil = max(7.0, p2_ceil - 0.35)

    ceilings = {
        "pillar_1_poetry_and_doctrine": round(p1_ceil, 2),
        "pillar_2_melody_and_maqamat": round(p2_ceil, 2),
        "pillar_3_radood_vocal_performance": round(p3_ceil, 2),
        "pillar_4_rhythm_and_latm": round(p4_ceil, 2),
        "pillar_5_choral_ahaat_and_sfx": round(p5_ceil, 2),
        "pillar_6_mixing_and_mastering": round(p6_ceil, 2),
    }

    ear_in = pillar_ear_scores or {}
    final_pillars = {}
    for pk, meta in SIX_PILLAR_HUSSAINI_EVALUATION_RUBRIC.items():
        raw_sc = float(ear_in.get(pk, ceilings[pk]))
        bounded = round(min(max(0.0, raw_sc), ceilings[pk]), 2)
        final_pillars[pk] = {
            "title_ar": meta["title_ar"],
            "weight": meta["weight"],
            "dsp_ceiling_10": ceilings[pk],
            "score_10": bounded,
            "passed_7_0_minimum": bounded >= 7.0,
        }

    weighted_sum = sum(
        final_pillars[pk]["score_10"] * meta["weight"]
        for pk, meta in SIX_PILLAR_HUSSAINI_EVALUATION_RUBRIC.items()
    )
    min_pillar_score = min(v["score_10"] for v in final_pillars.values())
    failed_pillars = [pk for pk, v in final_pillars.items() if not v["passed_7_0_minimum"]]
    veto = len(failed_pillars) > 0
    overall = round(min(weighted_sum, min_pillar_score + 0.5) if veto else weighted_sum, 2)
    release_ok = (not veto) and overall >= 8.5

    pitch_contour = extract_24edo_maqam_pitch_contour(wav_path, expected_maqam=expected_maqam)
    microscope_info = (
        render_phoneme_microscope_065x(wav_path, output_dir=microscope_output_dir)
        if auto_microscope_065x
        else None
    )

    return {
        "wav_path": wav_path, "genre": g_key, "style": st_key,
        "nasheed_style": ns_key if g_key == "nasheed" else None,
        "calibration_profile": cal_key, "detected_nai_form": nai_form_detected,
        "detected_lyria_model": "lyria-4", "sample_rate_hz": aud["sample_rate"],
        "duration_sec": dur_sec, "target_bpm": eff_bpm,
        "overall_six_pillar_score_10": overall, "release_ready_8_5_plus": release_ok,
        "veto_triggered": veto, "failed_pillars": failed_pillars,
        "gate_findings": sorted(set(gate_findings)),
        "anti_brickwall_lra_gate": {
            "measured_lra_lu": round(lra, 2),
            "target_masterwork_lra_lu": [6.0, 11.5],
            "passed": not (dur_sec >= 30.0 and lra < 2.5),
            "breathing_healthy": not (dur_sec >= 30.0 and lra < 4.0),
        },
        "quality_gate_passed_for_next_stage": (
            not veto
            and final_pillars["pillar_2_melody_and_maqamat"]["score_10"] >= 8.0
            and final_pillars["pillar_3_radood_vocal_performance"]["score_10"] >= 8.0
        ),
        "verdict": (
            "RELEASE_READY_SIX_PILLAR_PASS"
            if release_ok
            else ("REJECTED_DO_NOT_REPLACE_OR_EXTEND" if veto else "NEEDS_MINOR_POLISH")
        ),
        "pillars": final_pillars, "artifact_telemetry": art,
        "vocal_stability_telemetry": stab, "vocal_forward_telemetry": vf,
        "synth_wall_telemetry": synth_wall, "ground_truth_telemetry": gt,
        "authenticity_telemetry": auth,
        "majlis_authenticity_telemetry": majlis_auth,
        "pitch_contour_24edo_telemetry": pitch_contour,
        "microscope_065x": microscope_info,
    }


def _try_load_optional_module(module_name: str):
    """Gracefully load an optional DSP dependency (parselmouth, librosa) via importlib."""
    try:
        return importlib.import_module(module_name)
    except ImportError:
        return None


def render_phoneme_microscope_065x(
    wav_path: str,
    output_dir: str = None,
    speed: float = 0.65,
) -> dict:
    """Render a 0.65x slow-motion phoneme microscope WAV via FFmpeg (atempo=0.65) strictly outside read-only source."""
    if not wav_path or not os.path.isfile(wav_path):
        raise FileNotFoundError(f"Audio file not found for 0.65x microscope: {wav_path}")
    eff_speed = max(0.5, min(1.0, float(speed)))
    src_path = Path(wav_path).resolve()
    out_root = Path(output_dir).resolve() if output_dir else (Path.cwd() / "scratch" / "microscope").resolve()
    out_root.mkdir(parents=True, exist_ok=True)
    out_wav = out_root / f"{src_path.stem}_microscope_{eff_speed:.2f}x.wav"

    sr_in, stereo_in, _, _ = read_wav_any_depth(str(src_path), return_stereo=True, target_sr=48000)
    src_dur = len(stereo_in) / max(1.0, float(sr_in))

    ffmpeg_bin = shutil.which("ffmpeg")
    engine = "ffmpeg_atempo"
    if ffmpeg_bin:
        subprocess.run(
            [
                ffmpeg_bin,
                "-y",
                "-v",
                "error",
                "-i",
                str(src_path),
                "-filter:a",
                f"atempo={eff_speed:.2f}",
                "-ar",
                "48000",
                "-ac",
                "2",
                "-c:a",
                "pcm_s16le",
                str(out_wav),
            ],
            check=True,
        )
        sr_out, stereo_out, _, _ = read_wav_any_depth(str(out_wav), return_stereo=True, target_sr=48000)
        mic_dur = len(stereo_out) / max(1.0, float(sr_out))
    else:
        engine = "numpy_time_stretch_fallback"
        new_len = max(1, int(round(len(stereo_in) / eff_speed)))
        x_old = np.linspace(0.0, 1.0, len(stereo_in), endpoint=False)
        x_new = np.linspace(0.0, 1.0, new_len, endpoint=False)
        stretched = np.column_stack(
            (np.interp(x_new, x_old, stereo_in[:, 0]), np.interp(x_new, x_old, stereo_in[:, 1]))
        )
        _write_wav_pcm16(str(out_wav), 48000, stretched)
        mic_dur = new_len / 48000.0

    return {
        "source_path_read_only": str(src_path),
        "output_wav_path": str(out_wav),
        "speed": round(eff_speed, 2),
        "sample_rate_hz": 48000,
        "source_duration_sec": round(src_dur, 3),
        "microscope_duration_sec": round(mic_dur, 3),
        "engine": engine,
    }


def _extract_f0_autocorr_fallback(mono: np.ndarray, sr: int, time_step_sec: float = 0.02) -> np.ndarray:
    """Deterministic 48 kHz bandpass autocorrelation F0 contour extractor when Parselmouth/librosa are absent."""
    voc = butter_filter(mono, [75.0, min(520.0, 0.44 * sr)], sr, btype="band", order=3)
    win = max(256, int(0.05 * sr))
    hop = max(64, int(max(0.01, float(time_step_sec)) * sr))
    nf = max(0, (len(voc) - win) // hop)
    if nf == 0:
        return np.zeros(0, dtype=np.float64)
    rms = np.array([float(np.sqrt(np.mean(voc[i * hop : i * hop + win] ** 2))) for i in range(nf)])
    gate = max(1e-5, 0.22 * float(np.percentile(rms, 90)))
    lo_l = max(1, int(sr / 520.0))
    hi_l = max(lo_l + 2, int(sr / 75.0))
    hann = np.hanning(win)
    n_fft = 1 << ((2 * win - 1) - 1).bit_length()
    voiced = []
    active = [i for i in range(nf) if rms[i] >= gate]
    for b0 in range(0, len(active), 256):
        batch = active[b0 : b0 + 256]
        frames = np.vstack([voc[i * hop : i * hop + win] * hann for i in batch])
        spec = np.fft.rfft(frames, n=n_fft, axis=1)
        ac = np.fft.irfft(spec * np.conj(spec), n=n_fft, axis=1)[:, : hi_l + 1]
        for row in ac:
            ac0 = float(row[0])
            if ac0 <= 1e-9:
                continue
            norm = row / ac0
            pk = lo_l + int(np.argmax(norm[lo_l:hi_l]))
            if float(norm[pk]) >= 0.42:
                voiced.append(float(sr) / float(pk))
    return np.asarray(voiced, dtype=np.float64)


def extract_24edo_maqam_pitch_contour(
    wav_path: str,
    expected_maqam: str = "saba",
    tonic_hz: float = None,
    time_step_sec: float = 0.02,
) -> dict:
    """Extract vocal pitch contour (Parselmouth primary -> librosa -> autocorr fallback) and audit 24-EDO vs 12-TET."""
    sr, mono = _resolve_audio_input_mono(wav_path)
    mq_key = (expected_maqam or "saba").strip().lower()
    backend_used = "scipy_autocorr"
    f0_vals = np.zeros(0, dtype=np.float64)

    pm_mod = _try_load_optional_module("parselmouth")
    if pm_mod is not None:
        try:
            snd = pm_mod.Sound(str(wav_path))
            pitch = snd.to_pitch_ac(time_step=float(time_step_sec), pitch_floor=75.0, pitch_ceiling=520.0)
            arr = np.asarray(pitch.selected_array["frequency"], dtype=np.float64)
            f0_vals = arr[np.isfinite(arr) & (arr > 70.0) & (arr < 550.0)]
            backend_used = "parselmouth"
        except (RuntimeError, ValueError, OSError, AttributeError, KeyError):
            f0_vals = np.zeros(0, dtype=np.float64)

    if f0_vals.size == 0:
        librosa_mod = _try_load_optional_module("librosa")
        if librosa_mod is not None:
            try:
                yin_f0 = librosa_mod.yin(
                    mono.astype(np.float32),
                    fmin=75.0,
                    fmax=520.0,
                    sr=int(sr),
                    hop_length=max(128, int(round(float(time_step_sec) * sr))),
                )
                arr = np.asarray(yin_f0, dtype=np.float64)
                f0_vals = arr[np.isfinite(arr) & (arr > 75.0) & (arr < 515.0)]
                backend_used = "librosa"
            except (RuntimeError, ValueError, OSError, AttributeError):
                f0_vals = np.zeros(0, dtype=np.float64)

    if f0_vals.size == 0:
        f0_vals = _extract_f0_autocorr_fallback(mono, sr, time_step_sec=time_step_sec)
        backend_used = "scipy_autocorr"

    eff_tonic = (
        float(tonic_hz)
        if (tonic_hz and float(tonic_hz) > 40.0)
        else float(detect_live_cadence_tonic_hz(mono, sr, fallback_hz=estimate_singer_tonic_root_hz(mono, sr)))
    )
    if f0_vals.size == 0:
        return {
            "wav_path": str(wav_path),
            "expected_maqam": mq_key,
            "backend_used": backend_used,
            "tonic_hz": round(eff_tonic, 2),
            "voiced_frames_count": 0,
            "stationary_plateau_frames_count": 0,
            "quarter_tone_24edo_hit_ratio": 0.0,
            "within_18c_of_12tet_ratio": 0.0,
            "mean_24edo_grid_error_cents": 0.0,
            "mean_12tet_grid_error_cents": 0.0,
            "western_12tet_collapse_detected": False,
            "maqam_24edo_verified": True,
        }

    # NC132: Filter stationary held-note plateaus (>= 4 frames with <= 28c step) to avoid counting vibrato/glissando noise
    plateau_vals = []
    if f0_vals.size >= 8:
        run_start = 0
        for idx_p in range(1, f0_vals.size):
            step_c = abs(1200.0 * math.log2(f0_vals[idx_p] / max(40.0, f0_vals[idx_p - 1])))
            if step_c > 28.0:
                if (idx_p - run_start) >= 4:
                    plateau_vals.extend(f0_vals[run_start:idx_p].tolist())
                run_start = idx_p
        if (f0_vals.size - run_start) >= 4:
            plateau_vals.extend(f0_vals[run_start:].tolist())
    eval_f0 = np.asarray(plateau_vals, dtype=np.float64) if len(plateau_vals) >= 12 else f0_vals

    cents_mod = (1200.0 * np.log2(eval_f0 / max(40.0, eff_tonic))) % 1200.0
    qt_dist = np.min(np.abs(cents_mod[:, None] - np.asarray(_QUARTER_TONE_24EDO_CENT_CENTERS)[None, :]), axis=1)
    qt_hits = float(np.mean(qt_dist <= 22.0))

    err_24 = np.abs(cents_mod - (np.round(cents_mod / 50.0) * 50.0))
    err_12 = np.abs(cents_mod - (np.round(cents_mod / 100.0) * 100.0))
    within_12tet = float(np.mean(err_12 <= 18.0))

    requires_qt = mq_key in QUARTER_TONE_EASTERN_MAQAMS
    collapse_12tet = bool(requires_qt and eval_f0.size >= 25 and qt_hits < 0.06 and within_12tet > 0.78)
    return {
        "wav_path": str(wav_path),
        "expected_maqam": mq_key,
        "backend_used": backend_used,
        "tonic_hz": round(eff_tonic, 2),
        "voiced_frames_count": int(f0_vals.size),
        "stationary_plateau_frames_count": int(len(plateau_vals)),
        "median_f0_hz": round(float(np.median(eval_f0)), 2),
        "quarter_tone_24edo_hit_ratio": round(qt_hits, 4),
        "within_18c_of_12tet_ratio": round(within_12tet, 4),
        "mean_24edo_grid_error_cents": round(float(np.mean(err_24)), 2),
        "mean_12tet_grid_error_cents": round(float(np.mean(err_12)), 2),
        "western_12tet_collapse_detected": collapse_12tet,
        "maqam_24edo_verified": not collapse_12tet,
    }


__all__ = [
    "GENRE_DSP_CALIBRATION_PROFILES", "SIX_PILLAR_HUSSAINI_EVALUATION_RUBRIC",
    "audit_husseini_latm_choir_and_ahaat_authenticity",
    "audit_latmiya_audio_ground_truth", "detect_piano_and_pop_snare_transients",
    "detect_sustained_synth_pad_and_rush", "evaluate_six_pillars_hussaini_work",
    "extract_24edo_maqam_pitch_contour", "measure_husseini_dramatic_and_spectral_authenticity",
    "measure_vocal_stability_and_throat_quality",
    "render_phoneme_microscope_065x", "resolve_genre_calibration_key",
]
