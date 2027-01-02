#!/usr/bin/env python3
# pylint: disable=too-many-lines
"""Arabic Makharij, Iraqi/Bahrani/Qatifi/Fusha Dialect Lexicons, 0.65x Phoneme Locks, 5 Nai Validators & Visual Manifest."""

import importlib
import math
import re

from scripts import SKILL_VERSION
from scripts.lexicon_loader import (
    BAHRANI_MARKERS,
    BAHRANI_WORD_SHAPING_MAP,
    COLLOQUIAL_PHRASE_MAP,
    COLLOQUIAL_TANWEEN_MAP,
    COMMON_CORPUS_LEXICON,
    DAAD_DHAA_SPELLING_FIX_MAP,
    DEMONSTRATIVE_HAL_BAHRANI_MAP,
    DEMONSTRATIVE_HAL_IRAQI_MAP,
    DIALECTAL_DIPHTHONG_AND_VOWEL_MAP,
    FUSHA_DIALECT_CLASH_TOKENS,
    FUSHA_MARKERS,
    FUSHA_MIDLINE_TANWEEN_MAP,
    HYBRID_WORD_SHAPING_MAP,
    IRAQI_MARKERS,
    IRAQI_WORD_SHAPING_MAP,
    KAF_FATHA_TO_GAF_LEXICON,
    NON_SPLIT_PARTICLES,
    QATIFI_MARKERS,
    QATIFI_WORD_SHAPING_MAP,
    WORD_INITIAL_SUKUN_REPAIR_MAP,
    WORD_SEPARATION_MAP,
    __all__ as _LEXICON_ALL,
)

def classify_section_tag(tag_str):
    """Normalize any Arabic or English bracketed section header to chorus/verse/intro_outro."""
    clean = re.sub(r"[\[\]\u064B-\u0652]", "", tag_str).strip()
    lower = clean.lower()
    if lower.startswith("chorus") or any(k in clean for k in ("مستهل", "كسر", "لازمة", "لازمه")):
        return "chorus"
    if lower.startswith("verse") or any(k in clean for k in ("مقطع", "نزلة", "نزله", "دور")):
        return "verse"
    if lower.startswith(("intro", "outro")) or any(
        k in clean for k in ("مقدمة", "مقدمه", "خاتمة", "خاتمه", "وقفة", "وقفه", "فوج")
    ):
        return "intro_outro"
    return "other"


def _is_pure_estehlal_tag(tag_str):
    """Return True if tag is [المستهل] (not [الكسرة والمستهل])."""
    clean = re.sub(r"[\[\]\u064B-\u0652]", "", tag_str).strip()
    return ("مستهل" in clean and "كسر" not in clean) or clean.lower() == "chorus"


def format_kasra_three_vertical_lines(kasra_lines):
    """Format a Kasra into strictly 3 vertical lines for 3-line Extend windows."""
    if isinstance(kasra_lines, str):
        raw_list = [ln.strip() for ln in kasra_lines.splitlines() if ln.strip()]
    else:
        raw_list = [str(ln).strip() for ln in kasra_lines if str(ln).strip()]

    header = None
    content = []
    for item in raw_list:
        if item.startswith("[") and item.endswith("]"):
            header = item
        elif not (item.startswith("(") and (item.endswith(")") or item.endswith(") .."))):
            norm_item = item if item.endswith("..") else f"{item} .."
            content.append(norm_item)

    if len(content) == 4:
        h1 = content[0][:-2].strip()
        h2 = content[1][:-2].strip()
        three_lines = [
            f"{h1} .. {h2} ..",
            content[2],
            content[3],
        ]
    else:
        three_lines = content[:3]

    if header:
        return [header] + three_lines
    return three_lines


def _format_tatweel(text_val, use_tatweel=False):
    """Return text with Tatweel preserved if use_tatweel=True, else clean space-separated."""
    if use_tatweel:
        return text_val
    return re.sub(r"\s+", " ", text_val.replace("ـ", "")).strip()


def sanitize_poem_decorations(text):
    """Strip emojis, channel dividers, inline kashida, and poet banners safely."""
    out_lines = []
    boilerplate_prefixes = (
        "تمت",
        "الشاعر",
        "كلمات",
        "الرادود",
        "اداء",
        "أداء",
        "اللهم صل على محمد",
        "اللهم عجل لوليك",
        "السلام على الحسين",
        "قصائد حسينية مكتوبة",
        "قثائد حسينية مكتوبة",
        "قصائد محرم",
        "قصائد السبي",
        "المجموعة الا",
        "المجموعة الث",
        "المجموعة الر",
        "المجموعة الخ",
        "المجموعة الس",
        "المجموعة الت",
        "لايسمح",
        "لا يسمح",
        "نسألكم الدعاء",
        "نسالكم الدعاء",
        "الفاتحه لروح",
        "الفاتحة لروح",
        "رابط ",
    )
    arabic_letter_re = re.compile(r"[\u0621-\u064A\u067E\u0686\u06AF]")
    for raw_ln in text.splitlines():
        stripped_ln = raw_ln.strip()
        if not stripped_ln:
            continue
        if stripped_ln.startswith(("#", "✍")):
            continue
        if re.fullmatch(
            r"[\s💔❤😭✏★☆۞◆◇▪✦🙨🙜❀✿↻↺✍•●○■□►◄▲▼#@+*~=_ـ./\\|\-،:؛؟!⊰⊱─═\d\u0660-\u0669⁰¹²³⁴⁵⁶⁷⁸⁹()]+",
            stripped_ln,
        ):
            continue
        m_paren_hdr = re.match(
            r"^\(\s*(المستهل|اللازمة|اللازمه|المقطع|النزلة|النزله|الكسرة|الكسره|الختام|الخاتمة|الخاتمه)(?:[\s\-–—:]+[^)]*)?\)\s*$",
            stripped_ln,
        )
        if m_paren_hdr:
            out_lines.append(f"[{m_paren_hdr.group(1)}]")
            continue

        cleaned = (
            raw_ln.replace("\u06C6", "و ")
            .replace("\u06A9", "ك")
            .replace("\u06AA", "ك")
            .replace("\u06CC", "ي")
            .replace("\u06BE", "ه")
        )
        cleaned = re.sub(r"[💔❤😭✏★☆۞◆◇▪✦🙨🙜❀✿↻↺✍•●○■□►◄▲▼#@+*~=_/\\|\-«»\"“”⊰⊱─═⁰¹²³⁴⁵⁶⁷⁸⁹]+", " ", cleaned)
        cleaned = re.sub(r"\(\s*[عس]\s*\)", " ", cleaned)
        cleaned = re.sub(r"ك(?:\u064e\u0640|\u0640\u064e|\u064b)", "گ", cleaned)
        cleaned = re.sub(
            r"(?<=[\u0621-\u064A\u064B-\u0652\u067E\u0686\u06AF])\u0640+(?=[\u0621-\u064A\u064B-\u0652\u067E\u0686\u06AF])",
            "",
            cleaned,
        )
        cleaned = re.sub(r"\s+\u0640+\s+|\s+\u0640+$|^\u0640+\s+", " ", cleaned)
        cleaned = re.sub(r"(?<!\.)\.\.(?!\.)", " .. ", cleaned)
        cleaned = re.sub(r"\.{3,}|…", " .. ", cleaned)
        cleaned = re.sub(r"\s+", " ", cleaned).strip()
        if re.fullmatch(r"\[(?:intro|chorus|verse(?:\s+\d+)?|bridge|outro|instrumental)\]", cleaned, re.I):
            out_lines.append(cleaned)
            continue
        if not cleaned or not arabic_letter_re.search(cleaned):
            continue

        bare_spaced = re.sub(r"[\u064B-\u065F\u0670]", "", cleaned).strip(" :.،؛/\\-()[]")
        if not bare_spaced:
            continue
        if any(
            re.match(rf"^{re.escape(p.strip())}(?:$|[\s:.\-،])", bare_spaced)
            for p in boilerplate_prefixes
        ):
            continue
        if len(cleaned.split()) <= 4 and re.search(
            r"(?:^|\s)(?:خادم|الخادم|الكربلائي|الدراجي|الخفاجي|البديري|الشويلي|الطائي|الشاعر|الركابي|الغنامي|الابراهيمي|البزوني|المياحي|الخيكاني|العكيلي|المبارك|السعيدي|الربيعي|اللامي|العارضي|الذبحاوي|الجحيشي)(?:\s|$)",
            cleaned,
        ):
            continue
        out_lines.append(cleaned)
    return "\n".join(out_lines)


def normalize_iraqi_orthographic_gaf(text):
    """Normalize Swash Kaf, Kaf+Fatha/Tanween+Tatweel, and attested Iraqi Kaf+Fatha Gaf stems into 'گ'."""
    norm = (
        text.replace("\u06AA", "ك")
        .replace("\u06A9", "ك")
        .replace("\u06BE", "ه")
        .replace("\u06CC", "ي")
        .replace("\u06C6", "و")
    )
    norm = re.sub(r"ك(?:\u064e\u0640|\u0640\u064e|\u064b)", "گ", norm)
    for raw_kaf_gaf, shaped_gaf in KAF_FATHA_TO_GAF_LEXICON.items():
        norm = re.sub(rf"(?<!\S){re.escape(raw_kaf_gaf)}(?!\S)", shaped_gaf, norm)
    norm = re.sub(
        r"ك\u064E(?=(?:لب|عد|اع|مر|بل|در|طع|ض[يى]|ظي|طر|دام|وه|ام|ف[اه]|نطر|الو|الت))",
        "گ",
        norm,
    )
    norm = re.sub(r"(?<=[افملن])ك\u064E(?=(?:د|اك|اع|اه|ع|ف|ط))", "گ", norm)
    return norm


def normalize_daad_dhaa_homographs(text):
    """Correct common Iraqi poet Daad/Dhaa spelling swaps (including 'و' clitic prefix) before G2P shaping."""
    result = text
    for wrong_tok, fixed_tok in DAAD_DHAA_SPELLING_FIX_MAP.items():
        result = re.sub(rf"(?<!\S)و{re.escape(wrong_tok)}(?!\S)", f"وَ {fixed_tok}", result)
        result = re.sub(rf"(?<!\S){re.escape(wrong_tok)}(?!\S)", fixed_tok, result)
    result = re.sub(r"(?<!\S)ضل(?!\S)(?!\s+(?:الطريق|السبيل|عن|من))", "ظَلْ", result)
    return result


def normalize_demonstrative_hal(text, dialect="iraqi"):
    """Normalize attached demonstrative 'هالـ / هَالْـ' into authentic Iraqi/Bahrani phonetic forms."""
    dem_map = DEMONSTRATIVE_HAL_BAHRANI_MAP if dialect == "bahrani" else DEMONSTRATIVE_HAL_IRAQI_MAP
    result = text
    for raw_dem, phonetic_dem in dem_map.items():
        result = re.sub(rf"(?<!\S){re.escape(raw_dem)}(?!\S)", phonetic_dem, result)
    result = result.replace("يهل الغرب", "يَا هَلِ الغُرَبْ").replace("يَا هَلْ الغُرَبْ", "يَا هَلِ الغُرَبْ")
    return result


def repair_word_initial_sukun_and_diphthongs(text):
    """Repair plain initial Sukun, block prosthetic pre-Hamza 'إِبْأ', strip feminine Haa Sukun & medial diphthongs."""
    result = re.sub(r"(?<!\S)إِبْ([أإآ])", r"بِ\1", text)
    for bad_sukun, repaired in WORD_INITIAL_SUKUN_REPAIR_MAP.items():
        result = re.sub(rf"(?<!\S){re.escape(bad_sukun)}(?!\S)", repaired, result)
    for fusha_diph, coll_mono in DIALECTAL_DIPHTHONG_AND_VOWEL_MAP.items():
        result = re.sub(rf"(?<!\S){re.escape(fusha_diph)}(?!\S)", coll_mono, result)
    result = re.sub(r"(?<![\u0621-\u064A\u067E\u0686\u06AF\u064B-\u0652])([حعخغ])\u0652", r"\1ِ", result)
    result = re.sub(
        r"(?<![\u0621-\u064A\u067E\u0686\u06AF\u064B-\u0652])([\u0628-\u064A\u067E\u0686\u06AF])\u0652",
        r"\1ِ",
        result,
    )
    result = re.sub(
        r"\u064E([يو])\u0652(?=[\u0621-\u063A\u0641-\u064A\u067E\u0686\u06AF])",
        "\u064E\\g<1>",
        result,
    )
    result = re.sub(r"(?<!آ)([هة])\u0652(?=\s|$|\.\.|[،\)])", r"\1", result)
    return result


def de_cliticize_and_separate_words(text, use_tatweel=False):
    """Separate attached vocatives, prepositions, constructs, and clitics."""
    result = re.sub(r"[ \t]*(?<!\.)\.\.(?!\.)[ \t]*", " .. ", text)
    result = re.sub(r" +", " ", result)
    result = normalize_iraqi_orthographic_gaf(result)
    result = re.sub(
        r"(?<=[\u0621-\u064A\u064B-\u0652\u067E\u0686\u06AF])\u0640+(?=[\u0621-\u064A\u064B-\u0652\u067E\u0686\u06AF])",
        "",
        result,
    )
    result = normalize_daad_dhaa_homographs(result)
    for raw_phrase, shaped_phrase in COLLOQUIAL_PHRASE_MAP.items():
        result = result.replace(raw_phrase, shaped_phrase)
    for attached, separated in WORD_SEPARATION_MAP.items():
        target = _format_tatweel(separated, use_tatweel=use_tatweel)
        result = re.sub(rf"(?<!\S)و{re.escape(attached)}(?!\S)", f"وَ {target}", result)
        result = re.sub(rf"(?<!\S){re.escape(attached)}(?!\S)", target, result)
    return result


def _finalize_hemistich_pause_sukun(segment):
    """Apply pause Tanween conversion and closed-consonant Sukun on a single hemistich."""
    seg = segment.strip()
    if not seg:
        return seg
    trail_match = re.search(r"([\s\)\]\.\u2026،؛:!؟\"']+)$", seg)
    trail_punct = ""
    if trail_match:
        trail_punct = trail_match.group(1)
        seg = seg[: trail_match.start()].rstrip()
    seg = re.sub(r"(?:\u0627\u064B|\u064B\u0627|\u064B)$", "َا", seg)
    seg = re.sub(r"[ٌٍُِ]$", "ْ", seg)
    seg = re.sub(r"(?<!آ)([هة])\u0652$", r"\1", seg)
    if (
        seg
        and re.search(r"[\u0621-\u063A\u0641-\u064A\u067E\u0686\u06AF]$", seg)
        and not seg.endswith(("ْ", "ا", "آ", "ى", "و", "ي", "ه", "ة"))
    ):
        seg = seg + "ْ"
    return f"{seg}{trail_punct}"


def resolve_dialectal_and_prosodic_tanween(text, dialect="iraqi", use_tatweel=False):
    """Convert mid-line Tanween to phonetic Nunation and apply end-Sukun BEFORE '..'."""
    processed = de_cliticize_and_separate_words(text, use_tatweel=use_tatweel)
    for raw_phrase, phonetic_phrase in COLLOQUIAL_TANWEEN_MAP.items():
        processed = processed.replace(raw_phrase, phonetic_phrase)
    for raw_fusha, phonetic_fusha in FUSHA_MIDLINE_TANWEEN_MAP.items():
        processed = processed.replace(raw_fusha, phonetic_fusha)

    if dialect in ("iraqi", "bahrani", "iraqi_bahrani"):
        processed = re.sub(
            r"(\S+)ٍ\s+([تين])(?![اآى\u064B-\u0652])(\S+)",
            r"\1ِنْ \2ِ\3",
            processed,
        )

    processed = re.sub(r"(\S+?)(?:\u0627\u064B|\u064B\u0627|\u064B)(?=\s+(?!\.\.)\S)", r"\1َنْ", processed)
    processed = re.sub(r"(\S+)ٍ(?=\s+(?!\.\.)\S)", r"\1ِنْ", processed)
    processed = re.sub(r"(\S+)ٌ(?=\s+(?!\.\.)\S)", r"\1ُنْ", processed)

    lines = []
    for line in processed.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("["):
            lines.append(line)
            continue

        trailing_pause = ""
        if stripped.endswith(".."):
            trailing_pause = " .."
            stripped = stripped[:-2].rstrip()

        if ".." in stripped:
            parts = [p.strip() for p in stripped.split("..") if p.strip()]
            resolved_parts = [_finalize_hemistich_pause_sukun(part) for part in parts]
            stripped = " .. ".join(resolved_parts)
        else:
            stripped = _finalize_hemistich_pause_sukun(stripped)

        lines.append(f"{stripped}{trailing_pause}".strip())

    return repair_word_initial_sukun_and_diphthongs("\n".join(lines))


def _shape_prefixed_core(core, word_map, use_tatweel=False):
    """Attempt prefix decomposition on an unvocalized Arabic core token."""
    b_sep = "بِـ " if use_tatweel else "بِ "
    k_sep = "كَـ " if use_tatweel else "كَ "
    l_sep = "لِـ " if use_tatweel else "لِ "
    bal_pref = "بِـ ال" if use_tatweel else "بِال"
    kal_pref = "كَـ ال" if use_tatweel else "كَال"
    prefix_rules = (
        ("وبال", f"وَ {bal_pref}"),
        ("وكال", f"وَ {kal_pref}"),
        ("ولل", "وَ لِلْ"),
        ("وال", "وَ ال"),
        ("بال", bal_pref),
        ("كال", kal_pref),
        ("وب", f"وَ {b_sep}"),
        ("وك", f"وَ {k_sep}"),
        ("ول", f"وَ {l_sep}"),
        ("لل", "لِلْ"),
        ("ال", "ال"),
        ("و", "وَ "),
        ("ب", b_sep),
        ("ك", k_sep),
        ("ل", l_sep),
    )
    for raw_pref, vocalized_pref in prefix_rules:
        if not core.startswith(raw_pref):
            continue
        stem = core[len(raw_pref) :]
        min_stem = 3 if raw_pref in ("ب", "ك", "ل", "وب", "وك", "ول") else 2
        if stem in ("يه", "اي", "وي", "اه", "آه"):
            continue
        if raw_pref == "و" and stem in (
            "لو", "لا", "ما", "من", "هو", "هي", "هم", "لك", "لي", "له", "يه", "بي", "في", "اي"
        ):
            continue
        if len(stem) >= min_stem and stem in word_map:
            shaped_stem = _format_tatweel(word_map[stem], use_tatweel=use_tatweel)
            if vocalized_pref.endswith("ال") and stem[0] in _SUN_LETTERS and "\u0651" not in shaped_stem[:3]:
                if len(shaped_stem) >= 2 and "\u064B" <= shaped_stem[1] <= "\u0650":
                    shaped_stem = shaped_stem[:2] + "\u0651" + shaped_stem[2:]
                else:
                    shaped_stem = shaped_stem[0] + "\u0651" + shaped_stem[1:]
            return f"{vocalized_pref}{shaped_stem}"
    return core


def shape_token_morphologically(token, word_map, use_tatweel=False):
    """Decompose prefixes (ال، و، ب، ك، ل) and shape the stem if present in word_map."""
    result = token
    match = None if token == ".." else re.match(r"^([\(\[،]*)(.*?)([\)\]،]*)$", token)
    if match:
        lead_punct, core, trail_punct = match.groups()
        if core and core in word_map:
            result = f"{lead_punct}{_format_tatweel(word_map[core], use_tatweel=use_tatweel)}{trail_punct}"
        elif core and not re.search(r"[\u064B-\u0652]", core):
            result = f"{lead_punct}{_shape_prefixed_core(core, word_map, use_tatweel=use_tatweel)}{trail_punct}"
    return result


def shape_words_by_boundary(text, word_map, use_tatweel=False):
    """Apply prefix-aware morphological word shaping strictly on whitespace-delimited tokens."""
    out_lines = []
    for line in text.splitlines():
        tokens = line.split(" ")
        shaped_tokens = [
            shape_token_morphologically(tok, word_map, use_tatweel=use_tatweel) if tok else tok
            for tok in tokens
        ]
        out_lines.append(" ".join(shaped_tokens))
    return "\n".join(out_lines)


_SUN_LETTERS = frozenset("تثدذرزسشصضطظلن")
_INITIAL_LONG_I_STEMS = frozenset(
    (
        "في", "بيه", "بيها", "بيهم", "بيهن", "بيش", "ريش", "عيش", "عيشه", "حيره",
        "سيره", "ديره", "طينه", "قيمه", "شيمه", "شيعه", "شيعتك", "جين", "حين", "دين",
    )
)


def _vocalize_unseen_arabic_word(core, dialect="iraqi"):
    """Apply conservative Iraqi/Fusha rule-based Tashkeel to bare unseen Arabic words (idempotent)."""
    if (
        not core
        or re.search(r"[\u064B-\u0652]", core)
        or not re.fullmatch(r"[\u0621-\u064A\u067E\u0686\u06AF]+", core)
    ):
        return core
    if core in COMMON_CORPUS_LEXICON:
        return COMMON_CORPUS_LEXICON[core]

    prefix_out = ""
    stem = core
    if stem.startswith("وال") and len(stem) > 4:
        prefix_out, stem = "وَ ال", stem[3:]
    elif stem.startswith("بال") and len(stem) > 4:
        prefix_out, stem = "بِال", stem[3:]
    elif stem.startswith("لال") or (stem.startswith("لل") and len(stem) > 3):
        prefix_out, stem = "لِل", stem[2:]
    elif stem.startswith("ال") and len(stem) > 3:
        prefix_out, stem = "ال", stem[2:]
    elif stem.startswith("و") and len(stem) > 3 and stem[1:] in COMMON_CORPUS_LEXICON:
        return f"وَ {COMMON_CORPUS_LEXICON[stem[1:]]}"
    elif stem.startswith("و") and len(stem) == 5 and stem[2] == "ا":
        prefix_out, stem = "وَ ", stem[1:]

    if prefix_out == "لِل" and len(stem) >= 1 and stem[0] not in _SUN_LETTERS:
        prefix_out = "لِلْ"

    if prefix_out.endswith(("ال", "ل", "لِلْ")) and stem in COMMON_CORPUS_LEXICON:
        sun_mark = "\u0651" if stem[0] in _SUN_LETTERS else ""
        shaped_s = COMMON_CORPUS_LEXICON[stem]
        if sun_mark and len(shaped_s) >= 1 and "\u0651" not in shaped_s[:3]:
            shaped_s = shaped_s[0] + sun_mark + shaped_s[1:]
        return f"{prefix_out}{shaped_s}"

    if len(stem) <= 1:
        return f"{prefix_out}{stem}"

    long_v = set("اويىآ")
    out_chars = []
    n_len = len(stem)
    for idx, ch in enumerate(stem):
        nxt = stem[idx + 1] if idx + 1 < n_len else ""
        prv = stem[idx - 1] if idx > 0 else ""
        is_last = idx == n_len - 1
        out_chars.append(ch)
        if idx == 0 and prefix_out.endswith("ال") and ch in _SUN_LETTERS:
            out_chars.append("\u0651")
        is_consonantal_glide = ch in ("و", "ي") and (
            idx == 0 or nxt in ("ا", "آ") or (prv in ("ا", "آ") and not is_last)
        )
        if ch in long_v and not is_consonantal_glide:
            continue
        if is_last:
            if dialect != "fusha" and ch not in "هة":
                out_chars.append("\u0652")
            continue
        if prv in ("ا", "آ") and ch in ("و", "ي") and nxt not in ("ا", "آ"):
            out_chars.append("\u0650")
        elif idx == 0 and ch in ("ي", "ت", "ن") and n_len >= 4 and nxt not in ("ا", "آ", "ى"):
            out_chars.append("\u0650")
        elif idx == 0 and ch == "و":
            out_chars.append("\u0650" if nxt == "ي" and n_len <= 3 else "\u064E")
        elif idx == 0 and ch == "ا":
            continue
        elif nxt in ("ا", "آ"):
            out_chars.append("\u064E")
        elif nxt == "و":
            if idx + 2 < n_len and stem[idx + 2] in ("ا", "آ"):
                out_chars.append("\u0650" if idx == 0 and ch in ("ت", "ي", "ن") else "\u064E")
            else:
                out_chars.append("\u064F" if idx > 0 or ch not in "لمنس" else "\u064E")
        elif nxt == "ي" and idx + 2 == n_len:
            out_chars.append("\u0650")
        elif nxt == "ي":
            if idx == 0:
                out_chars.append("\u0650" if stem in _INITIAL_LONG_I_STEMS else "\u064E")
            else:
                rem_after_y = stem[idx + 2 :]
                is_past_or_pron_diph = rem_after_y in ("ت", "تك", "ته", "تها", "تهم", "توا", "تو", "نا", "نه")
                out_chars.append("\u064E" if is_past_or_pron_diph else "\u0650")
        elif prv == "ا" and idx == 1:
            out_chars.append("\u0652" if ch not in long_v and n_len >= 4 else "\u064E")
        elif prv == "ا" and idx == n_len - 2 and n_len in (4, 5) and ch not in long_v:
            out_chars.append("\u0650")
        elif idx % 2 == 0 or (idx + 2 == n_len):
            out_chars.append("\u064E")
        else:
            out_chars.append("\u0652" if idx > 0 and nxt not in long_v else "\u064E")

    vocalized = "".join(out_chars)
    vocalized = re.sub(r"\u064E([يو])\u0652(?=[\u0621-\u064A\u067E\u0686\u06AF])", "\u064E\\g<1>", vocalized)
    vocalized = re.sub(r"([هة])\u0652$", r"\1", vocalized)
    if len(vocalized) >= 2 and vocalized[1] == "\u0652":
        vocalized = vocalized[0] + "\u064E" + vocalized[2:]
    return f"{prefix_out}{vocalized}"


def _is_partially_vocalized_poet_word(core):
    """Return True if core has only a poet Shadda or a single disambiguating vowel without Sukun."""
    if not core or core in ("اللّٰه", "أُمّ", "حُبّ", "سِرّ", "وَ", "بِ", "لِ", "كَ", "فَ"):
        return False
    if core.endswith("\u0652") or "\u0652" in core:
        return False
    arabic_letters = re.findall(r"[\u0621-\u064A\u067E\u0686\u06AF]", core)
    if len(arabic_letters) < 3:
        return False
    vowel_marks = re.findall(r"[\u064B-\u0650\u0670]", core)
    return len(vowel_marks) <= 1


def shape_unseen_corpus_tokens(text, dialect="iraqi", use_tatweel=False):
    """Apply corpus lexicon and morphological vocalizer on unvocalized or partially vocalized words."""
    out_lines = []
    for line in text.splitlines():
        if line.strip().startswith("["):
            out_lines.append(line)
            continue
        tokens = line.split(" ")
        new_tokens = []
        for tok in tokens:
            if not tok or tok == "..":
                new_tokens.append(tok)
                continue
            m = re.match(r"^([\(\[\{\"“«'،\.\u2026•✦★✍]*)(.*?)([\)\]\}\"»'،\.\u2026؛:!؟•✦★]*)$", tok)
            if not m:
                new_tokens.append(tok)
                continue
            lead_p, core, trail_p = m.groups()
            if not core:
                new_tokens.append(tok)
                continue
            if core in COMMON_CORPUS_LEXICON:
                shaped_core = _format_tatweel(COMMON_CORPUS_LEXICON[core], use_tatweel=use_tatweel)
                new_tokens.append(f"{lead_p}{shaped_core}{trail_p}")
                continue
            if re.search(r"[\u064B-\u0652]", core):
                if _is_partially_vocalized_poet_word(core):
                    bare_core = re.sub(r"[\u064B-\u0652\u0670]", "", core)
                    shaped_core = shape_token_morphologically(
                        bare_core, COMMON_CORPUS_LEXICON, use_tatweel=use_tatweel
                    )
                    if shaped_core == bare_core:
                        shaped_core = _vocalize_unseen_arabic_word(bare_core, dialect=dialect)
                    new_tokens.append(f"{lead_p}{shaped_core}{trail_p}")
                else:
                    new_tokens.append(tok)
                continue
            shaped_core = shape_token_morphologically(core, COMMON_CORPUS_LEXICON, use_tatweel=use_tatweel)
            if shaped_core == core:
                shaped_core = _vocalize_unseen_arabic_word(core, dialect=dialect)
            new_tokens.append(f"{lead_p}{shaped_core}{trail_p}")
        out_lines.append(" ".join(new_tokens))
    return "\n".join(out_lines)


def heal_nc21_short_clause_pauses(text):
    """Remove mid-clause '..' before a single stranded word in 3-word Kasra lines."""
    vocative_refrains = frozenset(("مولاي", "يحسين", "بويه", "يمه", "اه", "آه", "لا", "والله"))
    healed_lines = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("[") or ".." not in stripped:
            healed_lines.append(line)
            continue
        trailing_pause = " .." if stripped.endswith("..") else ""
        body = stripped[:-2].rstrip() if stripped.endswith("..") else stripped
        if ".." not in body:
            healed_lines.append(line)
            continue
        parts = [p.strip() for p in body.split("..") if p.strip()]
        if len(parts) in (2, 3):
            w1 = [w for w in parts[0].split() if _strip_arabic_diacritics(w) not in ("و", "ف", "ب", "ل")]
            w2 = [w for w in parts[1].split() if _strip_arabic_diacritics(w) not in ("و", "ف", "ب", "ل")]
            w2_bare = _strip_arabic_diacritics(w2[0]) if len(w2) == 1 else ""
            if len(w1) == 2 and len(w2) == 1 and w2_bare not in vocative_refrains and not parts[1].startswith("("):
                merged = f"{parts[0]} {parts[1]}"
                parts = [merged] + parts[2:]
        healed_lines.append(f"{' .. '.join(parts)}{trailing_pause}".strip())
    return "\n".join(healed_lines)


def _count_dialect_markers(text):
    """Count Iraqi vs. Bahrani markers stably on diacritic-stripped & ortho-normalized text."""
    ortho = normalize_daad_dhaa_homographs(normalize_iraqi_orthographic_gaf(text))
    bare_text = re.sub(r"[\u064B-\u0652]", "", ortho)
    bahrani_hits = 0
    for marker in BAHRANI_MARKERS:
        if marker == "عَلَه":
            if (
                re.search(r"(?<!\S)عَل?َه(?!\S)", text)
                and "إِعْلَه" not in text
                and "اعله" not in bare_text
                and "إعله" not in bare_text
            ):
                bahrani_hits += 1
        else:
            bare_m = re.sub(r"[\u064B-\u0652]", "", marker)
            if bare_m and re.search(rf"(?<!\S){re.escape(bare_m)}(?!\S)", bare_text):
                bahrani_hits += 1
    iraqi_hits = 0
    for marker in IRAQI_MARKERS:
        bare_m = re.sub(r"[\u064B-\u0652]", "", marker)
        if bare_m and bare_m in bare_text:
            iraqi_hits += 1
    return bahrani_hits, iraqi_hits


def _count_qatifi_markers(text):
    """Count distinctive Eastern Arabian Qatifi markers on diacritic-stripped text."""
    ortho = normalize_daad_dhaa_homographs(normalize_iraqi_orthographic_gaf(text))
    bare_text = re.sub(r"[\u064B-\u0652]", "", ortho)
    hits = 0
    for marker in QATIFI_MARKERS:
        bare_m = re.sub(r"[\u064B-\u0652]", "", marker)
        if bare_m and re.search(rf"(?<!\S){re.escape(bare_m)}(?!\S)", bare_text):
            hits += 1
    return hits


def detect_and_shape_dialect(text, enforce_iraqi_dhaa=None, use_tatweel=False, dialect=None):
    """Identify Qatifi, Bahrani, Iraqi, Fusha, or Neutral Fusion and shape tokens."""
    bahrani_hits, iraqi_hits = _count_dialect_markers(text)
    qatifi_hits = _count_qatifi_markers(text)

    if dialect in ("qatifi", "bahrani", "iraqi", "iraqi_bahrani", "fusha"):
        detected = dialect
    elif qatifi_hits >= 2 and qatifi_hits >= iraqi_hits:
        detected = "qatifi"
    elif bahrani_hits > iraqi_hits:
        detected = "bahrani"
    elif iraqi_hits > bahrani_hits:
        detected = "iraqi"
    else:
        detected = "iraqi_bahrani"

    if enforce_iraqi_dhaa is None:
        enforce_iraqi_dhaa = detected == "iraqi"

    shaped = de_cliticize_and_separate_words(text, use_tatweel=use_tatweel)
    shaped = heal_nc21_short_clause_pauses(shaped)
    shaped = normalize_demonstrative_hal(shaped, dialect="bahrani" if detected == "qatifi" else detected)
    shaped = repair_word_initial_sukun_and_diphthongs(shaped)
    if detected == "qatifi":
        shaped = shaped.replace("إِعْلَه الجَمُرْ", "عَلَه الجَمِرْ")
        shaped = shape_words_by_boundary(shaped, BAHRANI_WORD_SHAPING_MAP, use_tatweel=use_tatweel)
        shaped = shape_words_by_boundary(shaped, QATIFI_WORD_SHAPING_MAP, use_tatweel=use_tatweel)
        if enforce_iraqi_dhaa:
            shaped = shaped.replace("فَاضِلْ", "فَاظِلْ").replace("ضْلُوعِي", "ظْلُوعِي")
        maqam_rule = "Calm Qatifi-Hasawi Faezi Storytelling Cadence & Warm Microtonal Imala in Maqam Husseini/Saba"
        dhad_mode = "Emphatic Iraqi Dhaa (ظ)" if enforce_iraqi_dhaa else "Standard/Qatifi-Bahrani Dhad (ض)"
        sound_dialect = "authentic Eastern Arabian Qatifi-Bahrani Gulf dialect"
    elif detected == "bahrani":
        shaped = shaped.replace("إِعْلَه الجَمُرْ", "عَلَه الجَمِرْ")
        shaped = shape_words_by_boundary(shaped, BAHRANI_WORD_SHAPING_MAP, use_tatweel=use_tatweel)
        if enforce_iraqi_dhaa:
            shaped = shaped.replace("فَاضِلْ", "فَاظِلْ").replace("ضْلُوعِي", "ظْلُوعِي")
        maqam_rule = "3rd-Word Faizi Vibrato & Soft Bahrani Imala in Maqam Hijaz/Saba"
        dhad_mode = "Emphatic Iraqi Dhaa (ظ)" if enforce_iraqi_dhaa else "Standard/Bahrani Dhad (ض)"
        sound_dialect = "authentic Bahrani colloquial dialect"
    elif detected == "iraqi":
        shaped = shape_words_by_boundary(shaped, IRAQI_WORD_SHAPING_MAP, use_tatweel=use_tatweel)
        if enforce_iraqi_dhaa:
            shaped = (
                shaped.replace("فَاضِلْ", "فَاظِلْ")
                .replace("ضْلُوعِي", "ظْلُوعِي")
                .replace("مَا ضَلْ", "مَا ظَلْ")
            )
        maqam_rule = "Emphatic Iraqi Tafkheem & Final-Word Sudden Drop in Maqam Saba/Lami"
        dhad_mode = "Emphatic Iraqi Dhaa (ظ)" if enforce_iraqi_dhaa else "Dual Dhad/Dhaa Support"
        sound_dialect = "authentic Iraqi colloquial dialect"
    elif detected == "fusha":
        maqam_rule = "Classical Arabic Fusha Tajweed Makharij with strict uvular [q] preservation"
        dhad_mode = "Classical Fusha Dhad (ض) vs Dhaa (ظ)"
        sound_dialect = "Classical Arabic Fusha"
    else:
        shaped = shape_words_by_boundary(shaped, HYBRID_WORD_SHAPING_MAP, use_tatweel=use_tatweel)
        if enforce_iraqi_dhaa:
            shaped = shaped.replace("فَاضِلْ", "فَاظِلْ").replace("ضْلُوعِي", "ظْلُوعِي")
        maqam_rule = (
            "Neutral Iraqi-Bahrani Fusion: Faizi 3rd-Word Vibrato + Karbalai Qarar Cadence "
            "in Maqam Saba/Bayati"
        )
        dhad_mode = "Emphatic Iraqi Dhaa (ظ)" if enforce_iraqi_dhaa else "Balanced Neutral Dhad (ض)"
        sound_dialect = "authentic Iraqi and Bahrani colloquial dialect"

    shaped = shape_unseen_corpus_tokens(shaped, dialect=detected, use_tatweel=use_tatweel)
    if enforce_iraqi_dhaa and detected != "fusha":
        shaped = (
            shaped.replace("فَاضِلْ", "فَاظِلْ")
            .replace("ضْلُوعِي", "ظْلُوعِي")
            .replace("مَا ضَلْ", "مَا ظَلْ")
        )
    shaped = resolve_dialectal_and_prosodic_tanween(shaped, dialect=detected, use_tatweel=use_tatweel)
    shaped = repair_word_initial_sukun_and_diphthongs(shaped)
    if detected != "fusha":
        shaped = (
            shaped.replace("أُمُّ البَنِينْ", "أُمّ البَنِينْ")
            .replace("أُمُّ الأَرْبَعَه", "أُمّ الأَرْبَعَه")
            .replace("عَلَه التَّرَايِبْ", "عَلَى التَّرَايِبْ")
        )
    return {
        "detected_dialect": detected,
        "sound_prompt_dialect_declaration": sound_dialect,
        "bahrani_score": bahrani_hits,
        "qatifi_score": qatifi_hits,
        "iraqi_score": iraqi_hits,
        "dhad_articulation": dhad_mode,
        "maqam_articulation_rule": maqam_rule,
        "shaped_lyrics": shaped,
    }


def audit_syllable_density(lyrics_text, target_bpm=None, max_syl_per_sec=4.2):
    """Fast-Meter Syllable Density Governor (<= 4.2 syl/s prevents neural vocoder garble)."""
    bpm_eff = float(target_bpm) if target_bpm and float(target_bpm) > 0.0 else 72.0
    beats_per_line = 3.0 if bpm_eff >= 88.0 else 4.0
    line_sec = max(1.6, (60.0 / bpm_eff) * beats_per_line)

    dense_lines = []
    max_rate = 0.0
    for idx, raw_ln in enumerate(lyrics_text.splitlines(), start=1):
        ln = raw_ln.strip()
        if not ln or (ln.startswith("[") and ln.endswith("]")):
            continue
        clean = re.sub(r"[^\u0621-\u064A\u067E\u0686\u06AF\s]", "", ln).strip()
        words = [w for w in clean.split() if w]
        if not words:
            continue
        syl_est = sum(max(1, int(round(len(w) * 0.58))) for w in words)
        n_segs = max(1, len([p for p in ln.split("..") if p.strip()]))
        eff_sec = line_sec * (1.0 + 0.55 * (n_segs - 1))
        rate = round(float(syl_est) / eff_sec, 2)
        max_rate = max(max_rate, rate)
        if rate > float(max_syl_per_sec):
            dense_lines.append(
                {
                    "line_number": idx,
                    "estimated_syllables": syl_est,
                    "estimated_syl_per_sec": rate,
                    "suggestion": "Split line with '..' breath pause or trim 1-2 words to stay <= 4.2 syl/s (NC27-C).",
                    "text": ln,
                }
            )
    return {
        "target_bpm": round(bpm_eff, 1),
        "cap_syl_per_sec": float(max_syl_per_sec),
        "max_syllables_per_sec": round(max_rate, 2),
        "exceeds_4_2_syl_per_sec_cap": bool(dense_lines),
        "dense_line_count": len(dense_lines),
        "dense_lines": dense_lines,
    }


def _smart_preserve_colloquial_author_tashkeel(text: str) -> str:
    """Preserve author-supplied disambiguating stem vowels & Shaddas while obeying NC45/NC56 (NC131)."""
    out = text.replace("\u0640", "")
    # Normalize spaced colloquial preposition "عَ الـ..." into smooth sung liaison ("عالتُّربه", "عالتُّرب")
    out = re.sub(r"(?<!\w)عَ?\s+التُّ?رْ?بَ?[ةه](?!\w)", "عالتُّربه", out)
    out = re.sub(r"(?<!\w)عَ?\s+التُّ?رْ?ب(?!\w)", "عالتُّرب", out)
    out = re.sub(r"(?<!\w)عَ?\s+التُّ?رْ?بَ?ان(?!\w)", "عالتُّربان", out)
    # 1. Strip redundant Sukuns (prevents NC45 Sukun spam while preserving vowels & Shaddas)
    out = out.replace("\u0652", "")
    # 2. Strip word-final Fusha short vowels & Tanween (NC56: colloquial lines pause on quiescent consonants)
    out = re.sub(r"[\u064B-\u0650\u0670]+(?=$|[\s\.\،\؟\!\:\)\]])", "", out)
    # 3. Strip redundant pre-glide short vowels before explicit long vowels ا/ى/و/ي (keeps diacritic ratio <= 0.38)
    out = re.sub(r"\u064E(?=[اى])", "", out)
    out = re.sub(r"\u064F(?=و)", "", out)
    out = re.sub(r"\u0650(?=ي)", "", out)
    return out


def format_clean_lyrics_for_lyria4(
    raw_poem,
    dialect=None,
    target_bpm=None,
    preserve_surgical_vowels=True,
    strip_chorus_parentheses=False,
):
    """Compile clean natural Arabic lyrics for Lyria 4 preserving author Tashkeel & 0.65x Makharij locks (NC131)."""
    sanitized = sanitize_poem_decorations(raw_poem.replace("\\n", "\n"))
    bahrani_hits, iraqi_hits = _count_dialect_markers(sanitized)
    qatifi_hits = _count_qatifi_markers(sanitized)
    if dialect in ("iraqi", "bahrani", "qatifi", "iraqi_bahrani", "fusha"):
        detected = dialect
    elif qatifi_hits >= 2 and qatifi_hits >= iraqi_hits:
        detected = "qatifi"
    elif bahrani_hits > iraqi_hits:
        detected = "bahrani"
    elif iraqi_hits > bahrani_hits:
        detected = "iraqi"
    else:
        detected = "iraqi_bahrani"

    illegal_tsh_fixed = len(re.findall(r"(?:^|[\s(\[]|[اوي\u0652])تْش|بْ?تْش", sanitized))
    if detected == "fusha":
        stripped = re.sub(r"([\u0600-\u06FF]+\u0652)[،,؛;]", r"\1", sanitized.replace("\u0640", ""))
    elif preserve_surgical_vowels:
        stripped = _smart_preserve_colloquial_author_tashkeel(sanitized)
    else:
        stripped = re.sub(r"[\u064B-\u0652\u0670]", "", sanitized)
    ch_converted = 0

    fusha_phrase_fixes = (
        ("في الدنا", "في الدُّنا"),
        ("في سماء الطهر", "في سَماءِ الطُّهرِ"),
        ("قلبنا أمنا", "قَلبَنا أَمْناً"),
        ("قد أشرق الحق", "قَد أَشرَقَ الحَقُّ"),
        ("المحبينا", "المُحِبِّينا"),
        ("وعاهد الله صدقا", "وعاهَدَ اللهَ صِدقاً"),
        ("بصادق القول", "بِصادِقِ القَولِ"),
        ("قصدنا باب الرضا", "قَصَدنا بابَ الرِّضا"),
        ("ونسأل الله قبولا", "ونَسأَلُ اللهَ قَبولاً"),
        ("سلام الله", "سَلامُ اللهِ"),
        ("صان الوفا عهدا", "صانَ الوَفا عَهداً"),
        ("إخلاصا", "إِخلاصاً"),
        ("نبني المجد", "نَبني المَجدَ"),
        ("راية التوحيد", "رايَةَ التَّوحيدِ"),
        ("ينير الدرب", "يُنيرُ الدَّربَ"),
    )
    phrase_fixes = (
        ("اترجمها ام البنين", "تْرَجِّمها .. أُمّ البنين"),
        ("إترجمها ام البنين", "تْرَجِّمها .. أُمّ البنين"),
        ("اترجمها أم البنين", "تْرَجِّمها .. أُمّ البنين"),
        ("إترجمها أم البنين", "تْرَجِّمها .. أُمّ البنين"),
        ("ترجمها .. ام البنين", "تْرَجِّمها .. أُمّ البنين"),
        ("ترجمها .. أم البنين", "تْرَجِّمها .. أُمّ البنين"),
        ("عله الترايب", "على الترايب"),
        ("اعله غايبها", "على غايبها"),
        ("إعله غايبها", "على غايبها"),
        ("ام البنين", "أُمّ البنين"),
        ("أم البنين", "أُمّ البنين"),
        ("يبو اليمه", "يَبو اليِمّه"),
        ("يبو اليمة", "يَبو اليِمّه"),
        ("مفجوعه بأحزان", "وبروحي أحزان"),
        ("مفجوعة بأحزان", "وبروحي أحزان"),
        ("بأحزاني", "وبروحي أحزاني"),
        ("بإيدي", "بيدي"),
        ("بإيدك", "بيدك"),
        ("بإيده", "بيده"),
        ("بإيدها", "بيدها"),
        ("بأنين", "بالأنين"),
        ("بألم", "بالألم"),
        ("بمحجر", "في محجر"),
    )
    cleaned = stripped
    if detected == "fusha":
        for src_p, dst_p in fusha_phrase_fixes:
            cleaned = cleaned.replace(src_p, dst_p)
    else:
        for src_p, dst_p in phrase_fixes:
            cleaned = cleaned.replace(src_p, dst_p)

        cleaned = re.sub(r"(?<!\w)[إا]من(?!\w)", "من", cleaned)
        cleaned = re.sub(r"(?<!\w)[إا]عله(?!\w)", "على", cleaned)
        cleaned = re.sub(r"(?<!\w)اعلى(?!\w)", "على", cleaned)
        cleaned = re.sub(r"(?<!\w)اعليك(?!\w)", "عليك", cleaned)
        cleaned = re.sub(r"(?<!\w)اعليه(?!\w)", "عليه", cleaned)
        cleaned = re.sub(r"(?<!\w)اعليها(?!\w)", "عليها", cleaned)
        cleaned = re.sub(r"(?<!\w)ابلا(?!\w)", "بلا", cleaned)
        cleaned = re.sub(r"(?<!\w)ابلياك(?!\w)", "بليّاك", cleaned)
        cleaned = re.sub(r"(?<!\w)اوي(?!\w)", "ويّ", cleaned)
        cleaned = re.sub(r"(?<!\w)اوياي(?!\w)", "ويّاي", cleaned)
        cleaned = re.sub(r"(?<!\w)اوياك(?!\w)", "ويّاك", cleaned)
        cleaned = re.sub(r"(?<!\w)اوياهم(?!\w)", "ويّاهم", cleaned)
        cleaned = re.sub(r"(?<!\w)[إا]حسين(?!\w)", "حسين", cleaned)
        cleaned = re.sub(r"(?<!\w)[إا]ب(?=[گقكجچتثدذرزسشصضطظعغفقكلمنهوي])", "ب", cleaned)
        cleaned = re.sub(r"(?<!\w)[إا]عيون", "عيون", cleaned)
        cleaned = cleaned.replace("فاظل", "فاضل")

    token_map = {
        "يبتشي": "يبكي",
        "تبتشي": "تبكي",
        "البتشي": "البَچي",
        "الحتشي": "الحَچي",
        "باچر": "باچِر",
        "باتشر": "باچِر",
        "چفوفك": "كفوفك",
        "تشفوفك": "كفوفك",
        "چفوفه": "كفوفه",
        "تشفوفه": "كفوفه",
        "چفوف": "كفوف",
        "تشفوف": "كفوف",
        "چفي": "كَفّي",
        "تشفي": "كَفّي",
        "چفك": "كَفّك",
        "تشفك": "كَفّك",
        "چبدي": "چَبْدي",
        "تشبدي": "چَبْدي",
        "چدي": "چِذي",
        "چذي": "چِذي",
        "تشدي": "چِذي",
        "مچان": "مَكان",
        "متشان": "مَكان",
        "چبير": "چِبير",
        "تشبير": "چِبير",
        "غناتي": "غَنَاتِي",
        "إهني": "إهْني",
        "إهنيّ": "إهْني",
        "اهني": "إهْني",
        "اهنيّ": "إهْني",
        "بالرمضا": "بالرَّمْضى",
        "بالرمضى": "بالرَّمْضى",
        "لاويه": "لاويّه",
        "لاويّه": "لاويّه",
        "هداويش": "هَداويش",
        "عفر": "عَفَر",
        "امبى": "أمبى",
        "أمبى": "أمبى",
        "هالحزة": "هالحَزّة",
        "هالحزه": "هالحَزّة",
        "هالحزّة": "هالحَزّة",
        "واجد": "واجِد",
        "شحوالش": "إشحوالِش",
        "اشحوالش": "إشحوالِش",
        "إشحوالش": "إشحوالِش",
        "شحوالك": "إشحوالَك",
        "اشحوالك": "إشحوالَك",
        "إشحوالك": "إشحوالَك",
        "حچي": "حَچي",
        "وحچي": "وحَچي",
        "حتشي": "حَچي",
        "وحتشي": "وحَچي",
        "ملچوم": "مَلچوم",
        "ملتشوم": "مَلچوم",
        "بلهيبه": "بِلَهيبه",
        "ولهيب": "ولَهيب",
        "عشت": "عِشت",
        "أذنت": "أذِنت",
        "وگلبه": "وگَلبه",
        "گلبه": "گَلبه",
        "گبلك": "گبلك",
        "حگه": "حگّه",
        "اوگف": "أوگف",
        "أوگف": "أوگف",
        "الصور": "الصُوَر",
        "فلسفة": "فَلْسَفة",
        "وفلسفة": "وفَلْسَفة",
        "الوكت": "الوَكْت",
        "لواهب": "لَواهب",
        "الحب": "الحُب",
        "يتعلم": "يتعلّم",
        "خلي": "خلّي",
        "حبه": "حبّه",
        "وحبه": "وحبّه",
        "اترجمها": "تْرَجِّمها",
        "ترجمها": "تْرَجِّمها",
        "اشلون": "إِشلون",
        "إشلون": "إِشلون",
        "عالغبره": "عالغَبره",
        "عالغبرة": "عالغَبره",
        "بالغبره": "بالغَبره",
        "بالغبرة": "بالغَبره",
        "الغبره": "الغَبره",
        "الغبرة": "الغَبره",
        "عالرمضى": "عالرَمضى",
        "عالرمضا": "عالرَمضى",
        "الرمضى": "الرَمضى",
        "الرمضا": "الرَمضى",
        "عالتله": "عالتَلّه",
        "عالتلة": "عالتَلّه",
        "عالمشرعه": "عالمَشرعه",
        "عالمشرعة": "عالمَشرعه",
        "بالمشرعه": "بالمَشرعه",
        "بالمشرعة": "بالمَشرعه",
        "المشرعه": "المَشرعه",
        "المشرعة": "المَشرعه",
        "والهم": "والهَمّ",
        "بهمي": "بهَمّي",
        "همي": "هَمّي",
        "بعدك": "بَعدك",
        "وبعدك": "وبَعدك",
        "شفتك": "شِفتك",
        "عفتك": "عِفتك",
        "ودعتك": "ودّعتك",
        "دلالي": "دَلّالي",
        "ودلالي": "ودَلّالي",
        "يبو": "يَبو",
        "اليمه": "اليِمّه",
        "اليمة": "اليِمّه",
        "سكينه": "سِكينه",
        "سكينة": "سِكينه",
        "وسكينه": "وسِكينه",
        "وسكينة": "وسِكينه",
        "رقيه": "رُقيّه",
        "رقية": "رُقيّه",
        "الصدر": "الصَدُر",
        "والصدر": "والصَدُر",
        "الصبر": "الصَبُر",
        "الجمر": "الجَمُر",
        "العمر": "العُمُر",
        "الصبح": "الصُبُح",
        "والصبح": "والصُبُح",
        "الظعن": "الظَعَن",
        "الدمع": "الدَمع",
        "والدمع": "والدَمع",
        "دمعي": "دَمعي",
        "ودمعي": "ودَمعي",
        "الحزن": "الحُزن",
        "والحزن": "والحُزن",
        "الخدر": "الخدر",
        "والخدر": "والخدر",
        "الجرح": "الجَرح",
        "والجرح": "والجَرح",
        "يبن": "يَبن",
        "البتوله": "البَتوله",
        "البتولة": "البَتوله",
        "الگبر": "الگَبُر",
        "ترضى": "تِرضى",
        "والعبره": "والعَبره",
        "والعبرة": "والعَبره",
        "العبره": "العَبره",
        "العبرة": "العَبره",
        "عالتربه": "عالتُربه",
        "عالتربة": "عالتُربه",
        "ظليت": "ظَلّيت",
        "ومغطى": "ومغَطّى",
        "صديت": "صَدّيت",
        "هدمني": "هَدّمني",
        "مقيده": "مقَيّده",
        "مقيدة": "مقَيّده",
        "عباس": "عبّاس",
    }
    if detected != "fusha":
        token_map.update(
            {
                "وقلبه": "وگَلبه",
                "قلبه": "گَلبه",
                "قلبي": "گلبي",
                "وبقلبي": "وبگلبي",
                "يقول": "يگول",
                "أقول": "أگول",
                "اقول": "أگول",
                "أقدر": "أگدر",
                "اقدر": "أگدر",
                "تقدر": "تگدر",
                "قدامي": "گدامي",
                "قبلك": "گبلك",
                "حقه": "حگّه",
                "أوقف": "أوگف",
                "اوقف": "أوگف",
                "الظلام": "الظَلام",
                "بظلام": "بظَلام",
                "الدخان": "الدُخان",
                "التربان": "التُربان",
                "جسمك": "جسمك",
                "صدرك": "صَدرك",
                "جريح": "جَريح",
                "مرمي": "مَرمي",
                "ظل": "ظَل",
                "وظل": "وظَل",
                "تلوذ": "تِلوذ",
                "ترجف": "تِرجف",
                "تندب": "تِندب",
                "تسمع": "تِسمع",
                "نداي": "نِداي",
                "تكفين": "تَكفين",
                "نحرك": "نَحرك",
                "السهام": "السِهام",
                "الطف": "الطَف",
                "السجاد": "السَجّاد",
                "تنتظره": "تِنتظره",
                "تتنادى": "تِتنادى",
                "مكان": "مَكان",
                "المكان": "المَكان",
                "هالمكان": "هالمَكان",
                "بمكان": "بمَكان",
                "دخان": "دُخان",
                "ودخان": "ودُخان",
                "وياي": "وِيّاي",
                "وياك": "وِيّاك",
                "وياه": "وِيّاه",
                "وياها": "وِيّاها",
                "ويانا": "وِيّانا",
                "وياهم": "وِيّاهم",
                "ويّاي": "وِيّاي",
                "ويّاك": "وِيّاك",
                "ويّاهم": "وِيّاهم",
                "مگطوع": "مَگطوع",
                "مگطوعه": "مَگطوعه",
                "مگطوعة": "مَگطوعه",
                "صيوان": "صِيوان",
                "بيسر": "بيَسِر",
                "ليه": "ليَّه",
                "سرمد": "سَرمَد",
                "بحرگه": "بحُرگه",
                "بحرگة": "بحُرگه",
                "تگعد": "تگَعِد",
                "وجنتك": "وِجنِتَك",
                "المهر": "المُهَر",
                "عالترب": "عالتُّرب",
                "عالتربه": "عالتُّربه",
                "عالتربة": "عالتُّربه",
            }
        )
        cleaned = re.sub(r"(?<!\w)ما\s+ظلّ?ي(?=\s)", "ما ظَل لي", cleaned)
    else:
        for colloquial_epenthetic in ("الصدر", "والصدر", "الصبر", "الجمر", "العمر", "الصبح", "والصبح"):
            token_map.pop(colloquial_epenthetic, None)

    out_lines = []
    for line in cleaned.splitlines():
        if line.strip().startswith("[") and line.strip().endswith("]"):
            hdr_inner = line.strip()[1:-1].strip()
            hdr_head = re.split(r"\s*[—\-:|/]\s*", hdr_inner)[0].strip()
            canon_m = re.match(r"^(intro|chorus|verse(?:\s+\d+)?|bridge|outro|instrumental)$", hdr_head, re.I)
            if canon_m:
                norm_en = " ".join(tok.capitalize() for tok in canon_m.group(1).split())
                out_lines.append(f"[{norm_en}]")
                continue
            hdr_ar = re.sub(r"[A-Za-z0-9_]+", "", hdr_head).strip()
            out_lines.append(f"[{hdr_ar or 'المقطع'}]")
            continue
        words = line.split(" ")
        new_words = []
        for w in words:
            prefix = ""
            suffix = ""
            core = w
            while core and core[0] in "([\"'":
                prefix += core[0]
                core = core[1:]
            while core and core[-1] in ")]\"'.،؟!":
                suffix = core[-1] + suffix
                core = core[:-1]
            bare_core = re.sub(r"[\u064B-\u0652\u0670]", "", core)
            if detected != "fusha":
                core = token_map.get(bare_core, core)
            new_words.append(f"{prefix}{core}{suffix}")
        joined_line = " ".join(new_words)
        if strip_chorus_parentheses:
            joined_line = re.sub(r"^\((.+?)\)[\s.]*$", r"\1", joined_line).strip()
            joined_line = re.sub(r"(?:\s*\.{2,})+$", "", joined_line).strip()
        out_lines.append(joined_line)

    final_lyrics = "\n".join(out_lines)
    density_report = audit_syllable_density(final_lyrics, target_bpm=target_bpm)
    return {
        "detected_dialect": detected,
        "clean_lyria4_lyrics": final_lyrics,
        "nc26_anti_token_shattering_applied": True,
        "nc27_ch_to_tsh_digraph_count": ch_converted,
        "nc27c_phonological_affricate_rule_applied": True,
        "nc27c_illegal_tsh_sukun_repaired": illegal_tsh_fixed,
        "nc63_chorus_parentheses_stripped": bool(strip_chorus_parentheses),
        "syllable_density_report": density_report,
        "nc29_mandatory_chunk_audit_sec": 20,
    }


def _strip_arabic_diacritics(text, keep_punctuation=False):
    """Remove Arabic Tashkeel (U+064B..U+065F, U+0670), plus Tatweel & punctuation unless keep_punctuation=True."""
    if keep_punctuation:
        return re.sub(r"[\u064B-\u065F\u0670]", "", text)
    cleaned = re.sub(r"[\u064B-\u065F\u0670\u0640]", "", text)
    cleaned = re.sub(r"[\(\)\[\]،.؟!:«»\"'\\-]", "", cleaned)
    return cleaned.strip()


def _infer_unvocalized_word_syllables(word):
    """Estimate prosodic syllables for an unvocalized Arabic token."""
    letters = re.sub(r"[^\u0621-\u063A\u0641-\u064A\u067E\u0686\u06AF]", "", word)
    if not letters:
        return ["CV"]
    if letters.startswith("ال") and len(letters) > 2:
        letters = letters[1:]
    n_chars = len(letters)
    if n_chars <= 2:
        return ["CVC"]
    long_vowels = sum(1 for ch in letters[1:] if ch in "اويىآ")
    if n_chars == 3 and long_vowels == 0:
        return ["CV", "CVC"]
    est = max(1, min(n_chars - 1, long_vowels + max(1, (n_chars - long_vowels) // 2)))
    return ["CV"] * est


def segment_arabic_prosodic_syllables(hemistich):
    """Segment an Arabic hemistich into prosodic CV/CVV/CVC syllables."""
    clean = re.sub(r"\[[^\]]*\]", " ", hemistich).replace("..", " ")
    clean = re.sub(r"[\(\)،.؟!:«»\"']", " ", clean)
    tokens = [tok.strip() for tok in clean.split() if tok.strip()]
    if not tokens:
        return []

    syllables = []
    short_vowels = {"\u064E", "\u064F", "\u0650"}
    tanween_marks = {"\u064B", "\u064C", "\u064D"}

    for token in tokens:
        has_tashkeel = bool(re.search(r"[\u064B-\u0652]", token))
        if not has_tashkeel:
            syllables.extend(_infer_unvocalized_word_syllables(token))
            continue

        word_syls = []
        idx = 0
        length = len(token)
        while idx < length:
            ch = token[idx]
            if not ("\u0621" <= ch <= "\u064A" or ch in "پچگ"):
                idx += 1
                continue
            if ch == "آ":
                word_syls.append("CVV")
                idx += 1
                continue

            marks = []
            next_idx = idx + 1
            while next_idx < length and ("\u064B" <= token[next_idx] <= "\u0652" or token[next_idx] == "\u0670"):
                marks.append(token[next_idx])
                next_idx += 1

            if "\u0651" in marks and word_syls and not word_syls[-1].endswith("C"):
                word_syls[-1] = word_syls[-1] + "C"

            if any(m in tanween_marks for m in marks):
                word_syls.append("CVC")
            elif any(m in short_vowels or m == "\u0670" for m in marks):
                if next_idx < length and token[next_idx] in "اويى":
                    glide_idx = next_idx + 1
                    glide_marks = []
                    while glide_idx < length and "\u064B" <= token[glide_idx] <= "\u0652":
                        glide_marks.append(token[glide_idx])
                        glide_idx += 1
                    if not any(m in short_vowels or m == "\u0651" for m in glide_marks):
                        word_syls.append("CVV")
                        idx = glide_idx
                        continue
                word_syls.append("CV")
            elif "\u0652" in marks:
                if word_syls:
                    word_syls[-1] = word_syls[-1] + "C"
            elif ch in "اويى" and word_syls and word_syls[-1] == "CV":
                word_syls[-1] = "CVV"

            idx = next_idx

        if not word_syls:
            word_syls = _infer_unvocalized_word_syllables(token)
        syllables.extend(word_syls)

    return syllables


def count_arabic_syllables(hemistich):
    """Count prosodic syllables (CV/CVV/CVC) in an Arabic hemistich."""
    return len(segment_arabic_prosodic_syllables(hemistich))


def _extract_poem_hemistichs(lines):
    """Normalize string, flat line list, or nested stanza list into clean hemistich strings."""
    if isinstance(lines, str):
        raw_lines = lines.replace("\\n", "\n").splitlines()
    elif lines and isinstance(lines[0], (list, tuple)):
        raw_lines = [ln for stanza in lines for ln in stanza]
    else:
        raw_lines = list(lines)

    hemistichs = []
    for raw in raw_lines:
        stripped = str(raw).strip()
        if not stripped or stripped.startswith("["):
            continue
        if stripped.endswith(".."):
            stripped = stripped[:-2].strip()
        if stripped.startswith("(") and stripped.endswith(")"):
            stripped = stripped[1:-1].strip()
        if ".." in stripped:
            parts = [p.strip().strip("()").strip() for p in stripped.split("..") if p.strip()]
            hemistichs.extend([p for p in parts if p])
        elif stripped:
            hemistichs.append(stripped)
    return hemistichs


def validate_stage1_iso_syllabic_lock(lines, max_syllable_spread=3):
    """Verify uniform prosodic syllable spread across Stage 1 hemistichs."""
    hemistichs = _extract_poem_hemistichs(lines)
    if not hemistichs:
        return {
            "is_stage1_locked": False,
            "hemistich_count": 0,
            "min_syllables": 0,
            "max_syllables": 0,
            "syllable_spread": 0,
            "refrain_consistent": False,
            "syllable_counts": [],
        }

    counts = [count_arabic_syllables(h) for h in hemistichs]
    min_syl = min(counts)
    max_syl = max(counts)
    spread = max_syl - min_syl

    refrain_consistent = True
    if isinstance(lines, (list, tuple)) and lines and isinstance(lines[0], (list, tuple)):
        first_stanza_norm = [_strip_arabic_diacritics(ln) for ln in lines[0] if ln.strip()]
        if len(lines) >= 3:
            last_stanza_norm = [_strip_arabic_diacritics(ln) for ln in lines[-1] if ln.strip()]
            if len(first_stanza_norm) == len(last_stanza_norm):
                refrain_consistent = first_stanza_norm == last_stanza_norm

    return {
        "is_stage1_locked": spread <= max_syllable_spread,
        "hemistich_count": len(hemistichs),
        "min_syllables": min_syl,
        "max_syllables": max_syl,
        "syllable_spread": spread,
        "refrain_consistent": refrain_consistent,
        "syllable_counts": counts,
    }


def lint_poem(text, stage=1):
    """Unified QC1-QC35 Lyria 4 Poem Linter (NC63-B/NC99 canonical tags & unwrapped chorus)."""
    dialect_report = detect_and_shape_dialect(text)
    tokens_raw = re.findall(r"[^\s\(\)\[\]،.]+", text)

    slurring_risks = sorted(
        {
            tok
            for tok in tokens_raw
            if tok in WORD_SEPARATION_MAP or tok in DEMONSTRATIVE_HAL_IRAQI_MAP
        }
    )
    raw_tanween_tokens = sorted({tok for tok in tokens_raw if re.search(r"[\u064B\u064C\u064D]", tok)})

    has_fusha = any(marker in text for marker in FUSHA_MARKERS)
    has_colloquial = any(marker in text for marker in IRAQI_MARKERS) or any(
        marker in text for marker in BAHRANI_MARKERS
    )
    fusha_colloquial_mix = bool(stage == 1 and has_fusha and has_colloquial)

    is_colloquial_context = has_colloquial or dialect_report["detected_dialect"] in ("iraqi", "bahrani")
    fusha_clash_tokens = []
    if is_colloquial_context and not (has_fusha and not has_colloquial):
        fusha_clash_tokens = sorted(
            {
                tok
                for tok in tokens_raw
                if tok in FUSHA_DIALECT_CLASH_TOKENS or tok == "عَلَى"
            }
        )

    marked_diphthongs = sorted(
        set(
            re.findall(
                r"\S*\u064E[يو]\u0652[\u0621-\u063A\u0641-\u064A\u067E\u0686\u06AF]\S*",
                text,
            )
        )
    )
    initial_sukun_tokens = sorted(
        {
            tok
            for tok in tokens_raw
            if re.match(r"^[\u0621-\u064A\u067E\u0686\u06AF]\u0652", tok)
        }
    )
    closed_haa_sukun = sorted(set(re.findall(r"\S*[هة]\u0652(?=\s|$|\.\.|[،\)])", text)))

    tags = re.findall(r"\[[^\]]+\]", text)
    commercial_forbidden = ("pre-chorus", "prechorus", "drop", "beat drop", "rap", "guitar solo")
    canonical_en_rx = re.compile(r"^(?:intro|chorus|bridge|outro|instrumental|verse(?:\s+[1-9])?)$")
    forbidden_tags = []
    english_tags = []
    for t in tags:
        norm_t = re.sub(r"\s+", " ", t.strip("[]").strip()).lower()
        if norm_t in commercial_forbidden:
            forbidden_tags.append(t)
        elif re.search(r"[A-Za-z]", t) and not canonical_en_rx.match(norm_t):
            english_tags.append(t)
    text_without_tags = re.sub(r"\[[^\]]+\]", " ", text)
    latin_outside_tags = sorted(set(re.findall(r"[A-Za-z]+", text_without_tags)))

    inline_json = "{" in text or "}" in text
    iso_report = validate_stage1_iso_syllabic_lock(text)
    repaired_lyrics = format_clean_lyrics_for_lyria4(
        dialect_report["shaped_lyrics"], strip_chorus_parentheses=True
    )["clean_lyria4_lyrics"]

    orphan_single_word_lines = []
    estehlal_over_4_lines = False
    nc63_chorus_paren_violation = False
    non_header_lines = []
    blocks_lint = re.split(r"(\[[^\]]+\])", text)
    cur_tag_lint = ""
    for chunk_l in blocks_lint:
        if chunk_l.startswith("[") and chunk_l.endswith("]"):
            cur_tag_lint = chunk_l
            continue
        lines_in_block = [ln.strip() for ln in chunk_l.splitlines() if ln.strip()]
        if _is_pure_estehlal_tag(cur_tag_lint):
            if len(lines_in_block) > 4:
                estehlal_over_4_lines = True
            for ln_item in lines_in_block:
                core_ln = ln_item[:-2].strip() if ln_item.endswith("..") else ln_item
                if core_ln.startswith("(") and core_ln.endswith(")"):
                    nc63_chorus_paren_violation = True
        for ln_item in lines_in_block:
            if not ln_item.startswith("["):
                non_header_lines.append(ln_item)
                core_words = [
                    w
                    for w in ln_item.replace("..", "").strip("() ").split()
                    if w and not w.startswith("ممم")
                ]
                if len(core_words) == 1:
                    orphan_single_word_lines.append(ln_item)

    extend_couplet_budget_violation = bool(stage >= 2 and len(non_header_lines) > 18)

    ready = (
        not slurring_risks
        and not raw_tanween_tokens
        and not fusha_colloquial_mix
        and not fusha_clash_tokens
        and not marked_diphthongs
        and not initial_sukun_tokens
        and not closed_haa_sukun
        and not forbidden_tags
        and not english_tags
        and not latin_outside_tags
        and not inline_json
        and not nc63_chorus_paren_violation
        and not orphan_single_word_lines
        and not estehlal_over_4_lines
        and not extend_couplet_budget_violation
        and iso_report["is_stage1_locked"]
    )

    return {
        "skill_version": SKILL_VERSION,
        "stage": stage,
        "ready_for_generation": ready,
        "detected_dialect": dialect_report["detected_dialect"],
        "sound_prompt_dialect_declaration": dialect_report["sound_prompt_dialect_declaration"],
        "slurring_risks_detected": slurring_risks,
        "raw_tanween_detected": raw_tanween_tokens,
        "fusha_colloquial_mixing_in_stage1": fusha_colloquial_mix,
        "fusha_dialect_clash_detected": fusha_clash_tokens,
        "marked_medial_diphthong_glides_detected": marked_diphthongs,
        "word_initial_sukun_detected": initial_sukun_tokens,
        "closed_feminine_haa_sukun_detected": closed_haa_sukun,
        "forbidden_section_tags_detected": forbidden_tags,
        "english_section_tags_detected": english_tags,
        "latin_chars_outside_tags_detected": latin_outside_tags,
        "inline_json_in_lyrics": inline_json,
        "nc63_chorus_parentheses_echo_violation": nc63_chorus_paren_violation,
        "orphan_single_word_lines_detected": orphan_single_word_lines,
        "estehlal_over_4_lines_violation": estehlal_over_4_lines,
        "extend_couplet_budget_violation": extend_couplet_budget_violation,
        "iso_syllabic_report": iso_report,
        "auto_repaired_lyrics": repaired_lyrics,
    }


def _estimate_arabic_vocalic_syllables(line_text: str) -> int:
    """Estimate sung Arabic vocalic nuclei count on clean or vocalized text."""
    clean = re.sub(r"\([^)]*\)", lambda m: m.group(0)[1:-1], line_text)
    clean = re.sub(r"[^\u0621-\u064A\u067E\u0686\u06AF\s]", "", clean)
    words = [w for w in clean.split() if w]
    total = 0
    for w in words:
        core = re.sub(r"^ال", "ل", w)
        long_v = len(re.findall(r"[اويىآ]", core))
        cons = max(0, len(core) - long_v)
        est = max(1, long_v + int(math.ceil(max(0, cons - long_v) * 0.55)))
        total += min(est, max(1, len(core) - 1) if len(core) > 1 else 1)
    return total


def _extract_rhyme_tail(line_text: str) -> str:
    """Extract normalized 2-letter rhyme tail of a poetic line."""
    clean = line_text.strip()
    if clean.startswith("(") and clean.endswith(")"):
        clean = clean[1:-1].strip()
    clean = re.sub(r"[\u064B-\u0652\u0670]", "", clean)
    words = re.findall(r"[\u0621-\u064A\u067E\u0686\u06AF]+", clean)
    if not words:
        return ""
    last = words[-1].replace("ة", "ه").replace("ى", "ا").replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")
    return last[-2:] if len(last) >= 2 else last


def validate_abudhiyah_jinas(lines):
    """Validate 4-line Iraqi Abudhiyah (3 homophonous Jinas lines + 4th ending in -يَّه)."""
    hemistichs = _extract_poem_hemistichs(lines)
    if len(hemistichs) != 4:
        return {
            "is_valid_abudhiyah": False,
            "hemistich_count": len(hemistichs),
            "error": "الأبوذية يجب أن تتكون من 4 أشطر بالضبط.",
        }

    end_words_raw = [h.split()[-1] if h.split() else "" for h in hemistichs]
    end_words_norm = [_strip_arabic_diacritics(w) for w in end_words_raw]
    jinas_match = len(set(end_words_norm[:3])) == 1 and bool(end_words_norm[0])
    fourth_word = end_words_norm[3]
    ends_with_yah = fourth_word.endswith(("يه", "ية"))

    return {
        "is_valid_abudhiyah": bool(jinas_match and ends_with_yah),
        "hemistich_count": 4,
        "jinas_word": end_words_raw[0] if jinas_match else None,
        "end_words": end_words_raw,
        "jinas_three_hemistichs_matched": jinas_match,
        "fourth_hemistich_yah_ending": ends_with_yah,
        "melodic_contour_blueprint": {
            "hemistich_1": "التأسيس في القرار والوسط مع تثبيت كلمة الجناس الأولى",
            "hemistich_2": "التموج النغمي والترجيع في مقام اللامي أو الصبا",
            "hemistich_3": "التصعيد الدرامي إلى ذروة الجواب (الحويزاوي / العلواني)",
            "hemistich_4_qafla": "الكسرة الفراتية الهابطة إلى القرار والختم بمدّة (-يَّه)",
        },
    }


def validate_zuhayri_mawal(lines):
    """Validate 7-line Iraqi Zuhayri Mawal (AAA_B_AAA or AAA_BBB_A with 4th-line Arq)."""
    hemistichs = _extract_poem_hemistichs(lines)
    if len(hemistichs) != 7:
        return {
            "is_valid_zuhayri": False,
            "hemistich_count": len(hemistichs),
            "error": "الموّال السبعوي (الزهيري) يجب أن يتكون من 7 أشطر.",
        }

    end_words = [_strip_arabic_diacritics(h.split()[-1]) if h.split() else "" for h in hemistichs]
    first_three_match = len(set(end_words[:3])) == 1 and bool(end_words[0])
    seventh_matches_first = end_words[6] == end_words[0]
    arq_distinct = end_words[3] != end_words[0] and bool(end_words[3])
    middle_pattern = "AAA_BBB_A" if len(set(end_words[3:6])) == 1 else "AAA_B_AAA"

    return {
        "is_valid_zuhayri": bool(first_three_match and seventh_matches_first and arq_distinct),
        "hemistich_count": 7,
        "scheme_detected": middle_pattern,
        "rhyme_a_word": end_words[0],
        "rhyme_b_arq_word": end_words[3],
        "end_words": end_words,
    }


def validate_darmi_couplet(lines):
    """Validate 2-hemistich Iraqi Popular Darmi couplet for Minbar Na'i."""
    hemistichs = _extract_poem_hemistichs(lines)
    if len(hemistichs) != 2:
        return {
            "is_valid_darmi": False,
            "hemistich_count": len(hemistichs),
            "error": "الدارمي الشعبي يتكون من شطرين مكثفين متكافئين بالضبط.",
        }
    syls = [count_arabic_syllables(h) for h in hemistichs]
    tails = [_extract_rhyme_tail(h) for h in hemistichs]
    rhyme_ok = bool(tails[0]) and tails[0] == tails[1]
    spread_ok = abs(syls[0] - syls[1]) <= 3 and all(6 <= s <= 16 for s in syls)
    return {
        "is_valid_darmi": bool(rhyme_ok and spread_ok),
        "hemistich_count": 2,
        "syllable_counts": syls,
        "rhyme_tails": tails,
        "rhyme_matched": rhyme_ok,
        "meter_balanced": spread_ok,
        "recommended_performance": "Free-Rubato Minbar Na'i (Maqam Saba / Lami / Bayati)",
    }


def validate_mimar_stanza(lines):
    """Validate 4-line Iraqi Popular Mimar stanza (AAAX ending in -مَر / -ر)."""
    hemistichs = _extract_poem_hemistichs(lines)
    if len(hemistichs) != 4:
        return {
            "is_valid_mimar": False,
            "hemistich_count": len(hemistichs),
            "error": "رباعية الميمر الشعبي تتكون من 4 أشطر (3 أشطر متحدة القافية + قفلة الميمر).",
        }
    tails = [_extract_rhyme_tail(h) for h in hemistichs]
    end_words = [_strip_arabic_diacritics(h.split()[-1]) if h.split() else "" for h in hemistichs]
    first_three_ok = len(set(tails[:3])) == 1 and bool(tails[0])
    fourth_mimar_ok = end_words[3].endswith(
        ("مر", "بر", "صبر", "جمر", "عمر", "كسر", "دهر", "شمر", "قبر", "گبر", "نحر", "صدر", "خدر")
    ) or end_words[3].endswith("ر")
    return {
        "is_valid_mimar": bool(first_three_ok and fourth_mimar_ok),
        "hemistich_count": 4,
        "end_words": end_words,
        "rhyme_tails": tails,
        "first_three_matched": first_three_ok,
        "fourth_mimar_cadence": fourth_mimar_ok,
        "recommended_performance": "Free-Rubato Minbar Na'i or Slow 56 BPM Muthakkal (Maqam Lami / Bayati)",
    }


def validate_faizi_stanza(poem_text):
    """Validate 4-hemistich Classical Iraqi/Bahrani/Qatifi Faizi elegiac stanza (AAAX / AABB)."""
    hemistichs = _extract_poem_hemistichs(poem_text)
    syls = [count_arabic_syllables(h) for h in hemistichs]
    tails = [_extract_rhyme_tail(h) for h in hemistichs]
    if len(hemistichs) != 4:
        return {
            "is_valid_faizi": False,
            "hemistich_count": len(hemistichs),
            "syllable_counts": syls,
            "rhyme_tails": tails,
            "rhyme_scheme_valid": False,
            "meter_balanced": False,
            "recommended_maqam_arc": "bayati_to_saba (or hijaz_to_saba)",
        }

    aaax = len(set(tails[:3])) == 1 and bool(tails[0])
    aabb = bool(tails[0]) and tails[0] == tails[1] and bool(tails[2]) and tails[2] == tails[3]
    rhyme_scheme_valid = bool(aaax or aabb)
    meter_balanced = bool(syls and all(8 <= s <= 16 for s in syls) and (max(syls) - min(syls) <= 4))
    return {
        "is_valid_faizi": bool(rhyme_scheme_valid and meter_balanced),
        "hemistich_count": 4,
        "syllable_counts": syls,
        "rhyme_tails": tails,
        "rhyme_scheme_valid": rhyme_scheme_valid,
        "meter_balanced": meter_balanced,
        "recommended_maqam_arc": "bayati_to_saba (or hijaz_to_saba)",
    }


def format_ashouri_interactive_ahaat(text):
    """Append '.. (آه .. آه) ..' after couplets for 1.5s congregation interaction."""
    out_lines = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("["):
            out_lines.append(line)
            continue
        if "(آه .. آه)" in stripped:
            out_lines.append(stripped)
            continue
        base = stripped[:-2].strip() if stripped.endswith("..") else stripped
        out_lines.append(f"{base} .. (آه .. آه) ..")
    return "\n".join(out_lines)


def format_bahrani_antiphonal_faujain(estehlal_lines):
    """Format Bahrani Mawkib lines into Antiphonal Dual-Choir ([الفَوْج الأَوَّل] / [الفَوْج الثَّانِي])."""
    if isinstance(estehlal_lines, str):
        clean_lines = [
            ln.strip() for ln in estehlal_lines.splitlines() if ln.strip() and not ln.strip().startswith("[")
        ]
    else:
        clean_lines = [ln.strip() for ln in estehlal_lines if ln.strip()]

    midpoint = max(1, len(clean_lines) // 2)
    fauj_1 = clean_lines[:midpoint]
    fauj_2 = clean_lines[midpoint:] if clean_lines[midpoint:] else clean_lines[:midpoint]

    def _wrap_choir_line(item):
        core = item[:-2].strip() if item.endswith("..") else item
        if not (core.startswith("(") and core.endswith(")")):
            core = f"({core})"
        return f"{core} .."

    block_1 = "\n".join(_wrap_choir_line(ln) for ln in fauj_1)
    block_2 = "\n".join(_wrap_choir_line(ln) for ln in fauj_2)
    return f"[الفَوْج الأَوَّل]\n{block_1}\n\n[الفَوْج الثَّانِي]\n{block_2}"


def split_long_lines_for_steady_pacing(text, max_words_per_line=5):
    """Split overly long lines into balanced vertical lines without stranding proclitics."""
    out_lines = []
    for raw_line in text.splitlines():
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("["):
            out_lines.append(raw_line)
            continue

        is_wrapped = False
        base = stripped[:-2].strip() if stripped.endswith("..") else stripped
        if base.startswith("(") and base.endswith(")"):
            is_wrapped = True
            base = base[1:-1].strip()

        if ".." in base:
            segments = [seg.strip() for seg in base.split("..") if seg.strip()]
            for seg in segments:
                out_lines.append(f"({seg}) .." if is_wrapped else f"{seg} ..")
            continue

        words = base.split()
        if len(words) <= max_words_per_line:
            out_lines.append(f"({base}) .." if is_wrapped else f"{base} ..")
            continue

        split_idx = len(words) // 2
        while split_idx > 1 and words[split_idx - 1] in NON_SPLIT_PARTICLES:
            split_idx -= 1
        if words[split_idx - 1] in NON_SPLIT_PARTICLES and split_idx < len(words) - 1:
            split_idx += 1

        part1 = " ".join(words[:split_idx])
        part2 = " ".join(words[split_idx:])
        if is_wrapped:
            out_lines.append(f"({part1}) ..")
            out_lines.append(f"({part2}) ..")
        else:
            out_lines.append(f"{part1} ..")
            out_lines.append(f"{part2} ..")

    return "\n".join(out_lines)


def verify_historical_narratives(text):
    """Verify Husseini poetry against authentic Ahl al-Bayt historical sources."""
    clean = re.sub(r"[\u064B-\u0652]", "", text)
    warnings = []
    verified_motifs = []

    authentic_checks = (
        (
            "abbas_martyrdom",
            ("المشرعة", "المشرعه", "العلقمي", "العلگمي", "چفين", "جفين", "بسهم", "العمد"),
            "مقتل أبي الفضل العباس (ع) على العلقمي وقطع الكفين والسهم في العين",
        ),
        (
            "infant_harmala_arrow",
            ("الرضيع", "عبد الله", "عبدالله", "حرملة", "مثلث", "بمهد", "رزقه السهم", "الطفل رزقه السهم"),
            "شهادة الطفل الرضيع عبد الله بالسهم المثلث في نحره",
        ),
        (
            "ten_horsemen_trampling",
            ("عشرة", "عشر خيول", "عشر اخيول", "خيل عشره", "خيل عشرة", "الحوافر", "للحوافر", "حوافر", "صدر الحسين"),
            "إجالة الخيول العشرة على الصدر الشريف بعد الشهادة",
        ),
        (
            "shimr_chest_and_nahr_martyrdom",
            ("صاعد إعله صدره", "صاعد اعله صدره", "جلوسه اعلى الصدر", "عالصدر", "قبض الشيبه", "يحز بمنحره"),
            "جثوم الشمر على الصدر الشريف وقبض الشيبة المقدسة وحزّ المنحر",
        ),
        (
            "imam_mahdi_intidhar_and_loyalty",
            ("فلسفة الانتظار", "للمهدي", "أبو صالح", "ابو صالح", "ناطر الغايب"),
            "عقيدة انتظار الإمام المهدي (عج) والوفاء الحسيني على نهج أم البنين (ع)",
        ),
        (
            "zainab_sajjad_protection",
            ("السجاد", "العليل", "زينب", "ما رأيت إلا جميلا"),
            "صمود العقيلة زينب (ع) وحفظها الإمام السجاد (ع)",
        ),
        (
            "zahra_door_compression",
            ("الضلع", "البسمار", "الزهراء", "الزهره", "الباب"),
            "مظلومية السيدة فاطمة الزهراء (ع) وإخفاء قبرها",
        ),
        (
            "umm_al_banin_madina",
            ("حذلم", "يثرب", "لدياره", "ام البنين", "أم البنين"),
            "استقبال أم البنين (ع) نعي بشير بن جذلم في المدينة المنورة",
        ),
    )
    for motif_id, keys, desc in authentic_checks:
        if any(k in clean for k in keys):
            verified_motifs.append({"motif_id": motif_id, "description_ar": desc})

    distortion_rules = [
        (
            "wedding_of_qasim_anachronism",
            r"(?:عرس\s+القاسم|زفاف\s+القاسم|ليلة\s+عرس|چف\s+الحنه|كف\s+الحنة|عريس\s+كربلا|عريس)",
            "التنبيه التاريخي (زفاف القاسم ع): رواية عرس القاسم يوم عاشوراء غير ثابتة في المقاتل المعتبرة كالإرشاد واللهوف ونفس المهموم؛ يُرجّح الاقتصار على بطولته وشبابه.",
        ),
        (
            "umm_al_banin_in_karbala",
            r"(?:أم\s+البنين|ام\s+البنين).{0,45}(?:بالخيم|بكربلا|بالطف|عالنهر|بالمشرعة)",
            "تحريف مكاني: السيدة أم البنين (ع) بقيت في المدينة المنورة ولم تحضر كربلاء.",
        ),
        (
            "layla_in_karbala",
            r"ليلى.{0,45}(?:بالخيم|بكربلا|بالطف|ودعت|شافت\s+الاكبر)",
            "تحقيق تاريخي: حضور السيدة ليلى أم علي الأكبر (ع) في كربلاء غير ثابت بالأسانيد الأقدمية عند المحققين.",
        ),
        (
            "infant_killed_by_sword",
            r"(?:الرضيع|عبد\s*الله|المهد).{0,35}(?:ذبح\s+بسيف|بسيف\s+الشمر|حز\s+وريده\s+الشمر)",
            "خطأ روائي: عبد الله الرضيع (ع) استشهد بسهم مثلث رماه حرملة في نحره، لا بالسيف على يد الشمر.",
        ),
        (
            "hijab_indignity_wording",
            r"(?:بلا\s+حجاب|ما\s*ضل\s+حجاب|ماضل\s+عدنه\s+حجاب|بلا\s+ستر)",
            "تنبيه وقار عقائدي: يُنصح بتجنب عبارة 'بلا حجاب'؛ فقد حرصت العقيلة زينب والحرائر على التستر بأيديهن وبقايا الأردية وحفظ العفة التامة.",
        ),
        (
            "excessive_mythic_body_count",
            r"(?:ثلاثمية\s+ألف|مئات\s+الألوف|مليون\s+قتيل).{0,30}(?:بسيف|طبر|ذبح)",
            "مبالغة روائية غير منضبطة: استعمل أوصاف البسالة الموثقة دون أرقام خرافية تصادم المقاتل الرصينة.",
        ),
        (
            "legendary_wound_count_1900",
            r"(?:ألف|الف)\s+جرح\s+وتسعمي[هة]|تسعمي[هة]\s+(?:جرح|طعنة)",
            "تدقيق مقاتلي: رقم (1900) جرح ورد في روايات متأخرة؛ والأثبت في المصادر الأولى عشرات الطعنات والضربات والسهام.",
        ),
        (
            "ghuluw_divine_attribution",
            r"(?:تقل|تقول)\s+كن\s+فيكون|انت\s+الخالق|انت\s+الرب",
            "تحذير عقائدي (الغلو): يجب تنزيه المقامات عن نسبة الخلق والتكوين المستقل عن الله سبحانه؛ التزم بتفويضهم وعبوديتهم لله.",
        ),
        (
            "abbas_drinking_water_claim",
            r"(?:(?:العباس|ابو\s*فاضل|ابوالفضل).{0,25}(?<!ما\s)(?<!لم\s)(?<!لا\s)(?:شرب\s+الماي|ارتوى\s+من\s+الماي)|(?<!ما\s)(?<!لم\s)(?<!لا\s)(?:شرب\s+الماي|ارتوى\s+من\s+الماي).{0,20}(?:العباس|ابو\s*فاضل|ابوالفضل))",
            "خطأ روائي: أبو الفضل العباس (ع) غرف الماء من الفرات ثم رماه وفاءً لعطش الحسين (ع) ولم يشرب منه.",
        ),
        (
            "ruqayyah_died_in_karbala_error",
            r"رقية.{0,30}(?:ماتت\s+بكربلا|انذبحت\s+بالطف|اندفنت\s+بالطف)",
            "خطأ مكاني: السيدة رقية (ع) توفيت في خربة الشام لا في أرض كربلاء.",
        ),
        (
            "sajjad_combat_error",
            r"(?:السجاد|العليل|زين\s*العابدين).{0,30}(?:شهر\s+سيفه\s+وقاتل|قتل\s+الاف|بارز\s+الفرسان)",
            "تحقيق تاريخي: الإمام السجاد (ع) كان مثقلاً بالمرض يوم العاشر حفظاً للإمامة، وجهاده الأعظم كان بالخطابة في الكوفة والشام.",
        ),
    ]
    for rule_id, pattern, msg in distortion_rules:
        if re.search(pattern, clean):
            warnings.append({"rule_id": rule_id, "severity": "warning", "message_ar": msg})

    score = max(0, 100 - 20 * len(warnings))
    return {
        "skill_version": SKILL_VERSION,
        "historical_accuracy_score": score,
        "is_historically_clean": len(warnings) == 0,
        "verified_authentic_motifs": verified_motifs,
        "distortions_and_warnings": warnings,
        "canonical_sources": ["الإرشاد للشيخ المفيد", "اللهوف في قتلى الطفوف لابن طاووس", "نفس المهموم للشيخ عباس القمي"],
    }


def _nc37_levenshtein_1(word_a: str, word_b: str) -> bool:
    """Return True if two distinct normalized Arabic stems are within edit distance 1."""
    if word_a == word_b or abs(len(word_a) - len(word_b)) > 1:
        return False
    if len(word_a) == len(word_b):
        return sum(ca != cb for ca, cb in zip(word_a, word_b)) == 1
    short_w, long_w = (word_a, word_b) if len(word_a) < len(word_b) else (word_b, word_a)
    for idx in range(len(long_w)):
        if long_w[:idx] + long_w[idx + 1 :] == short_w:
            return True
    return False


def audit_fusha_shadda_wasl_and_makharij(lyrics_text: str) -> dict:
    """Pre-flight Fusha Orthoepy, Shadda, Wasl, [q] uvular protection, Punctuation & Rhyme-Carryover Linter."""
    raw_lines = [ln.strip() for ln in lyrics_text.replace("\\n", "\n").splitlines() if ln.strip()]
    choir_shadda_risks = []
    comma_after_sukun_traps = []
    ellipses_drop_traps = []
    inline_echo_swallow_traps = []
    wasl_alif_traps = []
    half_vocalized_words = []
    rhyme_carryover_traps = []
    tatweel_hallucination_traps = []
    colloquial_gaf_in_fusha_traps = []

    diac_chars = set("\u064B\u064C\u064D\u064E\u064F\u0650\u0651\u0652\u0670")
    skip_medial = set("اويىآأإؤئة\u0640")
    lyric_entries = []
    section_idx = 0

    for ln in raw_lines:
        if ln.startswith("[") and ln.endswith("]"):
            section_idx += 1
            continue
        lyric_entries.append((section_idx, ln))

        if "گ" in ln:
            gaf_words = [w for w in re.findall(r"[\u0600-\u06FF]+", ln) if "گ" in w]
            colloquial_gaf_in_fusha_traps.append({
                "line": ln,
                "gaf_words": gaf_words,
                "fix": "Restore Classical Fusha uvular Qaf ('ق') in Fusha Tawashih/Ibtihalat/Muwashah (NC66).",
            })

        if ln.startswith("(") and ln.endswith(")") and "\u0651" in ln:
            shadda_words = [w for w in re.findall(r"[\u0600-\u06FF]+", ln) if "\u0651" in w]
            choir_shadda_risks.append({
                "line": ln,
                "shadda_words": shadda_words,
                "fix": "Anchor Shadda-bearing words with centered Solo Lead vocal (choir behind lead only) to prevent Lyria 4 gemination blur (NC37-A).",
            })

        for match in re.finditer(r"([\u0600-\u06FF]+\u0652)([،,؛;])", ln):
            comma_after_sukun_traps.append({
                "token": match.group(0),
                "fix": f"Remove punctuation '{match.group(2)}' after Sukun -> '{match.group(1)}' to prevent unwanted '-un' Tanween artifact (NC37-B).",
            })

        ln_unwrapped = ln[1:-1].strip() if ln.startswith("(") and ln.endswith(")") else ln
        ell_m = re.match(r"^([\u0600-\u06FF]+)\s*\.\.\s+(.+)$", ln_unwrapped)
        if ell_m:
            ellipses_drop_traps.append({
                "line": ln,
                "at_risk_word": ell_m.group(1),
                "fix": f"Remove '..' after '{ell_m.group(1)}' -> '{ell_m.group(1)} {ell_m.group(2)}' so Lyria 4 does not omit it (NC37-B).",
            })

        for w in re.findall(r"[\u0600-\u06FF]+", ln):
            if "\u0640" in w:
                tatweel_hallucination_traps.append({
                    "word": w,
                    "fix": w.replace("\u0640", ""),
                    "reason": "Unicode Tatweel (ـ U+0640) causes neural vocal models to hallucinate an extra consonant.",
                })
            if re.search(r"ال[\u0650\u0652]ا", w):
                wasl_alif_traps.append({
                    "word": w,
                    "fix": re.sub(r"ال[\u0650\u0652]ا", "الإِ", w),
                })

        for w in re.findall(r"[\u0600-\u06FF]+", ln):
            if not any(ch in diac_chars for ch in w):
                continue
            pairs = []
            for ch in w:
                if ch in diac_chars:
                    if pairs:
                        pairs[-1] = (pairs[-1][0], True)
                else:
                    pairs.append((ch, False))
            start_i = 2 if len(pairs) >= 4 and pairs[0][0] == "ا" and pairs[1][0] == "ل" else 0
            if len(pairs) >= 5 and pairs[0][0] in "بلوفك" and pairs[1][0] == "ا" and pairs[2][0] == "ل":
                start_i = 3
            missing_letters = []
            for idx in range(start_i + 1, max(start_i + 1, len(pairs) - 1)):
                base_ch, has_d = pairs[idx]
                next_ch = pairs[idx + 1][0] if idx + 1 < len(pairs) else ""
                if not has_d and base_ch not in skip_medial and next_ch not in ("ا", "ى"):
                    missing_letters.append(base_ch)
            if missing_letters:
                half_vocalized_words.append({
                    "word": w,
                    "missing_medial_consonants": missing_letters,
                    "fix": "Fully vocalize every medial consonant (e.g. جُمعةٍ -> جُمُعَةٍ) to prevent vowel guesswork (NC37-D).",
                })

    for idx in range(len(lyric_entries) - 1):
        sec_a, ln_a = lyric_entries[idx]
        sec_b, ln_b = lyric_entries[idx + 1]
        if re.search(r"\([^)]+\)\s*$", ln_a) and not ln_a.startswith("("):
            next_words = re.findall(r"[\u0600-\u06FF]+", re.sub(r"\([^)]*\)", "", ln_b))
            if len(next_words) >= 4:
                inline_echo_swallow_traps.append({
                    "echo_line": ln_a,
                    "next_dense_line": ln_b,
                    "fix": "Move inline echo '(...)' to its own line or remove it before a >=4-word line (NC37-C).",
                })
        if sec_a != sec_b:
            clean_a = ln_a[1:-1] if ln_a.startswith("(") and ln_a.endswith(")") else re.sub(r"\([^)]*\)", "", ln_a)
            clean_b = ln_b[1:-1] if ln_b.startswith("(") and ln_b.endswith(")") else re.sub(r"\([^)]*\)", "", ln_b)
            words_a = re.findall(r"[\u0600-\u06FF]+", clean_a)
            words_b = re.findall(r"[\u0600-\u06FF]+", clean_b)
            if words_a and words_b:
                stem_a = re.sub(r"^ال", "", _strip_arabic_diacritics(words_a[-1], keep_punctuation=True)).replace("أ", "ا").replace("إ", "ا")
                stem_b = re.sub(r"^ال", "", _strip_arabic_diacritics(words_b[-1], keep_punctuation=True)).replace("أ", "ا").replace("إ", "ا")
                if len(stem_a) >= 3 and len(stem_b) >= 3 and _nc37_levenshtein_1(stem_a, stem_b):
                    rhyme_carryover_traps.append({
                        "prev_section_end_word": words_a[-1],
                        "next_section_end_word": words_b[-1],
                        "fix": f"Replace near-homophone '{words_a[-1]}' before reprise ending in '{words_b[-1]}' (NC37-D).",
                    })

    fusha_body = "\n".join(ln for _, ln in lyric_entries)
    fusha_letters = len(re.findall(r"[\u0621-\u064A]", fusha_body))
    fusha_diacs = len(re.findall(r"[\u064B-\u0652\u0670]", fusha_body))
    fusha_diac_ratio = round(fusha_diacs / float(max(1, fusha_letters)), 3)
    unvocalized_fusha_irab_advisory = []
    if fusha_letters >= 25 and fusha_diac_ratio < 0.05:
        unvocalized_fusha_irab_advisory.append(
            "Low Fusha vocalization ratio (<0.05): add explicit Fusha I'rab & stem vowels on homographs/constructs to prevent Lyria 4 case-ending misreads."
        )

    total_issues = (
        len(choir_shadda_risks)
        + len(comma_after_sukun_traps)
        + len(ellipses_drop_traps)
        + len(inline_echo_swallow_traps)
        + len(wasl_alif_traps)
        + len(half_vocalized_words)
        + len(rhyme_carryover_traps)
        + len(tatweel_hallucination_traps)
        + len(colloquial_gaf_in_fusha_traps)
    )
    return {
        "nc37_preflight_passed": total_issues == 0,
        "fusha_qaf_makhraj_protected": len(colloquial_gaf_in_fusha_traps) == 0,
        "diacritic_to_letter_ratio": fusha_diac_ratio,
        "unvocalized_fusha_irab_advisory": unvocalized_fusha_irab_advisory,
        "total_issues": total_issues,
        "colloquial_gaf_in_fusha_traps": colloquial_gaf_in_fusha_traps,
        "choir_shadda_blur_risks": choir_shadda_risks,
        "comma_after_sukun_traps": comma_after_sukun_traps,
        "ellipses_drop_traps": ellipses_drop_traps,
        "inline_echo_swallow_traps": inline_echo_swallow_traps,
        "wasl_alif_traps": wasl_alif_traps,
        "half_vocalized_words": half_vocalized_words,
        "rhyme_carryover_traps": rhyme_carryover_traps,
        "tatweel_hallucination_traps": tatweel_hallucination_traps,
    }


def compute_strict_production_score(
    music_score: float,
    orthoepy_score: float,
    critical_verbal_defects: int = 0,
    major_verbal_defects: int = 0,
) -> dict:
    """Zero-Flattery Strict Production Score Ceiling (Eliminates Orchestral Halo Inflation)."""
    m_sc = max(0.0, min(10.0, float(music_score)))
    o_sc = max(0.0, min(10.0, float(orthoepy_score)))
    crit = max(0, int(critical_verbal_defects))
    maj = max(0, int(major_verbal_defects))

    weighted = 0.45 * m_sc + 0.55 * o_sc
    capped = min(weighted, o_sc + 1.2)
    cap_reason = "orthoepy_halo_cap" if capped < weighted else "none"

    if crit >= 1:
        capped = min(capped, 7.9)
        cap_reason = f"critical_verbal_defects_cap ({crit} critical)"
        release_ready = False
        verdict = "NEEDS_FIX_NOT_RELEASE_READY"
    elif maj >= 2:
        capped = min(capped, 8.4)
        cap_reason = f"major_verbal_defects_cap ({maj} major)"
        release_ready = False
        verdict = "NEEDS_POLISH_BEFORE_RELEASE"
    else:
        release_ready = bool(o_sc >= 8.8 and capped >= 8.8)
        verdict = "RELEASE_READY_STRICT_PASS" if release_ready else "BELOW_RELEASE_THRESHOLD"

    return {
        "music_score": round(m_sc, 2),
        "orthoepy_score": round(o_sc, 2),
        "critical_verbal_defects": crit,
        "major_verbal_defects": maj,
        "strict_overall_score": round(capped, 2),
        "release_ready": release_ready,
        "verdict": verdict,
        "cap_reason": cap_reason,
        "mandatory_audit_ffmpeg_filter": (
            "pan=mono|c0=0.5*c0+0.5*c1,highpass=f=140,"
            "equalizer=f=2600:t=q:w=1.2:g=4,equalizer=f=5500:t=q:w=1.5:g=2"
        ),
    }


def audit_single_pass_poem_overload(
    lyrics_text: str,
    stage_role: str = "lyria4_5min_song_plan",
) -> dict:
    """Enforce Lyria 4 5-minute Song Plan (<=28 lines, <=165 words, <=3 stanzas) & <=3-line Extend caps."""
    raw_lines = [ln.strip() for ln in (lyrics_text or "").replace("\\n", "\n").splitlines() if ln.strip()]
    headers = [ln for ln in raw_lines if ln.startswith("[") and ln.endswith("]")]
    sung_lines = [ln for ln in raw_lines if not (ln.startswith("[") and ln.endswith("]"))]
    words = re.findall(r"[\u0621-\u064A\u067E\u0686\u06AF\u064B-\u0652\u0670]+", "\n".join(sung_lines))

    nazla_or_verse_headers = [
        h for h in headers
        if any(kw in h for kw in ("نزلة", "النزلة", "مقطع", "المقطع", "كوبليه", "الدور", "دور", "Verse"))
    ]
    role = (stage_role or "lyria4_5min_song_plan").strip().lower()
    reasons = []
    if role == "extend_part":
        if len(sung_lines) > 3:
            reasons.append(
                f"extend_part_exceeds_3_vertical_lines ({len(sung_lines)} > 3; NC16 requires <=3 vertical lines per Extend part)"
            )
        if len(headers) > 1:
            reasons.append(
                f"extend_part_mixes_multiple_sections ({headers}; isolate [النزلة] and [الكسرة] in separate parts)"
            )
    else:
        if len(nazla_or_verse_headers) > 3:
            reasons.append(
                f"lyria4_5min_stanza_overload ({len(nazla_or_verse_headers)} > 3 Nazla stanzas; split >3 stanzas via Lyria 4 Outpaint Extend)"
            )
        if len(sung_lines) > 28:
            reasons.append(
                f"lyria4_5min_line_overload ({len(sung_lines)} > 28 vertical lines; exceeds ~307s 5-minute Song Plan ceiling)"
            )
        if len(words) > 165:
            reasons.append(
                f"lyria4_5min_word_overload ({len(words)} > 165 Arabic words in single 5-minute Song Plan)"
            )

    return {
        "stage_role": role,
        "lyria_model": "lyria-4",
        "vertical_sung_lines": len(sung_lines),
        "arabic_word_count": len(words),
        "nazla_section_count": len(nazla_or_verse_headers),
        "single_pass_overload_blocked": len(reasons) > 0,
        "violation_reasons": reasons,
        "remediation": (
            "For poems <=28 lines (2-3 stanzas), use a single coherent Lyria 4 5-minute Song Plan (~45s to 05:00 / 307s); "
            "for poems >28 lines, append remaining <=3-line sections via Lyria 4 Outpaint Extend (NC17 Lyrics Clear)."
        ),
    }


def audit_iraqi_latmiya_preflight(
    poem_text: str,
    target_bpm: float = 58.0,
    allow_unwrapped_mustahal: bool = False,
) -> dict:
    """Pre-flight Iraqi Karbalaei Prosody, Raddada, Fusha-Leak & G2P Landmine Gate for Lyria 4."""
    raw_lines = [ln.strip() for ln in poem_text.replace("\\n", "\n").splitlines() if ln.strip()]
    verbose_headers = []
    fusha_leaks = []
    g2p_landmines = []
    overlong_lines = []
    broken_stanza_rhymes = []

    sections = []
    cur_header = "[عام]"
    cur_lines = []
    for ln in raw_lines:
        if ln.startswith("[") and ln.endswith("]"):
            if cur_lines:
                sections.append((cur_header, cur_lines))
                cur_lines = []
            cur_header = ln
            inner = ln[1:-1].strip()
            is_canon_lyria_tag = bool(re.fullmatch(r"(?:Intro|Outro|Chorus|Bridge|Verse(?:\s+[1-9])?)", inner))
            if not is_canon_lyria_tag and (re.search(r"[A-Za-z0-9]", inner) or len(inner.split()) > 3 or "—" in inner):
                verbose_headers.append(ln)
        else:
            cur_lines.append(ln)
    if cur_lines:
        sections.append((cur_header, cur_lines))

    missing_mustahal_choir = False
    for hdr, s_lines in sections:
        if "مستهل" in hdr or "لازمة" in hdr:
            if s_lines and not any("(" in x and ")" in x for x in s_lines):
                missing_mustahal_choir = True

    all_lyric_text = "\n".join(ln for _, s_lines in sections for ln in s_lines)
    diac_count = len(re.findall(r"[\u064B-\u0652\u0670]", all_lyric_text))
    letter_count = max(1, len(re.findall(r"[\u0621-\u064A\u067E\u0686\u06AF]", all_lyric_text)))
    diacritic_ratio = round(diac_count / float(letter_count), 3)
    heavy_sukun_spam = diacritic_ratio > 0.38

    fusha_patterns = [
        (r"طَاحَ\s+ال", "طَاحَ -> طاح (Fusha past Fatha in Iraqi dialect)"),
        (r"ضَاعَ\s+ال", "ضَاعَ -> ضاع (Fusha past Fatha in Iraqi dialect)"),
        (r"أَدْرِكِ\s+ال", "أَدْرِكِ -> أدرك / ادرك (Fusha Kasra Wasl in Iraqi dialect)"),
        (r"لَا\s+وَلِيَّ", "لَا وَلِيَّ -> لا حامي / لا والي (Fusha لا النافية للجنس misread as وِلِيَّه)"),
        (r"(?<!\w)اعْلَه(?!\w)|(?<!\w)اعله(?!\w)", "اعله -> على (unvocalized Alif misread as Fusha أَعْلَى)"),
        (r"[\u064B-\u064D]", "Tanween (ً ٌ ٍ) forbidden in colloquial Iraqi Latmiya (causes 'يا نورٍ عيني' leak)"),
        (
            r"[\u0621-\u064A\u067E\u0686\u06AF]\u0651?[\u064E\u064F\u0650](?=\s|$|[.،؟!)\]])",
            "NC56 FATAL Word-final short vowel (َ ُ ِ) forbidden in Iraqi Lyria 4 lyrics (stretches 'نورَ -> نورا'!)",
        ),
    ]
    for pat, msg in fusha_patterns:
        if re.search(pat, all_lyric_text):
            fusha_leaks.append(msg)

    bare_tokens = re.findall(
        r"[\u0621-\u064A\u067E\u0686\u06AF\u0651]+",
        re.sub(r"[\u064B-\u0650\u0652\u0670]", "", all_lyric_text),
    )
    vocalized_tokens = re.findall(r"[\u0621-\u064A\u067E\u0686\u06AF\u064B-\u0652\u0670]+", all_lyric_text)
    cluster_gaf_traps = {
        "گطعة", "گطعه", "گطعت", "گطّعت", "إبگلبي", "ابگلبي",
        "تگطع", "تگطّع", "ملچوم", "حچي",
    }
    for tok in bare_tokens:
        plain = tok.replace("\u0651", "")
        if plain in cluster_gaf_traps:
            g2p_landmines.append(f"{tok}: high-risk G2P cluster/devoicing trap (e.g. وگفت->وتفت, گلبي->كلبي)")
        if plain == "دلالي" and "\u0651" not in tok:
            g2p_landmines.append("دلالي missing Shadda -> write دَلّالي (otherwise sung da-lā-lī 'my pampering')")
        if plain in ("أرد", "ارد") and "\u0651" in tok:
            g2p_landmines.append(f"{tok}: homograph trap read as 'أريد' ('I want') -> replace with 'أرجع'")
        if plain in ("سهران", "سهرانه", "سهرانة"):
            g2p_landmines.append(f"{tok}: regressive emphatic spread before ر turns س->ص ('صهرانه') -> use 'ذبلانه' or 'حيرانه'")
        if plain == "مسفوح":
            g2p_landmines.append(
                f"{tok}: NC59 lexical confusion trap (sung as 'مَسكوح') -> replace with 'مفضوح' or 'ينوح' or 'مجروح'"
            )
    medial_kasra_cvcc_traps = (
        "الخِدِر", "والخِدِر", "الجَرِح", "والجَرِح", "الدمِع", "والدمِع", "الدَمِع", "والدَمِع", "الحِزِن", "والحِزِن", "البِتوله"
    )
    nc70_medial_gemination_traps = ("كفَن", "وكفَن", "سَنَد", "وسَنَد", "تِقبَل", "الدُخّان", "التِربان")
    for vtok in vocalized_tokens:
        vplain = re.sub(r"[\u064B-\u0652\u0670]", "", vtok)
        if any(trap in vtok for trap in medial_kasra_cvcc_traps):
            g2p_landmines.append(
                f"{vtok}: NC59 Medial Kasra on CVCC stem stretches into long 'ي' on slow notes -> remove medial Kasra"
            )
        if any(trap in vtok for trap in nc70_medial_gemination_traps):
            g2p_landmines.append(
                f"{vtok}: NC70 Medial short vowel triggers Form-II gemination or labial glide -> write plain unvocalized stem"
            )
        if vplain in ("أرد", "ارد"):
            g2p_landmines.append(f"{vtok}: homograph trap read as 'أريد' ('I want') -> replace with 'أرجع'")
        if vplain in ("عالغبره", "عالغبرة") and "غَ" not in vtok:
            g2p_landmines.append(f"{vtok}: missing explicit Fatha on غ -> write 'عالغَبره'")
        if vplain == "والهم" and ("هَ" not in vtok or "\u0651" not in vtok):
            g2p_landmines.append(f"{vtok}: homograph with pronoun 'والهُم' -> write 'والهَمّ'")

    stanza_spread_violations = []
    for hdr, s_lines in sections:
        syls = [_estimate_arabic_vocalic_syllables(ln) for ln in s_lines]
        for ln, sy in zip(s_lines, syls):
            if sy >= 19 and ".." not in ln:
                overlong_lines.append({"section": hdr, "line": ln, "estimated_syllables": sy})
        if len(syls) >= 3 and "موال" not in hdr and "نعي" not in hdr:
            non_refrain_syls = [sy for ln, sy in zip(s_lines, syls) if not (ln.startswith("(") and ln.endswith(")"))]
            if len(non_refrain_syls) >= 3 and (max(non_refrain_syls) - min(non_refrain_syls)) > 4:
                stanza_spread_violations.append({
                    "section": hdr,
                    "syllables": non_refrain_syls,
                    "spread": max(non_refrain_syls) - min(non_refrain_syls),
                })
        verse_only = [ln for ln in s_lines if not (ln.startswith("(") and ln.endswith(")"))]
        if len(verse_only) == 4 and "مستهل" not in hdr and "خاتمة" not in hdr and "chorus" not in hdr.lower():
            tails = [_extract_rhyme_tail(ln) for ln in verse_only]
            is_valid_rhyme = (
                len(set(tails[:3])) <= 1
                or (tails[0] == tails[1] and tails[2] == tails[3])
                or max(tails.count(t) for t in set(tails)) >= 3
                or tails[1] == tails[3]
            )
            if not is_valid_rhyme:
                broken_stanza_rhymes.append({"section": hdr, "rhyme_tails": tails})

    _ = target_bpm
    bare_for_glottal = re.sub(r"[\u064B-\u0652\u0670]", "", all_lyric_text)
    glottal_whitelist = {"بأس", "بؤس", "بئر", "بؤر", "بأر"}
    prefix_glottal_warnings = sorted({
        tok
        for tok in re.findall(r"(?<!\w)ب[أإآ][\u0621-\u064A]{2,}", bare_for_glottal)
        if tok not in glottal_whitelist
    })
    chorus_paren_risk = any(
        ln.startswith("(") and ln.endswith(")")
        for hdr, s_lines in sections
        if ("مستهل" in hdr or "لازمة" in hdr)
        for ln in s_lines
    )

    overload_chk = audit_single_pass_poem_overload(poem_text, stage_role="lyria4_5min_song_plan")
    core_passed = (
        not verbose_headers
        and not fusha_leaks
        and not g2p_landmines
        and not overlong_lines
        and not broken_stanza_rhymes
        and not heavy_sukun_spam
        and not overload_chk["single_pass_overload_blocked"]
    )
    passed = bool(core_passed and (allow_unwrapped_mustahal or not missing_mustahal_choir))
    return {
        "v64_iraqi_preflight_passed": passed,
        "nc63_round5_ready": bool(core_passed and not prefix_glottal_warnings and not chorus_paren_risk),
        "nc63_prefix_glottal_warnings": prefix_glottal_warnings,
        "nc63_parentheses_collision_risk": bool(chorus_paren_risk),
        "verbose_or_latin_headers": verbose_headers,
        "missing_mustahal_raddada_parentheses": missing_mustahal_choir,
        "fusha_grammar_leaks": fusha_leaks,
        "lyria_g2p_cluster_landmines": sorted(set(g2p_landmines)),
        "heavy_sukun_token_shattering_spam": heavy_sukun_spam,
        "diacritic_to_letter_ratio": diacritic_ratio,
        "overlong_unsplit_lines": overlong_lines,
        "stanza_syllable_spread_violations": stanza_spread_violations,
        "broken_stanza_rhymes": broken_stanza_rhymes,
        "nc51_single_pass_overload": overload_chk,
    }


def audit_arabic_singing_phonotactics(poem_text: str, auto_heal: bool = False) -> dict:
    """Cross-Word Singing Phonotactics, Cadence Gemination & 4x4 Symmetry Gate."""
    healed = (poem_text or "").replace("\\n", "\n")
    heal_rules = (
        ("صَدرك كَسير", "صَدرك جَريح"),
        ("صدرك كسير", "صَدرك جَريح"),
        ("صَدرك سَليب", "صَدرك جَريح"),
        ("صدرك سليب", "صَدرك جَريح"),
        ("أمسح دماك بدمع", "أمسَح دِما نَحرك"),
        ("أمسَح دِماك بدمع", "أمسَح دِما نَحرك"),
        ("جسمك بلايا كفن .. مطروح بسهام", "جِسمك بلا تَكفين .. دامي من السِهام"),
        ("جِسمك بلايا كفَن .. مطروح بالسهام", "جِسمك بلا تَكفين .. دامي من السِهام"),
        ("بلايا كفن", "بلا تَكفين"),
        ("بلايا كفَن", "بلا تَكفين"),
        ("مطروح بسهام", "دامي من السِهام"),
        ("مطروح بالسهام", "دامي من السِهام"),
    )
    if auto_heal:
        for bad_p, fix_p in heal_rules:
            healed = healed.replace(bad_p, fix_p)

    text_scan = healed
    identical_boundary_collisions = []
    labial_nasal_glides = []
    superheavy_cvvc_cc_clusters = []
    iambic_cadence_traps = []
    asymmetric_3line_sections = []

    secs = []
    cur_h, cur_ls = "[عام]", []
    for raw_ln in [x.strip() for x in text_scan.splitlines() if x.strip()]:
        if raw_ln.startswith("[") and raw_ln.endswith("]"):
            if cur_ls:
                secs.append((cur_h, cur_ls))
                cur_ls = []
            cur_h = raw_ln
        else:
            cur_ls.append(raw_ln)
    if cur_ls:
        secs.append((cur_h, cur_ls))

    has_4line_stanza = any(len(ls) == 4 for _, ls in secs)
    for hdr, ls in secs:
        if has_4line_stanza and ("كسر" in hdr or "Bridge" in hdr) and len(ls) == 3:
            asymmetric_3line_sections.append(f"{hdr}: 3 lines inside 4/4 grid risks line-3 cutoff -> balance to 4 lines")

    for raw_ln in [x for _, ls in secs for x in ls]:
        bare_ln = re.sub(r"[\u064B-\u0652\u0670]", "", raw_ln)
        if re.search(r"بلايا\s+كفن", bare_ln):
            iambic_cadence_traps.append("بلايا كفن -> بلا تَكفين (fixes metrical gemination كَفَّن/كَفّ)")
        words = [w for w in re.findall(r"[\u0621-\u064A\u067E\u0686\u06AF]+", bare_ln) if w]
        for idx in range(len(words) - 1):
            w_a, w_b = words[idx], words[idx + 1]
            if len(w_a) >= 3 and len(w_b) >= 3 and w_a[-1] == w_b[0] and w_a[-1] not in "اوي":
                identical_boundary_collisions.append(f"{w_a} {w_b} ({w_a[-1]}+{w_b[0]} boundary fusion)")
            if w_a.endswith("ب") and (w_b.startswith("وم") or w_b.startswith("م")):
                labial_nasal_glides.append(f"{w_a} {w_b} (/b/+/w-m/ regressive nasalization -> replace final /b/)")
            if len(w_a) >= 4 and w_a[-2] in "اوي" and w_a[-1] not in "اويىهة":
                if len(w_b) >= 4 and w_b[0] in "بلك" and not w_b.startswith("بال") and not w_b.startswith("كال"):
                    if w_b[1] not in "اوي" and w_b[2] not in "اوي":
                        superheavy_cvvc_cc_clusters.append(
                            f"{w_a} {w_b} (CVVC+CC 3-consonant cluster causes epenthetic -i glide)"
                        )

    total_issues = (
        len(identical_boundary_collisions)
        + len(labial_nasal_glides)
        + len(superheavy_cvvc_cc_clusters)
        + len(iambic_cadence_traps)
        + len(asymmetric_3line_sections)
    )
    return {
        "nc76_phonotactics_clean": total_issues == 0,
        "total_phonotactic_issues": total_issues,
        "identical_boundary_collisions": identical_boundary_collisions,
        "labial_nasal_glides": labial_nasal_glides,
        "superheavy_cvvc_cc_clusters": superheavy_cvvc_cc_clusters,
        "iambic_cadence_gemination_traps": iambic_cadence_traps,
        "asymmetric_3line_bridge_sections": asymmetric_3line_sections,
        "healed_poem": healed,
    }


def audit_iraqi_makharij_and_dialect(poem_text: str, auto_heal: bool = False) -> dict:
    """Iraqi Dialect & 0.65x Phoneme Microscope Makharij Precision Gate & Auto-Healer (NC81/NC102/NC103)."""
    base_ph = audit_arabic_singing_phonotactics(poem_text, auto_heal=auto_heal)
    working = base_ph["healed_poem"] if auto_heal else (poem_text or "").replace("\\n", "\n")

    dima_nun_traps = []
    jismak_affrication_traps = []
    tiqbal_dialect_traps = []
    dhal_devoicing_traps = []
    feminine_prep_tanween_traps = []
    feminine_definite_ta_liaison_traps = []
    lunar_kunyah_duplication_traps = []
    maqtuah_solar_liaison_traps = []
    mashraah_epenthesis_traps = []
    ch_tsh_digraph_traps = []

    for raw_ln in [ln.strip() for ln in working.splitlines() if ln.strip() and not ln.strip().startswith("[")]:
        bare_ln = re.sub(r"[\u064B-\u0652\u0670]", "", raw_ln)
        if re.search(r"(?<!\w)دما\s+ن", bare_ln):
            dima_nun_traps.append(f"{raw_ln}: 'دما + نـ' fuses into Tanween 'دِمَنْ' -> heal to 'أمسَح دِما شيبك'")
        if re.search(r"عالترب[هة]\s+جسمك", bare_ln) or "جِسمك" in raw_ln or re.search(r"جسمك\s+بلا", bare_ln):
            jismak_affrication_traps.append(
                f"{raw_ln}: 'جِسمك / عالتربه جسمك / جسمك بلا' triggers Iraqi 'چِسمك' or 'جِسمَنْ بلا' -> heal to 'طايح / مَرمي'"
            )
        if re.search(r"ما\s+تقبل\s+تنام", bare_ln):
            tiqbal_dialect_traps.append(
                f"{raw_ln}: 'ما تقبل تنام' splits ق/گ -> heal to 'ما تِرضى تنام'"
            )
        if "وما ظل" in raw_ln and "ظَل" not in raw_ln:
            dhal_devoicing_traps.append(f"{raw_ln}: unvocalized 'وما ظل' risks devoicing to 'وما طَل' -> write 'وما ظَل'")
        if re.search(r"(?:رقي[هة]|سكين[هة]|فاطم[هة])\s+بليل", bare_ln):
            feminine_prep_tanween_traps.append(
                f"{raw_ln}: feminine name '-ه/ة' before 'بليل' triggers Fusha Tanween (NC86) -> heal to 'هالليله'"
            )
        if re.search(r"(?:رقي[هة]|سكين[هة]|فاطم[هة]|زهر[هة]|حميد[هة])\s+الليل[هة]", bare_ln):
            feminine_definite_ta_liaison_traps.append(
                f"{raw_ln}: feminine name '-ه/ة' before 'الليله' triggers Fusha tā' marbūṭah liaison (NC102) -> heal to 'هالليله'"
            )
        if re.search(r"(?<!\w)يبو\s+ال(?=[أإآابجحخعغفقكمهوي])(?!يم[هة])", bare_ln):
            lunar_kunyah_duplication_traps.append(
                f"{raw_ln}: fused 'يَبو + lunar الـ' risks syllable duplication (NC102) -> heal to 'يا بو الـ'"
            )
        if re.search(r"مقطوع[هة]\s+الزنود", bare_ln):
            maqtuah_solar_liaison_traps.append(
                f"{raw_ln}: Fusha 'ق' + '-ه + الزنود' elides 'ال' (NC86) -> heal to 'مَگطوع الزنود'"
            )
        if "المشرعه" in bare_ln and "المَشْرَعه" not in raw_ln:
            mashraah_epenthesis_traps.append(
                f"{raw_ln}: un-sukun'd 'المشرعه' opens into 'المَشَرعه' (NC86) -> lock Sukun 'المَشْرَعه'"
            )
        if re.search(r"(?:يبتشي|تبتشي|تشفك|تشفي|تشفوف|حتشي|ملتشوم|يبچي|تبچي|چفك)", bare_ln):
            ch_tsh_digraph_traps.append(
                f"{raw_ln}: Lyria 4 sings literal 'تش' digraph or ambiguous 'يبچي/چفك' -> replace with 'يبكي/تبكي/كَفّك' (V84)"
            )

    healed_out = working
    if auto_heal:
        diac = r"[\u064B-\u0652\u0670]*"
        regex_heals = (
            (rf"ع{diac}ا{diac}ل{diac}ت{diac}ر{diac}ب{diac}[هة]{diac}\s+ج{diac}س{diac}م{diac}ك", "عالتُربه طايح"),
            (
                rf"[أا]{diac}م{diac}س{diac}ح{diac}\s+د{diac}م{diac}ا{diac}\s+ن{diac}ح{diac}ر{diac}ك",
                "أمسَح دِما شيبك",
            ),
            (rf"ج{diac}س{diac}م{diac}ك{diac}\s+ب{diac}ل{diac}ا{diac}\s+ت{diac}ك{diac}ف{diac}ي{diac}ن", "مَرمي بلا تَكفين"),
            (rf"م{diac}ا{diac}\s+ت{diac}[قگ]{diac}ب{diac}ل{diac}\s+ت{diac}ن{diac}ا{diac}م", "ما تِرضى تنام"),
            (r"وما\s+ظل(?=\s|$)", "وما ظَل"),
            ("جِسمك", "جسمك"),
            (
                rf"ر{diac}ق{diac}ي{diac}[هة]{diac}\s+ب{diac}ل{diac}ي{diac}ل{diac}\s+ا{diac}ل{diac}ط{diac}ف",
                "رُقيّه هالليله",
            ),
            (rf"ر{diac}ق{diac}ي{diac}[هة]{diac}\s+(?:ب{diac}ل{diac}ي{diac}ل|ا{diac}ل{diac}ل{diac}ي{diac}ل{diac}[هة])", "رُقيّه هالليله"),
            (rf"س{diac}ك{diac}ي{diac}ن{diac}[هة]{diac}\s+(?:ب{diac}ل{diac}ي{diac}ل|ا{diac}ل{diac}ل{diac}ي{diac}ل{diac}[هة])", "سِكينه هالليله"),
            (rf"ف{diac}ا{diac}ط{diac}م{diac}[هة]{diac}\s+(?:ب{diac}ل{diac}ي{diac}ل|ا{diac}ل{diac}ل{diac}ي{diac}ل{diac}[هة])", "فاطمه هالليله"),
            (rf"ز{diac}ه{diac}ر{diac}[هة]{diac}\s+ا{diac}ل{diac}ل{diac}ي{diac}ل{diac}[هة]", "زَهره هالليله"),
            (rf"ح{diac}م{diac}ي{diac}د{diac}[هة]{diac}\s+ا{diac}ل{diac}ل{diac}ي{diac}ل{diac}[هة]", "حَميده هالليله"),
            (
                rf"(?<!\w)ي{diac}ب{diac}و{diac}\s+ا{diac}ل(?=[أإآابجحخعغفقكمهوي])(?!ي{diac}م{diac}[هة])",
                "يا بو ال",
            ),
            (rf"م{diac}ق{diac}ط{diac}و{diac}ع{diac}[هة]{diac}\s+ا{diac}ل{diac}ز{diac}ن{diac}و{diac}د", "مَگطوع الزنود"),
            (rf"ا{diac}ل{diac}م{diac}ش{diac}ر{diac}ع{diac}[هة]", "المَشْرَعه"),
            (rf"ي{diac}ب{diac}(?:ت{diac}ش|چ){diac}ي", "يبكي"),
            (rf"ت{diac}ب{diac}(?:ت{diac}ش|چ){diac}ي", "تبكي"),
            (rf"(?:ت{diac}ش|چ){diac}ف{diac}ك", "كَفّك"),
            (rf"(?:ت{diac}ش|چ){diac}ف{diac}و{diac}ف{diac}ك", "كفوفك"),
        )
        for pat_s, dst_p in regex_heals:
            healed_out = re.sub(pat_s, dst_p, healed_out)
        recheck = audit_iraqi_makharij_and_dialect(healed_out, auto_heal=False)
        recheck["healed_poem"] = healed_out
        recheck["auto_healed"] = True
        return recheck

    issue_count = (
        int(base_ph["total_phonotactic_issues"])
        + len(dima_nun_traps)
        + len(jismak_affrication_traps)
        + len(tiqbal_dialect_traps)
        + len(dhal_devoicing_traps)
        + len(feminine_prep_tanween_traps)
        + len(feminine_definite_ta_liaison_traps)
        + len(lunar_kunyah_duplication_traps)
        + len(maqtuah_solar_liaison_traps)
        + len(mashraah_epenthesis_traps)
        + len(ch_tsh_digraph_traps)
    )
    return {
        "nc81_makharij_and_dialect_clean": issue_count == 0,
        "nc76_phonotactics_clean": base_ph["nc76_phonotactics_clean"],
        "total_issues": issue_count,
        "dima_before_nun_tanween_traps": dima_nun_traps,
        "jismak_affrication_and_nasal_traps": jismak_affrication_traps,
        "tiqbal_tinam_dialect_split_traps": tiqbal_dialect_traps,
        "dhal_devoicing_traps": dhal_devoicing_traps,
        "feminine_preposition_tanween_traps": feminine_prep_tanween_traps,
        "feminine_definite_ta_liaison_traps": feminine_definite_ta_liaison_traps,
        "lunar_kunyah_duplication_traps": lunar_kunyah_duplication_traps,
        "maqtuah_solar_liaison_traps": maqtuah_solar_liaison_traps,
        "mashraah_epenthesis_traps": mashraah_epenthesis_traps,
        "ch_tsh_digraph_traps": ch_tsh_digraph_traps,
        "phonotactics_report": base_ph,
        "auto_healed": False,
        "healed_poem": healed_out,
    }


def _format_srt_timestamp(sec: float) -> str:
    """Backward-compatible wrapper delegating to scripts.visual_cinema_bridge._format_srt_timestamp."""
    return importlib.import_module("scripts.visual_cinema_bridge")._format_srt_timestamp(sec)  # pylint: disable=protected-access


def _probe_wav_duration_for_lyrics(audio_path: str) -> float:
    """Backward-compatible wrapper delegating to scripts.visual_cinema_bridge._probe_wav_duration_for_lyrics."""
    return importlib.import_module("scripts.visual_cinema_bridge")._probe_wav_duration_for_lyrics(audio_path)  # pylint: disable=protected-access


def export_timed_lyrics_manifest(*args, **kwargs) -> dict:
    """Backward-compatible wrapper delegating to scripts.visual_cinema_bridge.export_timed_lyrics_manifest."""
    return importlib.import_module("scripts.visual_cinema_bridge").export_timed_lyrics_manifest(*args, **kwargs)


def render_lyric_preview_video(*args, **kwargs) -> dict:
    """Backward-compatible wrapper delegating to scripts.visual_cinema_bridge.render_lyric_preview_video."""
    return importlib.import_module("scripts.visual_cinema_bridge").render_lyric_preview_video(*args, **kwargs)


__all__ = sorted(
    [k for k in _LEXICON_ALL if k not in ("ARABIC_DIALECT_LEXICONS_PATH", "load_arabic_dialect_lexicons")]
    + [
        "audit_arabic_singing_phonotactics",
        "audit_fusha_shadda_wasl_and_makharij",
        "audit_iraqi_latmiya_preflight",
        "audit_iraqi_makharij_and_dialect",
        "audit_single_pass_poem_overload",
        "audit_syllable_density",
        "classify_section_tag",
        "compute_strict_production_score",
        "count_arabic_syllables",
        "de_cliticize_and_separate_words",
        "detect_and_shape_dialect",
        "export_timed_lyrics_manifest",
        "format_ashouri_interactive_ahaat",
        "format_bahrani_antiphonal_faujain",
        "format_clean_lyrics_for_lyria4",
        "format_kasra_three_vertical_lines",
        "heal_nc21_short_clause_pauses",
        "lint_poem",
        "normalize_daad_dhaa_homographs",
        "normalize_demonstrative_hal",
        "normalize_iraqi_orthographic_gaf",
        "render_lyric_preview_video",
        "repair_word_initial_sukun_and_diphthongs",
        "resolve_dialectal_and_prosodic_tanween",
        "sanitize_poem_decorations",
        "segment_arabic_prosodic_syllables",
        "shape_token_morphologically",
        "shape_unseen_corpus_tokens",
        "shape_words_by_boundary",
        "split_long_lines_for_steady_pacing",
        "validate_abudhiyah_jinas",
        "validate_darmi_couplet",
        "validate_faizi_stanza",
        "validate_mimar_stanza",
        "validate_stage1_iso_syllabic_lock",
        "validate_zuhayri_mawal",
        "verify_historical_narratives",
    ]
)
