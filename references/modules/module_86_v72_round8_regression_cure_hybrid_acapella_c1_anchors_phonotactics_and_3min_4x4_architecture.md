# Module 86 — V72.0 Round-8 Regression Post-Mortem & Cure: Hybrid Acapella Firewall (`NC75`), C1-Anchor & Cross-Word Phonotactics (`NC76`), Full 3-Minute `4x4` `[Bridge]` Architecture (`NC77`), Anti-Canon Unison Lock (`NC78`), Synth-Wall Detector (`NC79`) & 22s Pure-Majlis Style Reference (`NC80`)

## 1. Ruthless Post-Mortem of Round-8 (`6/6` Rejected at `4.0–4.5/10` vs. Round-7 `JSON_2` `8.9/10` / `9.75/10` Master)

Full-duration (`0:00` to final second) auditory and spectral dissection of all 6 Round-8 tracks (`3 Compose` + `3 JSON`) paired with upstream Google `Lyria 3.5` documentation (`gemini-api-guides/music-generation.md` & `lyria-prompt-guide.md`) exposed the exact root causes of the Round-8 regression:

1. **`NC75` — Hybrid Category-Exclusion Acapella Gate & Raw-Hz Literal Ban (Reversing `NC71` Over-Purge):**
   - Official `Lyria 3.5` specification states: *"Lyria selects appropriate instrumentation for the requested genre automatically"* and *"uses a prompt rewriter internally"*. Removing `"zero musical instruments, no instruments, no synthesizer, no drums"` while adding `"58 Hz"` caused the prompt rewriter to synthesize a continuous `58 Hz` electronic sub-bass/synth-string pad + `39–54` trailer-snare/clap hits per track (`5/6` flagged `sharp_whip_or_clap = True`, `Compose_1` compressed to `LRA = 7.46 LU` orchestral synth wall), collapsing Eastern quarter-tones from `31.96%` (`R7_JSON_2`) down to `14.81%–20.62%` (`12-TET` minor).
   - **Cure (`NC75`):** Never write raw frequency literals (`58 Hz`, `60 Hz`, `808`), `"vocal-pad"`, or specific foley slap nouns (`whip`, `handclaps`, `finger snaps`); ALWAYS include bilingual Arabic+English genre anchoring (`لطمية حسينية عراقية كربلائية حزينة بدون موسيقى`) per Google's `"Match your language"` rule plus category-level exclusions (`zero musical instruments, no instruments, no synthesizer, no ambient synth pad, no piano, no strings, no drums, unaccompanied human voices and deep muffled bare-hand chest thud only`).

2. **`NC76` — C1-Anchor Preservation vs. Medial-C2 Bare Law + Cross-Word Singing Phonotactics (`audit_arabic_singing_phonotactics_v72`):**
   - Stripping `C1` initial vowels turned `الدُخّان -> الدخان` into `الدَّخّان` (`5/6` failures due to rhyme priming from `ودَلّالي`), `الظَلام -> الظلام` into `الظَّلّام / الإظلام` (`2/6`), and `تِلوذ -> تلوذ` into `تِتْلوذ` (`2/6`). Conversely, `C1`-only vowels (`الظَلام، الدُخان، التُربان، جِسمك، شِفتك، تِلوذ، تِرجِف، عالتُربه، والعَبره`) lock vowel quality with zero Form-II (`فَعَّلَ`) gemination (`6/6` proven in Round-7).
   - Cross-word & metrical traps resolved by `audit_arabic_singing_phonotactics_v72`:
     - Identical boundary consonants (`صَدرك كَسير` `كْ+كَ` -> `الصدرك / كَسِر / انكسير` in `4/6`) & labial `/b/ + /w-m/` (`سَليب ومَرضوضه` -> `سَليمي`) -> healed to **`صَدرك جَريح .. ومَرضوضه العظام`**.
     - Superheavy `CVVC + CC` clusters (`دماك بدمع -> دماكِ بدمع`, `مطروح بسهام -> مطروحي بسهام`) -> healed to **`أمسَح دِما نَحرك`** and **`دامي من السِهام`**.
     - Weak iambic `CV-CVC` hemistich cadence after open `ـا` (`بلايا كفن` -> `كَفَّن / كَفّ` in `11/12` takes across R7+R8!) -> healed to heavy `CVC-CVVC` **`بلا تَكفين`** (`فَعْلُنْ مَفَاعِيلُنْ`).

3. **`NC77` — Full 3-Minute (`<= 180s`) `Lyria 3.5` Symmetric `4x4` `[Bridge]` Architecture (Reversing `NC72` `[Verse 2]` 3-Line Regression):**
   - Replacing `[Bridge]` with a 3-line `[Verse 2]` caused `Lyria 3.5` to hallucinate a 3rd middle `[Chorus]` (`Compose_1`), drop line 3 (`Compose_3`), or repeat line 2 (`JSON_1`), and forced `120–125 BPM` double-time rushing inside a cramped `2:05` ceiling.
   - **Cure (`NC77`):** Utilize `flowmusic.app` / `Lyria 3.5`'s native full-song ceiling (up to `3:00` = `180s`) with official `[mm:ss - mm:ss]` pacing (`02:55` target: `10s` Intro + four `40s` 4-line symmetric `4x4` sections `[Chorus] -> [Verse 1] -> [Bridge] -> [Chorus]` at `10s/line` `60 BPM` + `8s` Outro hum fade), restoring `[Bridge]` as a 4-line balanced hushed Iraqi Maqam Lami weeping Qa'da (`رُقيّه تِلوذ.. / تِرجِف بليل.. / تِندَب يَبو السَجّاد .. ما تِسمَع نِداي / خويه بظَلام الطَف .. ما تقبل تنام`).

4. **`NC78` — Anti-Canon-Echo Unison Lock:** Explicitly bans delayed 1–2s backing-choir phrase repeats (`zero delayed call-and-response echo, zero canon vocal overlap, strictly simultaneous unison in chorus only, solo unadorned lead in verse and bridge`).

5. **`NC79 & NC80` — Synth-Wall / Pop-Rush Detector (`detect_sustained_synth_pad_and_rush_v72`) & Clean 22.3s Pure-Majlis Style Reference:** Flags compressed `LRA < 8.2 LU` synth-pad walls + `>= 115 BPM` double-time pop rush, and pairs `V72.0` prompts with an error-free `22.3s` `R7_JSON_2` Audio Style Reference clip in `flowmusic.app` to lock pure Iraqi Majlis vocal & chest-thud DNA.
