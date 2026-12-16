# Module 90 — V77.0 Lyria 4 Wave-1 Empirical Forensics, Pure Unaccompanied A Cappella Stem Lock & `0.65x` Makharij Precision (`NC101–NC105`)

## 1. Empirical Wave-1 `48 kHz` `Lyria 4` Postmortem (3 Full-Length `~4:30` `28`-Line Tracks Audited at `1.0x` + `0.65x`)

1. **`NC101` — Pure Unaccompanied `A Cappella` Stem-Closing Lock & Flow Music Custom Instructions (`flowmusic.app`):**
   - **Empirical Finding:** With `Producer settings -> Memories = OFF` and `Instructions` verified empty (`0/10000`), mentioning `(a cappella)` only mid-sentence inside Arabic melodic/rhythmic prose (`"بلحن رثائي شجي على مقام ... بسرعة 58 BPM"`) without an upfront `"أكابيلا صوتية بشرية خالصة بدون موسيقى وبدون أي آلات عزف"` lead left `Lyria 4`'s internal multi-stem slots (`melody`, `harmony`, `drums`) unconstrained. Across `3/3` full-length `48 kHz` generations (`5` credits/song on `flowmusic.app`; `0` credits for `Step 0`), `Lyria 4` auto-populated backing stems with oriental plucked strings, reed solos, sustained pads, and `96–162` electronic backbeat hits (`max_snare_periodicity = 0.587–0.639`).
   - **Architectural Law:** Lead all `latmiya` (`traditional_majlis` and `modern_studio`), `nai`, `ibtihalat`, `tawashih`, and `muwashah` `Lyria 4` prompts with an explicit Arabic-first stem-closing vocal lock (`"أكابيلا صوتية بشرية خالصة بدون موسيقى وبدون أي آلات عزف (Pure unaccompanied human vocal a cappella)"`) containing **zero** banned instrument keywords (`NC1/NC96`), purge ballad-arrangement trigger words from `modern_studio`, attach the `0-credit` `48 kHz` vocal-free `24-EDO Maqam + Bare-Chest Latm` Guide Stem (`--export-lyria4-guide-stem`), and provide a reusable `flow_music_custom_instructions_lock` for `Producer settings -> Instructions` (plus native `Download -> As stems` / `Single-Stem Remove` rescue when needed).

2. **`NC102` — Seven `0.65x` Phoneme Microscope Iraqi G2P & Phonotactic Locks (`84` Line Performances Audited):**
   - **Feminine `-ه/ة` Name + `الـ` Construct `Tā' Marbūṭah` Liaison (`3/3` = `100%` error rate):** Even when spelled with final `-ه`, `<feminine name> + الليله` triggers Fusha construct liaison (`-ti l-laylah`). Auto-healed to **`<name> هالليله`** (`6` syllables preserved; consonant `هـ` blocks both `-ti` construct liaison and `-an` indefinite Tanween).
   - **Labialization of `مكان` (`9/9` = `100%` error rate):** Unvoweled `هالمكان / المكان / مكان` labializes to `هالمُكان` (`hal-mukān`). Locked with explicit Fatha: **`هالمَكان / المَكان / مَكان / بمَكان`**.
   - **Regressive Devoicing of `دخان` (`8/9` = `89%` error rate):** Unvoweled `دخان / ودخان` clusters `[dkh]` and devoices to `تْخان` (`tkhān`). Locked with explicit Damma (`NC70`-safe): **`دُخان / ودُخان`**.
   - **Voiced `[g]` Before Emphatic `[ṭ]` (`2/3` partial devoicing):** Bare `مگطوع` partially devoices toward `[kṭ]` unless preceded by an open Fatha vowel (`مَگطوع / مَگطوعه / گَطعت`).
   - **Colloquial `وياي` Double-Waw Split:** Unvoweled `وياي / وياك / وياه / وياها` parses as `وَ + وياي` (`wa-wyāy`); locked to **`وِيّاي / وِيّاك / وِيّاه / وِيّاها / وِيّانا / وِيّاهم`**.
   - **Lunar Kunyah `يَبو الـ` Syllable Duplication:** Fused `يَبو + <lunar الـ>` (`يَبو الجود`) can stretch into `يَبو لُو الجود`; healed to two-token vocative **`يا بو الـ`** (`يا بو الجود / يا بو الفضل`) while preserving `يَبو اليِمّه` and solar `يَبو السَجّاد`.
   - **Enclitic `-ي` Before Solar Noun (`2/3` false `الـ` insertion):** Fused `ما ظلي / ما ظلّي صيوان` assimilates `-ī + ṣ` into `ما ظلّي الصّيوان`; split cleanly into **`ما ظَل لي صِيوان`**.

3. **`NC103` — Climax Final-`[Chorus]` Ad-Lib Echo Ban & Closed-Lip `[Outro]` Hum Lock:**
   - Explicitly locks **every** `[Chorus]` occurrence — including the final climax `[Chorus]` — to `100%` simultaneous time-aligned unison with zero delayed call-and-response ad-lib shouts, and locks `[Outro]` strictly to closed-lip humming (`ممم`) with zero open-mouth `"آه"` melisma.

4. **`NC104` — `Lyria 4` `48 kHz` Auto-Detection in `evaluate_six_pillars_hussaini_work` & `>100x` Batched FFT Autocorrelation:**
   - Auto-detects `lyria_model="lyria-4"` whenever `sample_rate >= 48000` or `duration_sec > 185.0` (`lyria_model="auto"` default) so valid `<= 28`-line 5-minute `Lyria 4` WAVs never hit the legacy `16`-line `Lyria 3.5` Stage-1 overload veto, while exact zero-padded batched FFT autocorrelation + single-pass stability reuse accelerates 5-minute `48 kHz` vocal audits by `>100x` with machine-epsilon numerical parity.

5. **`NC105` — Stereo Mid+Side AI-Snare Backbeat Stripping in `karbalaei_studio_master` (`--replace-ai-percussion`):**
   - Extends `strip_ai_percussion_from_vocal` across both `Mid` and `Side` stereo channels (attenuating `<25 ms` percussive snare-body and high-band clap spikes while preserving sustained `300–3400 Hz` vocal formants) before reinforcing `<360 Hz` bare-palm Husseiniya chest-latm thuds at `48 kHz`.
