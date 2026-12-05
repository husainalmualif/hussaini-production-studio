# Module 82 — V68.0 Round-4 Empirical Audit, Medial-Kasra Ban (`NC59`), Anti-Whip-Slap Calibration (`NC60`), Complete 2-Wing Sacred/Celebratory Taxonomy (`NC61`) & Vocal-Forward Waqar Laws (`NC62`)

## 1. Zero-Flattery Post-Mortem of Round 4 (`6` Live `V67.0` Tracks: `3 Compose` + `3 JSON`)

All `6` newly generated tracks for «إشلون أعوفك عالغبره مطروح» were audited across `100%` of their duration both by ear and by full-spectrum DSP telemetry:

### What `V67.0` Solved Completely (`100%` Verified Across All `6` Takes)
1. **100% Pure Human Vocal Acapella (`Axis 1`):** Zero piano chords, zero `50s` violin tarab solos, zero oud, zero electric bass, and zero pop drum kits across all `6` takes (`NC58` cured `V66.0`'s Negative-Prompt Inversion completely).
2. **`يا نور عيني` Restored (`5/6` Exact, Zero `نورا`):** Removing word-final Fatha (`نورَ -> نور`) eliminated the female-name elongation `نورا` completely.
3. **Baritone Qarar/Wasat Authority Restored:** `Compose #2` (`median_f0 = 223.3 Hz`, `wobble = 20.49c PASS`) and `JSON #3` (`median_f0 = 185.3 Hz`, `wobble = 24.27c PASS`, `Maqam Bayati QT = 29.91%`) achieved genuine Karbalaei Majlis vocal warmth.

### Three Newly Uncovered Root-Cause Defects Caught by Ear (`NC59–NC60`)
1. **`NC59-A` — Medial Epenthetic Kasra `CِC` Elongation Law:**
   - Writing explicit Kasra `ِ` on the 2nd consonant of a `CVCC` stem caused `Lyria 3.5` on slow (`60 BPM`) melismatic notes to stretch short `i` into long `ī` (`ي`):
     - `الخِدِر` ➔ sung **`الخِدير`** (`3/6` takes: `Compose #1`, `Compose #3`, `JSON #2`).
     - `الجَرِح` ➔ sung **`الجَريح / الجارِح`** (`4/6` takes: `Compose #2`, `Compose #3`, `JSON #1`, `JSON #2`).
     - `الدمِع` ➔ sung **`الدَّميع / الدَّمِّع`** (`4/6` takes: `Compose #1`, `Compose #2`, `JSON #2`, `JSON #3`).
   - Conversely, Damma `ُ` (`الصَدُر`) and unvocalized `الخدر` / `الجَرح` / `الدَمع` never stretched into `ي`!
   - **Rule (`NC59-A`):** Strictly ban explicit medial Kasra `ِ` on `CVCC` nouns in slow Latmiyas (`token_map` & `audit_iraqi_latmiya_preflight_v64()`).
2. **`NC59-B` — Rare Literary Lexeme Confusion (`مسفوح -> مَسكوح` in `4/6` Takes):**
   - `مسفوح` was mispronounced as **`مَسكوح` (`maskūḥ`)** in `Compose #1`, `Compose #2`, `JSON #1`, and `JSON #3` (`66.7%` failure rate), and `يبن البتوله` drifted to `البِتوله` / `يا بنَ البتوله`.
   - **Rule (`NC59-B`):** Flag `مسفوح` in `--audit-iraqi-preflight` (replace with natural Iraqi Husseini words: `مفضوح / ينوح / مجروح`) and lock `يَبن البَتوله`.
3. **`NC60` — Sharp Whip-Crack / Palm-Slap Token (`"bare-palm"`) & Multi-Chunk Piano Calibration:**
   - Writing `"heavy muffled bare-palm chest thumping"` triggered high-frequency `>2.4 kHz` palm-slap / cinematic whip-slash transients in `5/6` takes (`Compose #1`, `Compose #3`, `JSON #1`, `JSON #2`, `JSON #3`), violating **Waqar Law #4**.
   - Replaced with **`"deep low-frequency muffled chest thud pulse only, soft resonant sub-bass heartbeat with no sharp slap, no whip crack, and no handclaps"`**.
   - Calibrated `detect_piano_and_pop_snare_transients()` multi-chunk piano threshold (`max_p >= 3` or `tot_p >= max(6, ceil(0.85 * n_chunks))`) to eliminate false piano flags on `180s` pure vocal tracks (`Compose #2`) while adding explicit `sharp_whip_or_clap_transient_detected`.

---

## 2. Complete Two-Wing Sacred & Celebratory Vocal Arts Taxonomy (`NC61`)

1. **الفنون الرثائية والحسينية (`Elegiac & Husseini Arts`):**
   - **النعي الحسيني (`--genre nai`, `0 BPM Rubato`):** Free-tempo solo emotional pinnacle on `Saba, Lami, Bayati, Husseini` using Iraqi popular meters: **الدارمي (`--validate-darmi`)**, **الأبوذية (`--validate-abudhiyah`)**, **الميمر (`--validate-mimar`)**, and **الزهيري (`--validate-zuhayri`)**.
   - **الرثاء واللطميات الحسينية (`--genre latmiya`):** Sorrowful calm Muthakkal/Nazla (`54–68 BPM`) and energetic Mawkib/Shoor (`74–140 BPM`).
2. **الفنون الاحتفالية والروحانية (`Celebratory & Spiritual Arts`):**
   - **مواليد أهل البيت (ع) والجلوات (`--genre mawlid` / `--genre jalwat`):** Fast joyful rhythms (`92–118 BPM`) in `Ajam, Rast, Suznak`.
   - **الأناشيد الإسلامية والتواشيح والابتهالات (`--genre nasheed`, `tawashih`, `muwashah`, `ibtihalat`, `operetta`).**
   - **الزفات الإسلامية المحافظة (`--genre zafah`):** Conservative wedding/social celebration processions (`96–112 BPM`, `100%` human acapella harmonies + vocal percussion + natural Daf frame drums, strictly zero musical instruments).

---

## 3. Human Audio Engineering, Modernization & The 5 Sharia/Waqar Laws (`NC62`)

- **Condenser Mic Clarity + Human Vocal-Synth String Formants + Subservient Cinematic Foley:**
  - High-sensitivity Condenser articulation (`3.6–5.0 kHz`) + warm pharyngeal body (`180–320 Hz`), human `Ahaat / Hooo` glottal formants emulating cello/violin warmth with zero instruments (`synthesize_vocal_synth_strings_pad()`), balanced `24-EDO` pitch stability (`<= 28c` wobble without robotic Auto-Tune), and subservient Karbala foley (`-15 dB` below lead vocal).
- **Objective Vocal-Forward Sovereignty Gate (`measure_vocal_forward_waqar_balance_v68` / `--audit-vocal-forward`):**
  - Enforces `lead_to_accompaniment_db >= +1.5 dB` in `--audit-six-pillars` and auto-balances `>= +3.5 dB` in `--mode karbalaei_studio_master` so the Radood/Munshid always commands the foreground above accompaniment, safeguarding Sharia Urf, solemn dignity (`السمت والهيبة`), and doctrinal clarity.
