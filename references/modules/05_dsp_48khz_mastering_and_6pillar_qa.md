# Module 05 — Native `48 kHz` DSP Mastering (`21` Modes), Guide Stems, Genre-Calibrated 6-Pillar QA & Active-vs-Retracted `NC` Ledger

## 1. Native `48 kHz` Audio I/O, Guide Stems & `21`-Mode DSP Mastering (`scripts/dsp_mastering.py`)

- **Native `48 kHz` Pipeline (`NC93`):** `_decode_audio_with_ffmpeg` and `read_wav_any_depth` default to `48000 Hz` across 8/16/24/32-bit PCM/Float WAV and compressed MP3/M4A/OGG/FLAC, preserving `48 kHz` end-to-end without `44.1 kHz` downsampling.
- **Genre-Aware `48 kHz` Guide Stems (`export_lyria4_instrumental_guide_stem`, `NC90`):** Builds vocal-free `48 kHz` 16-bit PCM WAV (`3.5s–305s`; `<= 30s` `style_ref` or `timeline_lock`) strictly safe for Gemini API (`PROHIBITED_CONTENT`-free):
  - `latmiya` (`traditional_majlis`): pure `< 180 Hz` organic chest-latm pulse with zero tonal drone (`NC106`), preventing unwanted melodic instrument drift; `modern_studio`: `24-EDO Maqam` warm harmonic bed + bare-chest `< 220 Hz` pulse at `eff_bpm`.
  - `nai` / `ibtihalat`: Pure `24-EDO Maqam` sustained drone with **zero** chest-latm hits and `tempo_mode = "free_rubato"` (`bpm = None`).
  - `nasheed` (`accompanied`) / `tawashih` / `muwashah` / `mawlid` / `jalwat` / `zafah` / `operetta`: `24-EDO Maqam` drone + gentle `112 Hz` frame pulse (`0` chest-latm); `nasheed --nasheed-style acapella` uses Maqam pad only.
- **`21` Supported DSP Modes (`SUPPORTED_DSP_MODES`):** `vocal_pure_master`, `karbalaei_studio_master`, `latm`, `heavy_clip`, `thaqeel_muwazza`, `studio_arranged`, `modern_studio_ney_strings`, `cinematic_foley_latmiya`, `fazzaiya`, `bahrani_fast`, `bahrani_thulathi`, `bahrani_rubai`, `bahrani_haidari`, `bahrani_waqfa`, `bahrani_muthakkal`, `zanjeel_iraqi`, `zanjeel_bahrani`, `shoor`, `bandari`, `mawal`, `nai`.
- **175-Track Calibrated DSP Chain & Multi-Platform EBU R128 Targets:**
  - `apply_vocal_eq`: `-2.8 dB @ 450 Hz` mud cut, `+1.8 dB @ 1200 Hz` Baritone body, `+4.5 dB @ 2500 Hz` consonant presence.
  - `apply_lyria_harshness_tamer_2_4khz` (`--tame-lyria-harshness`, `NC41`), `apply_arabic_deesser` (`5.5–8.5 kHz`), `strip_ai_percussion_from_vocal` across **Mid+Side** (`--replace-ai-percussion`, `NC105`) + `suppress_whip_snap_transients` (`NC60`).
  - `synthesize_ahaat_drone` (Rosenberg glottal pulse `Tp=0.40, Tn=0.16`, `F1=730/F2=1090/F3=2440 Hz`, auto-locked via `estimate_singer_tonic_root_hz`, `-3.0 dB` sidechain ducking @ `-28 dBFS`), `apply_mid_side_vocal_stacking_enhancer` (`--vocal-stacking`), `apply_vintage_telephone_intro_fx`, `apply_dramatic_audio_drop`, and `6` Karbala Foley beds (`wind`, `water`, `horses`, `swords`, `fire`, `battlefield`).
  - `detect_extend_restart_loop` (`--auto-trim-tail-loop`) + raised-cosine fade (`--fade-out-sec`).
  - **ITU-R BS.1770-4 / EBU R128 Targets (`--platform-target`):** `streaming` (`-14.0 LUFS`), `apple_music` (`-16.0 LUFS`), `hires_qobuz` (`-18.0 LUFS`), `broadcast_tv` (`-23.0 LUFS`), all at `-1.0 dBTP` 4x oversampled True-Peak ceiling.

---

## 2. Genre-Calibrated 6-Pillar Evaluator (`scripts/six_pillar_evaluator.py`)

`evaluate_six_pillars_hussaini_work(..., genre, style, nasheed_style, expected_maqam, target_bpm)` routes to `GENRE_DSP_CALIBRATION_PROFILES` (`traditional_majlis`, `modern_studio`, `nai_rubato`, `tawashih_ibtihalat`, `nasheed_accompanied`, `nasheed_acapella`), enforcing single-pillar `< 7.0` veto (`REJECTED_DO_NOT_REPLACE_OR_EXTEND`) and `>= 8.5` release readiness:
1. **Pillar 1 (18% — Poetry & Doctrine):** `verify_historical_narratives`, `audit_iraqi_latmiya_preflight` (`latmiya`), `audit_fusha_shadda_wasl_and_makharij` `[q]` (`tawashih`/`ibtihalat`/`muwashah`), and 5 Nai form detectors (`nai`).
2. **Pillar 2 (20% — Melody & 24-EDO Maqam):** Cadence-locked `_extract_24edo_maqam_profile` (`NC43`), `quarter_tone_30_to_50c_pct >= 13.37%` & anti-`12-TET` collapse (`latmiya`/`nai`), and zero piano-hammer leakage (`traditional_majlis`, `nai_rubato`, `nasheed_acapella` only).
3. **Pillar 3 (22% — Radood/Munshid Performance):** `>100x` batched FFT autocorrelation detrended `240 ms` pitch wobble (`<= 35.0c` metered `Lyria 4` `24-EDO` vibrato, `<= 38.0c` melismatic Nai/Tawashih), `throat_harshness_vs_warmth_db`, and `>= 45.0s` duration floor for `nai`/`ibtihalat`.
4. **Pillar 4 (14% — Genre-Calibrated Rhythm & Anti-Backbeat Gate):** Chest-latm `< 360 Hz` required ONLY for `latmiya` (`traditional_majlis` & `modern_studio`); `modern_studio` allows sustained solemn bowed/reed accompaniment while blocking pop snare/clap backbeats (`periodicity >= 0.54`, `LRA < 5.27` pop wall); `nai_rubato` disables `patter_rush`/`double_time_drift`; `nasheed` bans chest-latm/grief checks while blocking compressed pop walls.
5. **Pillar 5 (13% — Choral / Accompaniment & SFX)** & **Pillar 6 (13% — Mixing & Mastering):** `measure_vocal_forward_waqar_balance`, `lr_phase_correlation >= 0.20`, and `true_peak_dbtp <= 0.3`.

---

## 3. Forensic Listening Protocol & Active-vs-Retracted `NC` Ledger

- **Mandatory Zero-Flattery Audit:** Inspect full-length `1.0x`, `10s` Mid-channel vocal-isolated slices, and **`0.65x` Phoneme Microscope** (`atempo=0.65`), plus A/B human & doctrinal sign-off (`living_artist_impersonation = False`) before release.
- **Quality-First Studio Decision Router (`NC106/NC107/NC108`, `scripts/surgical_rescue_router.py`):**
  1. **Words / Makharij / Vocal Phrasing / Embedded Instrument Surgery -> `flowmusic.app` (`Lyria 4` `Open in editor Beta` / `Split stems` / `stem_remove` / Back-to-Front `>= 10s` `lyric_inpaint`) + GPU `Demucs htdemucs_ft`**.
  2. **4-Bus Spectral Interlocking (`LPF 4.2/4.8 kHz`), 4-Tier Abbey-Road Spatial Reverbs (`180–200 Hz HPF + 6 kHz LPF`), Vocal-Triggered Sidechain Ducking (`-4.5 dB`), `CLAP`/`VST3`/`AU`, & Dynamic-Preserving `32-bit float` LUFS (`LRA >= 6 LU`) -> `SoundCraft v0.21.0+`** (`scripts/soundcraft_bridge.py`, `NC124–NC130` via `soundcraft-cli script` or `artcraft` MCP `soundcraft`).
  3. **Full-Band Stereo Ensemble Chest-Latm (`55 Hz–4.2 kHz`, `38` staggered palms, `Side/Mid ~0.52`), 4-Pattern Transitions (`Mustahal -> Verse -> Fill+180ms Waqfa -> Nazla Drop`), & Mode Separation -> `LoopCraft`** (`scripts/loopcraft_bridge.py`, `NC127/NC128`, `96 PPQ` / `24-tick` step, `.loopscript` + `.loopproj` + `48 kHz / 32-bit float`).
  4. **Melody-Locked `18-Voice` Raddada Congregation (`--build-melody-locked-choir`, `NC129`), Live-Tonic Breath-Gap Maqam Ahaat & Waqfa Drop SFX (`--build-responsive-ahaat-sfx`, `NC130`), & Specialized Precision Tools (`--surgical-chorus-transplant`, `--harvest-organic-percussion-kit`):** Built on `48 kHz / 32f`, audited by corpus-calibrated `audit_husseini_latm_choir_and_ahaat_authenticity` (`NC132`), writing all scratch files under `Path.cwd()/scratch`.
- **Retained Active `NC` Laws:** `NC1`, `NC3–NC10`, `NC12–NC13`, `NC15`, `NC18`, `NC20–NC25`, `NC28–NC37`, `NC39`, `NC41–NC50`, `NC52–NC54`, `NC56–NC57`, `NC59–NC67`, `NC69–NC76`, `NC78–NC81`, `NC84–NC86`, `NC88–NC132` (including `NC108` Quality Sovereignty, `NC110–NC127` Living Majlis 4-Bus Spatial Architecture, and **`NC128–NC132` Authentic Majlis Reconstruction: Stereo Ensemble Chest-Latm, Melody-Locked Unison/Octave Raddada, Live-Tonic Responsive Breath-Gap Ahaat/Waqfa SFX, Smart Author-Tashkeel Lock & Corpus-Calibrated Honest 6-Pillar Gate**).
- **Retired / Superseded Legacy & Retracted Laws:** `NC2`, `NC16`, `NC17`, `NC19`, `NC26–NC27-C`, `NC38`, `NC40`, `NC42_legacy`, `NC51`, `NC55`, `NC58`, `NC68`, `NC77`, `NC82_legacy`, `NC83`, and `NC101_global_overgeneralization` (documented explicitly in `references/hussaini_lyria4_constitution.json` under `retracted_nc_laws`).
