#!/usr/bin/env python3
"""Hussaini Production Studio — Unified CLI & Public API Facade (Lyria 4-First, 48 kHz)."""

import argparse
import json
import os
from pathlib import Path
import sys

_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

# pylint: disable=wrong-import-position
from scripts import SKILL_VERSION, get_skill_version
from scripts.arabic_makharij import (
    BAHRANI_MARKERS, BAHRANI_WORD_SHAPING_MAP, COLLOQUIAL_PHRASE_MAP,
    COLLOQUIAL_TANWEEN_MAP, COMMON_CORPUS_LEXICON, DAAD_DHAA_SPELLING_FIX_MAP,
    DEMONSTRATIVE_HAL_BAHRANI_MAP, DEMONSTRATIVE_HAL_IRAQI_MAP, DIALECTAL_DIPHTHONG_AND_VOWEL_MAP,
    FUSHA_DIALECT_CLASH_TOKENS, FUSHA_MARKERS, FUSHA_MIDLINE_TANWEEN_MAP,
    HYBRID_WORD_SHAPING_MAP, IRAQI_MARKERS, IRAQI_WORD_SHAPING_MAP,
    KAF_FATHA_TO_GAF_LEXICON, NON_SPLIT_PARTICLES, QATIFI_MARKERS,
    QATIFI_WORD_SHAPING_MAP, WORD_INITIAL_SUKUN_REPAIR_MAP, WORD_SEPARATION_MAP,
    audit_arabic_singing_phonotactics, audit_fusha_shadda_wasl_and_makharij,
    audit_iraqi_latmiya_preflight, audit_iraqi_makharij_and_dialect,
    audit_single_pass_poem_overload,
    audit_syllable_density, classify_section_tag, compute_strict_production_score,
    count_arabic_syllables, de_cliticize_and_separate_words, detect_and_shape_dialect,
    format_ashouri_interactive_ahaat, format_bahrani_antiphonal_faujain,
    format_clean_lyrics_for_lyria4, format_kasra_three_vertical_lines,
    heal_nc21_short_clause_pauses, lint_poem,
    normalize_daad_dhaa_homographs,
    normalize_demonstrative_hal, normalize_iraqi_orthographic_gaf,
    repair_word_initial_sukun_and_diphthongs,
    resolve_dialectal_and_prosodic_tanween, sanitize_poem_decorations,
    segment_arabic_prosodic_syllables, shape_token_morphologically,
    shape_unseen_corpus_tokens, shape_words_by_boundary,
    split_long_lines_for_steady_pacing, validate_abudhiyah_jinas,
    validate_darmi_couplet, validate_faizi_stanza, validate_mimar_stanza,
    validate_stage1_iso_syllabic_lock, validate_zuhayri_mawal, verify_historical_narratives,
)
from scripts.dsp_mastering import (
    COMMON_JINS_GRAPH, MAQAM_FREQS, ORCHESTRAL_12TET_SAFE_MAQAMS,
    PLATFORM_LUFS_TARGETS, QUARTER_TONE_EASTERN_MAQAMS, SUPPORTED_DSP_MODES,
    apply_arabic_deesser, apply_dramatic_audio_drop, apply_dynacord_echo,
    apply_eight_stage_husseini_mix_chain, apply_husseiniya_reverb, apply_lyria_harshness_tamer_2_4khz,
    apply_master_glue_compressor, apply_mid_side_reverb_clarity,
    apply_mid_side_vocal_stacking_enhancer, apply_noise_print_restoration,
    apply_optical_vocal_compressor, apply_track01_dammam_eq,
    apply_vintage_telephone_intro_fx, apply_vocal_eq, audit_rendered_audio,
    build_melody_locked_raddada_congregation, build_rhythm_bed,
    build_tonic_locked_responsive_ahaat_and_sfx, build_vocal_pulse_locked_chest_latm, butter_filter,
    compute_mono_compatibility, compute_smart_sidechain_ducking,
    compute_tempo_synced_delay_ms, detect_extend_restart_loop, detect_live_cadence_tonic_hz,
    detect_vocal_onset_offset_samples, estimate_singer_tonic_root_hz,
    export_lyria4_instrumental_guide_stem, extract_reference_audio_profile,
    extract_safe_instrumental_guide, harvest_organic_percussion_kit, mashup_two_atwar_tracks,
    master_lyria_studio_latmiya, measure_ebu_r128_loudness,
    measure_vocal_forward_waqar_balance, normalize_lufs_and_true_peak,
    process_audio_file, read_wav_any_depth, reinforce_husseiniya_chest_latm,
    remix_archive_radood_vocal, restore_outdoor_majlis_recording,
    separate_lead_radood_and_raddada_choir,
    strip_ai_percussion_from_vocal, suppress_whip_snap_transients,
    synthesize_ahaat_drone, synthesize_contextual_foley,
    synthesize_ensemble_husseini_percussion_kit, synthesize_percussion_hit,
    synthesize_vocal_synth_strings_pad, tape_saturate,
)
from scripts.lyria4_contracts import (
    BANNED_LYRIA_INSTRUMENT_KEYWORDS, BANNED_POP_LAHWI_TOKENS,
    FLOWMUSIC_CUSTOM_INSTRUCTIONS_CELEBRATORY,
    FLOWMUSIC_CUSTOM_INSTRUCTIONS_MODERN_STUDIO, FLOWMUSIC_CUSTOM_INSTRUCTIONS_NAI_RUBATO,
    FLOWMUSIC_CUSTOM_INSTRUCTIONS_NASHEED_ACAPELLA, FLOWMUSIC_CUSTOM_INSTRUCTIONS_NASHEED_ACCOMPANIED,
    FLOWMUSIC_CUSTOM_INSTRUCTIONS_PURE_VOCAL_LOCK, FLOWMUSIC_CUSTOM_INSTRUCTIONS_TAWASHIH_FUSHA,
    FLOWMUSIC_PLATFORM_MECHANICS, FORBIDDEN_LYRIA4_API_PARAMS, LYRIA4_API_REVISION, LYRIA4_API_VERSION,
    LYRIA4_COPRODUCTION_ARCHITECTURE, LYRIA4_GENERATE_CONTENT_ENDPOINT,
    LYRIA4_INTERACTIONS_ENDPOINT, LYRIA4_MAX_AUDIO_REF_SEC,
    LYRIA4_MIN_AUDIO_REF_SEC, LYRIA4_MIN_TIMEOUT_MS, LYRIA4_MIN_TIMEOUT_SEC,
    LYRIA4_MODEL_ID, build_lyria4_dual_api_payloads, build_wav_bytes_duration_check,
    call_lyria4_generate_content_api, call_lyria4_interactions_api,
    derive_auto_healing_plan_from_audit, diagnose_lyria_api_response,
    estimate_lyria4_production_cost, execute_lyria4_end_to_end_pipeline,
    extract_wav_from_lyria4_response, find_banned_lyria_instrument_keywords,
    load_dotenv_if_present, load_session_state, plan_lyria4_coproduction_edit,
    plan_lyria4_edit, save_session_state, validate_instrumental_audio_reference,
    validate_lyria4_request_payload,
)
from scripts.sacred_genres import (
    FIVE_BAND_SPECTRAL_OCCUPANCY, HUSSEINI_4LAYER_ONTOLOGY, HUSSEINI_PROSODIC_RHYTHM_MATRIX,
    MAQAM_AJNAS_AND_MODULATION_GRAPH, MAQAM_LYRIA4_ADHERENCE_MATRIX,
    MASTERWORK_DIRECTION_BLUEPRINTS, MODERN_LATMIYA_FOUR_AXES,
    MULTI_MAQAM_MELODIC_FINGERPRINT_LIBRARY, ORCHESTRAL_SIX_FAMILIES_WAQAR,
    POETIC_METERS_CATALOG, QARID_AND_POPULAR_ATWAR,
    SACRED_AND_CELEBRATORY_ARTS_TAXONOMY, WAQAR_AND_MODERNIZATION_LAWS,
    analyze_multi_meter_muwashah_structure, build_four_stage_latmiya_plan,
    build_lyria4_5min_full_song_plan, build_lyria4_arabic_positive_prompts,
    build_lyria4_song_plan, build_multi_tor_melodic_bridge,
    build_omni_sacred_vocal_package, build_sacred_package, build_session_bootstrap,
    build_session_bootstrap_json, get_flowmusic_custom_instructions,
    get_maqam_modulation_blueprint,
    load_constitution, log_generation_session, plan_poem_extend_stages,
    plan_staged_word_budget, recommend_tor_and_rhythm_for_poem,
    resolve_husseini_rhythm_matrix,
    select_melodic_fingerprint, validate_maqam_orchestration_compatibility,
    validate_spectral_occupancy,
)
from scripts.lexicon_loader import load_arabic_dialect_lexicons
from scripts.loopcraft_bridge import (
    DEFAULT_ORGANIC_KIT_DIR, HUSSAINI_LOOPCRAFT_PATTERNS, LOOPCRAFT_PPQ, LOOPCRAFT_ROOT_KEY,
    LOOPCRAFT_STEP_TICKS, LOOPCRAFT_WAQFA_VACUUM_MS,
    build_hussaini_loopcraft_project, discover_loopcraft_cli,
)
from scripts.six_pillar_evaluator import (
    GENRE_DSP_CALIBRATION_PROFILES, SIX_PILLAR_HUSSAINI_EVALUATION_RUBRIC,
    audit_husseini_latm_choir_and_ahaat_authenticity,
    audit_latmiya_audio_ground_truth, detect_piano_and_pop_snare_transients,
    detect_sustained_synth_pad_and_rush, evaluate_six_pillars_hussaini_work,
    extract_24edo_maqam_pitch_contour, measure_husseini_dramatic_and_spectral_authenticity,
    measure_vocal_stability_and_throat_quality,
    render_phoneme_microscope_065x, resolve_genre_calibration_key,
)
from scripts.soundcraft_bridge import (
    DEFAULT_SOUNDCRAFT_MCP_CONFIG, SOUNDCRAFT_BUILTIN_PLUGIN_MAP, SOUNDCRAFT_DEFAULT_CONFIG_PATH,
    SOUNDCRAFT_FALLBACK_ASSET_CONFIG_PATH, SOUNDCRAFT_FOUR_BUSES, SOUNDCRAFT_FOUR_SPATIAL_REVERBS,
    SOUNDCRAFT_MIN_VERSION, build_mashup_transition_automation, build_soundcraft_bus_automation,
    compute_vocal_sidechain_ducking_points, discover_soundcraft_cli, execute_soundcraft_session,
    export_mashup_soundcraft_session, export_soundcraft_session, load_soundcraft_mcp_config,
)
from scripts.surgical_rescue_router import (
    QUALITY_FIRST_STUDIO_DECISION_MATRIX, SURGICAL_RESCUE_DECISION_MATRIX,
    attenuate_unwanted_melodic_interlude, probe_local_audio_toolchain,
    route_quality_first_studio_plan, route_surgical_rescue_plan,
    transplant_clean_chorus_anchor,
)
from scripts.visual_cinema_bridge import (
    assert_zero_arabic_presentation_forms,
    export_cineflow_and_remotion_timeline,
    export_timed_lyrics_manifest,
    render_lyric_preview_video,
)
from scripts.vocal_asr_aligner import (
    HAS_FASTER_WHISPER,
    HAS_TORCHAUDIO_MMS_FA,
    align_lyrics_to_audio_acoustically,
    audit_sung_lyrics_asr_and_makharij,
    normalize_arabic_for_sung_alignment,
)
# pylint: enable=wrong-import-position


def parse_args(argv=None):
    """Parse unified CLI flags for Hussaini Production Studio (5 Sacred Genres, 15 Maqams, 21 DSP Modes)."""
    parser = argparse.ArgumentParser(
        description=f"Hussaini Production Studio Lyria 4 & 48 kHz DSP Engine ({SKILL_VERSION})"
    )
    parser.add_argument("--version", action="version", version=SKILL_VERSION)
    parser.add_argument("--input", help="Input vocal WAV/MP3/M4A file (decoded natively at 48 kHz)")
    parser.add_argument("--output", help="Output mastered 16-bit 48 kHz stereo WAV file")
    parser.add_argument("--mode", default="latm", choices=list(SUPPORTED_DSP_MODES), help="Husseiniya DSP mode (21 modes)")
    parser.add_argument(
        "--bpm",
        type=float,
        default=None,
        help="Target tempo in BPM (default: None -> resolved dynamically per genre/style; None/rubato for Nai & Ibtihalat)",
    )
    parser.add_argument(
        "--maqam-drone",
        default="saba",
        choices=list(MAQAM_FREQS.keys()) + ["auto"],
        help="24-EDO Maqam formant Ahaat drone (15 Arabic/Hussaini Maqams, or 'auto' for archive remix detection)",
    )
    parser.add_argument("--swing", type=float, default=0.0, help="Mawkib/Bandari swing (0.0-0.45)")
    parser.add_argument(
        "--foley",
        default="none",
        choices=["none", "wind", "water", "horses", "swords", "fire", "battlefield"],
        help="Contextual atmospheric Foley",
    )
    parser.add_argument("--audio-drop-sec", type=float, default=None, help="Timestamp (sec) for 3.0s solo Kasra drop")
    parser.add_argument("--replace-ai-percussion", action="store_true", help="Strip residual AI percussion before Latm")
    parser.add_argument("--no-synth-rhythm", action="store_true", help="Disable synthetic rhythm & Ahaat beds")
    parser.add_argument("--trim-end-sec", type=float, default=None, help="Trim input audio cleanly at timestamp (sec)")
    parser.add_argument("--fade-out-sec", type=float, default=0.0, help="Apply raised-cosine fade-out duration (sec)")
    parser.add_argument("--vintage-intro-sec", type=float, default=0.0, help="300-2800Hz vintage intro EQ duration (sec)")
    parser.add_argument("--vocal-stacking", action="store_true", help="Mono-safe Mid/Side Solo-vs-Choir vocal enhancer")
    parser.add_argument("--auto-trim-tail-loop", action="store_true", help="Auto-detect & trim trailing restart loops")
    parser.add_argument("--tame-lyria-harshness", action="store_true", help="Apply 2.4-3.8 kHz neural harshness tamer")
    parser.add_argument("--samples-dir", default=None, help="Optional directory of real WAV one-shots")
    parser.add_argument("--compile-lyrics", default=None, help="Compile natural clean Arabic lyrics for Lyria 4 & Makharij")
    parser.add_argument("--lint-poem", default=None, help="Run QC linter on poem text")
    parser.add_argument("--verify-history", default=None, help="Verify poem against Ahl al-Bayt historical narratives")
    parser.add_argument("--list-fingerprints", action="store_true", help="List all 19 Multi-Maqam Melodic Fingerprints")
    parser.add_argument("--select-fingerprint", default=None, help="Select melodic fingerprint key (or 'auto:<poem>')")
    parser.add_argument("--detect-artifacts", default=None, help="Run calibrated Piano & Pop-Snare forensic audit")
    parser.add_argument("--detect-tail-loop", default=None, help="Detect trailing restart loop & clean trim timestamp")
    parser.add_argument("--validate-abudhiyah", default=None, help="Validate 4-line Abudhiyah Jinas")
    parser.add_argument("--validate-zuhayri", default=None, help="Validate 7-line Zuhayri Mawal")
    parser.add_argument("--validate-darmi", default=None, help="Validate 2-hemistich Iraqi Popular Darmi couplet")
    parser.add_argument("--validate-mimar", default=None, help="Validate 4-line Iraqi Popular Mimar stanza")
    parser.add_argument("--validate-faizi", default=None, help="Validate 4-line/2-bayt Faizi elegiac stanza")
    parser.add_argument("--recommend-tor", default=None, help="Recommend Tor, BPM & Sound prompt")
    parser.add_argument("--stage-plan", default=None, choices=["iraqi", "bahrani", "iraqi_bahrani"], help="4-Stage progression")
    parser.add_argument("--export-constitution", action="store_true", help="Print canonical Hussaini Lyria 4 constitution")
    parser.add_argument(
        "--genre",
        default=None,
        choices=["latmiya", "nai", "tawashih", "ibtihalat", "muwashah", "nasheed", "jalwat", "mawlid", "zafah", "operetta"],
        help="Target sacred or celebratory genre",
    )
    parser.add_argument(
        "--latmiya-style",
        default="traditional_majlis",
        choices=["traditional_majlis", "modern_studio", "both"],
        help="Select Traditional Karbalaei Majlis or Contemporary Modern Studio Latmiya style",
    )
    parser.add_argument(
        "--mustahal-mode",
        default="auto",
        choices=["auto", "talqeen_jawab", "direct_chorus"],
        help="Mustahal opening mode for Latmiya Song Plans (auto -> talqeen_jawab for Arabic poems, or direct_chorus)",
    )
    parser.add_argument(
        "--style",
        default=None,
        choices=["traditional_majlis", "modern_studio"],
        help="Style alias for --remix-archive-vocal & Latmiya modes (overrides --latmiya-style when set)",
    )
    parser.add_argument(
        "--nasheed-style",
        default="accompanied",
        choices=["accompanied", "acapella"],
        help="Select Nasheed style: dignified accompanied or pure vocal harmonies acapella (default: accompanied)",
    )
    parser.add_argument(
        "--dialect",
        default="iraqi",
        choices=["iraqi", "bahrani", "qatifi", "iraqi_bahrani", "fusha"],
        help="Target dialect for genre packaging or lyric shaping",
    )
    parser.add_argument("--platform-target", default="streaming", choices=list(PLATFORM_LUFS_TARGETS.keys()), help="EBU R128 target")
    parser.add_argument("--check-orchestration", default=None, help="Check Quarter-Tone vs 12-TET compatibility")
    parser.add_argument("--audit-orthoepy", default=None, help="Pre-flight Fusha Shadda, Wasl-Alif & Qaf [q] audit")
    parser.add_argument(
        "--build-session-bootstrap",
        default=None,
        choices=["track_a", "track_a_modern", "track_b", "track_c"],
        help="Emit Mandatory Step-0 Gemini Producer MASTER_STATE Pre-Conditioning JSON",
    )
    parser.add_argument("--plan-staged-workflow", default=None, help="Plan 5-minute Lyria 4 staged word budget & workflow")
    parser.add_argument("--audit-iraqi-preflight", default=None, help="Audit Iraqi prosody, Raddada & G2P cluster traps")
    parser.add_argument("--audit-phonotactics", default=None, help="Audit & heal cross-word consonant collisions")
    parser.add_argument("--audit-makharij", default=None, help="Audit & heal Iraqi dialect & 0.65x Makharij precision traps")
    parser.add_argument("--audit-ground-truth", default=None, help="Genre-calibrated audio-driven ground-truth gate")
    parser.add_argument("--audit-six-pillars", default=None, help="Genre-calibrated 6-Pillar Hussaini Evaluation")
    parser.add_argument("--poem-text", default="", help="Optional poem text passed to --audit-six-pillars")
    parser.add_argument("--build-sacred-package", default=None, help="Build unified Flow Music & Lyria 4 genre package")
    parser.add_argument("--build-lyria4-song-plan", default=None, help="Compile <=28-line poem into 5-min Lyria 4 Song Plan")
    parser.add_argument("--export-lyria4-guide-stem", default=None, help="Export clean 48 kHz vocal-free genre-aware guide WAV")
    parser.add_argument("--maqam-modulation-guide", default=None, help="Inspect MaqamWorld-verified Ajnas, Ghammaz & modulation blueprint")
    parser.add_argument("--harvest-organic-percussion-kit", default=None, help="Harvest organic multi-velocity chest-latm/dammam 32-bit float one-shots via GPU Demucs")
    parser.add_argument("--guide-duration", type=float, default=24.0, help="Duration (sec) for --export-lyria4-guide-stem")
    parser.add_argument("--guide-mode", default="style_ref", choices=["style_ref", "timeline_lock"], help="Guide reference mode")
    parser.add_argument("--full-band-guide", action="store_true", help="Emit NC128 full-band 24-EDO Talqeen + stereo ensemble chest-latm Guide Stem")
    parser.add_argument("--build-melody-locked-choir", default=None, help="Build 18-voice (14 unison + 4 -12st Qarar octave) melody-locked Raddada congregation & clean lead (NC129)")
    parser.add_argument("--build-responsive-ahaat-sfx", default=None, help="Build live-tonic responsive breath-gap Maqam Ahaat, full-band stereo latm & Waqfa drop SFX (NC130)")
    parser.add_argument("--chorus-windows", default=None, help="Comma-separated START:END chorus/Jawab windows for --build-melody-locked-choir")
    parser.add_argument("--drop-times", default=None, help="Comma-separated section drop timestamps (sec) for --build-responsive-ahaat-sfx")
    parser.add_argument(
        "--plan-lyria4-edit",
        nargs=3,
        metavar=("INTERACTION_ID", "ACTION", "TARGET_OR_LYRIC"),
        default=None,
        help="Plan Lyria 4 Single-Stem Surgery, >=10s Lyric Inpaint, or 3-mode Outpainting",
    )
    parser.add_argument(
        "--estimate-lyria4-cost",
        nargs=2,
        type=int,
        metavar=("INITIAL_GENS", "EDIT_TURNS"),
        default=None,
        help="Compute pre-flight GATE 2 flat-rate cost ($0.10/turn on lyria-4)",
    )
    parser.add_argument("--diagnose-lyria-response", default=None, help="Diagnose Lyria 4 API JSON response")
    parser.add_argument("--extract-profile", default=None, help="Reverse-engineer reference WAV/MP3 profile")
    parser.add_argument("--audit-vocal-forward", default=None, help="Audit Vocal-Forward Sovereignty (Mid vs Side dB)")
    parser.add_argument("--explain-flowmusic", action="store_true", help="Print Google Flow Music & Lyria 4 mechanics")
    parser.add_argument("--audit-audio", default=None, help="Audit WAV loudness, True Peak, gaps & tail cutoff/loops")
    parser.add_argument("--export-soundcraft-session", default=None, help="Export SoundCraft (v0.21.0+) 48 kHz 4-bus session JSON & MCP batch")
    parser.add_argument("--soundcraft-output", default=None, help="Optional output path for --export-soundcraft-session JSON")
    parser.add_argument("--stems-dir", default=None, help="Optional directory of separated stems for --export-soundcraft-session")
    parser.add_argument("--execute-lyria4-pipeline", default=None, help="Execute end-to-end Lyria 4 v1beta pipeline with auto-healing loop")
    parser.add_argument("--lyria4-api-mode", default="interactions", choices=["interactions", "generate_content"], help="Lyria 4 API transport mode")
    parser.add_argument("--guide-stem-wav", default=None, help="Optional 48 kHz instrumental guide WAV for --execute-lyria4-pipeline")
    parser.add_argument("--max-heal-turns", type=int, default=2, help="Max auto-healing turns for --execute-lyria4-pipeline")
    parser.add_argument("--scratch-dir", default=None, help="Scratch directory for temporary outputs (default: ./scratch)")
    parser.add_argument("--pipeline-dry-run", action="store_true", help="Validate Step-0 & payloads without spending API calls")
    parser.add_argument("--render-microscope-065x", default=None, help="Render 0.65x FFmpeg phoneme microscope WAV into scratch/microscope")
    parser.add_argument("--extract-pitch-contour", default=None, help="Extract Parselmouth/librosa 24-EDO Maqam pitch contour")
    parser.add_argument("--extract-safe-guide", default=None, help="Isolate & delete vocals via Demucs GPU/CPU into Lyria 4 safe guide WAV")
    parser.add_argument("--allow-guide-fallback", action="store_true", help="Allow Mid/Side low-pass fallback if demucs is not installed")
    parser.add_argument("--export-timed-lyrics", default=None, help="Export Tashkeel SRT + FilmCraft JSON manifest synced to 48 kHz master")
    parser.add_argument("--render-lyric-preview", default=None, help="Render dark-canvas FFmpeg lyric preview MP4 synced to mastered WAV")
    parser.add_argument("--preview-output", default=None, help="Optional output MP4 path for --render-lyric-preview")
    parser.add_argument("--remix-archive-vocal", default=None, help="Isolate archive Radood vocal, extract 24-EDO/BPM & build 48 kHz remix + SoundCraft session")
    parser.add_argument("--mashup-atwar", nargs=2, metavar=("PART1_WAV", "PART2_WAV"), default=None, help="Connect two Atwar/poems smoothly with Maqam check, drone bridge & SoundCraft automation")
    parser.add_argument("--bridge-duration", type=float, default=4.0, help="Transition bridge duration in seconds for --mashup-atwar (default: 4.0)")
    parser.add_argument("--auto-pitch-align", action="store_true", help="Apply subtle <= +/-1.0 semitone pitch alignment on Part 2 in --mashup-atwar")
    parser.add_argument("--restore-outdoor-majlis", default=None, help="Restore outdoor Husseini procession audio (80 Hz HPF, PA horn taming, Vocal Rider)")
    parser.add_argument("--procession-type", default="latmiya", choices=["latmiya", "zanjeel", "shor", "shoor"], help="Outdoor procession profile for --restore-outdoor-majlis")
    parser.add_argument("--execute-soundcraft", default=None, help="Execute SoundCraft v0.21.0+ headless .scscript to save .scraft & bounce 32-bit float WAV")
    parser.add_argument("--bit-depth", default="32f", choices=["16", "24", "32f"], help="Output WAV bit depth for SoundCraft/LoopCraft/Surgical tools (default: 32f)")
    parser.add_argument("--build-loopcraft-rhythm", default=None, choices=sorted(HUSSAINI_LOOPCRAFT_PATTERNS.keys()), help="Build LoopCraft 96-PPQ .loopscript, .loopproj & 32-bit float rhythm WAV")
    parser.add_argument("--bars", type=int, default=8, help="Bar count for --build-loopcraft-rhythm (default: 8)")
    parser.add_argument("--include-transitions", action="store_true", help="Build 4-pattern LoopCraft arrangement (Mustahal, Verse, Fill+180ms Waqfa, Nazla Drop) (NC127)")
    parser.add_argument("--include-maqam-pad", action="store_true", help="Add filtered 24-EDO Maqam low pad to modern_studio LoopCraft output (suppressed in traditional_majlis) (NC127)")
    parser.add_argument("--probe-audio-toolchain", action="store_true", help="Probe local DAW, LoopCraft, GPU, Demucs & analysis toolchain readiness")
    parser.add_argument("--route-surgical-rescue", nargs="?", const="", default=None, help="Route acoustic/vocal defects across Flow Music vs SoundCraft vs LoopCraft vs Out-of-the-Box tools")
    parser.add_argument("--ear-defects-json", default=None, help="Optional JSON list (or path) of 0.65x ear defects for --route-surgical-rescue")
    parser.add_argument("--surgical-chorus-transplant", default=None, help="Precision NCC beat-phase splicer cloning clean Chorus anchor over canon-corrupted repeats")
    parser.add_argument("--anchor-window", nargs=2, type=float, metavar=("START_SEC", "END_SEC"), default=None, help="Clean anchor [start end] seconds for --surgical-chorus-transplant")
    parser.add_argument("--target-windows", default=None, help="Comma-separated START:END windows for --surgical-chorus-transplant (e.g. '86:120,191:228')")
    parser.add_argument("--surgical-interlude-attenuator", default=None, help="Sub-preserving spectral attenuator suppressing leaked melodic solos in non-vocal windows")
    parser.add_argument("--interlude-windows", default=None, help="Comma-separated START:END windows for --surgical-interlude-attenuator")
    parser.add_argument("--attenuation-db", type=float, default=-18.0, help="Mid/high attenuation dB for --surgical-interlude-attenuator (default: -18.0)")
    parser.add_argument("--separate-lead-choir", default=None, help="Phase-coherent STFT Wiener soft-mask splitting vocals WAV into radood_lead.wav & raddada_choir.wav (NC120)")
    parser.add_argument("--audit-sung-asr", default=None, help="Audit sung Arabic lyrics via faster-whisper for dropped lines, Makharij warnings & Outro hallucinations (NC118)")
    parser.add_argument("--export-cineflow-edl", default=None, help="Export CineFlow Profile-12 EDL, Remotion captions JSON & 6-Track OpenTimelineIO (.otio) (NC122)")
    parser.add_argument("--aspect-ratio", default="16:9", choices=["16:9", "9:16"], help="Aspect ratio for --export-cineflow-edl (default: 16:9)")
    return parser.parse_args(argv)


def _resolved_int_bpm(bpm_arg):
    """Convert optional float BPM CLI flag to integer or None."""
    if bpm_arg is None or float(bpm_arg) <= 0.0:
        return None
    return int(round(float(bpm_arg)))


def _dispatch_simple_payload(args, eff_bpm):
    """Dispatch stateless JSON/text inspection commands."""
    out = None
    if args.probe_audio_toolchain:
        out = probe_local_audio_toolchain()
    elif args.maqam_modulation_guide is not None:
        out = get_maqam_modulation_blueprint(args.maqam_modulation_guide)
    elif args.build_loopcraft_rhythm is not None:
        out = build_hussaini_loopcraft_project(
            pattern_style=args.build_loopcraft_rhythm,
            bpm=args.bpm,
            bars=args.bars,
            swing=args.swing if args.swing > 0.0 else None,
            output_dir=args.scratch_dir,
            bit_depth=args.bit_depth,
            samples_dir=args.samples_dir,
            include_transitions=args.include_transitions,
            include_maqam_pad=args.include_maqam_pad,
            maqam=args.maqam_drone,
        )
    elif args.estimate_lyria4_cost is not None:
        init_c, edit_c = args.estimate_lyria4_cost
        out = estimate_lyria4_production_cost(init_c, edit_c)
    elif args.diagnose_lyria_response is not None:
        raw_arg = args.diagnose_lyria_response
        if os.path.isfile(raw_arg):
            with open(raw_arg, "r", encoding="utf-8-sig") as fh_r:
                resp_obj = json.load(fh_r)
        else:
            resp_obj = json.loads(raw_arg.lstrip("\ufeff"))
        out = diagnose_lyria_api_response(resp_obj)
    elif args.export_lyria4_guide_stem is not None:
        if (args.genre or "latmiya") == "latmiya" and args.latmiya_style == "both":
            raise ValueError(
                "Specify --latmiya-style traditional_majlis or modern_studio for single-file guide stem export."
            )
        out = export_lyria4_instrumental_guide_stem(
            args.export_lyria4_guide_stem,
            maqam=args.maqam_drone,
            bpm=eff_bpm,
            duration_sec=args.guide_duration,
            guide_mode=args.guide_mode,
            genre=args.genre or "latmiya",
            style=args.latmiya_style,
            nasheed_style=args.nasheed_style,
            full_band_ensemble_guide=args.full_band_guide,
        )
    elif args.plan_lyria4_edit is not None:
        int_id, act_name, spec_str = args.plan_lyria4_edit
        s_sec, e_sec, sec_nm, old_l, new_l, t_stem = None, None, None, None, None, None
        if act_name == "lyric_inpaint" and ":" in spec_str:
            rng_p, _, lyr_p = spec_str.partition(":")
            if "@" in rng_p:
                sec_nm, _, rng_p = rng_p.partition("@")
            s_p, _, e_p = rng_p.partition("-")
            s_sec = float(s_p)
            e_sec = float(e_p) if e_p else s_sec + 12.0
            old_l, _, new_l = lyr_p.partition("->")
            if not new_l:
                new_l, old_l = old_l, None
        elif act_name.startswith("stem_"):
            t_stem = spec_str
        else:
            new_l = spec_str
        out = plan_lyria4_coproduction_edit(
            int_id,
            act_name,
            start_sec=s_sec,
            end_sec=e_sec,
            section_name=sec_nm,
            old_lyric=old_l,
            new_lyric=new_l,
            target_stem=t_stem,
            maqam=args.maqam_drone,
            bpm=eff_bpm,
        )
    elif args.export_constitution:
        out = load_constitution()
    elif args.explain_flowmusic:
        out = FLOWMUSIC_PLATFORM_MECHANICS
    elif args.list_fingerprints:
        out = {
            k: {
                "school": v["school"],
                "dialect": v["dialect"],
                "axis": v["axis"],
                "bpm": v["bpm"],
                "maqam_arc": v["maqam_arc"],
                "empirical_exp": v["empirical_exp"],
            }
            for k, v in MULTI_MAQAM_MELODIC_FINGERPRINT_LIBRARY.items()
        }
    elif args.select_fingerprint is not None:
        raw_fp = args.select_fingerprint
        out = (
            select_melodic_fingerprint(poem_text=raw_fp[5:])
            if raw_fp.startswith("auto:")
            else select_melodic_fingerprint(fingerprint_key=raw_fp)
        )
    elif args.stage_plan:
        out = build_four_stage_latmiya_plan(args.stage_plan, latmiya_style=args.latmiya_style)
    return out


def _dispatch_poetry_and_package(args, eff_bpm):
    """Dispatch poetry shaping, prosody validation, and Lyria 4 package builders."""
    out = None
    if args.compile_lyrics is not None:
        out = format_clean_lyrics_for_lyria4(
            args.compile_lyrics,
            dialect=args.dialect,
            target_bpm=float(eff_bpm) if eff_bpm else None,
        )
    elif args.lint_poem is not None:
        out = lint_poem(args.lint_poem.replace("\\n", "\n"))
    elif args.verify_history is not None:
        out = verify_historical_narratives(args.verify_history.replace("\\n", "\n"))
    elif args.validate_abudhiyah is not None:
        out = validate_abudhiyah_jinas(args.validate_abudhiyah)
    elif args.validate_zuhayri is not None:
        out = validate_zuhayri_mawal(args.validate_zuhayri)
    elif args.validate_darmi is not None:
        out = validate_darmi_couplet(args.validate_darmi)
    elif args.validate_mimar is not None:
        out = validate_mimar_stanza(args.validate_mimar)
    elif args.validate_faizi is not None:
        out = validate_faizi_stanza(args.validate_faizi)
    elif args.recommend_tor is not None:
        out = recommend_tor_and_rhythm_for_poem(args.recommend_tor)
    elif args.build_sacred_package is not None:
        out = build_omni_sacred_vocal_package(
            poem_text=args.build_sacred_package,
            genre=args.genre or "latmiya",
            dialect=args.dialect,
            maqam=args.maqam_drone,
            bpm=eff_bpm,
            latmiya_style=args.latmiya_style,
            nasheed_style=args.nasheed_style,
            mustahal_mode=args.mustahal_mode,
        )
    elif args.build_lyria4_song_plan is not None:
        out = build_lyria4_5min_full_song_plan(
            poem_text=args.build_lyria4_song_plan,
            dialect=args.dialect,
            maqam=args.maqam_drone,
            bpm=eff_bpm,
            latmiya_style=args.latmiya_style,
            genre=args.genre or "latmiya",
            nasheed_style=args.nasheed_style,
            mustahal_mode=args.mustahal_mode,
        )
    elif args.build_session_bootstrap is not None:
        out = build_session_bootstrap_json(
            track_mode=args.build_session_bootstrap,
            dialect=args.dialect,
            maqam=args.maqam_drone,
            bpm=eff_bpm,
            latmiya_style=args.latmiya_style,
            genre=args.genre or "latmiya",
            nasheed_style=args.nasheed_style,
        )
    elif args.plan_staged_workflow is not None:
        g_cur = args.genre or "latmiya"
        tm = (
            "track_a_modern"
            if (g_cur == "latmiya" and args.latmiya_style == "modern_studio")
            else (
                "track_b"
                if (g_cur == "operetta" or (g_cur == "nasheed" and args.nasheed_style == "accompanied"))
                else (
                    "track_c"
                    if g_cur in ("nai", "tawashih", "ibtihalat", "muwashah", "nasheed", "jalwat", "mawlid", "zafah")
                    else "track_a"
                )
            )
        )
        out = plan_staged_word_budget(poem_text=args.plan_staged_workflow, track_mode=tm, dialect=args.dialect)
    elif args.check_orchestration is not None:
        raw_chk = args.check_orchestration.strip()
        if ":" in raw_chk:
            mq_part, flag_part = raw_chk.split(":", 1)
            use_12 = flag_part.lower() in ("12tet", "chords", "piano", "true", "1")
        else:
            mq_part, use_12 = raw_chk, True
        out = validate_maqam_orchestration_compatibility(mq_part, uses_western_12tet_chords=use_12)
    elif args.audit_orthoepy is not None:
        out = audit_fusha_shadda_wasl_and_makharij(args.audit_orthoepy)
    elif args.audit_iraqi_preflight is not None:
        out = audit_iraqi_latmiya_preflight(args.audit_iraqi_preflight, target_bpm=args.bpm)
    elif args.audit_phonotactics is not None:
        out = audit_arabic_singing_phonotactics(args.audit_phonotactics, auto_heal=True)
    elif args.audit_makharij is not None:
        out = audit_iraqi_makharij_and_dialect(args.audit_makharij, auto_heal=True)
    elif args.export_timed_lyrics is not None:
        out = export_timed_lyrics_manifest(
            poem_text=args.export_timed_lyrics,
            mastered_wav_path=args.input,
            dialect=args.dialect,
            bpm=args.bpm,
            output_dir=args.scratch_dir,
        )
    elif args.execute_lyria4_pipeline is not None:
        raw_p = args.execute_lyria4_pipeline
        poem_src = Path(raw_p).read_text(encoding="utf-8") if os.path.isfile(raw_p) else raw_p.replace("\\n", "\n")
        out = execute_lyria4_end_to_end_pipeline(
            poem_text=poem_src,
            genre=args.genre or "latmiya",
            latmiya_style=args.latmiya_style,
            nasheed_style=args.nasheed_style,
            dialect=args.dialect,
            maqam=args.maqam_drone,
            bpm=eff_bpm,
            api_mode=args.lyria4_api_mode,
            guide_stem_wav_path=args.guide_stem_wav,
            scratch_dir=args.scratch_dir,
            max_heal_turns=args.max_heal_turns,
            dry_run=args.pipeline_dry_run,
        )
    return out


def _dispatch_audio_and_dsp(args, eff_bpm):
    """Dispatch audio forensics, genre prompt preview, DSP mastering & default bootstrap."""
    out = None
    if args.detect_artifacts is not None:
        out = detect_piano_and_pop_snare_transients(args.detect_artifacts)
    elif args.detect_tail_loop is not None:
        out = detect_extend_restart_loop(args.detect_tail_loop)
    elif args.audit_ground_truth is not None:
        out = audit_latmiya_audio_ground_truth(
            args.audit_ground_truth,
            expected_maqam=args.maqam_drone,
            target_bpm=args.bpm,
            genre=args.genre or "latmiya",
            style=args.latmiya_style,
            nasheed_style=args.nasheed_style,
        )
    elif args.audit_six_pillars is not None:
        out = evaluate_six_pillars_hussaini_work(
            args.audit_six_pillars,
            poem_text=args.poem_text,
            genre=args.genre or "latmiya",
            style=args.latmiya_style,
            nasheed_style=args.nasheed_style,
            expected_maqam=args.maqam_drone,
            target_bpm=args.bpm,
            microscope_output_dir=args.scratch_dir,
            platform_target=args.platform_target,
            stems_dir=args.stems_dir,
        )
    elif args.build_melody_locked_choir is not None:
        c_wins = None
        if args.chorus_windows:
            c_wins = [
                (float(p.split(":", 1)[0]), float(p.split(":", 1)[1]))
                for p in args.chorus_windows.split(",")
                if ":" in p
            ]
        out = build_melody_locked_raddada_congregation(
            lead_wav_path=args.build_melody_locked_choir,
            output_dir=args.scratch_dir,
            chorus_windows_sec=c_wins,
            bit_depth=args.bit_depth,
        )
    elif args.build_responsive_ahaat_sfx is not None:
        d_times = [float(x.strip()) for x in args.drop_times.split(",") if x.strip()] if args.drop_times else None
        out = build_tonic_locked_responsive_ahaat_and_sfx(
            lead_wav_path=args.build_responsive_ahaat_sfx,
            maqam=args.maqam_drone,
            bpm=args.bpm or 60.0,
            output_dir=args.scratch_dir,
            section_drop_times_sec=d_times,
            bit_depth=args.bit_depth,
        )
    elif args.extract_profile is not None:
        out = extract_reference_audio_profile(args.extract_profile)
    elif args.audit_vocal_forward is not None:
        out = measure_vocal_forward_waqar_balance(args.audit_vocal_forward)
    elif args.audit_audio is not None:
        out = audit_rendered_audio(args.audit_audio, platform_target=args.platform_target)
    elif args.export_soundcraft_session is not None:
        out = export_soundcraft_session(
            mastered_wav_path=args.export_soundcraft_session,
            genre=args.genre or "latmiya",
            latmiya_style=args.latmiya_style,
            nasheed_style=args.nasheed_style,
            platform_target=args.platform_target,
            stems_dir=args.stems_dir,
            output_session_path=args.soundcraft_output,
            bit_depth=args.bit_depth,
        )
    elif args.execute_soundcraft is not None:
        out = execute_soundcraft_session(
            mastered_wav_path=args.execute_soundcraft,
            genre=args.genre or "latmiya",
            latmiya_style=args.latmiya_style,
            nasheed_style=args.nasheed_style,
            platform_target=args.platform_target,
            stems_dir=args.stems_dir,
            output_dir=args.scratch_dir,
            bit_depth=args.bit_depth,
        )
    elif args.route_surgical_rescue is not None:
        six_rep = None
        if os.path.isfile(args.route_surgical_rescue):
            if args.route_surgical_rescue.lower().endswith(".json"):
                six_rep = json.loads(Path(args.route_surgical_rescue).read_text(encoding="utf-8-sig"))
            else:
                six_rep = evaluate_six_pillars_hussaini_work(
                    args.route_surgical_rescue,
                    poem_text=args.poem_text or "",
                    genre=args.genre or "latmiya",
                    style=args.latmiya_style if args.latmiya_style != "both" else "modern_studio",
                    nasheed_style=args.nasheed_style,
                    expected_maqam=args.maqam_drone,
                    target_bpm=args.bpm,
                    auto_microscope_065x=False,
                )
        ear_list = []
        if args.ear_defects_json:
            ear_list = (
                json.loads(Path(args.ear_defects_json).read_text(encoding="utf-8-sig"))
                if os.path.isfile(args.ear_defects_json)
                else json.loads(args.ear_defects_json.lstrip("\ufeff"))
            )
        out = route_surgical_rescue_plan(
            six_pillar_report=six_rep,
            ear_defects=ear_list,
            maqam=args.maqam_drone,
            bpm=eff_bpm or 58,
        )
    elif args.surgical_chorus_transplant is not None:
        if not args.anchor_window or not args.target_windows or not args.output:
            raise ValueError("--surgical-chorus-transplant requires --anchor-window START END, --target-windows, and --output.")
        t_wins = [
            (float(p.split(":", 1)[0]), float(p.split(":", 1)[1]))
            for p in args.target_windows.split(",")
            if ":" in p
        ]
        out = transplant_clean_chorus_anchor(
            wav_path=args.surgical_chorus_transplant,
            output_wav_path=args.output,
            anchor_start_sec=args.anchor_window[0],
            anchor_end_sec=args.anchor_window[1],
            target_windows=t_wins,
            bit_depth=args.bit_depth,
        )
    elif args.surgical_interlude_attenuator is not None:
        if not args.interlude_windows or not args.output:
            raise ValueError("--surgical-interlude-attenuator requires --interlude-windows and --output.")
        i_wins = [
            (float(p.split(":", 1)[0]), float(p.split(":", 1)[1]))
            for p in args.interlude_windows.split(",")
            if ":" in p
        ]
        out = attenuate_unwanted_melodic_interlude(
            wav_path=args.surgical_interlude_attenuator,
            output_wav_path=args.output,
            windows=i_wins,
            attenuation_db=args.attenuation_db,
            bit_depth=args.bit_depth,
        )
    elif args.render_microscope_065x is not None:
        out = render_phoneme_microscope_065x(args.render_microscope_065x, output_dir=args.scratch_dir)
    elif args.extract_pitch_contour is not None:
        out = extract_24edo_maqam_pitch_contour(args.extract_pitch_contour, expected_maqam=args.maqam_drone)
    elif args.harvest_organic_percussion_kit is not None:
        out = harvest_organic_percussion_kit(
            reference_audio_path=args.harvest_organic_percussion_kit,
            output_dir=args.scratch_dir,
            allow_spectral_fallback=True,
        )
    elif args.extract_safe_guide is not None:
        out = extract_safe_instrumental_guide(
            args.extract_safe_guide,
            output_wav_path=args.output,
            scratch_dir=args.scratch_dir,
            allow_spectral_fallback=args.allow_guide_fallback,
        )
    elif args.separate_lead_choir is not None:
        out = separate_lead_radood_and_raddada_choir(
            vocals_wav_path=args.separate_lead_choir,
            output_dir=args.scratch_dir,
            bit_depth=args.bit_depth,
        )
    elif args.audit_sung_asr is not None:
        v_stem = None
        if args.stems_dir and os.path.isdir(args.stems_dir):
            for cand in ("radood_lead.wav", "vocals.wav"):
                c_p = Path(args.stems_dir) / cand
                if c_p.is_file():
                    v_stem = str(c_p.resolve())
                    break
        out = audit_sung_lyrics_asr_and_makharij(
            wav_path=args.audit_sung_asr,
            poem_text=args.poem_text,
            vocals_stem_path=v_stem,
            dialect=args.dialect,
        )
    elif args.export_cineflow_edl is not None:
        out = export_cineflow_and_remotion_timeline(
            mastered_wav_path=args.export_cineflow_edl,
            poem_text=args.poem_text,
            dialect=args.dialect,
            bpm=args.bpm,
            genre=args.genre or "latmiya",
            latmiya_style=args.latmiya_style if args.latmiya_style != "both" else "modern_studio",
            aspect_ratio=args.aspect_ratio,
            stems_dir=args.stems_dir,
            output_dir=args.scratch_dir,
        )
    elif args.render_lyric_preview is not None:
        out = render_lyric_preview_video(
            mastered_wav_path=args.render_lyric_preview,
            poem_text=args.poem_text,
            output_mp4_path=args.preview_output,
            dialect=args.dialect,
            bpm=args.bpm,
        )
    elif args.remix_archive_vocal is not None:
        eff_style = args.style or (args.latmiya_style if args.latmiya_style != "both" else "modern_studio")
        eff_mq = None if args.maqam_drone == "auto" else args.maqam_drone
        out = remix_archive_radood_vocal(
            archive_input_path=args.remix_archive_vocal,
            output_wav_path=args.output,
            maqam=eff_mq,
            style=eff_style,
            bpm=args.bpm,
            scratch_dir=args.scratch_dir,
            allow_spectral_fallback=True,
        )
    elif args.mashup_atwar is not None:
        p1_wav, p2_wav = args.mashup_atwar
        out = mashup_two_atwar_tracks(
            part1_wav_path=p1_wav,
            part2_wav_path=p2_wav,
            output_wav_path=args.output,
            bridge_duration_sec=args.bridge_duration,
            auto_pitch_align=args.auto_pitch_align,
            scratch_dir=args.scratch_dir,
        )
    elif args.restore_outdoor_majlis is not None:
        out = restore_outdoor_majlis_recording(
            outdoor_raw_path=args.restore_outdoor_majlis,
            output_wav_path=args.output,
            procession_type=args.procession_type,
            scratch_dir=args.scratch_dir,
            allow_spectral_fallback=True,
        )
    elif args.input and args.output:
        out = process_audio_file(
            args.input,
            args.output,
            mode=args.mode,
            bpm=args.bpm,
            maqam_drone=args.maqam_drone,
            swing=args.swing,
            foley=args.foley,
            audio_drop_sec=args.audio_drop_sec,
            replace_ai_percussion=args.replace_ai_percussion,
            samples_dir=args.samples_dir,
            trim_end_sec=args.trim_end_sec,
            fade_out_sec=args.fade_out_sec,
            no_synth_rhythm=args.no_synth_rhythm,
            vintage_intro_sec=args.vintage_intro_sec,
            vocal_stacking=args.vocal_stacking,
            auto_trim_tail_loop=args.auto_trim_tail_loop,
            platform_target=args.platform_target,
            tame_lyria_harshness=args.tame_lyria_harshness,
        )
    elif args.genre is not None:
        out = build_lyria4_arabic_positive_prompts(
            genre=args.genre,
            dialect=args.dialect,
            maqam=args.maqam_drone,
            bpm=eff_bpm,
            latmiya_style=args.latmiya_style,
            nasheed_style=args.nasheed_style,
        )
    else:
        out = build_session_bootstrap(
            dialect=args.dialect,
            maqam=args.maqam_drone,
            bpm=eff_bpm,
            latmiya_style=args.latmiya_style,
            genre="latmiya",
            nasheed_style=args.nasheed_style,
        )
    return out


def main(argv=None):
    """Unified CLI entrypoint for Hussaini Production Studio (Lyria 4-First)."""
    args = parse_args(argv)
    eff_bpm = _resolved_int_bpm(args.bpm)

    payload = _dispatch_simple_payload(args, eff_bpm)
    if payload is None:
        payload = _dispatch_poetry_and_package(args, eff_bpm)
    if payload is None:
        payload = _dispatch_audio_and_dsp(args, eff_bpm)
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


__all__ = [
    "BAHRANI_MARKERS", "BAHRANI_WORD_SHAPING_MAP", "BANNED_LYRIA_INSTRUMENT_KEYWORDS", "BANNED_POP_LAHWI_TOKENS",
    "COLLOQUIAL_PHRASE_MAP", "COLLOQUIAL_TANWEEN_MAP", "COMMON_CORPUS_LEXICON",
    "COMMON_JINS_GRAPH", "DAAD_DHAA_SPELLING_FIX_MAP", "DEFAULT_ORGANIC_KIT_DIR",
    "DEFAULT_SOUNDCRAFT_MCP_CONFIG", "DEMONSTRATIVE_HAL_BAHRANI_MAP",
    "DEMONSTRATIVE_HAL_IRAQI_MAP", "DIALECTAL_DIPHTHONG_AND_VOWEL_MAP", "FIVE_BAND_SPECTRAL_OCCUPANCY",
    "FLOWMUSIC_CUSTOM_INSTRUCTIONS_CELEBRATORY", "FLOWMUSIC_CUSTOM_INSTRUCTIONS_MODERN_STUDIO",
    "FLOWMUSIC_CUSTOM_INSTRUCTIONS_NAI_RUBATO", "FLOWMUSIC_CUSTOM_INSTRUCTIONS_NASHEED_ACAPELLA",
    "FLOWMUSIC_CUSTOM_INSTRUCTIONS_NASHEED_ACCOMPANIED", "FLOWMUSIC_CUSTOM_INSTRUCTIONS_PURE_VOCAL_LOCK",
    "FLOWMUSIC_CUSTOM_INSTRUCTIONS_TAWASHIH_FUSHA", "FLOWMUSIC_PLATFORM_MECHANICS",
    "FORBIDDEN_LYRIA4_API_PARAMS", "FUSHA_DIALECT_CLASH_TOKENS",
    "FUSHA_MARKERS", "FUSHA_MIDLINE_TANWEEN_MAP", "GENRE_DSP_CALIBRATION_PROFILES",
    "HAS_FASTER_WHISPER", "HAS_TORCHAUDIO_MMS_FA",
    "HUSSAINI_LOOPCRAFT_PATTERNS", "HUSSEINI_4LAYER_ONTOLOGY", "HUSSEINI_PROSODIC_RHYTHM_MATRIX",
    "HYBRID_WORD_SHAPING_MAP", "IRAQI_MARKERS", "IRAQI_WORD_SHAPING_MAP",
    "KAF_FATHA_TO_GAF_LEXICON", "LOOPCRAFT_PPQ", "LOOPCRAFT_ROOT_KEY", "LOOPCRAFT_STEP_TICKS", "LOOPCRAFT_WAQFA_VACUUM_MS",
    "LYRIA4_API_REVISION", "LYRIA4_API_VERSION",
    "LYRIA4_COPRODUCTION_ARCHITECTURE", "LYRIA4_GENERATE_CONTENT_ENDPOINT", "LYRIA4_INTERACTIONS_ENDPOINT",
    "LYRIA4_MAX_AUDIO_REF_SEC", "LYRIA4_MIN_AUDIO_REF_SEC", "LYRIA4_MIN_TIMEOUT_MS",
    "LYRIA4_MIN_TIMEOUT_SEC", "LYRIA4_MODEL_ID", "MAQAM_AJNAS_AND_MODULATION_GRAPH", "MAQAM_FREQS",
    "MAQAM_LYRIA4_ADHERENCE_MATRIX", "MASTERWORK_DIRECTION_BLUEPRINTS", "MODERN_LATMIYA_FOUR_AXES",
    "MULTI_MAQAM_MELODIC_FINGERPRINT_LIBRARY", "NON_SPLIT_PARTICLES", "ORCHESTRAL_12TET_SAFE_MAQAMS",
    "ORCHESTRAL_SIX_FAMILIES_WAQAR", "PLATFORM_LUFS_TARGETS", "POETIC_METERS_CATALOG",
    "QARID_AND_POPULAR_ATWAR", "QATIFI_MARKERS", "QATIFI_WORD_SHAPING_MAP",
    "QUALITY_FIRST_STUDIO_DECISION_MATRIX",
    "QUARTER_TONE_EASTERN_MAQAMS", "SACRED_AND_CELEBRATORY_ARTS_TAXONOMY",
    "SIX_PILLAR_HUSSAINI_EVALUATION_RUBRIC", "SKILL_VERSION",
    "SOUNDCRAFT_BUILTIN_PLUGIN_MAP", "SOUNDCRAFT_DEFAULT_CONFIG_PATH",
    "SOUNDCRAFT_FALLBACK_ASSET_CONFIG_PATH", "SOUNDCRAFT_FOUR_BUSES", "SOUNDCRAFT_FOUR_SPATIAL_REVERBS",
    "SOUNDCRAFT_MIN_VERSION", "SUPPORTED_DSP_MODES", "SURGICAL_RESCUE_DECISION_MATRIX",
    "WAQAR_AND_MODERNIZATION_LAWS", "WORD_INITIAL_SUKUN_REPAIR_MAP", "WORD_SEPARATION_MAP",
    "align_lyrics_to_audio_acoustically",
    "analyze_multi_meter_muwashah_structure", "apply_arabic_deesser", "apply_dramatic_audio_drop",
    "apply_dynacord_echo", "apply_eight_stage_husseini_mix_chain", "apply_husseiniya_reverb",
    "apply_lyria_harshness_tamer_2_4khz",
    "apply_master_glue_compressor", "apply_mid_side_reverb_clarity", "apply_mid_side_vocal_stacking_enhancer",
    "apply_noise_print_restoration", "apply_optical_vocal_compressor", "apply_track01_dammam_eq",
    "apply_vintage_telephone_intro_fx", "apply_vocal_eq", "assert_zero_arabic_presentation_forms",
    "attenuate_unwanted_melodic_interlude",
    "audit_arabic_singing_phonotactics",
    "audit_fusha_shadda_wasl_and_makharij", "audit_husseini_latm_choir_and_ahaat_authenticity",
    "audit_iraqi_latmiya_preflight", "audit_iraqi_makharij_and_dialect",
    "audit_latmiya_audio_ground_truth", "audit_rendered_audio",
    "audit_single_pass_poem_overload", "audit_sung_lyrics_asr_and_makharij", "audit_syllable_density", "build_four_stage_latmiya_plan",
    "build_hussaini_loopcraft_project",
    "build_lyria4_5min_full_song_plan", "build_lyria4_arabic_positive_prompts", "build_lyria4_dual_api_payloads",
    "build_lyria4_song_plan", "build_mashup_transition_automation",
    "build_melody_locked_raddada_congregation",
    "build_multi_tor_melodic_bridge",
    "build_omni_sacred_vocal_package", "build_rhythm_bed", "build_sacred_package",
    "build_session_bootstrap", "build_session_bootstrap_json", "build_soundcraft_bus_automation",
    "build_tonic_locked_responsive_ahaat_and_sfx",
    "build_vocal_pulse_locked_chest_latm", "build_wav_bytes_duration_check", "butter_filter",
    "call_lyria4_generate_content_api", "call_lyria4_interactions_api", "classify_section_tag",
    "compute_mono_compatibility", "compute_smart_sidechain_ducking", "compute_strict_production_score",
    "compute_tempo_synced_delay_ms", "compute_vocal_sidechain_ducking_points", "count_arabic_syllables", "de_cliticize_and_separate_words",
    "derive_auto_healing_plan_from_audit", "detect_and_shape_dialect",
    "detect_extend_restart_loop", "detect_live_cadence_tonic_hz", "detect_piano_and_pop_snare_transients", "detect_sustained_synth_pad_and_rush",
    "detect_vocal_onset_offset_samples", "diagnose_lyria_api_response",
    "discover_loopcraft_cli", "discover_soundcraft_cli",
    "estimate_lyria4_production_cost", "estimate_singer_tonic_root_hz", "evaluate_six_pillars_hussaini_work",
    "execute_lyria4_end_to_end_pipeline", "execute_soundcraft_session", "export_cineflow_and_remotion_timeline",
    "export_lyria4_instrumental_guide_stem",
    "export_mashup_soundcraft_session", "export_soundcraft_session", "export_timed_lyrics_manifest", "extract_24edo_maqam_pitch_contour",
    "extract_reference_audio_profile", "extract_safe_instrumental_guide", "extract_wav_from_lyria4_response",
    "find_banned_lyria_instrument_keywords", "format_ashouri_interactive_ahaat", "format_bahrani_antiphonal_faujain",
    "format_clean_lyrics_for_lyria4", "format_kasra_three_vertical_lines", "get_flowmusic_custom_instructions",
    "get_maqam_modulation_blueprint",
    "get_skill_version", "harvest_organic_percussion_kit", "heal_nc21_short_clause_pauses", "lint_poem",
    "load_arabic_dialect_lexicons", "load_constitution", "load_dotenv_if_present", "load_session_state",
    "load_soundcraft_mcp_config", "log_generation_session", "main",
    "mashup_two_atwar_tracks", "master_lyria_studio_latmiya", "measure_ebu_r128_loudness",
    "measure_husseini_dramatic_and_spectral_authenticity", "measure_vocal_forward_waqar_balance",
    "measure_vocal_stability_and_throat_quality", "normalize_arabic_for_sung_alignment",
    "normalize_daad_dhaa_homographs", "normalize_demonstrative_hal",
    "normalize_iraqi_orthographic_gaf", "normalize_lufs_and_true_peak", "parse_args",
    "plan_lyria4_coproduction_edit", "plan_lyria4_edit", "plan_poem_extend_stages",
    "plan_staged_word_budget", "probe_local_audio_toolchain", "process_audio_file", "read_wav_any_depth",
    "recommend_tor_and_rhythm_for_poem", "reinforce_husseiniya_chest_latm",
    "remix_archive_radood_vocal", "render_lyric_preview_video",
    "render_phoneme_microscope_065x", "repair_word_initial_sukun_and_diphthongs",
    "resolve_dialectal_and_prosodic_tanween", "resolve_genre_calibration_key", "resolve_husseini_rhythm_matrix",
    "restore_outdoor_majlis_recording", "route_quality_first_studio_plan", "route_surgical_rescue_plan", "sanitize_poem_decorations", "save_session_state",
    "segment_arabic_prosodic_syllables", "select_melodic_fingerprint", "separate_lead_radood_and_raddada_choir",
    "shape_token_morphologically",
    "shape_unseen_corpus_tokens", "shape_words_by_boundary", "split_long_lines_for_steady_pacing",
    "strip_ai_percussion_from_vocal", "suppress_whip_snap_transients", "synthesize_ahaat_drone",
    "synthesize_contextual_foley", "synthesize_ensemble_husseini_percussion_kit",
    "synthesize_percussion_hit", "synthesize_vocal_synth_strings_pad",
    "tape_saturate", "transplant_clean_chorus_anchor", "validate_abudhiyah_jinas", "validate_darmi_couplet",
    "validate_faizi_stanza", "validate_instrumental_audio_reference", "validate_lyria4_request_payload",
    "validate_maqam_orchestration_compatibility", "validate_mimar_stanza", "validate_spectral_occupancy",
    "validate_stage1_iso_syllabic_lock", "validate_zuhayri_mawal", "verify_historical_narratives",
]


if __name__ == "__main__":
    raise SystemExit(main())
