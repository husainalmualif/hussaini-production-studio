# Module 83 — V69.0 Round-5 Forensic Audit, Flow Music (`flowmusic.app` / `Lyria 3.5`) Internals, Prefix-Glottal Ban (`NC63`), Anti-Gibberish Timeline (`NC64`) & Detrended Basim Calibration (`NC65`)

## 1. Zero-Flattery Round-5 Post-Mortem (`8` `V68.0` Tracks: `4 Compose` + `4 JSON`)

All `8` tracks generated in Round 5 for «إشلون أعوفك عالغبره مطروح» (`4 Compose > Lyrics` + `4 JSON Producer Chat`) were evaluated end-to-end by full listening and full-track DSP telemetry:

### What `V68.0` Provenly Achieved (`Round 5` Verification)
1. **Rare-Word & Medial-Kasra Cure (`NC59`):** `8/8` (`100%`) pronounced **`مفضوح`** accurately (zero `مسكوح`!), and `7/8` (`87.5%`) pronounced **`ضاع الخدر بعدك والجرح مفتوح`** accurately without `الخِدير / الجَريح` elongation (`Compose 4/4`, `JSON 3/4`, only ultra-slow `JSON #2 @ 1:39` drifted).
2. **Vocal-Forward Mix Sovereignty (`NC62`):** `8/8` (`100%`) achieved clear Radood-dominant foreground mixes (`+5.99 dB` to `+9.28 dB`, far above secular buried mixes and the `>= +1.5 dB` gate), with **`0` piano leakage** across all `8` tracks and **`0` sharp slap** in `4/8` tracks (`Compose #1, #2, #4` & `JSON #2`).
3. **`JSON (Producer Chat)` Beat `Compose > Lyrics` on Structural Discipline:**
   - **`JSON` (`4/4`):** `0/4` pseudo-Arabic gibberish tails and `0/4` swapped verse lines (`JSON #4` achieved nearly 100% clean wording + crisp `5s` ending stop; `JSON #2` achieved best emotional phrasing & `0` whip-slap; `JSON #3` achieved crisp `60 BPM` chest pulse + clean `البتوله` & `الخدر`).
   - **`Compose` (`3/4` Structural Failures):** `Compose #2` had deep `Maqam Bayati` (`1.264, QT=17.89%`) but invented **`66 seconds` (`1:32–2:38`) of pseudo-Arabic gibberish (`يا غوفر.. إغفر.. يامهـ..`)** after finishing the lyrics early AND clipped `عالغَـ مطروح` at `0:02`; `Compose #3 & #4` duplicated `والصدر نيران` at `0:55 / 1:17`; `Compose #1` rushed `1:26` and overlapped `[المستهل الثاني]` at `1:56`.

---

## 2. Three New Root-Cause Fixes (`NC63–NC65`)

### A. `NC63` — Prefix-Glottal `بـ + أ/إ` Drop & Parentheses-Echo Collisions
1. **Prefix `بـ + أ/إ` Drop (`7/8 = 87.5%` Failed/Slurred in Round 5):**
   - Directly fusing preposition `بـ` onto initial Hamza (`بأحزان`, `بألم`, `بأنفاس`, `بأمل`) collapses the glottal stop `/ʔ/` in neural Arabic G2P (`مفجوعه بأحزان` ➔ **`مفجوعه بحزان`**).
   - **Rule (`NC63-A`):** Break/separate glottal onsets (`وبروحي أحزان` or `بحَسْره وأحزان` or `بـ + الـ`) and strip redundant internal Sukun on liquid `م` (`ودَمْعي -> ودَمعي`, stopping `والدمعي` drift). Wait/guard automatically via `audit_iraqi_latmiya_preflight_v64()` (`nc63_prefix_glottal_warnings` + `nc63_v69_round5_ready`) and auto-heal in `format_clean_lyrics_for_lyria35()`.
2. **Parentheses `(...)` Collision Law (Google Official `Lyria Prompt Guide`):**
   - Official Google `Lyria 3.5` documentation specifies: *"Use parentheses for backing vocals, echoes, or ad-libs, like `(moving on)`."*
   - Wrapping full unison `[المستهل]` lines inside `(...)` caused chorus/solo overlapping collisions in `Compose #1 @ 1:56`, `JSON #1 @ 2:03`, `JSON #3 @ 1:57`, and `JSON #4 @ 2:20`.
   - **Rule (`NC63-B`):** Unison `[المستهل]` lines must be written **without wrapping parentheses** (`strip_chorus_parentheses=True` in Stage packages); reserve `(...)` strictly for short trailing call-and-response echoes at line ends.

### B. `NC64` — How `flowmusic.app` Works (`Gemini Producer` + `Lyria 3.5`) & Anti-Gibberish Timeline Lock
- **`flowmusic.app` Architecture (`FLOWMUSIC_PLATFORM_MECHANICS_V69`):**
  1. **Dual Layer (`Producer Chat` + `Lyria 3.5`):** `Lyria 3.5` (`44.1 kHz` stereo, up to `~184s`, internal prompt rewriter, explicit `[Intro] / [Chorus] / [Verse] / [Outro]` tags, separate `Sound` vs `Lyrics`) sits beneath the **Gemini Producer** orchestrator (`Instructions`, `Memories`, `Flows`, `Spaces` `.fmx` DAW instruments/FX, `Upload > Audio Reference`, `Remix > Replace / Trim / Extend / Cover`, `Split Stems`). Legacy API dials (`weirdness`, `sound_strength`, `lyrics_strength`) are deprecated/ignored in Lyria Pro/3.5; prompting & section tags carry 100% of control.
  2. **Why `66s` Gibberish Tails Happen (`Compose #2`):** `Lyria 3.5` targets a full-length song duration (`~2:30–2:55`) unless pinned by explicit timestamps + `[خاتمة بدون كلمات]` + explicit duration boundaries. When 15 short lines finish by `1:32`, unfilled remaining time triggers improvised "vocalise" gibberish (`يا غوفر...`).
  3. **Optimal Flow Music Operating Protocol (`V69.0`):**
     - Disable **`Memories`** when switching genres (`Latmiya` <-> `Zafah/Mawlid`) to stop upbeat reverb memory bleeding; lock pure Axis-1 baseline rules in session **`Instructions`**.
     - Always give **`[0:00 - 0:04]` brief chest-pulse breath** before unison chorus entry at `0:04` (stops `0:02` first-syllable clipping like `عالغَـ مطروح`) + explicit **`target duration 2:05`** + **`[خاتمة بدون كلمات]`** stop cue.
     - Never burn credits re-rolling from scratch when 85%+ of a take is strong: **`Remix > Trim`** cleanly removes tail noise, **`Remix > Replace`** surgically re-renders just a `10–14s` mispronounced couplet, **`Upload > Audio`** anchors `Saba/Bayati` Iraqi modal inflection, and **`Split Stems`** lets `hussaini_dsp_montage.py` attenuate harsh percussive transients while preserving 100% clean Radood vocals.

### C. `NC65` — Detrended Full-Track Pitch Stability Calibrated Against 5 Real Basim Recordings
- Benchmarking `measure_vocal_stability_and_throat_quality_v65` on `5` real Basim Karbalaei studio recordings proved that full-track (`180s`) raw window `std` flagged Basim himself (`ودعت الحسين = 36.21c`, `يا أكبر جبل = 38.52c`, `أريد أنساك f0 = 266.67 Hz`) because legitimate Arabic *portamento/glissando* slides within `240ms` look like high raw `std`.
- **Linear Detrending Calibration (`NC65`):** Subtracting linear slope per `240ms` window (`np.polyfit(x, cents, 1)`) cleanly separates real Basim & steady AI vocals (`11.56c–27.90c <= 28.0c` across `5/5` real Basim tracks and `7/7` clean Round-5 takes!) from erratic pitch shaking (`sig_shaky = 37.75c > 28.0c` and `Compose #3 = 30.83c > 28.0c`). High Tenor-Baritone Wasat/Jawab (`med_f0` up to `285 Hz` with warm `harsh <= -6.5 dB`) also passes cleanly.
