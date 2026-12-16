#!/usr/bin/env python3
# pylint: disable=wrong-import-position,too-many-lines,no-member,too-few-public-methods
"""Comprehensive Unit & Integration Test Suite for Hussaini Production Studio (V77.0 OMNI-ARCHITECT)."""

import ast
import collections
import json
import os
import re
import struct
import sys
import wave

import numpy as np

try:
    from scipy.io import wavfile
except ImportError:  # pragma: no cover - pure-NumPy WAV writer fallback
    class _WavfileFallback:
        """Pure-Python/NumPy RIFF WAV writer matching scipy.io.wavfile.write."""

        @staticmethod
        def write(filename, rate, data):
            """Write uint8, int16, or float32 mono/stereo array to RIFF WAV."""
            arr = np.asarray(data)
            chans = 1 if arr.ndim == 1 else int(arr.shape[1])
            if arr.dtype == np.float32:
                raw = arr.astype("<f4").tobytes()
                fmt_chunk = struct.pack(
                    "<HHIIHH", 3, chans, int(rate), int(rate) * chans * 4, chans * 4, 32
                )
                riff_sz = 36 + len(raw)
                with open(filename, "wb") as fh:
                    fh.write(
                        b"RIFF"
                        + struct.pack("<I", riff_sz)
                        + b"WAVEfmt "
                        + struct.pack("<I", 16)
                        + fmt_chunk
                    )
                    fh.write(b"data" + struct.pack("<I", len(raw)) + raw)
                return
            sampwidth = 1 if arr.dtype == np.uint8 else 2
            payload = arr.tobytes() if sampwidth == 1 else arr.astype("<i2").tobytes()
            with wave.open(str(filename), "wb") as wf:
                wf.setnchannels(chans)
                wf.setsampwidth(sampwidth)
                wf.setframerate(int(rate))
                wf.writeframes(payload)

    wavfile = _WavfileFallback()

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCRIPTS_DIR = os.path.join(ROOT_DIR, "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import hussaini_dsp_montage as hds  # noqa: E402


def test_single_source_version_and_v50_architecture():
    """Verify V77.0 OMNI-ARCHITECT version lock, SKILL.md router budget, JSON constitution, and Module 90."""
    assert hds.SKILL_VERSION == "V77.0 OMNI-ARCHITECT"
    skill_md = os.path.join(ROOT_DIR, "SKILL.md")
    assert os.path.isfile(skill_md)
    assert os.path.getsize(skill_md) <= 10500

    cancelled_legacy_files = (
        os.path.join(ROOT_DIR, "references", "hussaini_os_v48_5_constitution.json"),
        os.path.join(ROOT_DIR, "scripts", "hussaini_omni_v50_extensions.py"),
        os.path.join(ROOT_DIR, "references", "modules", "module_49_arud_bitmask_and_25_poetic_meters.md"),
        os.path.join(ROOT_DIR, "references", "modules", "module_50_melody_composition_and_24edo_guide_synth.md"),
        os.path.join(ROOT_DIR, "references", "modules", "module_51_6dialects_g2p_and_25_atwar_encyclopedia.md"),
        os.path.join(ROOT_DIR, "references", "modules", "module_52_pro_dsp_dynamic_ahaat_and_multi_ai_router.md"),
    )
    for obsolete_path in cancelled_legacy_files:
        assert not os.path.exists(obsolete_path)

    v50_module_doc = os.path.join(
        ROOT_DIR,
        "references",
        "modules",
        "module_54_to_65_v50_super_algorithm_and_175_corpus.md",
    )
    v51_module_doc = os.path.join(
        ROOT_DIR,
        "references",
        "modules",
        "module_66_v51_field_evaluation_consultation_and_style_taxonomy.md",
    )
    v52_module_doc = os.path.join(
        ROOT_DIR,
        "references",
        "modules",
        "module_67_v52_pure_vocal_dsp_corpus_phonetics_and_history.md",
    )
    v53_module_doc = os.path.join(
        ROOT_DIR,
        "references",
        "modules",
        "module_68_v53_dual_corpus_flow_bahrani_iraqi_mastery.md",
    )
    v54_module_doc = os.path.join(
        ROOT_DIR,
        "references",
        "modules",
        "module_69_v54_175_mp3_acoustic_lab_24edo_and_studio_dsp.md",
    )
    v55_module_doc = os.path.join(
        ROOT_DIR,
        "references",
        "modules",
        "module_70_v55_tabaa_al_bashar_7exp_lab_5stage_router_and_3poem_benchmark.md",
    )
    v56_module_doc = os.path.join(
        ROOT_DIR,
        "references",
        "modules",
        "module_71_v56_four_axes_modern_latmiya_pulse_locked_dsp_and_multi_method_lab.md",
    )
    v57_module_doc = os.path.join(
        ROOT_DIR,
        "references",
        "modules",
        "module_72_v57_clean_lyria35_orthography_ch_digraph_and_20s_chunk_audit.md",
    )
    v58_module_doc = os.path.join(
        ROOT_DIR,
        "references",
        "modules",
        "module_73_v58_muwashah_multi_meter_combined_json_and_masterwork_direction.md",
    )
    v60_module_doc = os.path.join(
        ROOT_DIR,
        "references",
        "modules",
        "module_74_v60_multi_maqam_diversity_nc27c_inpainting_and_spectral_forensics.md",
    )
    v61_module_doc = os.path.join(
        ROOT_DIR,
        "references",
        "modules",
        "module_75_v61_architecture_qatifi_dialect_jalwat_and_classical_muwashah.md",
    )
    v62_module_doc = os.path.join(
        ROOT_DIR,
        "references",
        "modules",
        "module_76_v62_waqar_fiqh_orchestral_six_families_qarid_atwar_and_multi_platform_lufs.md",
    )
    v63_module_doc = os.path.join(
        ROOT_DIR,
        "references",
        "modules",
        "module_77_v63_flow_music_two_layer_json_5band_spectrum_and_hybrid_stem_mastering.md",
    )
    v64_module_doc = os.path.join(
        ROOT_DIR,
        "references",
        "modules",
        "module_78_v64_iraqi_ground_truth_cadence_maqam_orthoepy_and_exp36_repair.md",
    )
    v65_module_doc = os.path.join(
        ROOT_DIR,
        "references",
        "modules",
        "module_79_v65_six_pillar_evaluation_preconditioning_json_restoration_and_vocal_stability.md",
    )
    v66_module_doc = os.path.join(
        ROOT_DIR,
        "references",
        "modules",
        "module_80_v66_iraqi_makharij_precision_chest_latm_and_stereo_studio_mastering.md",
    )
    v67_module_doc = os.path.join(
        ROOT_DIR,
        "references",
        "modules",
        "module_81_v67_postmortem_retraction_anti_inversion_axis1_sovereignty_and_word_final_vowel_ban.md",
    )
    v68_module_doc = os.path.join(
        ROOT_DIR,
        "references",
        "modules",
        "module_82_v68_round4_postmortem_medial_kasra_ban_vocal_forward_waqar_and_zafah_taxonomy.md",
    )
    v69_module_doc = os.path.join(
        ROOT_DIR,
        "references",
        "modules",
        "module_83_v69_round5_flowmusic_mechanics_prefix_glottal_and_anti_gibberish_outro.md",
    )
    v70_module_doc = os.path.join(
        ROOT_DIR,
        "references",
        "modules",
        "module_84_v70_official_lyria35_structure_fusha_firewall_and_four_sacred_arts_engine.md",
    )
    v71_module_doc = os.path.join(
        ROOT_DIR,
        "references",
        "modules",
        "module_85_v71_round7_medial_gemination_ban_zero_inversion_and_kasra_wannah_mastery.md",
    )
    v72_module_doc = os.path.join(
        ROOT_DIR,
        "references",
        "modules",
        "module_86_v72_round8_regression_cure_hybrid_acapella_c1_anchors_phonotactics_and_3min_4x4_architecture.md",
    )
    v73_module_doc = os.path.join(
        ROOT_DIR,
        "references",
        "modules",
        "module_87_v73_round9_makharij_precision_modern_studio_latmiya_and_creative_melodic_freedom.md",
    )
    assert os.path.isfile(v50_module_doc)
    assert os.path.isfile(v51_module_doc)
    assert os.path.isfile(v52_module_doc)
    assert os.path.isfile(v53_module_doc)
    assert os.path.isfile(v54_module_doc)
    assert os.path.isfile(v55_module_doc)
    assert os.path.isfile(v56_module_doc)
    assert os.path.isfile(v57_module_doc)
    assert os.path.isfile(v58_module_doc)
    assert os.path.isfile(v60_module_doc)
    assert os.path.isfile(v61_module_doc)
    assert os.path.isfile(v62_module_doc)
    assert os.path.isfile(v63_module_doc)
    assert os.path.isfile(v64_module_doc)
    assert os.path.isfile(v65_module_doc)
    assert os.path.isfile(v66_module_doc)
    assert os.path.isfile(v67_module_doc)
    assert os.path.isfile(v68_module_doc)
    assert os.path.isfile(v69_module_doc)
    assert os.path.isfile(v70_module_doc)
    assert os.path.isfile(v71_module_doc)
    assert os.path.isfile(v72_module_doc)
    assert os.path.isfile(v73_module_doc)

    constitution = hds.load_v50_0_constitution()
    assert (
        constitution["protocol_metadata"]["protocol_name"]
        == "Hussaini_Production_Studio_OS_V50_0_OMNI_ARCHITECT"
    )
    assert constitution["protocol_metadata"]["skill_version"] == "V77.0 OMNI-ARCHITECT"
    assert len(constitution["5_master_sound_prompts_library_modules_36_44_46_48_52"]) == 25
    assert len(hds.MASTER_SOUND_PROMPTS_V50) == 25
    assert len(constitution["8_v50_empirical_175_corpus_and_9_schools_modules_54_65"]["unified_9_schools_architecture"]) == 9
    assert len(hds.SUPPORTED_DSP_MODES) == 21
    assert "vocal_pure_master" in hds.SUPPORTED_DSP_MODES
    assert "karbalaei_studio_master" in hds.SUPPORTED_DSP_MODES
    assert "fazzaiya" in hds.SUPPORTED_DSP_MODES
    assert "modern_studio_ney_strings" in hds.SUPPORTED_DSP_MODES
    assert "cinematic_foley_latmiya" in hds.SUPPORTED_DSP_MODES
    assert len(hds.EXTENDED_ATWAR_PROMPTS_V52) == 14
    assert len(hds.MULTI_MAQAM_MELODIC_FINGERPRINT_LIBRARY_V60) == 19
    assert len(hds.MAQAM_FREQS) == 15
    v51_block = constitution["v51_0_protocol_negative_constraints_and_style_taxonomy"]
    assert v51_block["version"] == "V51.2 OMNI-ARCHITECT"
    assert len(v51_block["permanent_negative_constraints_nc1_to_nc17"]) >= 17
    v52_block = constitution["v52_0_module_67_upgrades"]
    assert v52_block["version"] == "V52.0 OMNI-ARCHITECT"
    assert v52_block["supported_dsp_modes_count"] == 18
    v53_block = constitution["v53_0_module_68_upgrades"]
    assert v53_block["version"] == "V53.0 OMNI-ARCHITECT"
    assert v53_block["dual_corpus_benchmark"]["idempotency_failures"] == 0
    v54_block = constitution["v54_0_module_69_upgrades"]
    assert v54_block["version"] == "V54.0 OMNI-ARCHITECT"
    assert v54_block["mp3_175_track_acoustic_lab"]["tracks_analyzed"] == 175
    v55_block = constitution["v55_0_module_70_upgrades"]
    assert v55_block["version"] == "V55.0 OMNI-ARCHITECT"
    assert v55_block["tabaa_al_bashar_7_experiments_lab"]["experiments_executed"] == 7
    assert v55_block["three_benchmark_poems_verification"]["unvocalized_tokens"] == 0
    v56_block = constitution["v56_0_module_71_upgrades"]
    assert v56_block["version"] == "V56.0 OMNI-ARCHITECT"
    assert v56_block["supported_dsp_modes_count"] == 20
    assert v56_block["golden_studio_60bpm_breakthrough_lab"]["total_cumulative_flow_experiments"] == 13
    v57_block = constitution["v57_0_module_72_upgrades"]
    assert v57_block["version"] == "V57.0 OMNI-ARCHITECT"
    assert v57_block["phonetic_and_makharij_stress_test_lab"]["total_cumulative_flow_experiments"] == 17
    v58_block = constitution["v58_0_module_73_upgrades"]
    assert v58_block["version"] == "V58.0 OMNI-ARCHITECT"
    assert v58_block["bukaa_alwaraq_3method_head_to_head_lab"]["total_cumulative_flow_experiments"] == 20
    v60_block = constitution["v60_0_module_74_upgrades"]
    assert v60_block["version"] == "V60.0 OMNI-ARCHITECT"
    assert v60_block["readiness_score_percent"] == 100
    assert v60_block["multi_maqam_melodic_fingerprint_count"] == 12
    assert v60_block["multi_school_9_experiment_v60_lab"]["total_cumulative_flow_experiments"] == 29
    v61_block = constitution["v61_0_module_75_upgrades"]
    assert v61_block["version"] == "V61.0 OMNI-ARCHITECT"
    assert v61_block["multi_maqam_melodic_fingerprint_count"] == 16
    assert v61_block["v61_live_experiments_lab"]["total_cumulative_flow_experiments"] == 32
    v62_block = constitution["v62_0_module_76_upgrades"]
    assert v62_block["version"] == "V62.0 OMNI-ARCHITECT"
    assert v62_block["multi_maqam_melodic_fingerprint_count"] == 19
    assert v62_block["orchestral_six_families_count"] == 6


def test_module_41_49_57_58_64_iraqi_prosthetic_clusters_and_v50_g2p_locks():
    """Verify selective Iraqi prosthetic clusters (QC33), syncopated nouns, V50/V51.2 G2P locks (NC3-NC16)."""
    raw = (
        "ياحسين يا بويه بچفك بچدم عيوني عيونك بمجلسك بگلبي بگاع خيام بهداي بهيبه بسبي بعفه .. "
        "عالباب للشام العافية حافية فاتحة وسادة ريش دنية خير بس امسح يالمطيني وادم هالحچايه غريبه "
        "مآتمنه في طف كربلا يا جد ثارك بطه والقائم رسم ركضت أشكال "
        "صوت أم البنين يصيح لمن رد ابن حذلم ردت نشده انجسم نصين يبشر گطعت إفادي ما أنشدك علأولادي"
    )
    res = hds.detect_and_shape_dialect(raw)
    assert res["detected_dialect"] == "iraqi"
    assert res["sound_prompt_dialect_declaration"] == "authentic Iraqi colloquial dialect"
    shaped = res["shaped_lyrics"]

    expected_tokens = (
        "يَا إِحْسَينْ",
        "إِبْچَفَّكْ",
        "إِبْچِدَمْ",
        "إِعْيُونِي",
        "إِعْيُونَكْ",
        "إِبْمَجْلِسَكْ",
        "إِبْگَلْبِي",
        "إِبْگَاعْ",
        "خِيَامْ",
        "إِبْهِدَايْ",
        "إِبْهَيبَه",
        "إِبْسَبِي",
        "إِبْعِفَّه",
        "إِعْلَه البَابْ",
        "لِلشَّامْ",
        "العَافْيَه",
        "حَافْيَه",
        "فَاتْحَه",
        "وِسَادَتْ رِيشْ",
        "دِنْيَتْ خَيرْ",
        "بَسْ إِمْسَحْ",
        "يَالمِطِّينِي",
        "وَادِمْ",
        "هَلْ حِچَايَه",
        "غَرِيبَه",
        "مَآتِمْنَا",
        "فِي طَفِّ كَرْبَلَا",
        "يَا جَدْ ثَارَكْ أَبْطَا",
        "وَالْقَايِمْ رَسَمْ",
        "رِكْضَتْ أَشْكَالْ",
        "صُوتْ أُمِّ البَنِينْ يِصِيحْ",
        "لَمَّنْ رَدْ إِبِنْ حَذْلَمْ",
        "رِدَتْ نَشْدَه",
        "انْگِسَمْ نُصَّينْ",
        "بِشِرْ گَطَّعِتْ إِفَّادِي",
        "مَا أَنْشِدَكْ إِعْلَه أَولَادِي",
    )
    for token in expected_tokens:
        assert token in shaped

    kasra_5_lines = [
        "[الكَسْرَة الثَّانِيَة]",
        "صَاحَتْ وَالدَّمِعْ بَادِي ..",
        "بِشِرْ گَطَّعِتْ إِفَّادِي ..",
        "مَا أَنْشِدَكْ عَلَى أَوْلَادِي ..",
        "عَلَى إِحْسَيْنْ النَّشِدْ كِلَّه .. اشْتَاگَيْتْ أَنْظُرْ لْخَدَّه ..",
        "(عَلَى إِحْسَيْنْ النَّشِدْ كِلَّه .. اشْتَاگَيْتْ أَنْظُرْ لْخَدَّه)",
    ]
    formatted_kasra = hds.format_kasra_three_vertical_lines(kasra_5_lines)
    assert len(formatted_kasra) == 4
    assert formatted_kasra[0] == "[الكَسْرَة الثَّانِيَة]"
    assert formatted_kasra[1] == "صَاحَتْ وَالدَّمِعْ بَادِي .. بِشِرْ گَطَّعِتْ إِفَّادِي .."
    assert formatted_kasra[2] == "مَا أَنْشِدَكْ عَلَى أَوْلَادِي .."
    assert "عَلَى إِحْسَيْنْ النَّشِدْ كِلَّه" in formatted_kasra[3]

    assert "إِحْسَيْنْ" not in shaped
    assert "خَيْرْ" not in shaped
    assert "غَرِيبَهْ" not in shaped
    assert "إِخْيَامْ" not in shaped


def test_module_49_plain_epenthetic_vowels_and_idempotency():
    """Verify plain initial clusters use soft epenthetic vowels (never word-initial Sukun or إِدْمُوعْ)."""
    raw = "بويه إِدْمُوعْ جْرُوحْ مْتُونِي سْنِينِي تْگِلَّه زَيْنَبْ"
    first_pass = hds.detect_and_shape_dialect(raw)["shaped_lyrics"]
    second_pass = hds.detect_and_shape_dialect(first_pass)["shaped_lyrics"]
    assert first_pass == second_pass
    for clean_tok in ("دُمُوعْ", "جُرُوحْ", "مِتُونِي", "سِنِينِي", "تِگِلَّه", "زَينَبْ"):
        assert clean_tok in first_pass


def test_module_43_and_49_bahrani_vs_neutral_isolation():
    """Verify Pure Bahrani shaping ('عَلَه البَابْ', 'گَلِبْ', 'فَاضِلْ') vs Neutral Tie shaping."""
    bahrani_res = hds.detect_and_shape_dialect("يا بويي ونتي عالباب بقلب وقلبي والصبر ويبوفاضل")
    assert bahrani_res["detected_dialect"] == "bahrani"
    assert bahrani_res["sound_prompt_dialect_declaration"] == "authentic Bahrani colloquial dialect"
    assert "عَلَه البَابْ" in bahrani_res["shaped_lyrics"]
    assert "گَلِبْ" in bahrani_res["shaped_lyrics"]
    assert "گَلْبِي" in bahrani_res["shaped_lyrics"]
    assert "فَاضِلْ" in bahrani_res["shaped_lyrics"]

    neutral_res = hds.detect_and_shape_dialect("ياحسين قلب وقلبي والصبر والجمرة ويبوفاضل")
    assert neutral_res["detected_dialect"] == "iraqi_bahrani"
    assert "قَلْبْ" in neutral_res["shaped_lyrics"]
    assert "قَلْبِي" in neutral_res["shaped_lyrics"]
    assert "فَاضِلْ" in neutral_res["shaped_lyrics"]


def test_module_40_tanween_compiler_colloquial_and_fusha():
    """Verify mid-line phonetic Nunation and pause Tanween resolution before '..'."""
    coll = hds.resolve_dialectal_and_prosodic_tanween("عينٍ تسيل بدمعي .. جرحٍ چبير ..", dialect="iraqi")
    assert "عَينِنْ تِسِيلْ" in coll
    assert "جَرْحِنْ چِبِيرْ .." in coll

    fusha = hds.resolve_dialectal_and_prosodic_tanween(
        "جسماً على الثرى .. قضى ظامئاً ..", dialect="fusha"
    )
    assert "جِسْمَنْ عَلَى الثَّرَى" in fusha
    assert "ظَامِئَا .." in fusha


def test_module_50_crying_isolation_and_anti_12tet_firewall():
    """Verify zero weeping/12-TET leakage in rhythmic prompts and exclusive weeping in 0 BPM Rubato."""
    for key, prompt in hds.MASTER_SOUND_PROMPTS_V48_5.items():
        lower = prompt.lower()
        if key == "minbar_nai_0bpm_rubato_saba_exclusive_weeping":
            assert "weeping" in lower
            assert "rubato" in lower
            continue
        for banned in hds.LATMIYA_SONG_LEAKAGE_BLACKLIST:
            if key == "zanjeel_procession_80bpm_hijaz" and banned == "dammam":
                continue
            assert banned not in lower, f"Leakage '{banned}' found in {key}"

    for genre in ("latmiya", "nasheed", "ibtihalat", "tawashih"):
        prof = hds.build_vocal_genre_profile(genre=genre, dialect="iraqi", maqam="saba", bpm=60)
        assert prof["song_leakage_terms_detected"] == []


def test_module_51_collective_estehlal_and_qc1_to_qc18_linter():
    """Verify collective '(...)' Estehlal wrapper, 5 Golden Pillars auditor, and QC13/14/17/18 linter."""
    raw_poem = "\n".join(
        [
            "[المُسْتَهَلّ]",
            "يَا إِحْسَينْ إِبْگَلْبِي ..",
            "صَوْتَكْ يِسْرِي إِبْدَمِّي ..",
            "مَا أَنْسَى إِخْيَامَكْ ..",
            "يَا سُلْطَانْ إِهْمُومِي ..",
            "[النَّزْلَة الأُولَى]",
            "وُگَفِتْ إِعْلَه البَابْ ..",
            "أَنْظُرْ دَرُبْ الشَّامْ ..",
            "دُمُوعْ إِعْيُونِي تْسِيلْ ..",
            "تِسُولِفْ بِالأَيْتَامْ ..",
            "إِبْچَفَّكْ يَا مَوْلَايْ ..",
            "إِمْسَحْ دَمْعَاتِي ..",
            "إِبْمَجْلِسَكْ أَرْتَاحْ ..",
            "تِشْفَى جُرُوحَاتِي ..",
            "[الكَسْرَة وَالمُسْتَهَلّ]",
            "غَرِيبَه هَلْ حِچَايَه ..",
            "ظَلَّتْ بِالخَرَابَه ..",
            "تِنَادِي يَا بُويَه ..",
            "شُوفْ إِشْ صَارْ إِبْحَالِي ..",
            "يَا إِحْسَينْ إِبْگَلْبِي ..",
            "صَوْتَكْ يِسْرِي إِبْدَمِّي ..",
            "مَا أَنْسَى إِخْيَامَكْ ..",
            "يَا سُلْطَانْ إِهْمُومِي ..",
        ]
    )
    unwrapped_lint = hds.lint_poem(raw_poem)
    assert unwrapped_lint["solo_estehlal_violation"] is True
    assert "مَوْلَايْ" in unwrapped_lint["marked_medial_diphthong_glides_detected"]

    repaired = unwrapped_lint["auto_repaired_lyrics"]
    clean_lint = hds.lint_poem(repaired)
    assert clean_lint["solo_estehlal_violation"] is False
    assert clean_lint["inline_json_in_lyrics"] is False
    assert clean_lint["fusha_dialect_clash_detected"] == []
    assert clean_lint["ready_for_generation"] is True

    pillars = hds.audit_legendary_latmiya_pillars(repaired)
    assert pillars["all_five_pillars_passed"] is True
    assert pillars["total_vertical_lines"] == 20

    bad_poem = "[المُسْتَهَلّ]\n{\"bpm\": 60}\nبويه عُيُونِي يا حُسَيْن عَلَى الباب خَيْرْ"
    bad_lint = hds.lint_poem(bad_poem)
    assert bad_lint["inline_json_in_lyrics"] is True
    assert "عُيُونِي" in bad_lint["fusha_dialect_clash_detected"]
    assert "عَلَى" in bad_lint["fusha_dialect_clash_detected"]
    assert "خَيْرْ" in bad_lint["marked_medial_diphthong_glides_detected"]
    assert bad_lint["ready_for_generation"] is False


def test_module_46_48_52_validators_formatters_and_stage_plan(tmp_path):
    """Verify Abudhiyah, Zuhayri, Ashouri, Faujain, Caesura splitter, 4-Stage Plan & Session Logger."""
    abudhiyah = [
        "گلبي بمأتمك يحسين ينصاب ..",
        "وذكرك من يمر الدمع ينصاب ..",
        "گلبي بدال گلبك ريت ينصاب ..",
        "وخدي دون خدك على الوطيه ..",
    ]
    assert hds.validate_abudhiyah_jinas(abudhiyah)["is_valid_abudhiyah"] is True

    zuhayri = [
        "يا صاح دمع الجفن عالخد جرى وسال ..",
        "والگلب من فرگتك ذاب بحزن وسال ..",
        "ما ظل صبر بالصدر عن غربتك وسال ..",
        "بالطف وگفنا بدمع نندب أبو السجاد ..",
        "والشام شافت سبي وآل النبي تنقاد ..",
        "ما تنطفي جمرته لو مرت الأعياد ..",
        "كل ما يمر عاشور دمعي تحدر وسال ..",
    ]
    assert hds.validate_zuhayri_mawal(zuhayri)["is_valid_zuhayri"] is True

    ashouri = hds.format_ashouri_interactive_ahaat("يَا إِحْسَينْ يَا مَظْلُومْ ..")
    assert "(آه .. آه)" in ashouri

    faujain = hds.format_bahrani_antiphonal_faujain(["مَاجُورَه يَا زَهْرَه ..", "بِمُصَابْ أَبُو السَّجَّادْ .."])
    assert "[الفَوْج الأَوَّل]" in faujain and "[الفَوْج الثَّانِي]" in faujain

    split_text = hds.split_long_lines_for_steady_pacing(
        "وُگَفِتْ إِبْمَجْلِسَكْ يَا سَيِّدِي إِعْلَه البَابْ أَنْتَظِرْ", max_words_per_line=4
    )
    for line in split_text.splitlines():
        core = line.replace("..", "").strip()
        assert not core.endswith("إِعْلَه") and not core.endswith("يَا")

    bridge = hds.build_multi_tor_melodic_bridge("tor_ashouri", "tor_lami_iraqi", "saba", "lami", 58)
    assert bridge["common_jins_compatible"] is True

    plan = hds.build_four_stage_latmiya_plan("iraqi")
    assert plan["stage_1_root_track"]["bpm"] == 58
    assert plan["stage_4_extend_3_kasra_finale"]["bpm"] == 56
    assert plan["stage_4_extend_3_kasra_finale"]["audio_drop_sec"] == 3.0

    for sample in (
        "هنيالي من خدمنك خادم مولاي",
        "يا عباس يا كفيل زينب",
        "شور حسين حسين لبيك",
        "يا بويي ونتي بالگلب",
        "بويه شلون دلالي",
    ):
        rec = hds.recommend_tor_and_rhythm_for_poem(sample)
        assert rec["recommended_bpm"] >= 56

    precond = hds.build_flowmusic_json_preconditioning()
    assert precond["reference_clip_id"] is None
    assert precond["session_mode"] == "Pre_Conditioning_Lock_Wait_For_Stage_JSON"

    stage_json = hds.build_stage_orchestration_json(
        "[المُسْتَهَلّ]\nياحسين بگلبي ..\n[النَّزْلَة الأُولَى]\nوگفت عالباب ..\n[الكَسْرَة وَالمُسْتَهَلّ]\nغريبه هالحچايه ..",
        stage_id="stage_1_root",
        title="يَا إِحْسَينْ إِبْگَلْبِي",
        global_bpm=58,
    )
    val_ok = hds.validate_stage_orchestration_json(stage_json)
    assert val_ok["is_valid_stage_json"] is True
    assert val_ok["qc19_passed"] is True
    assert val_ok["qc29_verbatim_passed"] is True
    assert val_ok["qc30_single_stanza_passed"] is True
    assert len(stage_json["sections"]) == 3
    assert len(stage_json["lyrics_register_verbatim"]) >= 6

    for st_id in ("stage_0_fusha_intro", "stage_2_extend_1", "stage_3_extend_2", "stage_4_extend_3"):
        sub_json = hds.build_stage_orchestration_json("يَا إِحْسَينْ ..", stage_id=st_id, global_bpm=58)
        assert hds.validate_stage_orchestration_json(sub_json)["is_valid_stage_json"] is True

    overcrowded_extend = hds.build_stage_orchestration_json(
        "\n".join(["[النَّزْلَة الثَّانِيَه]"] + ["يَا إِحْسَينْ إِبْگَلْبِي .."] * 20),
        stage_id="stage_2_extend_1",
        global_bpm=58,
    )
    val_over = hds.validate_stage_orchestration_json(overcrowded_extend)
    assert val_over["is_valid_stage_json"] is False
    assert val_over["qc30_single_stanza_passed"] is False

    orphan_lint = hds.lint_poem("[النَّزْلَة الأُولَى]\nمَرَّيتْ إِبْنَهَرْ عَلْقَمِي ..\nوَنَادَيتَه ..")
    assert len(orphan_lint["orphan_single_word_lines_detected"]) == 1
    assert orphan_lint["ready_for_generation"] is False

    bad_stage = {
        "stage_id": "stage_1_root",
        "sections": [{"section_tag": "[Chorus]", "lyrics_arabic": ["Hello {bad}"]}],
    }
    val_bad = hds.validate_stage_orchestration_json(bad_stage)
    assert val_bad["is_valid_stage_json"] is False
    assert len(val_bad["missing_stage_keys"]) > 0
    assert len(val_bad["section_errors"]) > 0
    assert hds.validate_stage_orchestration_json("bare plain text")["is_valid_stage_json"] is False

    log_file = tmp_path / "session_audit.jsonl"
    rec_log = hds.log_generation_session(str(log_file), "قصيدة الطف", poet_name="شاعر المنبر")
    assert rec_log["living_artist_impersonation"] is False
    assert log_file.is_file()


def test_16_dsp_modes_24bit_wav_profile_and_percussion_cleaning(tmp_path):
    """Verify 8/16/24-bit WAV reading, --extract-profile, --replace-ai-percussion, and all 16 DSP modes."""
    sr = 16000
    t_vec = np.linspace(0.0, 0.8, int(0.8 * sr), endpoint=False)
    vocal = 0.35 * np.sin(2.0 * np.pi * 160.0 * t_vec)

    in_16 = tmp_path / "in_16.wav"
    wavfile.write(str(in_16), sr, (vocal * 32767).astype(np.int16))

    in_8 = tmp_path / "in_8.wav"
    wavfile.write(str(in_8), sr, np.clip((vocal * 127 + 128), 0, 255).astype(np.uint8))
    assert hds.read_wav_any_depth(str(in_8))[3] == "8-bit PCM"

    in_24 = tmp_path / "in_24.wav"
    scaled_24 = np.clip(np.round(vocal * 8388607.0), -8388608, 8388607).astype(np.int32)
    b0 = (scaled_24 & 0xFF).astype(np.uint8)
    b1 = ((scaled_24 >> 8) & 0xFF).astype(np.uint8)
    b2 = ((scaled_24 >> 16) & 0xFF).astype(np.uint8)
    packed_24 = np.column_stack((b0, b1, b2)).tobytes()
    with wave.open(str(in_24), "wb") as wav_out:
        wav_out.setnchannels(1)
        wav_out.setsampwidth(3)
        wav_out.setframerate(sr)
        wav_out.writeframes(packed_24)
    sr_24, mono_24, ch_24, depth_24 = hds.read_wav_any_depth(str(in_24))
    assert sr_24 == sr and ch_24 == 1 and depth_24 == "24-bit PCM"
    assert len(mono_24) == len(vocal)

    prof = hds.extract_reference_audio_profile(str(in_16))
    assert prof["closest_maqam"] in hds.MAQAM_FREQS

    samples_dir = tmp_path / "samples"
    samples_dir.mkdir()
    wavfile.write(str(samples_dir / "latm.wav"), sr, (vocal[:800] * 32767).astype(np.int16))

    for idx, mode in enumerate(hds.SUPPORTED_DSP_MODES):
        out_wav = tmp_path / f"out_{mode}.wav"
        foley_choice = ("none", "wind", "water", "horses")[idx % 4]
        res = hds.process_audio_file(
            str(in_24 if idx == 0 else in_16),
            str(out_wav),
            mode=mode,
            bpm=62.0,
            maqam_drone="saba_zamzam" if idx == 1 else "saba",
            swing=0.18,
            foley=foley_choice,
            audio_drop_sec=0.1 if idx % 3 == 0 else None,
            replace_ai_percussion=(idx % 2 == 0),
            samples_dir=str(samples_dir) if idx == 0 else None,
        )
        assert out_wav.is_file() and out_wav.stat().st_size > 200
        assert res["mode"] == mode

    in_8k = tmp_path / "in_8k.wav"
    t_8k = np.linspace(0.0, 0.5, 4000, endpoint=False)
    wavfile.write(str(in_8k), 8000, (0.3 * np.sin(2.0 * np.pi * 150.0 * t_8k) * 32767).astype(np.int16))
    out_8k = tmp_path / "out_8k.wav"
    assert hds.main(["--input", str(in_8k), "--output", str(out_8k), "--mode", "latm", "--replace-ai-percussion"]) == 0
    assert hds.main(["--compile-lyrics", "ياحسين بچفك عيوني"]) == 0
    assert hds.main(["--lint-poem", "ياحسين يا بويه"]) == 0
    assert hds.main(["--enforce-estehlal", "[المُسْتَهَلّ]\nيَا إِحْسَينْ .."]) == 0
    assert hds.main(["--build-stage-json", "[المُسْتَهَلّ]\nيَا إِحْسَينْ .."]) == 0
    assert hds.main(["--stage-plan", "iraqi"]) == 0
    assert hds.main(["--export-constitution"]) == 0
    assert hds.main(["--extract-profile", str(in_16)]) == 0


def test_v52_float32_wav_ebu_r128_pure_master_and_audit(tmp_path):
    """Verify 32-bit Float WAV I/O, EBU R128 loudness, vocal_pure_master trim/fade, and --audit-audio."""
    sr = 16000
    t_vec = np.linspace(0.0, 2.2, int(sr * 2.2), endpoint=False)
    mono_sig = 0.28 * np.sin(2.0 * np.pi * 190.0 * t_vec) + 0.14 * np.sin(2.0 * np.pi * 55.0 * t_vec)
    stereo_f32 = np.column_stack((mono_sig, 0.92 * mono_sig)).astype(np.float32)

    in_f32 = tmp_path / "in_f32.wav"
    wavfile.write(str(in_f32), sr, stereo_f32)

    read_sr, read_st, chans, depth = hds.read_wav_any_depth(str(in_f32), return_stereo=True)
    assert read_sr == sr
    assert chans == 2
    assert depth == "32-bit Float"
    assert read_st.shape == stereo_f32.shape

    raw_stats = hds.measure_ebu_r128_loudness(read_st, sr)
    assert -30.0 < raw_stats["integrated_lufs"] < -5.0

    # Verify short-clip O(N) boxcar smoothing never mismatches array lengths
    short_clip = mono_sig[:600]
    assert len(hds.strip_ai_percussion_from_vocal(short_clip, sr)) == 600
    assert len(hds.compute_smart_sidechain_ducking(short_clip, sr)) == 600

    out_pure = tmp_path / "out_pure_v52.wav"
    res = hds.process_audio_file(
        str(in_f32),
        str(out_pure),
        mode="vocal_pure_master",
        bpm=60,
        trim_end_sec=1.6,
        fade_out_sec=0.35,
        no_synth_rhythm=True,
    )
    assert res["pure_vocal_master"] is True
    audit = hds.audit_rendered_audio(str(out_pure))
    assert audit["duration_sec"] == 1.6
    assert abs(audit["integrated_lufs"] - res["integrated_lufs"]) <= 0.1
    assert abs(audit["true_peak_dbtp"] - res["true_peak_dbtp"]) <= 0.1
    assert audit["true_peak_dbtp"] <= -0.9
    assert audit["tail_last_150ms_dbfs"] < -24.0
    assert audit["abrupt_tail_cutoff_risk"] is False
    assert audit["broadcast_compliant"] is True
    assert hds.main(["--audit-audio", str(out_pure)]) == 0


def test_v52_corpus_phonetics_kaf_daad_sanitization_and_idempotency():
    """Verify V52 decorator sanitization, Swash-Kaf/kaf-tanween Gaf normalization, Daad/Dhaa & idempotency."""
    sanitized = hds.sanitize_poem_decorations("۞ [المستهل] 💔 صَوتْ أم البنين — ..\nالشاعر: فلان")
    assert "[المستهل]" in sanitized
    assert "💔" not in sanitized
    assert "فلان" not in sanitized

    gaf_norm = hds.normalize_iraqi_orthographic_gaf("كًلبي کلب گعدت \u06AA\u064E\u0640ال")
    assert gaf_norm.startswith("گلبي")
    assert "\u06AA" not in gaf_norm

    daad_norm = hds.normalize_daad_dhaa_homographs("ضل يبچي على الضلع")
    assert "ظَلْ" in daad_norm
    assert "الضلع" in daad_norm

    fusha_res = hds.detect_and_shape_dialect("إِنَّا أَعْطَيْنَاكَ الْكَوْثَرَ وَجِسْمًا طَاهِرًا")
    assert fusha_res["detected_dialect"] in ("fusha", "iraqi_bahrani", "iraqi")

    colloquial_poem = "[النزلة]\nوي اهلي ويه وياي وياهم واليه ..\nوعلى الحرام اخت القمر .."
    first = hds.detect_and_shape_dialect(colloquial_poem)["shaped_lyrics"]
    second = hds.detect_and_shape_dialect(first)["shaped_lyrics"]
    assert first == second


def test_v52_historical_verifier_stage_planner_and_atwar_routing():
    """Verify --verify-history, --plan-stages NC16 partitioner, and Fazzaiya/Tawashih routing."""
    clean_poem = (
        "[المستهل]\nصوت أم البنين يصيح يبن حذلم\n"
        "[الكوبليه الأول]\nيا ناشد على الطف وعندك علم\nأربع إخوة راحوا وما ظل سهم\n"
        "يا عباس عالعلگمي والمشرعة"
    )
    hist_ok = hds.verify_historical_narratives(clean_poem)
    assert hist_ok["is_historically_clean"] is True
    assert hist_ok["historical_accuracy_score"] == 100
    assert any(m["motif_id"] == "umm_al_banin_madina" for m in hist_ok["verified_authentic_motifs"])
    assert "الإرشاد للشيخ المفيد" in hist_ok["canonical_sources"]

    hist_bad = hds.verify_historical_narratives("أم البنين بالخيم بكربلا وشفت عرس القاسم")
    assert hist_bad["is_historically_clean"] is False
    assert len(hist_bad["distortions_and_warnings"]) >= 2

    plan = hds.plan_poem_extend_stages(clean_poem, target_method="both", bpm=60)
    assert plan["extend_stages"]
    assert all(blk["nc16_three_line_compliant"] for blk in plan["extend_stages"])
    assert all("method_2_pad_warning" in blk for blk in plan["extend_stages"])
    assert "vocal_pure_master" in plan["mastering_recommendation"]

    faz = hds.recommend_tor_and_rhythm_for_poem("فزاعية حماس گوم وياي")
    assert faz["recommended_dsp_mode"] == "fazzaiya"
    assert faz["recommended_bpm"] == 84
    assert "Fazzaiya" in faz["master_sound_prompt"]

    taw = hds.recommend_tor_and_rhythm_for_poem("تواشيح أهل الكساء صل على محمد")
    assert taw["recommended_dsp_mode"] == "vocal_pure_master"
    assert taw["recommended_bpm"] == 86
    assert "Tawashih" in taw["master_sound_prompt"]

    assert hds.main(["--verify-history", clean_poem]) == 0
    assert hds.main(["--plan-stages", clean_poem]) == 0


def test_v53_dual_corpus_bahrani_iraqi_ear_locks_and_audio_profiler(tmp_path):
    """Verify V53 Kashida healing, Tawshih guard, QC34 pre-Hamza lock, Bahrani isolation, 11 Muqatila rules & profiler."""
    raw_social = (
        "المجموعة الرابعة\n"
        "اللهم صل على محمد وال محمد وعجل فرجهم\n"
        "●●●●●●●●●●●●\n"
        "لــو مــا وجـهـته كــربلة •.•.• إبأرض الشام ما بگت خوان\n"
        "✍ مـوسـى الخـادم\n"
        "#قصائد_السبي_محرم_الحرام_١٤٤٤_هـ"
    )
    sanitized = hds.sanitize_poem_decorations(raw_social)
    assert "لــو" not in sanitized and "ل و" not in sanitized
    assert "لو ما وجهته كربلة" in sanitized
    assert "اللهم صل" not in sanitized and "●●●●" not in sanitized

    shaped_res = hds.detect_and_shape_dialect(sanitized)
    shaped = shaped_res["shaped_lyrics"]
    assert "بِأَرْضِ" in shaped and "إِبْأَرْضِ" not in shaped
    assert "بِگَتْ" in shaped and "إِخْوَانْ" in shaped

    # Ensure banner 'صل على' or vocalized Fazzaiya header routes accurately
    rec_latm = hds.recommend_tor_and_rhythm_for_poem("اللهم صل على محمد وال محمد\n[فَزَّاعِيَّة]\nوسفه كربلا سبي")
    assert rec_latm["recommended_dsp_mode"] == "fazzaiya"
    assert rec_latm["recommended_bpm"] == 84
    assert len(rec_latm["recommended_maqam_progression"]) == 4
    assert "الفزاعية" in rec_latm["detected_poetic_wazn_ar"]

    # Bahrani 2nd-fem '-ish' isolation and standard Dhad preservation
    bahr = hds.detect_and_shape_dialect("عَلَه التَّلْ عيونش وگلبش يا خويي فاضل")
    assert bahr["detected_dialect"] == "bahrani"
    assert "عِيُونِشْ" in bahr["shaped_lyrics"] and "گَلْبِشْ" in bahr["shaped_lyrics"]
    assert "فَاضِلْ" in bahr["shaped_lyrics"]

    # Idempotency with ماضل + بكلبي + Kaf-Fatha inflections
    p_idem = "ماضل بكلبي وكال الكمر .. بلحضه هالضلام واضلوعنه"
    pass1 = hds.detect_and_shape_dialect(p_idem)["shaped_lyrics"]
    pass2 = hds.detect_and_shape_dialect(pass1)["shaped_lyrics"]
    assert pass1 == pass2
    assert "بِگَلْبِي" in pass1 or "إِبْگَلْبِي" in pass1
    assert "گَالْ" in pass1 and "الگَمَرْ" in pass1
    assert "لَحْظَه" in pass1 and "هَلظَّلَامْ" in pass1 and "أَضْلُوعْنَه" in pass1

    # Expanded Muqatila & Aqida rules
    hv = hds.verify_historical_narratives(
        "ألف جرح وتسعميه .. تقل كن فيكون .. شرب الماي العباس .. رقية ماتت بكربلا"
    )
    rule_ids = {w["rule_id"] for w in hv["distortions_and_warnings"]}
    assert {
        "legendary_wound_count_1900",
        "ghuluw_divine_attribution",
        "abbas_drinking_water_claim",
        "ruqayyah_died_in_karbala_error",
    }.issubset(rule_ids)
    assert hds.verify_historical_narratives("العباس ما شرب الماي على العلقمي")["is_historically_clean"] is True

    # Windowed Baritone f0 median & BPM profiler accuracy check
    sr = 16000
    dur = 4.0
    t_arr = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    beat_hz = 85.0 / 60.0
    env = 0.35 + 0.65 * (0.5 * (1.0 + np.cos(2.0 * np.pi * beat_hz * t_arr))) ** 6
    sig = 0.25 * env * np.sin(2.0 * np.pi * 147.0 * t_arr)
    wav_test = tmp_path / "prof_85bpm.wav"
    wavfile.write(str(wav_test), sr, (sig * 32767).astype(np.int16))
    prof = hds.extract_reference_audio_profile(str(wav_test))
    assert 80 <= prof["estimated_bpm"] <= 90
    assert 140.0 <= prof["estimated_fundamental_hz"] <= 155.0
    assert prof["recommended_dsp_mode"] == "fazzaiya"
    assert prof["integrated_lufs"] == prof["integrated_lufs_approx"]


def test_v54_175track_dsp_deesser_optical_stereo_24edo_and_multi_tor(tmp_path):
    """Verify V54 De-Esser, Optical Compressor, Stereo Reverb, 24-EDO Saba/Bayati, active participles & 9-School Router."""
    # 1. Active participle فَاعِلْ Kasra, 'آهْ' Sukun preservation, 'وَلَوْ' prefix guard & idempotency
    poem = "إحسين آه .. يَا سِرّ عَطَاء خالق وصادق .. ولو هل دمع"
    p1 = hds.detect_and_shape_dialect(poem)["shaped_lyrics"]
    p2 = hds.detect_and_shape_dialect(p1)["shaped_lyrics"]
    assert p1 == p2
    assert "آهْ" in p1
    assert "خَالِقْ" in p1 and "صَادِقْ" in p1
    assert "وَ لَوْ" in p1 and "وَ لِ وَ" not in p1

    # 2. Substring 'شور' inside 'عاشور' never triggers Shoor; Bahrani service retains Bahrani dialect
    bahr_thul = hds.recommend_tor_and_rhythm_for_poem(
        "عاشور ظل جمرة بألم\nوالراية ترفرف بالعزم\nعيونش يزينب تنادي\nگلبش صبر"
    )
    assert bahr_thul["detected_dialect"] == "bahrani"
    assert bahr_thul["recommended_dsp_mode"] == "bahrani_thulathi"
    assert bahr_thul["recommended_bpm"] == 76
    assert "Bahrani" in bahr_thul["master_sound_prompt"]

    # Abudhiyah Jinas & Hosa & Short ecstatic Shoor routing
    abud = hds.recommend_tor_and_rhythm_for_poem(
        "دمع عيني على الخدين جاري\nوطيفك بالليل ما فارگ جاري\nأنا المذبوح والمگطوع جاري\nعلى التربان مرمي بالغاضريه"
    )
    assert abud["recommended_dsp_mode"] == "nai" and abud["recommended_bpm"] == 0
    shoor_ec = hds.recommend_tor_and_rhythm_for_poem("عشگ مجنون\nحبيب حسين\nلأجلك ذوب\nياسر النور")
    assert shoor_ec["recommended_dsp_mode"] == "shoor" and shoor_ec["recommended_bpm"] == 132
    hosa = hds.recommend_tor_and_rhythm_for_poem("[هوسة]\nنضل للماي المشرعة نردها")
    assert hosa["recommended_bpm"] == 88 and "Hosa" in hosa["master_sound_prompt"]

    # 3. Arabic De-Esser (5.5-8.5kHz attenuation) & Optical Vocal Compressor
    sr = 44100
    t_s = np.linspace(0.0, 1.0, sr, endpoint=False)
    sib_test = 0.15 * np.sin(2.0 * np.pi * 180.0 * t_s) + 0.35 * np.sin(2.0 * np.pi * 6800.0 * t_s)
    deessed = hds.apply_arabic_deesser(sib_test, sr)
    hi_before = float(np.sqrt(np.mean(hds.butter_filter(sib_test, [5500.0, 8500.0], sr, btype="band") ** 2)))
    hi_after = float(np.sqrt(np.mean(hds.butter_filter(deessed, [5500.0, 8500.0], sr, btype="band") ** 2)))
    assert hi_after < 0.72 * hi_before

    dyn_sig = np.concatenate([0.08 * np.sin(2.0 * np.pi * 180.0 * t_s[: sr // 2]), 0.65 * np.sin(2.0 * np.pi * 180.0 * t_s[: sr // 2])])
    leveled = hds.apply_optical_vocal_compressor(dyn_sig, sr)
    ratio_before = float(np.max(np.abs(dyn_sig[sr // 2 :]))) / max(float(np.max(np.abs(dyn_sig[: sr // 2]))), 1e-6)
    ratio_after = float(np.max(np.abs(leveled[sr // 2 :]))) / max(float(np.max(np.abs(leveled[: sr // 2]))), 1e-6)
    assert ratio_after < ratio_before

    # 4. 24-EDO Maqam Saba (bin 8) vs Bayati (bin 10) harmonic discrimination & Stereo Decorrelated Tail Fade
    dur_m = 2.4
    tm = np.linspace(0.0, dur_m, int(sr * dur_m), endpoint=False)
    tonic = 146.83
    notes = [
        tonic,
        tonic * (2.0 ** (3.0 / 24.0)),   # E-half-flat (neutral 2nd)
        tonic * (2.0 ** (5.0 / 24.0)),   # F
        tonic * (2.0 ** (8.0 / 24.0)),   # G-flat (Saba diminished 4th!)
        tonic * (2.0 ** (8.0 / 24.0)),
        tonic,
    ]
    seg_len = len(tm) // len(notes)
    saba_sig = np.zeros_like(tm)
    for idx_n, f_note in enumerate(notes):
        sl = slice(idx_n * seg_len, (idx_n + 1) * seg_len)
        tv = tm[sl]
        saba_sig[sl] = 0.28 * (np.sin(2 * np.pi * f_note * tv) + 0.5 * np.sin(2 * np.pi * 2 * f_note * tv) + 0.25 * np.sin(2 * np.pi * 3 * f_note * tv))
    saba_wav = tmp_path / "saba_24edo.wav"
    wavfile.write(str(saba_wav), sr, (saba_sig * 32767).astype(np.int16))
    prof_saba = hds.extract_reference_audio_profile(str(saba_wav))
    assert prof_saba["closest_maqam"] == "saba"
    assert "maqam_top3_candidates" in prof_saba and "crest_factor_db" in prof_saba

    out_stereo = tmp_path / "saba_v54_master.wav"
    hds.process_audio_file(str(saba_wav), str(out_stereo), mode="thaqeel_muwazza", bpm=58, maqam_drone="saba", fade_out_sec=0.5)
    _, st_arr, _, _ = hds.read_wav_any_depth(str(out_stereo), return_stereo=True)
    assert not np.allclose(st_arr[:, 0], st_arr[:, 1])  # True stereo decorrelation!
    au_saba = hds.audit_rendered_audio(str(out_stereo))
    assert au_saba["broadcast_compliant"] is True
    assert au_saba["abrupt_tail_cutoff_risk"] is False and au_saba["tail_last_150ms_dbfs"] < -35.0


def test_v55_three_benchmark_poems_g2p_5stage_router_and_nc18_nc22():
    """Verify V55 Module 70: NC18-NC22 locks, 5-Stage Prosodic Router, and 3-Poem Benchmark (100% G2P & Idempotency)."""
    # 1. Verify NC18 & NC19 on V55 prompts and preconditioning JSON
    for p_key in ("ashura_majlis_noha_58bpm_saba_lami_v55", "pure_acapella_weeping_noha_auto_bpm_saba_lami_v55"):
        prompt_str = hds.EXTENDED_ATWAR_PROMPTS_V52[p_key]
        assert "55Hz" not in prompt_str and "53Hz" not in prompt_str and "320ms" not in prompt_str
        assert "chest slaps" not in prompt_str.lower() and "no drums" not in prompt_str.lower()
        assert "strictly no musical instruments" in prompt_str.lower()

    pre = hds.build_flowmusic_json_preconditioning()
    assert "Lyria 3.5" in pre["acoustic_lock"]["lyria_model_lock"]
    assert pre["acoustic_lock"]["remix_cover_strength_cap"] <= 0.45

    # 2. Verify NC21 (short-clause pause healing) & NC22 (liaison Kasra & open -a before الـ) + morphological fixes
    tabaa_sample = (
        "طبع البشر ينسه الوفه\n"
        "بس انته مو مثل البشر\n"
        "ناموسك بظل العرش\n"
        "وتنزل هوى للمختنگ\n"
        "والخدمه بالصدگ وجذب\n"
        "الخدمه انكساري .. ودمعتي\n"
        "الخدمه قراري .. بصفنتي .. مولاي\n"
        "حامل جمرتي .. بديه\n"
        "وتطلع حسرتي .. الرقيه .. مولاي\n"
        "سهرانه عينك بالدمع\n"
        "وسهرانه عيني بلا دمع\n"
        "تاليها مطرت .. حوافر\n"
        "وروحك تعلت .. بواتر .. مولاي\n"
        "صار الطفل رزقه السهم .. والنار مرزوقه بمهد .. خيل عشره"
    )
    res_tabaa = hds.detect_and_shape_dialect(tabaa_sample)
    assert res_tabaa["detected_dialect"] == "iraqi"
    s_tabaa = res_tabaa["shaped_lyrics"]
    assert hds.detect_and_shape_dialect(s_tabaa)["shaped_lyrics"] == s_tabaa
    assert "طَبْعِ البَشَرْ يِنْسَى الوَفَا" in s_tabaa
    assert "بَسْ إِنْتَ مُو مِثِلِ البَشَرْ" in s_tabaa
    assert "نَامُوسَكْ" in s_tabaa and "نِامُوسَكْ" not in s_tabaa
    assert "بِالصِّدِگْ" in s_tabaa and "بِالدَّمِعْ" in s_tabaa and "بِلَا دَمِعْ" in s_tabaa
    assert "عَينَكْ" in s_tabaa and "عِينَكْ" not in s_tabaa
    assert "الخِدْمَه إِنْكِسَارِي وَ دَمْعِتِي" in s_tabaa
    assert "الخِدْمَه قَرَارِي بِصَفْنِتِي .. مَولَايْ" in s_tabaa
    assert "الرُّقَيَّه .. مَولَايْ" in s_tabaa
    assert "تَالِيهَا مِطْرَتْ حَوَافِرْ" in s_tabaa
    assert "بَوَاتِرْ" in s_tabaa and "بُواتَرْ" not in s_tabaa

    rec_tabaa = hds.recommend_tor_and_rhythm_for_poem(tabaa_sample)
    assert rec_tabaa["recommended_bpm"] == 58
    assert rec_tabaa["recommended_maqam"] == "saba_zamzam"
    assert "five_stage_analysis" in rec_tabaa
    assert rec_tabaa["five_stage_analysis"]["stage_5_phonetic_g2p_and_flowmusic_lock"]["lyria_model_lock"] == "Lyria 3.5"
    hist_tabaa = hds.verify_historical_narratives(tabaa_sample)
    assert hist_tabaa["is_historically_clean"] is True
    motifs_tabaa = {m["motif_id"] for m in hist_tabaa["verified_authentic_motifs"]}
    assert {"infant_harmala_arrow", "ten_horsemen_trampling"}.issubset(motifs_tabaa)

    # 3. Verify Bahrani Benchmark Poem 2 («صورة جسد عالغبرة» — Nader Al-Tattan)
    bahrani_sample = (
        "أختصر كل الحدث و أستعجِل الظهيره\n"
        "واندفن وجه النهر والكل جَمَد في حِيره\n"
        "مات كل شي و رحل إلاّ الحُسين و حُبّه\n"
        "صورة جسد عالغبره .. صورة جرح ما يبره\n"
        "آه هذا الشمر .. بيه الحقد لواهب\n"
        "الحُسين اعلى الثرى .. صاعد على صدره الشمر\n"
        "ما صعد حافي بعد .. بنعاله جالس عالصدر\n"
        "طوّل جلوسه اعلى الصدر .. واحسين يناظر للخدر\n"
        "وش ناوي تفعل يا شمر .. صوب النحر\n"
        "قبض الشيبه و بقى يحز بمنحره\n"
        "مشى سيفه اعلى النحر أْو ظل يهبّره\n"
        "والمُستقر جهنم .. والمجِد نصيبه .. يظل اسمه مُخلد للقيامه"
    )
    res_bahr = hds.detect_and_shape_dialect(bahrani_sample)
    assert res_bahr["detected_dialect"] == "bahrani"
    assert res_bahr["bahrani_score"] >= 6
    s_bahr = res_bahr["shaped_lyrics"]
    assert hds.detect_and_shape_dialect(s_bahr)["shaped_lyrics"] == s_bahr
    assert "أَسْتَعْجِلْ الظَّهِيرَه" in s_bahr
    assert "عَالْغَبْرَه" in s_bahr and "عَالصَّدِرْ" in s_bahr
    assert "بِيه الحِقِدْ لَوَاهِبْ" in s_bahr
    assert "المُسْتَقَرْ" in s_bahr and "مُخَلَّدْ لِلْقِيَامَه" in s_bahr
    rec_bahr = hds.recommend_tor_and_rhythm_for_poem(bahrani_sample)
    assert rec_bahr["detected_dialect"] == "bahrani"
    assert rec_bahr["recommended_dsp_mode"] == "bahrani_muthakkal"
    assert rec_bahr["recommended_bpm"] == 56
    hist_bahr = hds.verify_historical_narratives(bahrani_sample)
    assert any(m["motif_id"] == "shimr_chest_and_nahr_martyrdom" for m in hist_bahr["verified_authentic_motifs"])

    # 4. Verify Iraqi Benchmark Poem 3 («فلسفة الانتظار» — Haidar Turki Al-Karbalaei)
    intidhar_sample = (
        "فلسفة الانتظار .. للغايب باختصار\n"
        "اترجمها ام البنين\n"
        "——-\n"
        "يامن ناطر الغايب .. وحچي اسمعونك بكل يوم\n"
        "المامذبوحله ابن ادم .. ايسولف حقه ماملچوم\n"
        "——-\n"
        "ابلايه انفاس ابو صالح .. كلشي الدنيا ماتسوه\n"
        "هوه الفارگ احبابه .. روحه اتضل تواليها"
    )
    res_int = hds.detect_and_shape_dialect(hds.sanitize_poem_decorations(intidhar_sample))
    assert res_int["detected_dialect"] == "iraqi"
    s_int = res_int["shaped_lyrics"]
    assert hds.detect_and_shape_dialect(s_int)["shaped_lyrics"] == s_int
    assert "أُمّ البَنِينْ" in s_int and "البَنَينْ" not in s_int
    assert "نَاطِرْ الغَايِبْ" in s_int and "وَ حَچِي يِسَمْعُونَكْ" in s_int
    assert "تِوَالِيهَا" in s_int
    plan_int = hds.plan_poem_extend_stages(intidhar_sample, bpm=58)
    assert plan_int["total_extend_blocks"] >= 2
    hist_int = hds.verify_historical_narratives(intidhar_sample)
    motifs_int = {m["motif_id"] for m in hist_int["verified_authentic_motifs"]}
    assert {"imam_mahdi_intidhar_and_loyalty", "umm_al_banin_madina"}.issubset(motifs_int)

    # Check zero unvocalized >=2-letter tokens across all 3 samples
    for shaped_poem in (s_tabaa, s_bahr, s_int):
        for tok in shaped_poem.split():
            core = re.sub(r"[^\u0621-\u064A\u067E\u0686\u06AF\u064B-\u0652\u0670]", "", tok)
            letters = re.findall(r"[\u0621-\u064A\u067E\u0686\u06AF]", core)
            if len(letters) >= 2:
                assert re.search(r"[\u064B-\u0652\u0670]", core), f"Unvocalized token: {tok}"


def test_v56_four_axes_pulse_locked_latm_auto_tonic_and_nc23_nc25(tmp_path):
    """Verify V56.0 Module 71: 4-Axis architecture, Golden Studio 60BPM prompts, NC23-NC25, auto-tonic f0, pulse-locked latm & 6 Foley types."""
    # 1. Verify 4-Axis Architecture & 5 New V56 Prompts (NC25: zero 'chest-beat' token)
    axes = hds.MODERN_LATMIYA_FOUR_AXES_V56
    assert len(axes) == 4
    for axis_key in (
        "axis_1_human_voice_choral_and_body_latm",
        "axis_2_traditional_mawkib_procession_instruments",
        "axis_3_modern_studio_strings_and_wind",
        "axis_4_electronic_engineering_and_dramatic_foley",
    ):
        assert axis_key in axes
        assert axes[axis_key]["prompt_keys"]

    for v56_key in (
        "golden_iraqi_studio_latmiya_60bpm_saba_bayati_v56",
        "golden_bahrani_studio_latmiya_60bpm_saba_bayati_v56",
        "modern_studio_ney_cello_violin_lament_60bpm_saba_lami_v56",
        "mawkib_dammam_cymbals_brass_procession_78bpm_hijaz_v56",
        "cinematic_electronic_sub_pads_and_foley_latmiya_60bpm_lami_v56",
    ):
        p_text = hds.EXTENDED_ATWAR_PROMPTS_V52[v56_key]
        assert "chest-beat" not in p_text.lower()
        assert "thump" in p_text.lower() or "dammam" in p_text.lower()

    # 2. Verify NC24 Colloquial Un-Damma'd 'أُمّ' Lock & Pre-'الـ' Bahrani 'عَلَى التَّرَايِبْ' Liaison Lock
    nc24_text = "إِتْرَجِمْهَا أُمُّ البَنِينْ وَ أُمُّ الأَرْبَعَه .. عَلَه التَّرَايِبْ عَالْغَبْرَه"
    shaped_nc24 = hds.detect_and_shape_dialect(nc24_text)["shaped_lyrics"]
    assert "أُمّ البَنِينْ" in shaped_nc24 and "أُمُّ البَنِينْ" not in shaped_nc24
    assert "أُمّ الأَرْبَعَه" in shaped_nc24 and "أُمُّ الأَرْبَعَه" not in shaped_nc24
    assert "عَلَى التَّرَايِبْ" in shaped_nc24 and "عَلَه التَّرَايِبْ" not in shaped_nc24

    # 3. Verify Singer-Tonic-Locked Root f0 Detector, Pulse-Locked <460Hz Chest Latm & Whip-Snap Suppressor
    sr = 16000
    dur = 3.2
    t_arr = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    # Simulate 180.5 Hz Bahrani baritone vocal pulsed at 60 BPM (1.0 Hz)
    pulse_env = 0.25 + 0.75 * (0.5 * (1.0 + np.cos(2.0 * np.pi * 1.0 * t_arr))) ** 4
    baritone_sig = 0.35 * pulse_env * (
        np.sin(2.0 * np.pi * 180.5 * t_arr) + 0.45 * np.sin(2.0 * np.pi * 361.0 * t_arr)
    )
    tonic_root = hds.estimate_singer_tonic_root_hz(baritone_sig, sr)
    assert 86.0 <= tonic_root <= 95.0

    latm_bed, hit_count = hds.build_vocal_pulse_locked_chest_latm(
        baritone_sig, sr, mode="thaqeel_muwazza", target_bpm=60.0
    )
    assert len(latm_bed) == len(baritone_sig)
    assert hit_count >= 2
    hi_latm_rms = float(np.sqrt(np.mean(hds.butter_filter(latm_bed, [1200.0, 5000.0], sr, btype="band") ** 2)))
    lo_latm_rms = float(np.sqrt(np.mean(hds.butter_filter(latm_bed, [45.0, 350.0], sr, btype="band") ** 2)))
    assert lo_latm_rms > 8.0 * hi_latm_rms

    # Add a sharp 3.2 kHz whip-snap burst and verify suppress_whip_snap_transients attenuates it
    whip_sig = baritone_sig.copy()
    burst_idx = slice(int(0.50 * sr), int(0.512 * sr))
    whip_sig[burst_idx] += 0.85 * np.sin(2.0 * np.pi * 3200.0 * t_arr[burst_idx])
    cleaned_whip = hds.suppress_whip_snap_transients(whip_sig, sr)
    burst_hi_before = float(
        np.sqrt(np.mean(hds.butter_filter(whip_sig, [1850.0, 6500.0], sr, btype="band")[burst_idx] ** 2))
    )
    burst_hi_after = float(
        np.sqrt(np.mean(hds.butter_filter(cleaned_whip, [1850.0, 6500.0], sr, btype="band")[burst_idx] ** 2))
    )
    assert burst_hi_after < 0.75 * burst_hi_before

    # 4. Verify 6 Historical Karbala Foley types & 2 new DSP modes (modern_studio_ney_strings, cinematic_foley_latmiya)
    for f_type in ("wind", "water", "horses", "swords", "fire", "battlefield"):
        foley_arr = hds.synthesize_contextual_foley(4000, sr, foley_type=f_type)
        assert len(foley_arr) == 4000
        assert float(np.max(np.abs(foley_arr))) > 1e-4

    in_v56 = tmp_path / "in_v56.wav"
    wavfile.write(str(in_v56), sr, (baritone_sig * 32767).astype(np.int16))
    for new_mode in ("modern_studio_ney_strings", "cinematic_foley_latmiya"):
        out_v56 = tmp_path / f"out_{new_mode}.wav"
        res_v56 = hds.process_audio_file(
            str(in_v56),
            str(out_v56),
            mode=new_mode,
            bpm=60.0,
            maqam_drone="saba",
            foley="swords" if new_mode == "modern_studio_ney_strings" else "none",
            replace_ai_percussion=True,
            fade_out_sec=0.3,
        )
        assert out_v56.is_file()
        assert res_v56["mode"] == new_mode
        assert -15.5 <= res_v56["integrated_lufs"] <= -12.5
        assert res_v56["true_peak_dbtp"] <= -0.9


def test_v57_clean_lyria35_orthography_ch_digraph_and_nc26_nc29():
    """Verify V57.0 Module 72: NC26 Clean Lyria 3.5 Orthography, NC27 چ->تش & clean گ, NC28 Anti-Pop prompts & NC29."""
    iraqi_in = (
        "[المُسْتَهَلّ]\n"
        "(فَلْسَفَةِ الِانْتِظَارْ .. لِلْغَايِبْ بِاخْتِصَارْ)\n"
        "(إِتْرَجِمْهَا أُمُّ البَنِينْ)\n"
        "وَقَلْبَه إِمْنِ الوَلَه جَمْرَه .. إِمْنِ أُمّ عَبَّاسْ يِتْعَلَّمْ\n"
        "إِعْلَه غَايِبْهَا مِنْ تِبْچِي .. وَحَچِي يِسَمْعُونَكْ بِكِلْ يَومْ\n"
        "تَرَى أُمّ الأَرْبَعَه قَبْلَكْ .. يِسُولِفْ حَقَّه مَا مَلْچُومْ"
    )
    res_iq = hds.format_clean_lyrics_for_lyria35(iraqi_in)
    assert res_iq["nc26_anti_token_shattering_applied"] is True
    assert res_iq["nc27_ch_to_tsh_digraph_count"] == 3
    assert res_iq["nc29_mandatory_chunk_audit_sec"] == 20
    cl_iq = res_iq["clean_lyria35_lyrics"]
    assert "فَلْسَفة الانتظار" in cl_iq
    assert "تْرَجِّمها .. أُمّ البنين" in cl_iq
    assert "وگَلبه من الوله" in cl_iq and "إمن" not in cl_iq
    assert "على غايبها من تبتشي" in cl_iq and "چ" not in cl_iq
    assert "وحَتشِي يسمعونك" in cl_iq
    assert "گبلك" in cl_iq and "حگّه" in cl_iq and "مَلتشوم" in cl_iq
    assert hds.format_clean_lyrics_for_lyria35(cl_iq)["clean_lyria35_lyrics"] == cl_iq

    bahr_in = (
        "[الكَسْرَة]\n"
        "كِلْ الصُّوَرْ أَطْوِيهَا .. خَلِّي الزَّمَنْ يِرْوِيهَا\n"
        "أُوقَفْ عَلَيهَا بِحَسْرَه .. مَرْمِي عَلَه التَّرَايِبْ\n"
        "مَاتْ حَتَّى الوَكِتْ .. بِيهْ الحِقِدْ لَوَاهِبْ .. يَا بُويِي عِيُونِشْ"
    )
    res_bh = hds.format_clean_lyrics_for_lyria35(bahr_in)
    assert res_bh["detected_dialect"] == "bahrani"
    assert res_bh["recommended_v57_prompt_key"] == "v57_bahrani_matam_pure_58bpm_saba_bayati"
    cl_bh = res_bh["clean_lyria35_lyrics"]
    assert "الصُوَر" in cl_bh and "أوگف" in cl_bh and "على الترايب" in cl_bh
    assert "الوَكْت" in cl_bh and "لَواهب" in cl_bh
    assert hds.format_clean_lyrics_for_lyria35(cl_bh)["clean_lyria35_lyrics"] == cl_bh

    for key in ("v57_iraqi_karbalaei_pure_majlis_60bpm_saba_lami", "v57_bahrani_matam_pure_58bpm_saba_bayati"):
        p_lower = hds.EXTENDED_ATWAR_PROMPTS_V52[key].lower()
        assert "no piano" in p_lower and "no pop singing" in p_lower
        assert "zero musical instruments" in p_lower
        assert "warm deep emotional" not in p_lower

    # Verify Nader Al-Tattan 11-poem Bahrani markers, ch->tsh expansion, and non-Shoor routing
    nt_clean = hds.format_clean_lyrics_for_lyria35("لمن أحچي .. چنت اظنك .. باچر .. قلبي .. اوي زوارك .. اعلى بالي")
    assert "أحتشي" in nt_clean["clean_lyria35_lyrics"] and "تشنت" in nt_clean["clean_lyria35_lyrics"]
    assert "باتشر" in nt_clean["clean_lyria35_lyrics"] and "گلبي" in nt_clean["clean_lyria35_lyrics"]
    assert "ويّ زوارك" in nt_clean["clean_lyria35_lyrics"] and "على بالي" in nt_clean["clean_lyria35_lyrics"]
    assert hds.recommend_tor_and_rhythm_for_poem("عرفنا خلقك الأجمل .. شهدنا أنك الأول .. صلى الله عليك نبي مرسل .. بالحب صدر المعجم")["recommended_dsp_mode"] == "vocal_pure_master"
    assert hds.recommend_tor_and_rhythm_for_poem("فاضوا هياما .. طاروا غراما .. أنصار الإبا")["recommended_dsp_mode"] == "zanjeel_bahrani"

    assert hds.main(["--compile-clean-lyria", "على غايبها من تبچي .. يسولف حقه ما ملچوم"]) == 0


def test_v58_muwashah_analyzer_combined_json_and_telephone_intro_fx():
    """Verify V58.0 Module 73: Multi-meter Muwashah analyzer, NC30-NC31 Combined JSON, NC27-B تْش, & Al-Akraf 300-2800Hz Intro FX."""
    # 1. Verify 5 Masterwork Direction Blueprints & V58 Muwashah anti-piano/anti-pop prompt
    assert len(hds.MASTERWORK_DIRECTION_BLUEPRINTS_V58) == 5
    p_v58 = hds.EXTENDED_ATWAR_PROMPTS_V52["v58_bahrani_muwashah_hybrid_72bpm_bayati_hijaz_saba"].lower()
    assert "no piano" in p_v58 and "no pop drums" in p_v58 and "no snare backbeat" in p_v58

    # 2. Verify NC27-B surgical affricate Sukun (الحچي -> الحَتْشِي, البچي -> البَتْشِي) + idempotency
    nc27b = hds.format_clean_lyrics_for_lyria35("قبل الحچي صرت أموت من البچي .. گابل حبيبك واحچيله")
    cl_27b = nc27b["clean_lyria35_lyrics"]
    assert "الحَتْشِي" in cl_27b and "البَتْشِي" in cl_27b and "واحتشيله" in cl_27b
    assert hds.format_clean_lyrics_for_lyria35(cl_27b)["clean_lyria35_lyrics"] == cl_27b

    # 3. Multi-meter Muwashah analyzer (tagged Bukaa Al-Waraq & untagged auto-grouping)
    bukaa_stage1 = (
        "[المستهل السردي]\n"
        "لو أعطي كل واحد قلم هالليلة .. يوصف شعوره واللي يمر عالخاطر\n"
        "گابل حبيبك يالمحب واحچيله .. لو منت شاعر فجأة تصبح شاعر\n"
        "[الموشح الأول]\n"
        "هذا بدمع كاتب .. أبياته ويعاتب .. ليش الفجر قاسي .. بلهيبه\n"
        "وهذا على أوراقه .. تتموّج أشواقه .. وعنوانه بس كلمة .. مصيبة\n"
        "[اللازمة الجماعية]\n"
        "(راحت أيام .. جتنا أيام .. واحنا نحيي ليلة الضربة)\n"
        "(علي .. علي .. علي .. هذا عزّنا)\n"
        "[نزلة الحسين]\n"
        "قبل الحچي صرت أموت من البچي .. أسمع حسين إشكتب تدمع العين\n"
        "يا علي فدوة لا تكسره .. يكفي من نحره يجري دمه"
    )
    bukaa_stage2 = (
        "[نزلة زينب والختام]\n"
        "بعد زينب .. قصاصة من الورق كتبتها بحنين\n"
        "(لا تنسوها ياللي تواسوها .. زينب زينب تفداها البشر)"
    )
    ana = hds.analyze_multi_meter_muwashah_structure(bukaa_stage1)
    assert ana["is_multi_meter_muwashah"] is True
    assert ana["section_count"] == 4
    assert ana["meter_diversity_count"] >= 3
    assert "Bayati" in ana["recommended_maqam_arc"]
    assert "Hijaz" in ana["recommended_maqam_arc"]

    untagged = (
        "لو أعطي كل واحد قلم هالليلة .. يوصف شعوره واللي يمر عالخاطر\n"
        "گابل حبيبك يالمحب واحچيله .. لو منت شاعر فجأة تصبح شاعر\n\n"
        "هذا بدمع كاتب .. أبياته ويعاتب\n"
        "(راحت أيام .. جتنا أيام)"
    )
    ana_un = hds.analyze_multi_meter_muwashah_structure(untagged)
    assert ana_un["is_multi_meter_muwashah"] is True
    assert ana_un["section_count"] >= 2

    # 4. Combined Pre-Conditioning + Multi-Section Muwashah JSON (NC30 & NC31)
    comb = hds.build_v58_combined_muwashah_json(
        bukaa_stage1, title="بكاء الورق", axis_mode="hybrid_axis1_3", stage_2_text=bukaa_stage2
    )
    assert comb["execution_mode"] == "V58_COMBINED_PRECONDITIONING_AND_MUWASHAH_GENERATION"
    assert comb["session_preconditioning_lock"]["model_lock"] == "Lyria 3.5"
    assert "no piano" in comb["session_preconditioning_lock"]["anti_pop_firewall"]
    assert len(comb["arrangement_sections"]) == 4
    assert all(not re.search(r"[A-Za-z]", ln) for ln in comb["lyrics_register_verbatim"])
    assert any("الحَتْشِي" in ln for ln in comb["lyrics_register_verbatim"])
    assert "stage_2_extend_json" in comb
    assert comb["stage_2_extend_json"]["lyrics_panel_action"] == "OVERWRITE_WITH_STAGE_2_ONLY"

    pure_iq = hds.build_v58_combined_muwashah_json(
        "[المستهل]\n(طبع البشر ينسى الوفا .. يبويه شلون دلالي)", axis_mode="axis1_pure"
    )
    assert "zero musical instruments" in pure_iq["sound_description"].lower()

    # 5. Al-Akraf 300-2800Hz Vintage Telephone Intro FX -> full-bandwidth studio drop
    sr = 16000
    t_v = np.linspace(0.0, 2.0, 2 * sr, endpoint=False)
    full_sig = (
        0.30 * np.sin(2.0 * np.pi * 80.0 * t_v)
        + 0.30 * np.sin(2.0 * np.pi * 1000.0 * t_v)
        + 0.30 * np.sin(2.0 * np.pi * 5500.0 * t_v)
    )
    fx_sig = hds.apply_vintage_telephone_intro_fx(full_sig, sr, intro_end_sec=1.0, crossfade_sec=0.1)
    assert len(fx_sig) == len(full_sig)
    # Intro (<0.8s) suppresses 80Hz sub-bass & 5500Hz highs; post-drop (>1.1s) restores full spectrum
    intro_lo = float(np.sqrt(np.mean(hds.butter_filter(fx_sig[: int(0.8 * sr)], 150.0, sr, btype="low") ** 2)))
    post_lo = float(np.sqrt(np.mean(hds.butter_filter(fx_sig[int(1.1 * sr) :], 150.0, sr, btype="low") ** 2)))
    assert intro_lo < 0.30 * post_lo
    assert np.allclose(fx_sig[int(1.1 * sr) :], full_sig[int(1.1 * sr) :])

    assert hds.main(["--build-muwashah-json", bukaa_stage1]) == 0


def test_v60_multi_maqam_diversity_nc27c_replace_forensics_and_vocal_stacking(tmp_path):
    """Verify V60.0 Module 74: 19 Fingerprints, 15 Maqams, NC27-C, NC32 Replace, NC33 Forensics & NC34 Auto-Trim/Stacking."""
    # 1. Verify 19 Multi-Maqam Melodic Fingerprints, 15 Maqams & auto-selection breaking melodic monotony
    assert len(hds.MULTI_MAQAM_MELODIC_FINGERPRINT_LIBRARY_V60) == 19
    for fp_key, fp_val in hds.MULTI_MAQAM_MELODIC_FINGERPRINT_LIBRARY_V60.items():
        assert "zero piano" in fp_val["sound_prompt"].lower()
        assert all(m in hds.MAQAM_FREQS for m in fp_val["maqam_arc"]), fp_key

    assert hds.select_melodic_fingerprint_v60(poem_text="أشم خدك يا طفلي الرضيع يا بويي")["fingerprint_key"] == "v60_bahrani_cradle_nahawand_kurd_saba_64bpm"
    assert hds.select_melodic_fingerprint_v60(poem_text="صلى الإله على نور .. يا سيد الرسل")["fingerprint_key"] == "v60_classical_devotional_tawashih_rast_ajam_86bpm"
    assert hds.select_melodic_fingerprint_v60(poem_text="عشگ مجنون\nحبيب حسين\nلأجلك ذوب\nياسر النور")["fingerprint_key"] == "v60_iraqi_rapid_shoor_kurd_bayati_shuri_124bpm"
    assert hds.select_melodic_fingerprint_v60(poem_text="دمع عيني على الخدين جاري\nوطيفك بالليل ما فارگ جاري\nأنا المذبوح والمگطوع جاري\nعلى التربان مرمي بالغاضريه")["fingerprint_key"] == "v60_minbar_rubato_abudhiyah_nai_sikah_saba_0bpm"

    comb_fp = hds.build_v58_combined_muwashah_json(
        "[المستهل]\nأشم خدك يا رضيعي",
        fingerprint_key="v60_bahrani_cradle_nahawand_kurd_saba_64bpm",
    )
    assert comb_fp["selected_melodic_fingerprint"] == "v60_bahrani_cradle_nahawand_kurd_saba_64bpm"
    assert "dark bowed bass cello drone" in comb_fp["sound_description"].lower()
    assert comb_fp["global_bpm"] == 64

    # 2. Verify NC27-C Phonological Affricate Sukun Law, Elision Locks & <= 4.2 syl/s Density Governor
    nc27c_in = "ليش الفجر قاسي بلهيبه .. باتْشِر يبتْشي وتْشنت تْشفوفك گطعت چفوفك قبل الحچي"
    nc27c_res = hds.format_clean_lyrics_for_lyria35(nc27c_in, target_bpm=124.0)
    cl_27c = nc27c_res["clean_lyria35_lyrics"]
    assert nc27c_res["nc27c_phonological_affricate_rule_applied"] is True
    assert nc27c_res["nc27c_illegal_tsh_sukun_repaired"] >= 3
    assert "بِلَهيبه" in cl_27c
    assert "باتشر" in cl_27c and "باتْشر" not in cl_27c
    assert "يبتشي" in cl_27c and "يبتْشي" not in cl_27c
    assert "تشفوفك" in cl_27c and "تْشفوفك" not in cl_27c
    assert "الحَتْشِي" in cl_27c
    assert hds.format_clean_lyrics_for_lyria35(cl_27c)["clean_lyria35_lyrics"] == cl_27c

    dense_audit = hds.audit_syllable_density_v60(
        "هذا سطر طويل جداً مزدحم بالكلمات المتلاحقة المتسارعة بلا أي توقف أو سكتة تنفسية",
        target_bpm=124.0,
    )
    assert dense_audit["exceeds_4_2_syl_per_sec_cap"] is True
    assert dense_audit["max_syllables_per_sec"] > 4.2

    # 3. Verify NC32 Live Remix > Replace Surgical Inpainting Planner
    rep_ok = hds.build_remix_replace_inpainting_plan(
        "19afceef-e747-480f-ae7e-6e0955472c89", 56.0, 67.0, "ليش الفجر قاسي بلهيبه", "ليش الفجر قاسي بلهيبه"
    )
    assert rep_ok["settings"]["window_sec"] == 11.0
    assert not rep_ok["window_warnings"]
    assert "بِلَهيبه" in rep_ok["edit_lyrics_diff"]["fixed_lyric_clean"]
    assert "dark bowed bass cello drone" in rep_ok["instruction"].lower()

    rep_warn = hds.build_remix_replace_inpainting_plan(
        "2af13afc", 10.0, 14.0, "old", "new", axis_mode="axis1_pure"
    )
    assert len(rep_warn["window_warnings"]) == 1
    assert "zero musical instruments" in rep_warn["instruction"].lower()

    # 4. Verify NC33 Zero-Vibrato 240ms 12-TET Piano Detector & Dual-Band Pop-Snare Detector
    sr = 16000
    dur = 6.0
    t_arr = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    # 4a) Synthetic 12-TET exponentially decaying piano chord strikes (A4=440Hz, C5=523.25Hz, E5=659.25Hz)
    piano_sig = np.zeros_like(t_arr)
    for strike_sec, f_note in ((0.4, 440.0), (1.3, 523.25), (2.2, 659.25), (3.1, 440.0), (4.0, 587.33)):
        s_i = int(strike_sec * sr)
        n_l = min(len(t_arr) - s_i, int(0.8 * sr))
        tn = np.arange(n_l, dtype=np.float64) / float(sr)
        env_p = np.exp(-5.0 * tn) * np.minimum(1.0, tn / 0.004)
        piano_sig[s_i : s_i + n_l] += 0.35 * env_p * (
            np.sin(2.0 * np.pi * f_note * tn) + 0.4 * np.sin(2.0 * np.pi * 2.0 * f_note * tn)
        )
    art_piano = hds.detect_piano_and_pop_snare_transients(piano_sig, sample_rate=sr)
    assert art_piano["piano_leakage_detected"] is True
    assert art_piano["total_rigid_decay_notes"] >= 3
    assert art_piano["passed_nc33_zero_artifact_gate"] is False

    # 4b) Clean vibrato Arabic vocal (5.5 Hz +/- 35 cents) + muffled 60 Hz chest thuds -> ZERO piano, ZERO snare
    vib_phase = 2.0 * np.pi * np.cumsum(210.0 * (2.0 ** (0.35 * np.sin(2.0 * np.pi * 5.5 * t_arr) / 12.0))) / float(sr)
    clean_vocal = 0.28 * np.sin(vib_phase) + 0.14 * np.sin(2.0 * vib_phase) + 0.15 * np.sin(2.0 * np.pi * 60.0 * t_arr)
    art_clean = hds.detect_piano_and_pop_snare_transients(clean_vocal, sample_rate=sr)
    assert art_clean["piano_leakage_detected"] is False
    assert art_clean["pop_snare_detected"] is False
    assert art_clean["passed_nc33_zero_artifact_gate"] is True

    # 5. Verify NC34 Tail Restart Loop Detector + Auto-Trim + 5th Masterwork Blueprint (Mid/Side Vocal Stacking)
    loop_dur = 22.0
    tl = np.linspace(0.0, loop_dur, int(sr * loop_dur), endpoint=False)
    loop_sig = 0.30 * np.sin(2.0 * np.pi * 195.0 * tl)
    # Cadential silence valley at 16.0-18.0s followed by accidental restart jump at 18.5-21.5s!
    loop_sig[int(16.0 * sr) : int(18.0 * sr)] *= 0.008
    loop_sig[int(18.0 * sr) :] = 0.32 * np.sin(2.0 * np.pi * 220.0 * tl[int(18.0 * sr) :])
    loop_det = hds.detect_extend_restart_loop(loop_sig, sample_rate=sr)
    assert loop_det["tail_loop_detected"] is True
    assert 15.5 <= loop_det["recommended_trim_sec"] <= 18.0

    # Clean decaying track has no tail loop
    clean_end = 0.30 * np.sin(2.0 * np.pi * 195.0 * tl)
    clean_end[int(18.0 * sr) :] *= np.linspace(1.0, 0.0, len(tl) - int(18.0 * sr))
    assert hds.detect_extend_restart_loop(clean_end, sample_rate=sr)["tail_loop_detected"] is False

    # 5th Blueprint: Mid/Side Vocal Stacking preserves exact mono Mid while boosting choir Side vs solo Side
    t_ms = np.linspace(0.0, 4.0, 4 * sr, endpoint=False)
    solo_half = 0.12 * np.sin(2.0 * np.pi * 420.0 * t_ms[: 2 * sr])
    choir_half = 0.48 * np.sin(2.0 * np.pi * 420.0 * t_ms[2 * sr :])
    mid_in = np.concatenate([solo_half, choir_half])
    side_in = 0.12 * np.concatenate([
        0.12 * np.sin(2.0 * np.pi * 620.0 * t_ms[: 2 * sr]),
        0.48 * np.sin(2.0 * np.pi * 620.0 * t_ms[2 * sr :]),
    ])
    st_in = np.column_stack((mid_in + side_in, mid_in - side_in))
    st_out = hds.apply_mid_side_vocal_stacking_enhancer(st_in, sr)
    assert np.allclose(0.5 * (st_out[:, 0] + st_out[:, 1]), mid_in, atol=1e-6)
    out_side = 0.5 * (st_out[:, 0] - st_out[:, 1])
    solo_ratio = float(np.sqrt(np.mean(out_side[int(0.4 * sr) : int(1.5 * sr)] ** 2))) / float(
        np.sqrt(np.mean(mid_in[int(0.4 * sr) : int(1.5 * sr)] ** 2))
    )
    choir_ratio = float(np.sqrt(np.mean(out_side[int(2.4 * sr) : int(3.6 * sr)] ** 2))) / float(
        np.sqrt(np.mean(mid_in[int(2.4 * sr) : int(3.6 * sr)] ** 2))
    )
    assert choir_ratio > solo_ratio * 1.45

    # End-to-end process_audio_file with auto_trim_tail_loop + vintage_intro_sec + vocal_stacking + CLI smoke tests
    in_loop = tmp_path / "in_v60_loop.wav"
    out_v60 = tmp_path / "out_v60_master.wav"
    wavfile.write(str(in_loop), sr, (loop_sig * 32767).astype(np.int16))
    proc_v60 = hds.process_audio_file(
        str(in_loop),
        str(out_v60),
        mode="vocal_pure_master",
        bpm=64.0,
        vintage_intro_sec=2.0,
        vocal_stacking=True,
        auto_trim_tail_loop=True,
        no_synth_rhythm=True,
    )
    assert out_v60.is_file()
    assert proc_v60["auto_trimmed_tail_loop_sec"] is not None
    assert proc_v60["vocal_stacking_applied"] is True
    assert proc_v60["vintage_intro_sec"] == 2.0
    aud_v60 = hds.audit_rendered_audio(str(out_v60))
    assert aud_v60["tail_loop_detected"] is False
    assert aud_v60["duration_sec"] <= 18.5
    assert aud_v60["broadcast_compliant"] is True

    assert hds.main(["--list-fingerprints"]) == 0
    assert hds.main(["--select-fingerprint", "v60_bahrani_cradle_nahawand_kurd_saba_64bpm"]) == 0
    assert hds.main(["--select-fingerprint", "auto:أشم خدك يا رضيعي"]) == 0
    assert hds.main(["--plan-replace", "19afceef", "56", "67", "بلهيبه", "بِلَهيبه"]) == 0
    assert hds.main(["--detect-artifacts", str(in_loop)]) == 0
    assert hds.main(["--detect-tail-loop", str(in_loop)]) == 0


def test_v61_architecture_qatifi_jalwat_muwashah_reverb_clarity_and_mono_check(tmp_path):
    """Verify V61.0 Module 75: 15 Maqams (+Husseini/Suznak), Qatifi NC35 orthoepy, Jalwat/Muwashah/Na'i genres, Mid-Side Reverb EQ & Mono Check."""
    # 1. Verify 15 Maqams incl. Husseini & Suznak in MAQAM_FREQS, COMMON_JINS_GRAPH & 24-EDO templates
    assert "husseini" in hds.MAQAM_FREQS and "suznak" in hds.MAQAM_FREQS
    assert "husseini" in hds.COMMON_JINS_GRAPH and "suznak" in hds.COMMON_JINS_GRAPH
    assert "suznak" in hds.COMMON_JINS_GRAPH["rast"]

    # 2. Verify Qatifi dialect detection, shaping & NC35 clean Lyria 3.5 orthoepy locks + idempotency
    qatifi_raw = "يا غناتي إهنيّ الفرح واجد بالرمضا .. خلف چبدي لاويه هداويش عفر شحوالش هالحزة چدي"
    q_shaped = hds.detect_and_shape_dialect(qatifi_raw)
    assert q_shaped["detected_dialect"] == "qatifi"
    assert q_shaped["qatifi_score"] >= 5
    assert "Qatifi-Bahrani" in q_shaped["sound_prompt_dialect_declaration"]

    q_clean = hds.format_clean_lyrics_for_lyria35(qatifi_raw, target_bpm=98.0)
    assert q_clean["detected_dialect"] == "qatifi"
    cl_q = q_clean["clean_lyria35_lyrics"]
    assert "غَنَاتِي" in cl_q
    assert "إهْني " in cl_q and "إهنيّ" not in cl_q
    assert "چَبْدي" in cl_q and "چِذي" in cl_q and "بالرَّمْضى" in cl_q
    assert "لاويّه" in cl_q and "هَداويش" in cl_q and "عَفَر" in cl_q and "إشحوالِش" in cl_q
    assert hds.format_clean_lyrics_for_lyria35(cl_q)["clean_lyria35_lyrics"] == cl_q

    # 3. Verify all 4 new V61 Fingerprints & expanded 7-genre profile router (Jalwat, Muwashah, Na'i)
    assert hds.select_melodic_fingerprint_v60(poem_text="يا هلا بهالمولد .. جلوة أفراحنا العلوية")["fingerprint_key"] == "v61_qatifi_bahrani_jalwat_mawlid_ajam_rast_98bpm"
    assert hds.select_melodic_fingerprint_v60(poem_text="الابتهال .. يا نور طه .. البطانة والتسليم")["fingerprint_key"] == "v61_classical_muwashah_ibtihal_husseini_suznak_74bpm"
    assert hds.select_melodic_fingerprint_v60(poem_text="يا غناتي لاويه هداويش عفر إهني")["fingerprint_key"] == "v61_qatifi_faezi_husseini_saba_66bpm"
    assert hds.select_melodic_fingerprint_v60(poem_text="الطور الدشتي حزين")["fingerprint_key"] == "v61_minbar_dashti_qatifi_nai_0bpm"

    jal = hds.build_vocal_genre_profile(genre="jalwat", dialect="qatifi", maqam="ajam", bpm=98)
    assert jal["uses_chest_latm"] is False and "zero chest latm" in jal["sound_prompt"].lower()
    muw = hds.build_vocal_genre_profile(genre="muwashah", dialect="fusha", maqam="suznak", bpm=74)
    assert muw["uses_chest_latm"] is False and "bitanah" in muw["sound_prompt"].lower()
    nai_q = hds.build_vocal_genre_profile(genre="nai", dialect="qatifi", maqam="husseini", bpm=0)
    assert nai_q["bpm"] == 0 and nai_q["uses_chest_latm"] is False

    # 4. Verify Mid-Side Reverb Clarity (100-400Hz Side EQ) & Mono Compatibility Check (code_artifact.html)
    sr = 16000
    t_v = np.linspace(0.0, 2.0, 2 * sr, endpoint=False)
    mid_c = 0.35 * np.sin(2.0 * np.pi * 200.0 * t_v)
    side_mud = 0.25 * np.sin(2.0 * np.pi * 160.0 * t_v) + 0.15 * np.sin(2.0 * np.pi * 1800.0 * t_v)
    st_muddy = np.column_stack((mid_c + side_mud, mid_c - side_mud))
    st_clean = hds.apply_mid_side_reverb_clarity(st_muddy, sr, side_cut_hz=320.0)
    # Center mid must remain bit-exact; low-frequency side mud (<250Hz) must drop significantly
    assert np.allclose(0.5 * (st_clean[:, 0] + st_clean[:, 1]), mid_c, atol=1e-6)
    s_before = 0.5 * (st_muddy[:, 0] - st_muddy[:, 1])
    s_after = 0.5 * (st_clean[:, 0] - st_clean[:, 1])
    lo_before = float(np.sqrt(np.mean(hds.butter_filter(s_before, 240.0, sr, btype="low") ** 2)))
    lo_after = float(np.sqrt(np.mean(hds.butter_filter(s_after, 240.0, sr, btype="low") ** 2)))
    assert lo_after < 0.50 * lo_before

    # Mono check: correlated stereo passes; out-of-phase stereo fails
    ok_mono = hds.compute_mono_compatibility(st_clean)
    assert ok_mono["mono_safe"] is True and ok_mono["lr_phase_correlation"] > 0.3
    bad_mono = hds.compute_mono_compatibility(np.column_stack((mid_c, -mid_c)))
    assert bad_mono["mono_safe"] is False and bad_mono["lr_phase_correlation"] < -0.9

    wav_check = tmp_path / "v61_mono_check.wav"
    wavfile.write(str(wav_check), sr, (st_clean * 32767).astype(np.int16))
    aud = hds.audit_rendered_audio(str(wav_check))
    assert aud["mono_compatibility"]["mono_safe"] is True

    assert hds.main(["--genre", "jalwat", "--dialect", "qatifi", "--bpm", "98"]) == 0
    assert hds.main(["--genre", "muwashah", "--maqam-drone", "suznak", "--bpm", "74"]) == 0
    assert hds.main(["--genre", "nai", "--dialect", "qatifi", "--bpm", "0"]) == 0


def test_v62_waqar_nc36_orchestral_six_families_qarid_and_multi_platform_lufs(tmp_path):
    """Verify V62.0 Module 76: NC36 Quarter-Tone vs. 12-TET lock, Axis-5 6 families, Qarid Atwar, Operetta & Multi-Platform LUFS."""
    # 1. Verify Axis-5 6 Orchestral Families, Qarid Atwar catalog & 15-Maqam partition completeness
    assert len(hds.ORCHESTRAL_SIX_FAMILIES_WAQAR_V62) == 6
    assert len(hds.QARID_AND_POPULAR_ATWAR_V62["qarid_classical_fusha"]) == 3
    assert set(hds.QUARTER_TONE_EASTERN_MAQAMS) | set(hds.ORCHESTRAL_12TET_SAFE_MAQAMS) == set(hds.MAQAM_FREQS.keys())
    assert hds.QUARTER_TONE_EASTERN_MAQAMS.isdisjoint(hds.ORCHESTRAL_12TET_SAFE_MAQAMS)

    # 2. Verify NC36 Quarter-Tone vs. 12-TET Orchestration Compatibility Firewall
    clash_saba = hds.validate_maqam_orchestration_compatibility("saba", uses_western_12tet_chords=True)
    assert clash_saba["contains_quarter_tone"] is True
    assert clash_saba["quarter_tone_clash_risk"] is True
    assert clash_saba["nc36_passed"] is False

    safe_saba_24 = hds.validate_maqam_orchestration_compatibility("saba", uses_western_12tet_chords=False)
    assert safe_saba_24["nc36_passed"] is True

    safe_nah = hds.validate_maqam_orchestration_compatibility("nahawand", uses_western_12tet_chords=True)
    assert safe_nah["orchestral_12tet_compatible"] is True
    assert safe_nah["nc36_passed"] is True

    # 3. Verify V62 Fingerprints & Operetta genre routing
    assert hds.select_melodic_fingerprint_v60(poem_text="يا صاحب العصر .. فجر الوعود")["fingerprint_key"] == "v62_orchestral_mahdawi_anthem_nahawand_kurd_78bpm"
    assert hds.select_melodic_fingerprint_v60(poem_text="طور الحدي والقزويني في مسير القوافل")["fingerprint_key"] == "v62_qarid_hadi_qazwini_caravan_sikah_bayati_68bpm"
    op_prof = hds.build_vocal_genre_profile(genre="operetta", dialect="fusha", maqam="nahawand", bpm=78)
    assert op_prof["uses_chest_latm"] is False
    assert op_prof["nc36_orchestration_check"]["nc36_passed"] is True

    # 4. Verify Multi-Platform EBU R128 Mastering Targets (-14, -16, -18, -23 LUFS)
    sr = 16000
    t_arr = np.linspace(0.0, 2.0, 2 * sr, endpoint=False)
    sig = 0.30 * np.sin(2.0 * np.pi * 200.0 * t_arr)
    in_wav = tmp_path / "in_v62_lufs.wav"
    wavfile.write(str(in_wav), sr, (sig * 32767).astype(np.int16))

    for pt_key, expected_lufs in (("streaming", -14.0), ("apple_music", -16.0), ("hires_qobuz", -18.0), ("broadcast_tv", -23.0)):
        out_wav = tmp_path / f"out_v62_{pt_key}.wav"
        res_pt = hds.process_audio_file(
            str(in_wav),
            str(out_wav),
            mode="vocal_pure_master",
            bpm=78.0,
            no_synth_rhythm=True,
            platform_target=pt_key,
        )
        assert res_pt["platform_target"] == pt_key
        assert res_pt["target_lufs"] == expected_lufs
        assert abs(res_pt["integrated_lufs"] - expected_lufs) <= 1.2
        aud_pt = hds.audit_rendered_audio(str(out_wav), platform_target=pt_key)
        assert aud_pt["broadcast_compliant"] is True
        assert aud_pt["platform_target"] == pt_key

    assert hds.main(["--check-orchestration", "saba:12tet"]) == 0
    assert hds.main(["--check-orchestration", "nahawand:12tet"]) == 0
    assert hds.main(["--genre", "operetta", "--maqam-drone", "hijaz", "--bpm", "84"]) == 0


def test_v62_nc37_fusha_shadda_wasl_orthoepy_linter_and_strict_score_ceiling():
    """Verify V62.0 NC37: Pre-flight Fusha Shadda/Wasl/Punctuation/Echo linter & zero-flattery score cap."""
    bad_exp30 = (
        "[التمهيد]\n"
        "مَتَى يَا إِمَامَ الهُدَى الِانْبِعَاثْ\n"
        "[اللازمة]\n"
        "(عَجِّلْ فَدَتْكَ نُفُوسُ المُخْلِصِينْ)\n"
        "[الدور]\n"
        "فِي كُلِّ جُمعةٍ نَرْفَعُ الأَكُفَّ بِالدُّعَاءْ\n"
        "[الذروة]\n"
        "(فَإِنَّ الصَّبَاحَ بِنُورِكَ أَجْمَلْ)\n"
        "[الخاتمة]\n"
        "(يَا صَاحِبَ العَصْرِ يَا نُورَ الأَمَلْ)\n"
        "(عَجِّلْ .. يَا صَاحِبَ العَصْرِ وَالزَّمَانْ)"
    )
    res30 = hds.audit_fusha_shadda_wasl_and_makharij_v62(bad_exp30)
    assert res30["nc37_preflight_passed"] is False
    assert len(res30["choir_shadda_blur_risks"]) >= 3
    assert len(res30["wasl_alif_traps"]) == 1
    assert len(res30["half_vocalized_words"]) == 1
    assert len(res30["ellipses_drop_traps"]) == 1
    assert len(res30["rhyme_carryover_traps"]) == 1

    bad_exp31 = (
        "[اللازمة]\n"
        "عَجِّلْ، فَدَتْكَ نُفُوسُ المُخْلِصِينْ\n"
        "[الذروة]\n"
        "وَنَحْمِلُ رَايَةَ خَيْرِ الأَنَامْ (خَيْرِ الأَنَامْ)\n"
        "يَا مَهْدِيَّ آلِ مُحَمَّدٍ أَقْبِلْ (يَا مَهْدِيُّ أَقْبِلْ)"
    )
    res31 = hds.audit_fusha_shadda_wasl_and_makharij_v62(bad_exp31)
    assert res31["nc37_preflight_passed"] is False
    assert len(res31["comma_after_sukun_traps"]) == 1
    assert len(res31["inline_echo_swallow_traps"]) == 1

    res_tatweel = hds.audit_fusha_shadda_wasl_and_makharij_v62("أَهِـيْ يَا وِيلْ گَلْبِي")
    assert res_tatweel["nc37_preflight_passed"] is False
    assert len(res_tatweel["tatweel_hallucination_traps"]) == 1
    assert res_tatweel["tatweel_hallucination_traps"][0]["fix"] == "أَهِيْ"

    clean_exp32 = (
        "[التمهيد]\n"
        "مَتَى يَا إِمَامَ الهُدَى الإِنْبِعَاثْ\n"
        "[اللازمة]\n"
        "عَجِّلْ فَدَتْكَ نُفُوسُ المُخْلِصِينْ\n"
        "[الدور]\n"
        "فِي كُلِّ جُمُعَةٍ نَرْفَعُ الأَكُفَّ بِالدُّعَاءْ\n"
        "[الذروة]\n"
        "فَإِنَّ الظَّلَامَ بِنُورِكَ يَرْحَلْ\n"
        "[الخاتمة]\n"
        "يَا صَاحِبَ العَصْرِ يَا نُورَ الأَمَلْ\n"
        "عَجِّلْ يَا صَاحِبَ العَصْرِ وَالزَّمَانْ"
    )
    res32 = hds.audit_fusha_shadda_wasl_and_makharij_v62(clean_exp32)
    assert res32["nc37_preflight_passed"] is True
    assert res32["total_issues"] == 0

    strict_fail = hds.compute_strict_production_score_v62(9.5, 6.2, critical_verbal_defects=4, major_verbal_defects=2)
    assert strict_fail["strict_overall_score"] <= 7.4
    assert strict_fail["release_ready"] is False

    strict_pass = hds.compute_strict_production_score_v62(9.2, 9.0, critical_verbal_defects=0, major_verbal_defects=1)
    assert strict_pass["strict_overall_score"] >= 9.0
    assert strict_pass["release_ready"] is True

    assert hds.main(["--audit-orthoepy", clean_exp32]) == 0


def test_v63_two_layer_json_bootstrap_5band_spectrum_word_budget_and_harshness_tamer(tmp_path):
    """Verify V63.0 Module 77: NC38 Stage-0 bootstrap, NC39 5-band spectrum, NC40 5-min budget & NC41 2.4-3.8kHz tamer."""
    # 1. Verify all 15 Maqams have Lyria 3.5 adherence & 30s Audio-Ref policies
    assert set(hds.MAQAM_LYRIA35_ADHERENCE_AND_AUDIO_REF_MATRIX_V63.keys()) == set(hds.MAQAM_FREQS.keys())
    assert hds.MAQAM_LYRIA35_ADHERENCE_AND_AUDIO_REF_MATRIX_V63["saba"]["audio_reference_policy"] == "mandatory_30s_make_tracks_for_my_vocal"
    assert hds.MAQAM_LYRIA35_ADHERENCE_AND_AUDIO_REF_MATRIX_V63["nahawand"]["lyria35_text_adherence"] == "high"

    # 2. Verify NC38 Stage-0 Bootstrap & NC39 5-Band Anti-Negative-Prompt-Inversion Guard
    boot_a = hds.build_v63_session_bootstrap_json("track_a", dialect="qatifi", target_duration="05:30")
    assert boot_a["session_bootstrap"]["action"] == "INITIALIZE_AND_LOCK_STATE_ONLY_DO_NOT_GENERATE"
    nc39_ok = hds.validate_spectral_occupancy_v63(boot_a)
    assert nc39_ok["nc39_passed"] is True
    assert nc39_ok["negative_prompt_inversion_risk"] is False
    assert not nc39_ok["missing_spectral_bands"]

    bad_neg_only = {"strict_constraints": {"exclude_instruments": ["oud", "piano", "pop drums"]}}
    nc39_fail = hds.validate_spectral_occupancy_v63(bad_neg_only)
    assert nc39_fail["nc39_passed"] is False
    assert nc39_fail["negative_prompt_inversion_risk"] is True
    assert len(nc39_fail["missing_spectral_bands"]) == 5

    # 3. Verify NC40 5-Minute Staged Word Budget & 4-Stage Extend Planner (inherit_master_state=True on Stages 2-4)
    sample_poem = "\n".join(
        [
            "يَا صَاحِبَ العَصْرِ يَا نُورَ الأَمَلْ بِكَ تَسْتَقِيمُ الحَيَاةُ وَالعَمَلْ",
            "عَجِّلْ فَدَتْكَ نُفُوسُ المُخْلِصِينْ يَا وَعْدَ رَبِّي وَغَوْثَ العَالَمِينْ",
        ]
        * 17
    )
    plan = hds.plan_v63_five_minute_word_budget(sample_poem, track_mode="track_a", dialect="qatifi", target_duration_sec=315)
    assert plan["requires_staged_extend"] is True
    assert plan["word_budget"]["status"] == "optimal_nc40_word_budget"
    assert len(plan["stages_1_to_4"]) == 4
    assert plan["stages_1_to_4"][0]["inherit_master_state"] is False
    assert all(st["inherit_master_state"] is True for st in plan["stages_1_to_4"][1:])
    assert plan["nc39_spectral_occupancy"]["nc39_passed"] is True
    assert any(adv["maqam"] == "saba" for adv in plan["audio_reference_advisories"])

    # 4. Verify NC41 Dynamic 2.4-3.8 kHz Lyria Harshness Tamer reduces upper-mid spike while remaining mono-safe
    sr = 48000
    t_arr = np.linspace(0.0, 1.5, int(1.5 * sr), endpoint=False)
    warm = 0.25 * np.sin(2.0 * np.pi * 800.0 * t_arr)
    harsh = 0.25 * np.sin(2.0 * np.pi * 3100.0 * t_arr)
    stereo_harsh = np.column_stack((warm + harsh, warm + harsh))
    tamed = hds.apply_lyria_harshness_tamer_2_4khz(stereo_harsh, sr, max_cut_db=2.8)
    assert tamed.shape == stereo_harsh.shape
    fft_before = np.abs(np.fft.rfft(stereo_harsh[:, 0]))
    fft_after = np.abs(np.fft.rfft(tamed[:, 0]))
    freqs = np.fft.rfftfreq(len(t_arr), 1.0 / sr)
    harsh_bin = int(np.argmin(np.abs(freqs - 3100.0)))
    assert fft_after[harsh_bin] < fft_before[harsh_bin] * 0.85
    assert hds.compute_mono_compatibility(tamed)["mono_safe"] is True

    in_wav = tmp_path / "in_v63_harsh.wav"
    out_wav = tmp_path / "out_v63_tamed.wav"
    wavfile.write(str(in_wav), sr, (np.clip(stereo_harsh, -0.95, 0.95) * 32767).astype(np.int16))
    res_tame = hds.process_audio_file(
        str(in_wav),
        str(out_wav),
        mode="vocal_pure_master",
        no_synth_rhythm=True,
        tame_lyria_harshness=True,
        platform_target="streaming",
    )
    assert res_tame["lyria_harshness_tamed_2_4khz"] is True
    assert hds.audit_rendered_audio(str(out_wav), platform_target="streaming")["broadcast_compliant"] is True

    assert hds.main(["--build-v63-bootstrap", "track_b", "--dialect", "fusha"]) == 0
    assert hds.main(["--check-maqam-ref", "saba"]) == 0
    assert hds.main(["--plan-v63-workflow", sample_poem[:200], "--genre", "operetta", "--dialect", "fusha"]) == 0


def test_v63_nc42_back_to_front_chained_surgical_replace_planner():
    """Verify V63.0 NC42: Back-to-Front chained surgical Remix > Replace ordering & close-window merging."""
    defects = [
        {"start_sec": 10.0, "end_sec": 20.0, "old_line": "منارارات", "fixed_line": "منارات", "defect_note": "intro stutter"},
        {"start_sec": 70.0, "end_sec": 80.0, "old_line": "ونراك كهاهنا", "fixed_line": "ونراك هاهنا", "defect_note": "verse stutter"},
        {"start_sec": 157.0, "end_sec": 167.0, "old_line": "عجي يا", "fixed_line": "عجل يا", "defect_note": "outro dropped Lam"},
    ]
    plan = hds.plan_chained_surgical_replace_v63("c7622fcc-9bc7-45fd-a0e5-3b550a7c9305", defects)
    assert plan["ordering_rule"].startswith("BACK_TO_FRONT")
    assert plan["total_passes"] == 3
    assert plan["merged_windows_count"] == 0
    # Verify strict descending order (outro -> verse -> intro) so earlier timestamps never shift!
    assert plan["passes"][0]["window_sec"] == [157.0, 167.0]
    assert plan["passes"][1]["window_sec"] == [70.0, 80.0]
    assert plan["passes"][2]["window_sec"] == [10.0, 20.0]
    assert plan["passes"][0]["target_clip"] == "c7622fcc-9bc7-45fd-a0e5-3b550a7c9305"
    assert plan["passes"][1]["target_clip"] == "<pass_1_replaced_uuid>"

    # Verify close windows (< 4s gap) auto-merge cleanly into one pass
    close_defects = [
        {"start_sec": 10.0, "end_sec": 18.0, "old_line": "a", "fixed_line": "b"},
        {"start_sec": 19.0, "end_sec": 26.0, "old_line": "c", "fixed_line": "d"},
    ]
    merged_plan = hds.plan_chained_surgical_replace_v63("c7622fcc-9bc7-45fd-a0e5-3b550a7c9305", close_defects)
    assert merged_plan["total_passes"] == 1
    assert merged_plan["merged_windows_count"] == 1
    assert merged_plan["passes"][0]["window_sec"] == [10.0, 27.0]

    assert hds.main(
        [
            "--plan-chained-replace",
            "c7622fcc-9bc7-45fd-a0e5-3b550a7c9305",
            "10-20:منارارات->منارات;157-167:عجي->عجل",
        ]
    ) == 0


def test_v64_cadence_maqam_iraqi_preflight_and_audio_ground_truth_gate(tmp_path):
    """Verify V64.0 Module 78: NC43 cadence Maqam lock, NC44-NC45 Iraqi preflight & NC46-NC47 ground-truth gate."""
    # 1. Verify NC43: distinct saba_zamzam vs lami frequencies, 300c minor-3rd bin 6 on bayati/saba, & zero triad hums in Track A
    assert hds.MAQAM_FREQS["saba_zamzam"] != hds.MAQAM_FREQS["lami"]
    for mq_k in ("bayati", "bayati_shuri", "husseini", "saba", "saba_zamzam"):
        assert 6 in hds._MAQAM_24EDO_TEMPLATES[mq_k]  # pylint: disable=protected-access
    track_a_occ = str(hds.FIVE_BAND_SPECTRAL_OCCUPANCY_V63["TRACK_A_PURE_ACAPELLA_LATMIYA"]).lower()
    assert "humming pads" not in track_a_occ and "choir harmonies" not in track_a_occ

    # 2. Verify NC44-NC45: Exp 35's broken input fails every pre-flight check; Exp 36's clean poem passes 100%
    broken_exp35 = (
        "[الموال والنعي الحر — 0 BPM — Maqam Saba]\n"
        "يَا خُويَه يَا حْسَينْ گَلْبِي انْكَسَرْ عِگِبْ عَينَكْ\n"
        "[المستهل]\n"
        "يَا خُويَه يَا حْسَينْ طَاحَ العَلَمْ وَالخِدِرْ ضَاعْ\n"
        "زَينَبْ تِصِيحْ اعْلَه التَّلْ گُومْ أَدْرِكِ الحَالْ\n"
        "[النزلة الأولى]\n"
        "وِگْفَتْ زَينَبْ تِنْظُرْ لَا وَلِيَّ وَلَا صِيوَانْ وَالدَّمِعْ يِجْرِي سَلَّابَه\n"
        "مُرْتَابَه\n"
        "تِجَاوِبْهَا\n"
        "تِگَطِّعْ دَلَالِي\n"
    )
    pf_bad = hds.audit_iraqi_latmiya_preflight_v64(broken_exp35, target_bpm=62.0)
    assert pf_bad["v64_iraqi_preflight_passed"] is False
    assert pf_bad["verbose_or_latin_headers"]
    assert pf_bad["missing_mustahal_raddada_parentheses"]
    assert len(pf_bad["fusha_grammar_leaks"]) >= 4
    assert any("دلالي" in lm for lm in pf_bad["lyria_g2p_cluster_landmines"])
    assert any("وگفت" in lm or "گلبي" in lm for lm in pf_bad["lyria_g2p_cluster_landmines"])
    assert pf_bad["heavy_sukun_token_shattering_spam"] is True
    assert pf_bad["broken_stanza_rhymes"]

    clean_exp36 = (
        "[المستهل]\n"
        "(دمع زينب على التربان .. جمر يجري بلا صيوان)\n"
        "(يا بو السجّاد حزني زاد ياذيني)\n"
        "(سواد الليل هدّ الحيل دلّيني)\n"
        "[النزلة الأولى]\n"
        "يا خويه حسين .. ما ظلّت خيم بليّاك\n"
        "غريبه بكربلا .. ودمعي يهلّ ذكراك\n"
        "خلص صبري .. بعد خدري .. وجيت أنخاك\n"
        "أنادي وين .. يا ضيّ العين واسيني\n"
    )
    pf_ok = hds.audit_iraqi_latmiya_preflight_v64(clean_exp36, target_bpm=62.0)
    assert pf_ok["v64_iraqi_preflight_passed"] is True
    assert not pf_ok["fusha_grammar_leaks"]
    assert not pf_ok["lyria_g2p_cluster_landmines"]

    # 3. Verify NC46-NC47: Audio-Driven Ground-Truth Gate catches 12-TET Western collapse & passes slow Bayati microtonal lament
    sr = 16000
    # 3a) Synthetic Western C-Major 12-TET rushed triad arpeggio -> must FAIL ground-truth gate
    dur_bad = 8.0
    t_bad = np.linspace(0.0, dur_bad, int(sr * dur_bad), endpoint=False)
    c_notes = [261.63, 329.63, 392.00, 349.23, 392.00, 329.63, 293.66, 261.63] * 5
    seg_b = len(t_bad) // len(c_notes)
    sig_bad = np.zeros_like(t_bad)
    for idx_b, fn in enumerate(c_notes):
        sl = slice(idx_b * seg_b, (idx_b + 1) * seg_b)
        tv = t_bad[sl] - t_bad[sl.start]
        env_b = np.sin(np.pi * np.linspace(0.0, 1.0, len(tv))) ** 0.5
        sig_bad[sl] = 0.32 * env_b * (np.sin(2 * np.pi * fn * tv) + 0.45 * np.sin(4 * np.pi * fn * tv))
    wav_bad = tmp_path / "western_12tet_rushed.wav"
    wavfile.write(str(wav_bad), sr, (sig_bad * 32767).astype(np.int16))
    gt_bad = hds.audit_latmiya_audio_ground_truth_v64(str(wav_bad), expected_maqam="bayati", target_bpm=60.0)
    assert gt_bad["ground_truth_gate_passed"] is False
    assert gt_bad["audio_music_ceiling_10"] <= 5.0

    # 3b) Synthetic slow cadential Bayati lament (D3=146.83Hz, E-half-flat=+150c, F=+300c, G=+500c -> D3 cadence) -> PASSES
    dur_ok = 9.0
    t_ok = np.linspace(0.0, dur_ok, int(sr * dur_ok), endpoint=False)
    tonic = 146.83
    b_notes = [
        tonic * (2.0 ** (3.0 / 24.0)),   # +150c Bayati neutral 2nd
        tonic * (2.0 ** (6.0 / 24.0)),   # +300c minor 3rd
        tonic * (2.0 ** (3.0 / 24.0)),   # +150c Bayati neutral 2nd
        tonic,                           # 0c Qarar cadence
        tonic * (2.0 ** (3.0 / 24.0)),   # +150c Bayati neutral 2nd
        tonic,                           # 0c Qarar cadence
    ]
    seg_o = len(t_ok) // len(b_notes)
    sig_ok = np.zeros_like(t_ok)
    for idx_o, fn in enumerate(b_notes):
        sl = slice(idx_o * seg_o, (idx_o + 1) * seg_o)
        tv = t_ok[sl] - t_ok[sl.start]
        sig_ok[sl] = 0.30 * (np.sin(2 * np.pi * fn * tv) + 0.5 * np.sin(4 * np.pi * fn * tv))
    wav_ok = tmp_path / "authentic_bayati_slow.wav"
    wavfile.write(str(wav_ok), sr, (sig_ok * 32767).astype(np.int16))
    gt_ok = hds.audit_latmiya_audio_ground_truth_v64(str(wav_ok), expected_maqam="bayati", target_bpm=60.0)
    assert gt_ok["detected_maqam_cadence_locked"] in ("bayati", "bayati_shuri", "husseini", "saba")
    assert gt_ok["quarter_tone_30_to_50c_pct"] >= 20.0
    assert gt_ok["ground_truth_gate_passed"] is True
    assert gt_ok["audio_music_ceiling_10"] >= 9.5

    assert hds.main(["--audit-iraqi-preflight", clean_exp36, "--bpm", "62"]) == 0
    assert hds.main(["--audit-ground-truth", str(wav_ok), "--maqam-drone", "bayati", "--bpm", "60"]) == 0


def test_v65_six_pillar_evaluation_vocal_stability_veto_and_4layer_symphony(tmp_path):
    """Verify V65.0 Module 79: 6-Pillar Rubric, <=28c Vocal Stability Gate, Single-Pillar Veto & 4-Layer Symphony."""
    # 1. Verify 6-Pillar Rubric weights sum to 1.00 and 4-layer human vocal symphony is restored in Track A
    assert len(hds.SIX_PILLAR_HUSSAINI_EVALUATION_RUBRIC_V65) == 6
    total_w = sum(v["weight"] for v in hds.SIX_PILLAR_HUSSAINI_EVALUATION_RUBRIC_V65.values())
    assert abs(total_w - 1.0) < 1e-6
    track_a = str(hds.FIVE_BAND_SPECTRAL_OCCUPANCY_V63["TRACK_A_PURE_ACAPELLA_LATMIYA"]).lower()
    assert "zannah" in track_a and "ahaat" in track_a and "studio-recorded pure vocal clarity" in track_a
    assert "grief-stricken" not in track_a and "raw unaccompanied" not in track_a

    # 2. Shaky unstable vocal (>28c held-note wobble, like failed Exp 36 = 37.1c) MUST trigger veto & block credit waste!
    sr = 16000
    dur = 6.0
    t_arr = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    # 55-cent wild pitch wobble at 6.5 Hz -> held_note_wobble_cents ~ 38c (> 28c!)
    inst_f0 = 196.0 * (2.0 ** ((55.0 * np.sin(2.0 * np.pi * 6.5 * t_arr)) / 1200.0))
    phase_wobble = 2.0 * np.pi * np.cumsum(inst_f0) / float(sr)
    sig_shaky = 0.32 * (np.sin(phase_wobble) + 0.45 * np.sin(2.0 * phase_wobble))
    wav_shaky = tmp_path / "shaky_unstable_throat.wav"
    wavfile.write(str(wav_shaky), sr, (sig_shaky * 32767).astype(np.int16))

    stab_bad = hds.measure_vocal_stability_and_throat_quality_v65(str(wav_shaky))
    assert stab_bad["held_note_wobble_cents"] > 28.0
    assert stab_bad["vocal_pitch_unstable"] is True
    assert stab_bad["stability_passed"] is False

    ev_bad = hds.evaluate_six_pillars_hussaini_work_v65(str(wav_shaky), expected_maqam="saba_zamzam", target_bpm=60.0)
    assert ev_bad["single_pillar_veto_triggered"] is True
    assert "pillar_3_radood_vocal_performance" in ev_bad["failed_pillars"]
    assert ev_bad["allow_credit_spending_on_replace_or_extend"] is False
    assert ev_bad["verdict"] == "REJECTED_DO_NOT_REPLACE_OR_EXTEND"
    assert ev_bad["overall_six_pillar_score_10"] <= 4.0

    # 3. Rock-steady studio Bayati vocal (wobble ~ 8c <= 28c) PASSES all 6 pillars cleanly
    tonic = 146.83
    notes_steady = [
        tonic * (2.0 ** (3.0 / 24.0)),
        tonic * (2.0 ** (6.0 / 24.0)),
        tonic * (2.0 ** (3.0 / 24.0)),
        tonic,
    ]
    seg_n = len(t_arr) // len(notes_steady)
    sig_steady = np.zeros_like(t_arr)
    for idx_s, fn in enumerate(notes_steady):
        sl = slice(idx_s * seg_n, (idx_s + 1) * seg_n)
        tv = t_arr[sl] - t_arr[sl.start]
        gentle_vib = fn * (2.0 ** ((8.0 * np.sin(2.0 * np.pi * 5.2 * tv)) / 1200.0))
        ph = 2.0 * np.pi * np.cumsum(gentle_vib) / float(sr)
        sig_steady[sl] = 0.32 * (np.sin(ph) + 0.5 * np.sin(2.0 * ph))
    wav_steady = tmp_path / "steady_studio_bayati.wav"
    wavfile.write(str(wav_steady), sr, (sig_steady * 32767).astype(np.int16))

    ev_ok = hds.evaluate_six_pillars_hussaini_work_v65(str(wav_steady), expected_maqam="bayati", target_bpm=60.0)
    assert ev_ok["vocal_stability_telemetry"]["held_note_wobble_cents"] <= 28.0
    assert ev_ok["single_pillar_veto_triggered"] is False
    assert ev_ok["allow_credit_spending_on_replace_or_extend"] is True
    assert ev_ok["verdict"] == "RELEASE_READY_SIX_PILLAR_PASS"
    assert hds.main(["--audit-six-pillars", str(wav_steady), "--maqam-drone", "bayati", "--bpm", "60"]) == 0

    # 4. Verify NC51: Single-pass full-poem cramming is HARD BLOCKED; --build-multipart-package splits cleanly into parts!
    crammed_full_poem = (
        "[المستهل]\n"
        "(صوت أم البنين يصيح يبن حذلم)\n"
        "[النزلة الأولى]\n"
        "لمن رد ابن حذلم .. ينعى ويصرخ بصوته\n"
        "إجته أم الگمر وتصيح .. يا هالناعي بسكوته\n"
        "تگله يبن حذلم گول .. عن حسين وإخوته\n"
        "[الكسرة الأولى]\n"
        "أريد أنشد ردت نشده .. رد لدياره لو بعده\n"
        "دليلي انگسم نصين .. وراهم طايحه بشده\n"
        "[النزلة الثانية]\n"
        "يگلها عظم الله أجرچ .. عبدالله وگع بالبر\n"
        "ومن بعده ترى عثمان .. ظل على الثرى موذر\n"
        "يالحره وترى الثالث .. أخبرچ وگع جعفر\n"
        "[الكسرة الثانية]\n"
        "صاحت والدمع بادي .. بشر گطعت إفادي\n"
        "ما أنشدك على أولادي .. على حسين النشد كله\n"
    )
    ov_bad = hds.audit_single_pass_poem_overload_v65(crammed_full_poem, stage_role="stage_1_root")
    assert ov_bad["single_pass_overload_blocked"] is True
    assert ov_bad["nazla_section_count"] == 2
    assert hds.audit_iraqi_latmiya_preflight_v64(crammed_full_poem)["v64_iraqi_preflight_passed"] is False

    pkg = hds.build_multipart_json_and_compose_package_v65(
        crammed_full_poem, title="صوت أم البنين يصيح", dialect="iraqi", maqam="saba", bpm=58
    )
    assert pkg["part_1_stage1_root_stanza1_only"]["anti_cramming_verification"]["single_pass_overload_blocked"] is False
    assert len(pkg["parts_2_to_n_isolated_3line_extends"]) >= 2
    for ext_p in pkg["parts_2_to_n_isolated_3line_extends"]:
        assert ext_p["nc16_three_line_verification"]["single_pass_overload_blocked"] is False
        assert ext_p["method_2_primary_extend_json"]["lyrics_panel_action"] == "OVERWRITE_AND_CLEAR_ALL_PREVIOUS_STAGE_LYRICS"
    assert hds.main(["--build-multipart-package", crammed_full_poem, "--dialect", "iraqi", "--maqam-drone", "saba", "--bpm", "58"]) == 0


def test_v66_iraqi_makharij_pop_drum_gate_and_stereo_karbalaei_master(tmp_path):
    """Verify V66.0–V67.0 Modules 80–81: NC56 word-final vowel ban, V57 single-vowel locks, NC54 stereo master & NC58 pure Axis-1."""
    # 1. NC52 + NC56: Single-internal-vowel Iraqi homograph locks + ZERO word-final vowels ('يا نور عيني', NOT 'نورَ'!)
    raw_ishlon = (
        "[المستهل]\n"
        "(اشلون اعوفك .. عالغبره مطروح)\n"
        "(يا نورٍ عيني .. يا غالي الروح)\n"
        "[النزلة الأولى]\n"
        "جيتك من الخيمه .. مفجوعه بأحزان\n"
        "شفتك على الرمضى .. والصدر نيران\n"
        "[الكسرة الأولى]\n"
        "بعدك يبو اليمه .. والهم دليلي\n"
        "ترضى ارجع وحدي .. ودلالي مجروح\n"
    )
    comp = hds.format_clean_lyrics_for_lyria35(raw_ishlon, dialect="iraqi", target_bpm=60.0)
    cl_txt = comp["clean_lyria35_lyrics"]
    assert "إِشلون" in cl_txt and "اعوفك" in cl_txt and "عالغَبره" in cl_txt
    assert "يا نور عيني" in cl_txt and "نورَ" not in cl_txt and "\u064D" not in cl_txt
    assert "الرَمضى" in cl_txt and "والصَدُر" in cl_txt
    assert "بَعدك" in cl_txt and "يَبو اليِمّه" in cl_txt and "والهَمّ" in cl_txt
    assert "تِرضى ارجع" in cl_txt and "ودَلّالي" in cl_txt
    # Verify بالغبره & سكينه fixes
    fix_extra = hds.format_clean_lyrics_for_lyria35("بالغبره وسكينه", dialect="iraqi")["clean_lyria35_lyrics"]
    assert "بالغَبره" in fix_extra and "بَال" not in fix_extra and "وسِكينه" in fix_extra
    assert hds.format_clean_lyrics_for_lyria35(cl_txt, dialect="iraqi")["clean_lyria35_lyrics"] == cl_txt
    assert hds.audit_iraqi_latmiya_preflight_v64(cl_txt, target_bpm=60.0)["v64_iraqi_preflight_passed"] is True

    # NC56: Verify audit_iraqi_latmiya_preflight_v64 HARD-BLOCKS 'يا نورَ عيني' (word-final Fatha -> 'نورا'!), أَرِدّ, سهرانه, etc.
    noura_bug_poem = "[المستهل]\n(إِشلون أعوفك .. عالغَبره مطروح)\n(يا نورَ عيني .. يا غالي الروح)\n"
    pf_noura = hds.audit_iraqi_latmiya_preflight_v64(noura_bug_poem, target_bpm=60.0)
    assert pf_noura["v64_iraqi_preflight_passed"] is False
    assert any("NC56" in x for x in pf_noura["fusha_grammar_leaks"])

    flawed_v65_1 = (
        "[المستهل]\n"
        "(إِشلون أعوفك .. عالغبره مطروح)\n"
        "(يا نورٍ عيني .. يا غالي الروح)\n"
        "[الكسرة الأولى]\n"
        "سهرانه عالتلّه .. والهم دليلي\n"
        "تِرضى أَرِدّ وحدي .. ودَلّالي مجروح\n"
    )
    pf_flawed = hds.audit_iraqi_latmiya_preflight_v64(flawed_v65_1, target_bpm=60.0)
    assert pf_flawed["v64_iraqi_preflight_passed"] is False
    assert pf_flawed["fusha_grammar_leaks"]
    assert len(pf_flawed["lyria_g2p_cluster_landmines"]) >= 4

    # 2. NC58: Pure Axis-1 Majlis Sovereignty — ZERO instrument names, ZERO 13-item negation list, Baritone anchor restored!
    pkg67 = hds.build_multipart_json_and_compose_package_v65(
        cl_txt, title="إشلون أعوفك", dialect="iraqi", maqam="saba_zamzam", bpm=60
    )
    p1_json = pkg67["part_1_stage1_root_stanza1_only"]["method_2_primary_stage_json"]
    snd67 = p1_json["sound_description"].lower()
    for banned_tok in ("violin", "cello", "ney", "oud", "guitar", "electric bass", "darbuka", "modern", "55-110"):
        assert banned_tok not in snd67
    assert "baritone radood" in snd67 and "no high-pitch screaming" in snd67
    assert "strictly 100% pure human vocal acapella" in snd67
    assert isinstance(p1_json["lyrics_register_verbatim"], list)
    assert hds.validate_spectral_occupancy_v63(p1_json)["nc39_passed"] is True

    # 3. NC54: True Stereo Mid-Side Karbalaei Studio Mastering preserves stereo width & reinforces <360 Hz chest-latm
    sr = 48000
    dur = 4.0
    t_s = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    mid_voc = 0.28 * np.sin(2.0 * np.pi * 196.0 * t_s) + 0.12 * np.sin(2.0 * np.pi * 1380.0 * t_s)
    # Add periodic 64 BPM sub-chest pulses + wide stereo strings difference in Side
    beat_p = int((60.0 / 64.0) * sr)
    for b_pos in range(0, len(t_s) - 4000, beat_p):
        tb = np.linspace(0.0, 0.08, int(0.08 * sr), endpoint=False)
        mid_voc[b_pos : b_pos + len(tb)] += 0.20 * np.sin(2.0 * np.pi * 68.0 * tb) * np.exp(-25.0 * tb)
    side_str = 0.11 * np.sin(2.0 * np.pi * 440.0 * t_s + 0.7)
    st_in = np.column_stack((mid_voc + side_str, mid_voc - side_str))
    in_st_wav = tmp_path / "stereo_studio_in.wav"
    out_st_wav = tmp_path / "stereo_studio_master.wav"
    wavfile.write(str(in_st_wav), sr, np.clip(st_in * 32767, -32768, 32767).astype(np.int16))

    m_res = hds.process_audio_file(
        str(in_st_wav),
        str(out_st_wav),
        mode="karbalaei_studio_master",
        bpm=64.0,
        platform_target="streaming",
    )
    assert m_res["stereo_preserved_mid_side"] is True
    assert m_res["reinforced_chest_latm_hits"] >= 3
    assert -15.2 <= m_res["integrated_lufs"] <= -12.8
    assert m_res["true_peak_dbtp"] <= -0.5
    assert m_res["lr_phase_correlation"] >= 0.40
    sr_o, st_out, _, _ = hds.read_wav_any_depth(str(out_st_wav), return_stereo=True)
    assert sr_o == sr and st_out.ndim == 2
    # Confirm true stereo side difference was NOT collapsed to zero!
    assert float(np.std(st_out[:, 0] - st_out[:, 1])) > 0.01


def test_v68_medial_kasra_ban_anti_whip_slap_zafah_darmi_mimar_and_vocal_forward_waqar(tmp_path):
    """Verify V68.0 Module 82 (NC59-NC62): Medial-Kasra & مسفوح ban, soft chest thud, Zafah/Darmi/Mimar & Vocal-Forward Waqar."""
    # 1. NC59: Medial Epenthetic Kasra CِC Elongation Ban ('الخِدِر->الخدر', 'الجَرِح->الجَرح', 'الدمِع->الدَمع', 'يبن البتوله->يَبن البَتوله')
    healed = hds.format_clean_lyrics_for_lyria35(
        "يبن البتوله والدمِع مفضوح .. ضاع الخِدِر بعدك والجَرِح مفتوح",
        dialect="iraqi",
        target_bpm=60.0,
    )["clean_lyria35_lyrics"]
    assert "يَبن البَتوله" in healed
    assert "والدَمع" in healed and "الدمِع" not in healed
    assert "الخدر" in healed and "الخِدِر" not in healed
    assert "والجَرح" in healed and "والجَرِح" not in healed

    # Verify audit_iraqi_latmiya_preflight_v64 blocks 'مسفوح' (sung 'مَسكوح' in 4/6 takes) & explicit medial Kasra 'الخِدِر / الجَرِح'
    bad_r4 = (
        "[المستهل]\n"
        "(إِشلون أعوفك .. عالغَبره مطروح)\n"
        "(يَبن البَتوله .. والدمِع مسفوح)\n"
        "[النزلة الأولى]\n"
        "ضاع الخِدِر بَعدك .. والجَرِح مفتوح\n"
    )
    pf_r4 = hds.audit_iraqi_latmiya_preflight_v64(bad_r4, target_bpm=60.0)
    assert pf_r4["v64_iraqi_preflight_passed"] is False
    assert any("مسفوح" in lm for lm in pf_r4["lyria_g2p_cluster_landmines"])
    assert sum(1 for lm in pf_r4["lyria_g2p_cluster_landmines"] if "NC59 Medial Kasra" in lm) >= 3

    clean_v68 = (
        "[المستهل]\n"
        "(إِشلون أعوفك .. عالغَبره مطروح)\n"
        "(يَبن البَتوله .. ودَمْعي مفضوح)\n"
        "[النزلة الأولى]\n"
        "جيتك من الخيمه .. مفجوعه بأحزان\n"
        "شِفتك على الرَمضى .. غافي وعطشان\n"
        "ناديت يا خويه .. والصَدُر نيران\n"
        "ضاع الخدر بَعدك .. والجَرح مفتوح\n"
    )
    assert hds.audit_iraqi_latmiya_preflight_v64(clean_v68, target_bpm=60.0)["v64_iraqi_preflight_passed"] is True

    # 2. NC60: Soft low-frequency chest thud prompt (zero 'bare-palm' whip-slap trigger) & 180s multi-chunk piano calibration
    pkg68 = hds.build_multipart_json_and_compose_package_v65(
        clean_v68, title="إشلون أعوفك", dialect="iraqi", maqam="saba_zamzam", bpm=60
    )
    snd68 = pkg68["part_1_stage1_root_stanza1_only"]["method_2_primary_stage_json"]["sound_description"].lower()
    assert "deep low-frequency muffled chest thud pulse only" in snd68
    assert "no sharp slap" in snd68 and "no whip crack" in snd68 and "no handclaps" in snd68
    assert "bare-palm" not in snd68

    # 3. NC61: Complete 2-Wing Sacred/Celebratory Taxonomy ('zafah', 'mawlid', '--validate-darmi', '--validate-mimar')
    assert "1_elegiac_and_hussaini_arts" in hds.SACRED_AND_CELEBRATORY_ARTS_TAXONOMY_V68
    assert "2_celebratory_and_spiritual_arts" in hds.SACRED_AND_CELEBRATORY_ARTS_TAXONOMY_V68
    assert len(hds.WAQAR_AND_MODERNIZATION_LAWS_V68) == 5

    zaf = hds.build_vocal_genre_profile(genre="zafah", dialect="iraqi", maqam="rast", bpm=104)
    assert zaf["uses_chest_latm"] is False
    assert zaf["uses_musical_instruments"] is False
    assert zaf["fiqh_non_lahwi_compliant"] is True
    assert "zero musical instruments" in zaf["sound_prompt"].lower()

    maw = hds.build_vocal_genre_profile(genre="mawlid", dialect="bahrani", maqam="ajam", bpm=100)
    assert maw["uses_chest_latm"] is False and maw["uses_musical_instruments"] is False

    darmi_ok = hds.validate_darmi_couplet("يا خويه گوم اشوفك عالنهر عطشان .. ضاع الخدر بعدك واحترگ صيوان")
    assert darmi_ok["is_valid_darmi"] is True
    assert hds.validate_darmi_couplet("شطر يتيم فقط")["is_valid_darmi"] is False

    mimar_ok = hds.validate_mimar_stanza(
        "يا دار وين احبابنا الطيبين\nراحوا وظلت وحشة الصيوانين\nبچيت عليهم بالدمع والعلين\nظليت وحدي ومهجتي عالجمر"
    )
    assert mimar_ok["is_valid_mimar"] is True
    assert hds.validate_mimar_stanza("سطر واحد\nسطر ثاني")["is_valid_mimar"] is False

    # 4. NC62: Vocal-Forward Sovereignty Gate (blocks buried vocals < +1.5 dB; karbalaei_studio_master enforces >= +3.5 dB!)
    sr = 16000
    t_arr = np.linspace(0.0, 4.0, 4 * sr, endpoint=False)
    buried_mid = 0.08 * np.sin(2.0 * np.pi * 220.0 * t_arr) + 0.05 * np.sin(2.0 * np.pi * 900.0 * t_arr)
    loud_side = 0.30 * np.sin(2.0 * np.pi * 650.0 * t_arr + 0.6)
    st_buried = np.column_stack((buried_mid + loud_side, buried_mid - loud_side))
    vf_bad = hds.measure_vocal_forward_waqar_balance_v68(st_buried, sample_rate=sr)
    assert vf_bad["lead_to_accompaniment_db"] < 1.5
    assert vf_bad["vocal_forward_waqar_passed"] is False

    buried_wav = tmp_path / "buried_pop_mix.wav"
    repaired_wav = tmp_path / "vocal_forward_master.wav"
    wavfile.write(str(buried_wav), sr, np.clip(st_buried * 32767, -32768, 32767).astype(np.int16))
    ev_buried = hds.evaluate_six_pillars_hussaini_work_v65(str(buried_wav), expected_maqam="bayati", target_bpm=60.0)
    assert "pillar_6_mixing_and_mastering" in ev_buried["failed_pillars"]

    m_vf = hds.process_audio_file(str(buried_wav), str(repaired_wav), mode="karbalaei_studio_master", bpm=60.0)
    assert m_vf["vocal_forward_waqar_passed"] is True
    assert m_vf["lead_to_accompaniment_db"] >= 2.5

    assert hds.main(["--genre", "zafah", "--dialect", "iraqi", "--maqam-drone", "rast", "--bpm", "104"]) == 0
    assert hds.main(["--genre", "mawlid", "--dialect", "bahrani", "--bpm", "100"]) == 0
    assert hds.main(["--validate-darmi", "يا خويه گوم اشوفك عالنهر عطشان .. ضاع الخدر بعدك واحترگ صيوان"]) == 0
    assert hds.main(["--validate-mimar", "يا دار وين احبابنا الطيبين\\nراحوا وظلت وحشة الصيوانين\\nبچيت عليهم بالدمع والعلين\\nظليت وحدي ومهجتي عالجمر"]) == 0
    assert hds.main(["--audit-vocal-forward", str(repaired_wav)]) == 0


def test_v69_flowmusic_mechanics_prefix_glottal_anti_gibberish_outro_and_detrended_basim(tmp_path):
    """Verify V69.0 Module 83 (NC63-NC65): ب+أ glottal ban, chorus (...) unwrap, outro cap, Flow Music mechanics & detrended Basim pitch."""
    # 1. NC63-A: Prefix ب+أ glottal drop ('مفجوعه بأحزان' -> 'وبروحي أحزان') & internal liquid Sukun ('ودَمْعي' -> 'ودَمعي')
    v69_healed = hds.format_clean_lyrics_for_lyria35(
        "[المستهل الأول]\n(إِشلون أعوفك .. عالغَبره مطروح)\n(يَبن البَتوله .. ودَمْعي مفضوح)\n[النزلة الأولى]\nجيتك من الخيمه .. مفجوعه بأحزان",
        dialect="iraqi",
        target_bpm=60.0,
        strip_chorus_parentheses=True,
    )["clean_lyria35_lyrics"]
    assert "وبروحي أحزان" in v69_healed and "بأحزان" not in v69_healed
    assert "ودَمعي مفضوح" in v69_healed and "ودَمْعي" not in v69_healed
    assert "(إِشلون" not in v69_healed and "إِشلون أعوفك" in v69_healed

    # Preflight exposes NC63 prefix glottal & (...) overlap risk cleanly via nc63_v69_round5_ready
    pf_glottal = hds.audit_iraqi_latmiya_preflight_v64(
        "[المستهل]\n(إِشلون أعوفك .. عالغَبره مطروح)\n[النزلة الأولى]\nجيتك من الخيمه .. مفجوعه بأحزان\n",
        target_bpm=60.0,
    )
    assert "بأحزان" in pf_glottal["nc63_prefix_glottal_warnings"]
    assert pf_glottal["nc63_lyria35_parentheses_collision_risk"] is True
    assert pf_glottal["nc63_v69_round5_ready"] is False

    # 2. NC64: Multi-part package includes 4s intro cue, unwrapped unison chorus, target_duration 02:07 & [خاتمة صامتة]
    clean_poem_v69 = (
        "[المستهل]\n"
        "(إِشلون أعوفك .. عالغَبره مطروح)\n"
        "(يا نور عيني .. يا غالي الروح)\n"
        "(يَبن البَتوله .. ودَمْعي مفضوح)\n"
        "(يا نور عيني .. يا غالي الروح)\n"
        "[النزلة الأولى]\n"
        "جيتك من الخيمه .. مفجوعه بأحزان\n"
        "شِفتك على الرَمضى .. غافي وعطشان\n"
        "ناديت يا خويه .. والصَدُر نيران\n"
        "ضاع الخدر بَعدك .. والجَرح مفتوح\n"
        "[الكسرة الأولى]\n"
        "بَعدك يَبو اليِمّه .. ياهو يجيلي\n"
        "ذبلانه عالتَلّه .. والهَمّ دليلي\n"
        "تِرضى أرجع وحدي .. ودَلّالي مجروح\n"
    )
    pkg69 = hds.build_multipart_json_and_compose_package_v65(
        clean_poem_v69, title="إشلون أعوفك", dialect="iraqi", maqam="saba_zamzam", bpm=60
    )
    assert "flowmusic_platform_workflow_v69" in pkg69
    p1_root = pkg69["part_1_stage1_root_stanza1_only"]
    assert p1_root["anti_cramming_verification"]["single_pass_overload_blocked"] is False
    comp69 = p1_root["method_1_secondary_compose"]["lyrics"]
    assert "[مقدمة خافتة]" in comp69 and "[خاتمة صامتة]" in comp69
    assert "(إِشلون أعوفك" not in comp69 and "وبروحي أحزان" in comp69 and "ودَمعي مفضوح" in comp69
    assert "ضاع الخدر بَعدك .. والجَرح مفتوح" in comp69 and "تِرضى أرجع وحدي" in comp69
    p1_j69 = p1_root["method_2_primary_stage_json"]
    assert p1_j69["target_duration"] == "02:07"
    assert "brief 4-second deep muffled chest thud heartbeat intro" in p1_j69["sound_description"].lower()
    assert hds.main(["--explain-flowmusic"]) == 0

    # 3. NC65: Linear-detrended stability passes sweeping Karbalaei portamento slides & 266 Hz Tenor-Baritone Wasat/Jawab
    sr = 16000
    dur = 6.0
    t_arr = np.linspace(0.0, dur, int(sr * dur), endpoint=False)
    glide_f0 = 266.0 * (2.0 ** ((-0.40 * t_arr + 7.0 * np.sin(2.0 * np.pi * 5.0 * t_arr) / 100.0) / 12.0))
    ph_glide = 2.0 * np.pi * np.cumsum(glide_f0) / float(sr)
    sig_glide = 0.35 * (np.sin(ph_glide) + 0.45 * np.sin(2.0 * ph_glide))
    wav_glide = tmp_path / "karbalaei_clean_glide_266hz.wav"
    wavfile.write(str(wav_glide), sr, (sig_glide * 32767).astype(np.int16))
    stab_glide = hds.measure_vocal_stability_and_throat_quality_v65(str(wav_glide))
    assert stab_glide["held_note_wobble_cents"] <= 28.0
    assert stab_glide["median_vocal_f0_hz"] > 240.0
    assert stab_glide["strained_throat_harshness"] is False
    assert stab_glide["stability_passed"] is True


def test_v70_official_lyria35_structure_fusha_firewall_and_four_sacred_arts():
    """Verify V70.0 Module 84 (NC66-NC69): Fusha Qaf firewall, NC67 self-veto fix, NC68 clean Extend & NC69 4 Sacred Arts."""
    # 1. NC66: Fusha Qaf sovereignty — Classical Arabic 'قلبي / أقول / حقه / قبلك' MUST NEVER turn into colloquial 'گ'!
    fusha_tw = hds.format_clean_lyrics_for_lyria35(
        "يا ربّ قلبي بالرجاء يقول .. الصبر في درب الهدى مقبول",
        dialect="fusha",
        target_bpm=74.0,
    )["clean_lyria35_lyrics"]
    assert "قلبي" in fusha_tw and "يقول" in fusha_tw and "الصبر" in fusha_tw
    assert "گ" not in fusha_tw and "الصَبُر" not in fusha_tw

    # Expanded NC63-A/NC66 prefix-glottal healing in colloquial Iraqi
    iq_glottal = hds.format_clean_lyrics_for_lyria35(
        "شلت الجرح بإيدي .. وبأحزاني صحت بأنين وبألم",
        dialect="iraqi",
        target_bpm=60.0,
    )["clean_lyria35_lyrics"]
    assert "بيدي" in iq_glottal and "وبروحي أحزاني" in iq_glottal
    assert "بالأنين" in iq_glottal and "بالألم" in iq_glottal

    # 2. NC67 + NC68: Unwrapped V70 Mustahal passes nc63_v69_round5_ready=True, symmetric 34s Mustahals & clean Extend sound
    ishlon_full = (
        "[المستهل]\n"
        "(إِشلون أعوفك .. عالغَبره مطروح)\n"
        "(يا نور عيني .. يا غالي الروح)\n"
        "(يَبن البَتوله .. ودَمْعي مفضوح)\n"
        "(يا نور عيني .. يا غالي الروح)\n"
        "[النزلة الأولى]\n"
        "جيتك من الخيمه .. مفجوعه بأحزان\n"
        "شِفتك على الرَمضى .. غافي وعطشان\n"
        "ناديت يا خويه .. والصَدُر نيران\n"
        "ضاع الخدر بَعدك .. والجَرح مفتوح\n"
        "[الكسرة الأولى]\n"
        "بَعدك يَبو اليِمّه .. ياهو يجيلي\n"
        "ذبلانه عالتَلّه .. والهَمّ دليلي\n"
        "تِرضى أرجع وحدي .. ودَلّالي مجروح\n"
        "[النزلة الثانية]\n"
        "يمّك وگف دَمعي .. يحرس جراحك\n"
        "يا خويه ما يطفى .. نوحي بصياحك\n"
        "عالتَلّه أتانيّك .. يمتى صباحك\n"
    )
    lat_pkg = hds.build_omni_sacred_vocal_package_v70(
        ishlon_full,
        genre="latmiya",
        title="إشلون أعوفك",
        dialect="iraqi",
        maqam="saba_zamzam",
        bpm=60,
        lyria_model="lyria-3.5",
    )
    assert lat_pkg["preflight_orthoepy_and_prosody_audit"]["v64_iraqi_preflight_passed"] is True
    assert lat_pkg["preflight_orthoepy_and_prosody_audit"]["nc63_v69_round5_ready"] is True
    p1_lat = lat_pkg["flowmusic_package"]["part_1_stage1_root_stanza1_only"]
    assert "[Intro] -> [Chorus] -> [Verse 1] -> [Bridge] -> [Chorus] -> [Outro]" in p1_lat["method_2_primary_stage_json"]["sound_description"]
    canon_lyrics = p1_lat["method_1_secondary_compose"]["compose_canonical_lyria35_lyrics"]
    assert "[Chorus]" in canon_lyrics and "[Verse 1]" in canon_lyrics and "[Bridge]" in canon_lyrics
    assert "[Intro]" not in canon_lyrics and "[Outro]" not in canon_lyrics
    ext_parts = lat_pkg["flowmusic_package"]["parts_2_to_n_isolated_3line_extends"]
    assert len(ext_parts) >= 1
    ext_snd = ext_parts[0]["method_2_primary_extend_json"]["sound_description"].lower()
    assert "4-second" not in ext_snd and "2:05" not in ext_snd

    # 3. NC69: Test Na'i (0 BPM Abudhiyah), Tawashih (Fusha Hijaz), and Nasheed (Fusha Bayati) packages & CLI
    nai_pkg = hds.build_omni_sacred_vocal_package_v70(
        "أَنَا المَهْضُومُ يَا زَهْرَاءُ وَجْدِي\nعَلَى الخَدَّيْنِ دَمْعُ العَيْنِ وَجْدِي\nبِأَرْضِ الطَّفِّ ظَامِي القَلْبِ وَجْدِي\nغَرِيبُ الدَّارِ مَسْلُوبُ الهَوِيَّه",
        genre="nai",
        dialect="iraqi",
        maqam="lami",
        bpm=0,
        lyria_model="lyria-3.5",
    )
    assert nai_pkg["detected_nai_meter"] == "abudhiyah"
    assert nai_pkg["bpm"] == 0 and "lami" in nai_pkg["method_2_primary_stage_json"]["sound_description"].lower()

    tw_pkg = hds.build_omni_sacred_vocal_package_v70(
        "[المطلع]\nمولاي صلّ وسلّم دائماً أبدا .. على حبيبك خير الخلق كلّهم\n[الدور]\nيا ربّ قلبي بباب الجود يبتهل .. يقول أنت رجائي حين أرتحل",
        genre="tawashih",
        dialect="fusha",
        maqam="hijaz",
        bpm=74,
        lyria_model="lyria-3.5",
    )
    assert tw_pkg["nc66_fusha_qaf_firewall_active"] is True
    assert "قلبي" in tw_pkg["method_1_secondary_compose"]["lyrics"]
    assert "يقول" in tw_pkg["method_1_secondary_compose"]["lyrics"]
    assert "گ" not in tw_pkg["method_1_secondary_compose"]["lyrics"]

    ns_pkg = hds.build_omni_sacred_vocal_package_v70(
        "[اللازمة]\nنور الهدى في قلبي أشرقا\n[المقطع الأول]\nيقول فؤادي للورى صادقاً",
        genre="nasheed",
        dialect="fusha",
        maqam="bayati",
        bpm=90,
        lyria_model="lyria-3.5",
    )
    assert ns_pkg["nc66_fusha_qaf_firewall_active"] is True
    assert "قلبي" in ns_pkg["method_1_secondary_compose"]["lyrics"]

    assert hds.main(["--build-sacred-package", "يا خويه گوم اشوفك عالنهر عطشان .. ضاع الخدر بعدك واحترگ صيوان", "--genre", "nai", "--maqam-drone", "lami"]) == 0
    assert hds.main(["--build-sacred-package", "[المطلع]\nيا رب قلبي يقول الله", "--genre", "tawashih", "--dialect", "fusha"]) == 0
    assert hds.main(["--build-sacred-package", "[اللازمة]\nنور الهدى في قلبي", "--genre", "nasheed", "--dialect", "fusha"]) == 0


def test_v71_round7_medial_gemination_ban_zero_inversion_and_kasra_wannah_mastery(tmp_path):
    """Verify V71.0 Module 85 (NC70-NC74): medial-vowel gemination ban, zero-inversion acoustics, [Verse 2] outline & studio master."""
    # 1. NC70: Medial short vowels on plain stems ('كفَن', 'سَنَد', 'تِقبَل', 'الدُخّان', 'التِربان') are caught as G2P gemination/glide traps
    pf_bad = hds.audit_iraqi_latmiya_preflight_v64(
        "[المستهل]\nظَلّيت وحدي .. بليل الظلام\n[النزلة الأولى]\nجيتك من الدُخّان .. ودَلّالي مذبوح\n"
        "شفتك على التِربان .. ومغَطّى بجروح\nأمسح دماك بدمع .. والعَبره ما تروح\nجسمك بلايا كفَن .. مطروح بالسهام\n",
        target_bpm=60.0,
        allow_unwrapped_mustahal=True,
    )
    assert pf_bad["v64_iraqi_preflight_passed"] is False
    joined_traps = " | ".join(pf_bad["lyria_g2p_cluster_landmines"])
    assert "كفَن" in joined_traps and "الدُخّان" in joined_traps and "التِربان" in joined_traps

    # Clean V71 poem with plain unambiguous stems + surgical homograph locks ('والعَبره', 'دَلّالي', 'عالتُربه', 'ظَلّيت') passes 100%!
    clean_v71_poem = (
        "[المستهل]\n"
        "ظليت وحدي .. بليل الظلام\n"
        "عالتربه جسمك .. وتصيح الأيتام\n"
        "صدرك كسير .. ومرضوضه العظام\n"
        "عالتربه جسمك .. وتصيح الأيتام\n"
        "[النزلة الأولى]\n"
        "جيتك من الدخان .. ودلالي مذبوح\n"
        "شفتك على التربان .. ومغطى بجروح\n"
        "أمسح دماك بدمع .. والعبره ما تروح\n"
        "جسمك بلايا كفن .. مطروح بسهام\n"
        "[الكسرة الأولى]\n"
        "رقيه تلوذ بثوبي .. وتنادي عالماي\n"
        "ترجف بليل الخوف .. وما ظل سند وياي\n"
        "خويه بظلام الطف .. ما تقبل تنام\n"
        "[النزلة الثانية]\n"
        "صديت للمشرعه .. أنخى أبو الجود\n"
        "يم النهر طايح .. ومقطوعه الزنود\n"
        "والعيله بالصحرا .. تنتظره يعود\n"
    )
    pkg71 = hds.build_omni_sacred_vocal_package_v70(
        clean_v71_poem,
        genre="latmiya",
        title="ظليت وحدي بليل الظلام",
        dialect="iraqi",
        maqam="saba_zamzam",
        bpm=60,
        lyria_model="lyria-3.5",
    )
    assert pkg71["preflight_orthoepy_and_prosody_audit"]["v64_iraqi_preflight_passed"] is True
    assert pkg71["preflight_orthoepy_and_prosody_audit"]["nc63_v69_round5_ready"] is True

    # 2. NC71 + NC72 + NC73: Zero-inversion positive sound prompt, monophonic Zannah, [Verse 2] anti-cutoff & zero silent Arabic tags
    m1 = pkg71["flowmusic_package"]["part_1_stage1_root_stanza1_only"]["method_1_secondary_compose"]
    pos_snd = m1["sound_v71_zero_inversion_positive"].lower()
    for banned_neg_token in ("piano", "oud", "strings", "drums", "whip", "slap", "handclaps", "vocal-pad"):
        assert banned_neg_token not in pos_snd
    assert "monophonic human zannah" in pos_snd
    assert "[Intro] -> [Chorus] -> [Verse 1] -> [Verse 2] -> [Chorus] -> [Outro]" in m1["sound_v71_zero_inversion_positive"]
    v2_lyrics = m1["compose_v71_verse2_no_bridge_cutoff_lyrics"]
    assert "[Verse 2]" in v2_lyrics and "[Bridge]" not in v2_lyrics
    assert "والعَبره" in v2_lyrics and "عالتُربه" in v2_lyrics and "ظَلّيت" in v2_lyrics and "دَلّالي" in v2_lyrics
    assert "كفَن" not in v2_lyrics and "كفن" in v2_lyrics
    j_verb = m1["json_v71_zero_stage_leak_verbatim"]
    assert "[مقدمة خافتة]" not in j_verb and "[خاتمة صامتة]" not in j_verb

    # 3. NC74: Upgraded karbalaei_studio_master (215 Hz mud cleanup + 62 Hz chest warmth + >= 3.8 dB Vocal-Forward)
    sr = 44100
    t_s = np.linspace(0.0, 2.0, sr * 2, endpoint=False)
    lead_sig = 0.25 * np.sin(2.0 * np.pi * 196.0 * t_s) + 0.08 * np.sin(2.0 * np.pi * 62.0 * t_s)
    side_sig = 0.06 * np.sin(2.0 * np.pi * 392.0 * t_s)
    in_wav = tmp_path / "v71_in.wav"
    out_wav = tmp_path / "v71_master.wav"
    stereo_pcm = np.clip(np.column_stack((lead_sig + side_sig, lead_sig - side_sig)) * 32767.0, -32767, 32767).astype(np.int16)
    wavfile.write(str(in_wav), sr, stereo_pcm)
    res_m = hds.master_lyria_studio_latmiya_v66(str(in_wav), str(out_wav), bpm=60.0, no_synth_rhythm=True)
    assert res_m["vocal_forward_waqar_passed"] is True
    assert res_m["lead_to_accompaniment_db"] >= 3.8


def test_v72_round8_regression_cure_full_3min_architecture_and_phonotactics():
    """Verify V72.0 Module 86 (NC75-NC79): Hybrid acapella gate, C1 anchors, cross-word phonotactics & 3-min 4x4 layout."""
    # 1. NC76: Detect all 5 Round-7/Round-8 cross-word & metrical singing traps before auto-healing
    flawed_poem = (
        "[المستهل]\n"
        "ظَلّيت وحدي .. بليل الظلام\n"
        "عالتُربه جسمك .. وتصيح الأيتام\n"
        "صَدرك كَسير .. ومَرضوضه العظام\n"
        "صَدرك سَليب .. ومَرضوضه العظام\n"
        "[النزلة الأولى]\n"
        "جيتك من الدخان .. ودَلّالي مذبوح\n"
        "شفتك على التربان .. ومغَطّى بجروح\n"
        "أمسح دماك بدمع .. والعَبره ما تروح\n"
        "جسمك بلايا كفن .. مطروح بسهام\n"
        "[الكسرة الأولى]\n"
        "رُقيّه تلوذ بثوبي .. وتنادي عالماي\n"
        "ترجف بليل الخوف .. وما ظل سند وياي\n"
        "خويه بظلام الطف .. ما تقبل تنام\n"
    )
    ph_raw = hds.audit_arabic_singing_phonotactics_v72(flawed_poem, auto_heal=False)
    assert ph_raw["nc76_phonotactics_clean"] is False
    assert ph_raw["identical_boundary_collisions"]  # صدرك كسير (ك+ك)
    assert ph_raw["labial_nasal_glides"]  # سليب ومرضوضه (ب+وم)
    assert ph_raw["superheavy_cvvc_cc_clusters"]  # دماك بدمع & مطروح بسهام
    assert ph_raw["iambic_cadence_gemination_traps"]  # بلايا كفن
    assert ph_raw["asymmetric_3line_bridge_sections"]  # 3-line الكسرة inside 4-line poem

    # 2. Auto-heal + 4x4 symmetric 16-line V72 poem passes 100% clean phonotactics & preflight!
    v72_symmetric_poem = (
        "[المستهل]\n"
        "ظليت وحدي .. بليل الظلام\n"
        "عالتربه جسمك .. وتصيح الأيتام\n"
        "صدرك جريح .. ومرضوضه العظام\n"
        "عالتربه جسمك .. وتصيح الأيتام\n"
        "[النزلة الأولى]\n"
        "جيتك من الدخان .. ودلالي مذبوح\n"
        "شفتك على التربان .. ومغطى بجروح\n"
        "أمسح دما نحرك .. والعبره ما تروح\n"
        "جسمك بلا تكفين .. دامي من السهام\n"
        "[الكسرة الأولى]\n"
        "رقيه تلوذ بثوبي .. وتنادي عالماي\n"
        "ترجف بليل الخوف .. وما ظل سند وياي\n"
        "تندب يبو السجاد .. ما تسمع نداي\n"
        "خويه بظلام الطف .. ما تقبل تنام\n"
    )
    ph_clean = hds.audit_arabic_singing_phonotactics_v72(v72_symmetric_poem, auto_heal=True)
    assert ph_clean["nc76_phonotactics_clean"] is True
    pkg72 = hds.build_omni_sacred_vocal_package_v70(
        v72_symmetric_poem,
        genre="latmiya",
        title="ظليت وحدي بليل الظلام",
        dialect="iraqi",
        maqam="saba_zamzam",
        bpm=60,
        lyria_model="lyria-3.5",
    )
    assert pkg72["preflight_orthoepy_and_prosody_audit"]["v64_iraqi_preflight_passed"] is True
    m1_72 = pkg72["flowmusic_package"]["part_1_stage1_root_stanza1_only"]["method_1_secondary_compose"]
    snd72 = m1_72["sound_v72_hybrid_acapella_3min"]
    assert "لطمية حسينية عراقية كربلائية" in snd72
    assert "zero musical instruments" in snd72.lower() and "no synthesizer" in snd72.lower()
    assert "58 hz" not in snd72.lower() and "whip" not in snd72.lower() and "vocal-pad" not in snd72.lower()
    assert "zero delayed call-and-response echo" in snd72.lower()
    assert "[Intro] -> [Chorus] -> [Verse 1] -> [Bridge] -> [Chorus] -> [Outro]" in snd72

    lyr72 = m1_72["compose_v72_full_3min_4x4_lyrics"]
    assert "الظَلام" in lyr72 and "الدُخان" in lyr72 and "التُربان" in lyr72 and "تِلوذ" in lyr72
    assert "صَدرك جَريح" in lyr72 and "تَكفين" in lyr72 and "تِندب يَبو السَجّاد" in lyr72
    assert "[Bridge]" in lyr72 and m1_72["json_v72_full_3min_stage_payload"]["target_duration"] == "02:55"
    assert hds.main(["--audit-phonotactics", flawed_poem]) == 0


def test_v73_round9_makharij_precision_modern_studio_and_creative_melodic_freedom():
    """Verify V73.0 Module 87 (NC81-NC84): Round-9 Iraqi Makharij traps, Modern Studio style & Creative Melodic prompts."""
    # 1. NC81: Detect all 4 Round-9 Iraqi G2P & dialect collisions before healing
    round9_poem = (
        "[المستهل]\n"
        "ظَلّيت وحدي .. بليل الظَلام\n"
        "عالتُربه جِسمك .. وتصيح الأيتام\n"
        "صَدرك جَريح .. ومَرضوضه العظام\n"
        "عالتُربه جِسمك .. وتصيح الأيتام\n"
        "[النزلة الأولى]\n"
        "جيتك من الدُخان .. ودَلّالي مذبوح\n"
        "شِفتك على التُربان .. ومغَطّى بجروح\n"
        "أمسَح دِما نَحرك .. والعَبره ما تروح\n"
        "جِسمك بلا تَكفين .. دامي من السِهام\n"
        "[الكسرة الأولى]\n"
        "رُقيّه تِلوذ بثوبي .. وتنادي عالماي\n"
        "تِرجف بليل الخوف .. وما ظل سند وياي\n"
        "تِندب يَبو السَجّاد .. ما تِسمع نِداي\n"
        "خويه بظَلام الطَف .. ما تقبل تنام\n"
    )
    raw_v73 = hds.audit_iraqi_makharij_and_dialect_v73(round9_poem, auto_heal=False)
    assert raw_v73["nc81_makharij_and_dialect_clean"] is False
    assert raw_v73["dima_before_nun_tanween_traps"]
    assert raw_v73["jismak_affrication_and_nasal_traps"]
    assert raw_v73["tiqbal_tinam_dialect_split_traps"]
    assert raw_v73["dhal_devoicing_traps"]

    healed_v73 = hds.audit_iraqi_makharij_and_dialect_v73(round9_poem, auto_heal=True)
    assert healed_v73["nc81_makharij_and_dialect_clean"] is True
    assert healed_v73["auto_healed"] is True
    h_txt = healed_v73["healed_poem"]
    assert "عالتُربه طايح" in h_txt and "چِسمك" not in h_txt and "جِسمك" not in h_txt
    assert "أمسَح دِما شيبك" in h_txt and "دِما نَحرك" not in h_txt
    assert "مَرمي بلا تَكفين" in h_txt and "ما تِرضى تنام" in h_txt and "وما ظَل سند" in h_txt

    # Plain 'جسمك' stays un-kasra'd in format_clean_lyrics_for_lyria35 while 'وما ظل' locks Fatha 'ظَل'
    shaped_clean = hds.format_clean_lyrics_for_lyria35("جسمك وما ظل", dialect="iraqi")["clean_lyria35_lyrics"]
    assert "جسمك" in shaped_clean and "جِسمك" not in shaped_clean and "ظَل" in shaped_clean

    # 2. NC82 + NC83 + NC84: Dual-Style (Traditional Majlis & Modern Studio) + Creative Melodic Freedom + Compose lock
    mod_pkg = hds.build_omni_sacred_vocal_package_v70(
        round9_poem,
        genre="latmiya",
        title="ظليت وحدي بليل الظلام",
        dialect="iraqi",
        latmiya_style="modern_studio",
        lyria_model="lyria-3.5",
    )
    assert mod_pkg["latmiya_style"] == "modern_studio"
    assert mod_pkg["maqam"] == "kurd"
    assert mod_pkg["bpm"] == 62
    assert mod_pkg["nc81_makharij_and_dialect_audit"]["nc81_makharij_and_dialect_clean"] is True
    assert "--vocal-stacking" in mod_pkg["local_dsp_mastering_cli"]

    m1_mod = mod_pkg["flowmusic_package"]["part_1_stage1_root_stanza1_only"]["method_1_secondary_compose"]
    snd_trad = m1_mod["sound_v73_traditional_creative_3min"]
    snd_mod = m1_mod["sound_v73_modern_studio_creative_3min"]
    assert m1_mod["sound_v73_selected"] == snd_mod
    assert "لطمية حسينية عراقية حديثة" in snd_mod
    assert "creative melodic freedom" in snd_mod.lower()
    assert "maqam kurd and nahawand-bayati" in snd_mod.lower()
    assert "[0:00" not in snd_mod and "[0:00" not in snd_trad  # NC83: zero rigid inline timestamp bloat
    assert "58 hz" not in snd_mod.lower() and "piano" in snd_mod.lower() and "no piano" in snd_mod.lower()
    assert "STRICT_100_PERCENT_VERBATIM" in m1_mod["json_v73_verbatim_locked_payload"]["verbatim_rewrite_ban"]

    assert hds.main(["--audit-makharij-v73", round9_poem]) == 0
    assert hds.main(["--audit-makharij", round9_poem]) == 0
    assert (
        hds.main(
            [
                "--build-sacred-package",
                round9_poem,
                "--genre",
                "latmiya",
                "--latmiya-style",
                "modern_studio",
                "--dialect",
                "iraqi",
            ]
        )
        == 0
    )


def test_v73_clean_zero_collision_architecture():
    """Verify zero duplicate symbols, zero orphaned functions, clean corpus tree, and canonical API aliases."""
    # 1. Clean repository tree: zero obsolete saved_tests_and_checkpoints & root ci.yml, corpus relocated cleanly
    assert not os.path.exists(os.path.join(ROOT_DIR, "saved_tests_and_checkpoints"))
    assert not os.path.exists(os.path.join(ROOT_DIR, "ci.yml"))
    assert os.path.isfile(os.path.join(ROOT_DIR, "references", "corpus", "hussaini_175_corpus_master_index.json"))
    assert os.path.isfile(os.path.join(ROOT_DIR, "references", "corpus", "hussaini_175_latmiyat_swarm_report.md"))

    # 2. AST verification: zero duplicate top-level functions/globals & zero orphaned top-level functions
    dsp_path = os.path.join(SCRIPTS_DIR, "hussaini_dsp_montage.py")
    with open(dsp_path, "r", encoding="utf-8") as fh:
        dsp_src = fh.read()
    with open(__file__, "r", encoding="utf-8") as fh:
        test_src = fh.read()

    tree = ast.parse(dsp_src)
    top_funcs = [n.name for n in tree.body if isinstance(n, ast.FunctionDef)]
    top_vars = [t.id for n in tree.body if isinstance(n, ast.Assign) for t in n.targets if isinstance(t, ast.Name)]
    assert not [k for k, v in collections.Counter(top_funcs).items() if v > 1]
    assert not [k for k, v in collections.Counter(top_vars).items() if v > 1]

    orphaned = [
        fn
        for fn in top_funcs
        if len(re.findall(rf"\b{re.escape(fn)}\b", dsp_src)) <= 1
        and len(re.findall(rf"\b{re.escape(fn)}\b", test_src)) == 0
    ]
    assert not orphaned, f"Orphaned top-level functions detected: {orphaned}"

    # 3. Canonical version-agnostic API aliases point identically without collision
    assert hds.load_constitution is hds.load_v50_0_constitution
    assert hds.MASTER_SOUND_PROMPTS is hds.MASTER_SOUND_PROMPTS_V50
    assert hds.MULTI_MAQAM_MELODIC_FINGERPRINT_LIBRARY is hds.MULTI_MAQAM_MELODIC_FINGERPRINT_LIBRARY_V60
    assert hds.SIX_PILLAR_HUSSAINI_EVALUATION_RUBRIC is hds.SIX_PILLAR_HUSSAINI_EVALUATION_RUBRIC_V65
    assert hds.build_omni_sacred_vocal_package is hds.build_omni_sacred_vocal_package_v70
    assert hds.build_multipart_json_and_compose_package is hds.build_multipart_json_and_compose_package_v65
    assert hds.audit_iraqi_makharij_and_dialect is hds.audit_iraqi_makharij_and_dialect_v73
    assert hds.audit_arabic_singing_phonotactics is hds.audit_arabic_singing_phonotactics_v72
    assert hds.detect_sustained_synth_pad_and_rush is hds.detect_sustained_synth_pad_and_rush_v72
    assert hds.build_dual_style_creative_prompts is hds.build_v73_dual_style_creative_prompts
    assert hds.evaluate_six_pillars_hussaini_work is hds.evaluate_six_pillars_hussaini_work_v65
    assert hds.master_lyria_studio_latmiya is hds.master_lyria_studio_latmiya_v66
    assert hds.build_session_bootstrap_json is hds.build_v63_session_bootstrap_json
    assert hds.plan_staged_word_budget is hds.plan_v63_five_minute_word_budget

    # 4. Harmonized constitution JSON: zero dead scratch paths, zero (...) directive clash, complete upgrade blocks
    const = hds.load_constitution()
    assert (
        const["8_v50_empirical_175_corpus_and_9_schools_modules_54_65"]["empirical_corpus_foundation"]["manifest_path"]
        == "references/corpus/hussaini_175_corpus_master_index.json"
    )
    assert "ZERO '(...)' parentheses" in const["protocol_metadata"]["system_context_directive"]
    for block_key in (
        "v68_0_module_82_upgrades",
        "v70_0_module_84_upgrades",
        "v71_0_module_85_upgrades",
        "v72_0_module_86_upgrades",
        "v73_0_module_87_upgrades",
    ):
        assert block_key in const

    # 5. Clean non-versioned CLI flags & top-level primary_compose_ready makharij healing across all stages
    clean_pkg = hds.build_omni_sacred_vocal_package(
        "[المستهل]\nظليت وحدي .. بليل الظلام\nعالتربه جسمك .. بلا تكفين\nأمسح دما نحرك .. فوق التربان\nوما ظل خدر .. بعدك يحسين\n"
        "[النزلة 1]\nجيتك من الخيمه .. وبروحي أحزان\nشفتك على الرمضى .. غافي وعطشان\nناديت يا خويه .. والصدر نيران\nضاع الخدر بعدك .. والجرح مفتوح",
        genre="latmiya",
        dialect="iraqi",
    )
    assert "primary_compose_ready" in clean_pkg and "secondary_json_ready" in clean_pkg
    assert "عالتُربه طايح" in clean_pkg["primary_compose_ready"]["lyrics"]
    assert "أمسَح دِما شيبك" in clean_pkg["primary_compose_ready"]["lyrics"]
    assert "جسمك" not in clean_pkg["primary_compose_ready"]["lyrics"]
    assert "جسمك" not in " ".join(clean_pkg["secondary_json_ready"]["lyrics_register_verbatim"])
    assert hds.main(["--build-session-bootstrap", "track_a", "--dialect", "iraqi"]) == 0
    assert hds.main(["--plan-staged-workflow", "يا حسين بگلبي\nنور عيني ودربي"]) == 0


def test_v74_mandatory_step0_preconditioning_restoration_and_round10_forensics():
    """Verify V74.0 Module 88 (NC85-NC88): Mandatory Step-0 Pre-Conditioning across all genres, Round-10 Makharij & Modern Zero-Drum/String locks."""
    # 1. NC85: Step-0 Pre-Conditioning surfaced first across ALL 4 sacred arts, zero contradictions, 5-band occupancy valid
    round10_fixture = (
        "[المستهل]\n"
        "دمع العيون يسيل .. بوحشة الميدان\n"
        "يا راية العبّاس .. ونبضة الوجدان\n"
        "عالتَلّه أنادي .. والخيمه دُخان\n"
        "يا راية العبّاس .. ونبضة الوجدان\n"
        "[النزلة الأولى]\n"
        "ناديت عالنَهَر .. وينك يَبو الجود\n"
        "يَم المَشرعه .. مَقطوعه الزنود\n"
        "والعيله بالحَرَم .. تِنتظرك تِعود\n"
        "شِفتك عالرَمضى .. مَرمي وعطشان\n"
        "[الكسرة الأولى]\n"
        "رُقيّه بليل الطَف .. تِرجف وياي\n"
        "تِنحب على صَدري .. وتِسأل عالماي\n"
        "مَبحوح صوتي .. ما تِسمع نِداي\n"
        "ضاع الخدر بَعدك .. والصَدُر نيران\n"
    )
    raw_r10_audit = hds.audit_iraqi_makharij_and_dialect(round10_fixture, auto_heal=False)
    assert raw_r10_audit["nc81_makharij_and_dialect_clean"] is False
    assert raw_r10_audit["feminine_preposition_tanween_traps"]
    assert raw_r10_audit["maqtuah_solar_liaison_traps"]
    assert raw_r10_audit["mashraah_epenthesis_traps"]

    for style_k, exp_track in (
        ("traditional_majlis", "TRACK_A_PURE_ACAPELLA_LATMIYA"),
        ("modern_studio", "TRACK_A_MODERN_STUDIO_VOCAL_SYMPHONY"),
    ):
        pkg_l = hds.build_omni_sacred_vocal_package(
            round10_fixture, genre="latmiya", title="لطمية عاشورائية", dialect="iraqi", latmiya_style=style_k, bpm=58
        )
        assert "step_0_preconditioning_prompt_ready" in pkg_l
        s0 = pkg_l["step_0_preconditioning_prompt_ready"]
        assert s0["credit_cost"] == 0
        assert s0["session_rules"]["memories"] == "OFF"
        boot = s0["producer_chat_bootstrap_json"]
        assert boot["session_bootstrap"]["action"] == "INITIALIZE_AND_LOCK_STATE_ONLY_DO_NOT_GENERATE"
        assert boot["session_bootstrap"]["track_mode"] == exp_track
        assert "53-68 Hz" not in str(boot)
        assert "STRICT_100_PERCENT_VERBATIM_LOCK" in boot["session_bootstrap"]["master_state"]["verbatim_lyrics_lock"]
        assert hds.validate_spectral_occupancy(boot)["nc39_passed"] is True

        # NC86 + NC102: Verify Makharij auto-heals applied in primary_compose_ready & secondary_json_ready
        lyr = pkg_l["primary_compose_ready"]["lyrics"]
        assert "رُقيّه هالليله" in lyr and "رُقيّه بليل" not in lyr and "رُقيّه الليله" not in lyr
        assert "مَگطوع الزنود" in lyr and "مَقطوعه الزنود" not in lyr
        assert "المَشْرَعه" in lyr

        sec_j = pkg_l["secondary_json_ready"]
        assert sec_j["inherit_master_state"] is True
        assert "five_band_positive_occupancy" in sec_j and len(sec_j["sections"]) == 4
        assert "ONCE ONLY" in sec_j["single_line_pass_rule"]

    # NC87: Verify modern_studio Sound purges 'string' & 'Eastern melody' tokens and explicitly bans drum kits & rimshots
    mod_prompts = hds.build_dual_style_creative_prompts(dialect="iraqi", maqam="kurd", bpm=58)
    mod_snd = mod_prompts["sound_v73_modern_studio_creative_3min"].lower()
    assert "string" not in mod_snd and "eastern melody" not in mod_snd
    assert "no drum kit" in mod_snd and "no rimshot" in mod_snd and "iraqi karbalaei husseini" in mod_snd

    # Verify Step-0 Pre-Conditioning on Na'i, Tawashih, and Nasheed + legacy build_flowmusic_json_preconditioning cleanup
    for g_chk, p_chk in (
        ("nai", "يا خويه گوم اشوفك عالنهر عطشان .. ضاع الخدر بعدك واحترگ صيوان"),
        ("tawashih", "[المطلع]\nمولاي صلّ وسلّم دائماً أبدا\n[الدور]\nيا ربّ قلبي بباب الجود يبتهل"),
        ("nasheed", "[اللازمة]\nنور الهدى في قلبي أشرقا\n[المقطع]\nيقول فؤادي للورى صادقاً"),
    ):
        g_pkg = hds.build_omni_sacred_vocal_package(p_chk, genre=g_chk)
        assert "step_0_preconditioning_prompt_ready" in g_pkg
        assert g_pkg["step_0_preconditioning_prompt_ready"]["credit_cost"] == 0

    legacy_pre = hds.build_flowmusic_json_preconditioning()
    assert legacy_pre["action"] == "INITIALIZE_AND_LOCK_STATE_ONLY_DO_NOT_GENERATE"
    assert "ZERO outer (...)" in legacy_pre["acoustic_lock"]["collective_estehlal_choir"]
    assert hds.main(["--build-session-bootstrap", "track_a_modern", "--dialect", "iraqi", "--latmiya-style", "modern_studio"]) == 0
    assert "v74_0_module_88_upgrades" in hds.load_constitution()


def test_v75_lyria4_coproduction_48khz_guide_stem_and_cost_governance(tmp_path):
    """Verify V75.0 Module 89 (NC89-NC94): Lyria 4 5-min Song Plan, >=48s Nai floor, 48 kHz guide stem, stem/inpaint surgery & zero path leaks."""
    mod89 = os.path.join(
        ROOT_DIR,
        "references",
        "modules",
        "module_89_v75_lyria4_coproduction_48khz_5min_and_stem_conditioning.md",
    )
    assert os.path.isfile(mod89)
    assert "v75_0_module_89_upgrades" in hds.load_constitution()

    # 1. NC89: Multi-stanza poem (2 Nazlas + 2 Kasras <= 28 lines) fits in single Lyria 4 5-min Song Plan (48 kHz WAV)
    two_stanza_poem = (
        "[المستهل]\n"
        "يا كربلا بالدمع .. نحيي الليالي\n"
        "نبچي على المظلوم .. بين العوالي\n"
        "ما ننسى عاشوراء .. مهما يجرالي\n"
        "نبچي على المظلوم .. بين العوالي\n"
        "[النزلة الأولى]\n"
        "وگفت على التلّه .. والروح حيرانه\n"
        "أنظر خيام الطف .. بالنار شعلانه\n"
        "والعيله بالصحرا .. تمشي وعطشانه\n"
        "ناديت يا عباس .. ضاعت آمالي\n"
        "[الكسرة الأولى]\n"
        "بالظلمه وحدي .. والدمع يجري\n"
        "مكسور گلبي .. ومنهدم صبري\n"
        "[النزلة الثانية]\n"
        "رديت للميدان .. أدور أحبابي\n"
        "شفت الگمر مطروح .. ومخضب ترابي\n"
        "صحت بحزن مبحوح .. يا داحي البابي\n"
        "إشلون أرد الشام .. مقيد حبالي\n"
    )
    pkg_v75 = hds.build_omni_sacred_vocal_package(two_stanza_poem, genre="latmiya", dialect="iraqi", bpm=58)
    assert pkg_v75["lyria_model"] == "lyria-4"
    assert pkg_v75["target_sample_rate_hz"] == 48000
    assert pkg_v75["fits_single_5min_lyria4_pass"] is True
    assert "[Verse 1]" in pkg_v75["primary_compose_ready"]["lyrics"]
    assert "[Verse 2]" in pkg_v75["primary_compose_ready"]["lyrics"]
    sp5 = hds.build_lyria4_5min_full_song_plan(two_stanza_poem, dialect="iraqi", bpm=58)
    api_body = sp5["gemini_interactions_api_v1beta_payload"]["body"]
    assert api_body["model"] == "lyria-4"
    assert api_body["response_format"]["mime_type"] == "audio/wav"
    assert "system_instruction" not in api_body

    # NC89: >=48s floor on short 2-line Nai in Lyria 4 vs 28s floor in Lyria 3.5
    short_darmi = "يا خويه گوم اشوفك عالنهر عطشان .. ضاع الخدر بعدك واحترگ صيوان"
    nai_l4 = hds.build_omni_sacred_vocal_package(short_darmi, genre="nai", lyria_model="lyria-4")
    nai_l35 = hds.build_omni_sacred_vocal_package(short_darmi, genre="nai", lyria_model="lyria-3.5")
    mm4, ss4 = [int(x) for x in nai_l4["target_duration"].split(":")]
    mm35, ss35 = [int(x) for x in nai_l35["target_duration"].split(":")]
    assert (mm4 * 60 + ss4) >= 48
    assert (mm35 * 60 + ss35) < 48

    # 2. NC90 + NC93: 0-credit 48 kHz vocal-free 24-EDO Maqam + Latm guide stem & 48 kHz end-to-end mastering preservation
    guide_wav = str(tmp_path / "guide_saba_48k.wav")
    g_res = hds.export_lyria4_instrumental_guide_stem(
        guide_wav, maqam="saba_zamzam", bpm=58.0, duration_sec=6.0, guide_mode="style_ref"
    )
    assert os.path.isfile(guide_wav)
    assert g_res["sample_rate_hz"] == 48000
    assert g_res["contains_human_vocals"] is False
    assert g_res["gemini_api_lyria4_upload_safe"] is True
    assert g_res["credit_cost"] == 0
    assert g_res["chest_latm_hits_rendered"] >= 4

    master_48k = str(tmp_path / "master_48k.wav")
    m_res = hds.master_lyria_studio_latmiya(guide_wav, master_48k, bpm=58.0)
    assert m_res["sample_rate"] == 48000

    # 3. NC91 + NC92: Single-Stem Surgery, >=10s Melody-Preserving Lyric Inpaint & Prepend Outpainting
    st_rem = hds.plan_lyria4_coproduction_edit("v1_turn1", "stem_remove", target_stem="drum kit and strings")
    assert st_rem["single_stem_per_turn_rule_enforced"] is True
    assert "Remove all drum kit and strings" in st_rem["prompt_delta"]
    assert st_rem["gemini_interactions_api_v1beta_payload"]["previous_interaction_id"] == "v1_turn1"

    inp_short = hds.plan_lyria4_coproduction_edit(
        "v1_turn1", "lyric_inpaint", start_sec=90.0, end_sec=95.0, new_lyric="سطر مصحح"
    )
    assert inp_short["warnings"]
    inp_clean = hds.plan_lyria4_coproduction_edit(
        "v1_turn1", "lyric_inpaint", start_sec=90.0, end_sec=102.0, section_name="[Bridge]", new_lyric="سطر مصحح"
    )
    assert not inp_clean["warnings"]
    assert "In [Bridge], between 1:30 and 1:42" in inp_clean["prompt_delta"]

    prep = hds.plan_lyria4_coproduction_edit("v1_turn1", "outpaint_prepend", duration_delta_sec=12)
    assert prep["prompt_delta"].startswith("Prepend a 12-second")

    # 4. NC94 + CLI + Zero-Path-Leak Guard
    cost = hds.estimate_lyria4_production_cost(initial_generations=1, edit_turns=2, model="lyria-4")
    assert cost["estimated_total_usd"] == 0.30
    assert "lyria-realtime-exp" in hds.LYRIA4_COPRODUCTION_ARCHITECTURE["deprecated_models_shut_down"]
    assert hds.main(["--estimate-lyria4-cost", "1", "2"]) == 0
    assert hds.main(["--export-lyria4-guide-stem", str(tmp_path / "cli_guide.wav"), "--guide-duration", "4"]) == 0
    assert hds.main(["--plan-lyria4-edit", "v1_abc", "stem_isolate", "lead and backing vocals"]) == 0

    win_usr = "C:" + "\\Users\\"
    posix_usr = "C:" + "/Users/"
    for rel_chk in (
        "SKILL.md",
        "README.md",
        "VERSION",
        os.path.join("scripts", "hussaini_dsp_montage.py"),
        os.path.join("references", "corpus", "hussaini_175_latmiyat_swarm_report.md"),
        os.path.join("references", "modules", "module_77_v63_flow_music_two_layer_json_5band_spectrum_and_hybrid_stem_mastering.md"),
    ):
        with open(os.path.join(ROOT_DIR, rel_chk), "r", encoding="utf-8") as fh_chk:
            txt_chk = fh_chk.read()
        file_usr = "file:///c:" + "/users/"
        assert win_usr not in txt_chk and posix_usr not in txt_chk and file_usr not in txt_chk.lower()


def test_v76_live_aistudio_lyria4_zero_inversion_dual_api_and_zero_collision(tmp_path):
    """Verify V76.0 (NC95-NC100): Arabic-first prompts, zero forbidden instrument tokens, dual v1beta APIs & zero Lyria 3.5 leaks."""
    assert "v76_0_module_89_upgrades" in hds.load_constitution()
    assert hds.build_lyria4_arabic_positive_prompts is hds.build_lyria4_arabic_positive_prompts_v76
    assert hds.build_lyria4_dual_api_payloads is hds.build_lyria4_dual_api_payloads_v76
    assert hds.diagnose_lyria_api_response is hds.diagnose_lyria_api_response_v76
    assert hds.BANNED_LYRIA_INSTRUMENT_KEYWORDS is hds.BANNED_LYRIA_INSTRUMENT_KEYWORDS_V76

    full_28_line_poem = (
        "[المستهل]\n"
        "يا كربلا بالدمع .. نحيي الليالي\n"
        "نبچي على المظلوم .. بين العوالي\n"
        "ما ننسى عاشوراء .. مهما يجرالي\n"
        "نبچي على المظلوم .. بين العوالي\n"
        "[النزلة الأولى]\n"
        "سرت بظلام الليل .. والروح حيرانه\n"
        "أنظر خيام الطف .. بالنار شعلانه\n"
        "والعيله بالصحرا .. تمشي وعطشانه\n"
        "ناديت يا عباس .. ضاعت آمالي\n"
        "[الكسرة الأولى]\n"
        "بالظلمه وحدي .. والدمع يجري\n"
        "مفجوعه بالطف .. ومنهدم صبري\n"
        "ذبلانه عالتله .. ومكسور ظهري\n"
        "من يسمع الونات .. ويرحم لحالي\n"
        "[النزلة الثانية]\n"
        "رديت للميدان .. أدور أحبابي\n"
        "شفت الگمر مطروح .. ومخضب ترابي\n"
        "صحت بحزن مبحوح .. يا داحي البابي\n"
        "إشلون أروح الشام .. مقيد حبالي\n"
        "[الكسرة الثانية]\n"
        "أيتامك بصحرا .. ظلوا ضايعين\n"
        "عالغبره ينحبون .. والمدمع حنين\n"
        "يم النهر ناديت .. يا راعي اليمين\n"
        "ودعتك بدمعي .. وهمي بقى ببالي\n"
    )

    samples = [
        ("latmiya", "traditional_majlis", "iraqi", full_28_line_poem),
        ("latmiya", "modern_studio", "iraqi", full_28_line_poem),
        ("nai", "traditional_majlis", "iraqi", "يا خويه گوم اشوفك عالنهر عطشان .. ضاع الخدر بعدك واحترگ صيوان"),
        ("tawashih", "traditional_majlis", "fusha", "[المطلع]\nمولاي صل وسلّم دائماً أبدا\n[الدور]\nيا رب قلبي بباب الجود يبتهل"),
        ("nasheed", "traditional_majlis", "fusha", "[اللازمة]\nنور الهدى في قلبي أشرقا\n[المقطع]\nيقول فؤادي للورى صادقا"),
    ]

    for g_name, st_name, dl_name, p_txt in samples:
        pkg = hds.build_omni_sacred_vocal_package(
            p_txt, genre=g_name, latmiya_style=st_name, dialect=dl_name, lyria_model="lyria-4"
        )
        serialized = json.dumps(pkg, ensure_ascii=False)

        # NC100: Zero duplicate part_0 key & zero Lyria 3.5 leaks inside any lyria-4 package
        assert "part_0_session_preconditioning_json" not in pkg
        assert "flowmusic_package" not in pkg
        assert not re.findall(r"(?i)lyria[\s_-]*3\.5|lyria35", serialized)

        # NC95: Arabic-first Sound prompt (starts with Arabic & dominant Arabic letters)
        snd = pkg["primary_compose_ready"]["sound"]
        assert re.match(r"^[\u0600-\u06FF]", snd)
        ar_chars = len(re.findall(r"[\u0600-\u06FF]", snd))
        en_chars = len(re.findall(r"[A-Za-z]", snd))
        assert ar_chars > en_chars * 2

        # NC96: Zero forbidden instrument keywords anywhere in Step-0, Compose, Producer JSON, or API payloads
        for zone_key in (
            "step_0_preconditioning_prompt_ready",
            "primary_compose_ready",
            "secondary_json_ready",
            "gemini_api_v1beta_ready",
        ):
            zone_l = json.dumps(pkg[zone_key], ensure_ascii=False).lower()
            for banned_kw in hds.BANNED_LYRIA_INSTRUMENT_KEYWORDS:
                assert not re.search(rf"\b{re.escape(banned_kw)}\b", zone_l), f"Banned '{banned_kw}' leaked in {g_name}/{zone_key}"

        # NC97 + NC98: Dual official Gemini API v1beta contracts (Interactions + generateContent)
        api_dual = pkg["gemini_api_v1beta_ready"]
        assert api_dual["interactions_api"]["headers"]["Api-Revision"] == "2026-05-20"
        assert api_dual["interactions_api"]["body"]["store"] is True
        assert api_dual["interactions_api"]["body"]["response_format"] == {"type": "audio", "mime_type": "audio/wav"}
        mm_in = api_dual["interactions_api"]["body_with_inline_48khz_guide_stem"]["input"]
        assert isinstance(mm_in, list) and len(mm_in) == 2 and mm_in[1]["type"] == "audio"

        gc_cfg = api_dual["generate_content_api"]["body_rest_wav"]["generationConfig"]
        assert gc_cfg["responseModalities"] == ["AUDIO", "TEXT"]
        assert gc_cfg["responseFormat"] == {"audio": {"mimeType": "AUDIO_WAV"}}

        if g_name == "latmiya":
            # NC99 + NC100: Full 28 sung lines preserved without truncation, zero invented [Bridge 2]
            comp_lyr = pkg["primary_compose_ready"]["lyrics"]
            assert "[Bridge 2]" not in comp_lyr
            assert "[Verse 1]" in comp_lyr and "[Verse 2]" in comp_lyr and "[Verse 3]" in comp_lyr and "[Bridge]" in comp_lyr
            sung_comp = [ln for ln in comp_lyr.splitlines() if ln.strip() and not ln.startswith("[")]
            sung_json = [ln for ln in pkg["secondary_json_ready"]["lyrics_register_verbatim"] if not ln.startswith("[")]
            assert len(sung_comp) == 28 and len(sung_json) == 28
            assert len(pkg["secondary_json_ready"]["sections"]) == 7

    # Inline base64 encoding when an actual 48 kHz Guide Stem WAV path is supplied
    g_wav = str(tmp_path / "g48.wav")
    hds.export_lyria4_instrumental_guide_stem(g_wav, maqam="saba_zamzam", bpm=58.0, duration_sec=4.0)
    real_dual = hds.build_lyria4_dual_api_payloads("لطمية", "[Chorus]\nيا حسين", guide_stem_wav_path=g_wav)
    b64_part = real_dual["interactions_api"]["body_with_inline_48khz_guide_stem"]["input"][1]["data"]
    assert len(b64_part) > 1000 and not b64_part.startswith("<")

    # NC94/NC97/NC98: Dual response & block-code diagnostics (0 output tokens normal, $0.00 on safety/recitation block)
    ok_int = hds.diagnose_lyria_api_response({
        "steps": [
            {
                "type": "model_output",
                "content": [
                    {"type": "text", "text": "[0:00-0:35] [Chorus]"},
                    {"type": "audio", "data": "UklGRg=="},
                    {"type": "text", "text": "Lyrics verified"},
                ],
            }
        ],
        "usage": {"total_output_tokens": 0},
    })
    assert ok_int["has_audio"] is True and ok_int["billed_usd"] == 0.10 and len(ok_int["song_plan_and_lyrics_blocks"]) == 2

    blk_int = hds.diagnose_lyria_api_response({"error": {"code": "prohibited_content", "message": "vocal upload"}})
    assert blk_int["is_blocked"] is True and blk_int["block_code"] == "prohibited_content" and blk_int["billed_usd"] == 0.00

    ok_gc = hds.diagnose_lyria_api_response({
        "candidates": [
            {
                "content": {
                    "parts": [
                        {"text": "Song Plan"},
                        {"inlineData": {"mimeType": "audio/wav", "data": "UklGRg=="}, "thoughtSignature": "sig_5mb"},
                    ]
                }
            }
        ],
        "usageMetadata": {"candidatesTokenCount": 0},
    })
    assert ok_gc["has_audio"] is True and ok_gc["has_thought_signature_for_multiturn"] is True and ok_gc["billed_usd"] == 0.10

    blk_gc = hds.diagnose_lyria_api_response({
        "candidates": [{"finishReason": "RECITATION", "finishMessage": "copyrighted lyrics", "content": {"parts": []}}]
    })
    assert blk_gc["is_blocked"] is True and blk_gc["block_code"] == "RECITATION" and blk_gc["billed_usd"] == 0.00
    assert hds.main(["--diagnose-lyria-response", '{"error":{"code":"safety","message":"blocked"}}']) == 0


def test_v77_lyria4_wave1_forensics_pure_acapella_065x_makharij_and_48khz_fft_audit(tmp_path):
    """Verify V77.0 Module 90 (NC101-NC105): Upfront pure a cappella stem lock, 0.65x phoneme heals, 48kHz Lyria 4 6-Pillar auto-detect & Mid+Side snare stripping."""
    mod90 = os.path.join(
        ROOT_DIR,
        "references",
        "modules",
        "module_90_v77_lyria4_wave1_forensics_pure_acapella_stem_lock_and_065x_makharij.md",
    )
    assert os.path.isfile(mod90)
    const = hds.load_constitution()
    assert const["protocol_metadata"]["skill_version"] == "V77.0 OMNI-ARCHITECT"
    assert "v77_0_module_90_upgrades" in const

    # 1. NC101 + NC102 + NC103: Upfront stem-closing pure vocal lock + 7 Wave-1 0.65x phoneme traps healed
    wave1_trap_fixture = (
        "[المستهل]\n"
        "بوحشة البرّيه .. ضاق المكان\n"
        "نار الخيم تسعر .. والجو دخان\n"
        "عالتله ناديتك .. بدمع وحنان\n"
        "نار الخيم تسعر .. والجو دخان\n"
        "[النزلة الأولى]\n"
        "صوب النهر ناديت .. وينك يبو الجود\n"
        "يم المشرعه .. مگطوع الزنود\n"
        "والعيله بالصحرا .. تنتظرك تعود\n"
        "ترضى نمشي غربه .. ما ظلي صيوان\n"
        "[الكسرة الأولى]\n"
        "سكينه الليله .. ترجف وياي\n"
        "بَعدك يبو اليمه .. من يسمع نداي\n"
        "تندب يبو السجاد .. وتنادي عالماي\n"
        "ضاع الخدر بعدك .. والصدر نيران\n"
        "[النزلة الثانية]\n"
        "رديت للميدان .. والخد عالتراب\n"
        "يا خويه شيبني .. هضمك والمصاب\n"
        "ظليت بالصحرا .. يحرگني الغياب\n"
        "أودع هالمكان .. وبروحي أحزان\n"
    )
    raw_makh = hds.audit_iraqi_makharij_and_dialect(wave1_trap_fixture, auto_heal=False)
    assert raw_makh["feminine_definite_ta_liaison_traps"]
    assert raw_makh["lunar_kunyah_duplication_traps"]

    for st_mode in ("traditional_majlis", "modern_studio"):
        pkg77 = hds.build_omni_sacred_vocal_package(
            wave1_trap_fixture, genre="latmiya", latmiya_style=st_mode, dialect="iraqi", lyria_model="lyria-4"
        )
        s0 = pkg77["step_0_preconditioning_prompt_ready"]
        assert "أكابيلا صوتية بشرية خالصة بدون موسيقى" in s0["flow_music_custom_instructions_lock"]
        snd77 = pkg77["primary_compose_ready"]["sound"]
        assert snd77.startswith("أكابيلا صوتية بشرية خالصة بدون موسيقى وبدون أي آلات عزف")
        assert "بما فيها المستهل الختامي دون أي صيحات إيكو متأخرة" in snd77
        assert "بهمهمة شفاه مطبقة مغلقة الفم" in snd77
        for banned_kw in hds.BANNED_LYRIA_INSTRUMENT_KEYWORDS:
            assert banned_kw not in snd77.lower()

        lyr77 = pkg77["primary_compose_ready"]["lyrics"]
        assert "المَكان" in lyr77 and "هالمَكان" in lyr77
        assert "دُخان" in lyr77
        assert "يا بو الجود" in lyr77 and "يَبو الجود" not in lyr77
        assert "يَبو اليِمّه" in lyr77 and "يَبو السَجّاد" in lyr77
        assert "مَگطوع الزنود" in lyr77
        assert "سِكينه هالليله" in lyr77 and "سِكينه الليله" not in lyr77
        assert "وِيّاي" in lyr77
        assert "ما ظَل لي صِيوان" in lyr77
        assert "climax_chorus_adlib_ban" in pkg77["secondary_json_ready"]

    # 2. NC104: 48 kHz Lyria 4 auto-detection in evaluate_six_pillars_hussaini_work + batched FFT vocal stability parity
    sr_48 = 48000
    dur_s = 4.0
    t_ax = np.arange(int(sr_48 * dur_s), dtype=np.float64) / float(sr_48)
    clean_baritone = 0.25 * np.sin(2.0 * np.pi * 165.0 * t_ax) + 0.08 * np.sin(2.0 * np.pi * 330.0 * t_ax)
    stereo_48 = np.column_stack((clean_baritone, 0.35 * clean_baritone))
    wav_48 = str(tmp_path / "clean_lyria4_48k.wav")
    hds._write_wav_pcm16(wav_48, sr_48, stereo_48)  # pylint: disable=protected-access

    healed_24_lines = pkg77["primary_compose_ready"]["lyrics"]
    six_auto = hds.evaluate_six_pillars_hussaini_work(
        wav_48, poem_text=healed_24_lines, expected_maqam="kurd", target_bpm=60.0, lyria_model="auto"
    )
    assert six_auto["detected_lyria_model"] == "lyria-4"
    assert six_auto["pillars"]["pillar_1_poetry_and_doctrine"]["score_10"] >= 9.0
    assert abs(six_auto["vocal_stability_telemetry"]["median_vocal_f0_hz"] - 165.0) < 3.0
    assert six_auto["vocal_stability_telemetry"]["held_note_wobble_cents"] < 5.0
    assert hds.main(["--audit-six-pillars", wav_48, "--maqam-drone", "kurd", "--bpm", "60", "--poem-text", healed_24_lines]) == 0

    # 3. NC105: Stereo Mid+Side AI-snare transient suppression at 48 kHz in master_lyria_studio_latmiya
    rng = np.random.default_rng(77)
    snare_48 = stereo_48.copy()
    for hit_t in (0.6, 1.4, 2.2, 3.0):
        idx0 = int(hit_t * sr_48)
        burst = rng.normal(0.0, 0.38, int(0.014 * sr_48))
        snare_48[idx0 : idx0 + len(burst), 0] += burst
        snare_48[idx0 : idx0 + len(burst), 1] -= burst
    snare_in = str(tmp_path / "snare_48k.wav")
    snare_out = str(tmp_path / "remediated_48k.wav")
    hds._write_wav_pcm16(snare_in, sr_48, np.clip(snare_48, -0.95, 0.95))  # pylint: disable=protected-access
    rem_res = hds.master_lyria_studio_latmiya(snare_in, snare_out, bpm=58.0, replace_ai_percussion=True)
    assert rem_res["sample_rate"] == 48000
    assert rem_res["replace_ai_percussion"] is True
    assert rem_res["vocal_forward_waqar_passed"] is True
