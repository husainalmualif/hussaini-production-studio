# Module 02 — Five Sacred Genres, Waqar Jurisprudence, 9 Schools, 19 Fingerprints & Golden Latmiya Architecture

## 1. Two-Wing Sacred & Celebratory Arts Taxonomy & Five Calibrated `Lyria 4` Genres

### Wing 1 — Elegiac & Hussaini Arts (`1_elegiac_and_hussaini_arts`)
1. **`traditional_majlis` (`--genre latmiya --latmiya-style traditional_majlis`):**
   - **Sonic Identity:** `100%` unaccompanied human vocals (`Baritone Radood` + `100%` simultaneous unison `Raddada` in `[Chorus]` + low human `Ahaat`/`Zannah`) + deep bare-palm chest-latm `< 360 Hz` (`54–140 BPM`: `54–68` Muthakkal/Nazla, `74–96` Mawkib/Fazzaiya, `115–140` Shoor).
   - **Prompt & Lock:** Leads with `"أكابيلا صوتية بشرية خالصة بدون موسيقى وبدون أي آلات عزف (Pure unaccompanied human vocal a cappella)"`, `FLOWMUSIC_CUSTOM_INSTRUCTIONS_PURE_VOCAL_LOCK`, `0` banned instrument nouns (`NC96`).
2. **`modern_studio` (`--genre latmiya --latmiya-style modern_studio`):**
   - **Sonic Identity:** Organic bare-palm/studio chest-latm (`56–76 BPM`, e.g., `Kurd`, `Nahawand`, `Saba Zamzam`, `Lami`) combined with **dignified, solemn, mournful musical instrumentation & atmospheric background** (`legato cello and low bowed strings, mournful breathy ney, subtle atmospheric dark harmonic bed`).
   - **Prompt & Scoped `NC96` Lock:** Uses `FLOWMUSIC_CUSTOM_INSTRUCTIONS_MODERN_STUDIO` (never Pure A Cappella lock!) and blocks **lahwi/pop/club nouns** (`BANNED_POP_LAHWI_TOKENS`: `drum kit`, `pop snare`, `synth bass`, `rock guitar`, `autotune`, `upbeat dance`, etc.) while authorizing solemn non-lahwi 6-family articulations (`ORCHESTRAL_SIX_FAMILIES_WAQAR`). See `references/modules/06_husseini_4layer_ontology_and_8stage_mix.md` for the 4-Layer Architecture, `MaqamWorld` Ghammaz modulation graph, and 8-Stage Mixing & `LRA >= 6.0 LU` standards. Sustained solemn bowed/reed accompaniment is NOT penalized as piano leakage, while pop snare/clap backbeats (`periodicity >= 0.54` or `LRA < 5.27` pop wall) are vetoed.
3. **`nai` (`--genre nai` — Pulpit Free-Meter Rubato):**
   - **Sonic Identity:** Unaccompanied solo mournful free-meter rubato recitative (`Saba`, `Lami`, `Bayati`, `Husseini`, `Sikah`) across **5 validated forms (`abudhiyah`, `darmi`, `mimar`, `zuhayri`, `faizi`)**. Zero chest-latm, zero choir, zero percussion, zero instruments.
   - **Duration & Tempo:** `tempo_mode: "free_rubato"` (`bpm: null`, zero numeric zero-tempo tokens!), `>= 48s` floor (`6s` closed-mouth Wannah breath intro + solo verse + `10s` closed-mouth hum decay) satisfying `Lyria 4`'s `~45s` min floor (`NC89`).

### Wing 2 — Celebratory & Spiritual Arts (`2_celebratory_and_spiritual_arts`)
4. **`tawashih` / `ibtihalat` / `muwashah` (`--genre tawashih|ibtihalat|muwashah`):**
   - **Sonic Identity:** Pure Classical `Fusha` Tajweed/Makharij (`NC66` `[q]` uvular protection, never converted to `[g]`), antiphonal `Solo Munshid` vs simultaneous `Bitanah` choir (`68–84 BPM` on `Hijaz`, `Rast`, `Suznak`) or free-meter solo rubato (`Ibtihalat >= 48s`, `bpm: null`). Style negatives forbid commercial pop phrasing & colloquial dialect drift.
5. **`nasheed` (`--genre nasheed --nasheed-style accompanied|acapella`) + Celebratory (`mawlid`, `jalwat`, `zafah`, `operetta`):**
   - **`accompanied` (default):** Dignified inspiring Baritone Munshid + balanced male choir + natural `Daf` frame pulse & solemn accompaniment (`78–112 BPM`, `Bayati`/`Rast`/`Ajam`/`Nahawand`/`Suznak`). Uses `FLOWMUSIC_CUSTOM_INSTRUCTIONS_NASHEED_ACCOMPANIED`.
   - **`acapella`:** `100%` human vocal harmonies (`0` melodic instruments). Uses `FLOWMUSIC_CUSTOM_INSTRUCTIONS_PURE_VOCAL_LOCK`.
   - **Zero Latmiya Bleed:** Never injects chest-latm, weeping Wannah, or grief vetoes into Nasheed/Mawlid/Jalwat/Zafah. Style negatives block upbeat dance grooves and compressed club/pop walls (`LRA < 5.5` + `periodicity >= 0.42`).

---

## 2. Jurisprudential Dignity (`الوقار`) & The Five Sharia/Waqar Laws (`NC36`, `NC62`)

Rooted in *موسيقى الوقار والشجن* and canonical Shia jurisprudence (`أسلوب اللحن لا ذات الآلة`):
1. **Non-Lahwi Fiqh Gate:** Ban melodies, rhythms, or ornamentation evoking *majalis al-lahw* (pop/club/dance beats).
2. **Vocal-Forward Sovereignty:** Lead Radood/Munshid commands foreground clarity (`>= +3.74 dB` Traditional Majlis, `>= +1.50 dB` Modern Studio floor / Accompanied Nasheed, `>= +3.50 dB` Nai, `>= +2.00 dB` Tawashih).
3. **Solemn Maqam Selection & `NC36` Firewall:** Never pair 24-EDO quarter-tone Maqams (`saba`, `bayati`, `bayati_shuri`, `husseini`, `sikah`, `rast`, `suznak`) with Western 12-TET chords (`50-cent` clash); reserve 12-TET orchestral harmony strictly for 12-TET-safe Maqams (`nahawand`, `kurd`, `hijaz`, `hijaz_kar`, `nawa_athar`, `lami`, `saba_zamzam`, `ajam`) via `--check-orchestration`.
4. **Ergonomic Latm Alignment:** Sync pulse to solemn chest-latm (`54–140 BPM`) or dignified frame pulse without sharp whip-snaps (`NC60`).
5. **Balanced Vocal Processing & Subservient SFX:** Preserve natural rasp/breath without robotic Auto-Tune; keep historical Foley subservient (`-15 dB` below lead).

### Four Modern Axes & Six Dignified Orchestral Families (`ORCHESTRAL_SIX_FAMILIES_WAQAR`)
- **4 Axes (`MODERN_LATMIYA_FOUR_AXES`):** (1) Human Voice, Choral & Body Latm (sovereign core), (2) Traditional Mawkib (`dammam`, `tasa`, mournful brass), (3) Modern Studio Solemn Accompaniment (`mournful reed ney`, `warm low bowed orchestral accompaniment`, `bare-palm chest-latm`), (4) Electronic/Dramatic Foley (`atmospheric dark bed`, `6`-type Karbala Foley, pulse-locked chest-latm).
- **6 Waqar Orchestral Families:** (1) Woodwinds (`ney`, `flute`, `oboe`, `bassoon`), (2) Reeds & Brass (`clarinet`, slow `legato_saxophone` zero jazz, quiet `harmonica`, dignified `martial_brass`), (3) Legato Strings & Solo Oud Taqsim (`violin`, `viola`, `cello`, `solo_oud_taqsim`), (4) Contemplative Guitars (`fingerpicking`/`clean_tone`, `12-TET`-safe only), (5) Keys & Vocal Pads (`contemplative_piano_12tet_only` non-Latmiya, `oriental_24edo_keyboard`, `ambient_pads`, `layered_choir`), (6) Dignified Percussion (`bendir`, `dammam`, `tasa`, `timpani`, `dignified_cinematic_drums`).
- **5-Band Positive Occupancy (`FIVE_BAND_SPECTRAL_OCCUPANCY`, `NC39`):** All 4 track modes (`TRACK_A_PURE_ACAPELLA_LATMIYA`, `TRACK_A_MODERN_STUDIO_VOCAL_SYMPHONY`, `TRACK_B_DIGNIFIED_ORCHESTRAL_NASHEED`, `TRACK_C_TAWASHIH_IBTIHAL_MAWLID`) occupy `40–120 Hz`, `120–400 Hz`, `400–2000 Hz`, `2000–5000 Hz`, and `5000–16000 Hz` positively.

---

## 3. Nine Schools (`175-MP3` Corpus) & `19` Melodic Fingerprints (`MULTI_MAQAM_MELODIC_FINGERPRINT_LIBRARY`)

Empirical analysis of `175` reference tracks (`24.24` hours; global stanza cycle `70.81s`, sub-chest thud `53–68 Hz`, EQ curve `-2.8 dB @ 450 Hz`, `+1.8 dB @ 1200 Hz`, `+4.5 dB @ 2500 Hz`) defines **9 Schools** (`School 01` Basim Al-Karbalaei `22`, `School 02` Bujabara Ahsa/Gulf `49`, `School 03` Al-Akraf Bahrani Tawshih `19`, `School 04` Sayyid Salam Southern Iraqi `9`, `School 05` Harb/Ayyashi/Faqid Shoor & Bandari `10`, `School 06` Janami/Bayati/Qahtan Najafi Dialogic `11`, `School 07` Bouhamad/Khayyat/Biladi 3D Studio & Tasri' `10`, `School 08` Kaabi/Saad/Amiri Basra/Wasit Zanjeel `14`, `School 09` Karimi/Rasoli/Taheri Persian Zamineh/Shoor `16`), **19 selectable Melodic Fingerprints** (`--list-fingerprints`, `--select-fingerprint`), and **5 Masterwork Blueprints** (`300–2800 Hz` vintage intro drop, `Qa'da` cadence mute, `0.5x/1.0x/1.25x/2.0x` progressive gears, `+6..+12 st` Qarar-to-Jawab arc, M/S vocal stacking).

### Ethical Emulation & Historical/Doctrinal Verification
- Keep `reference_clip_id = null` (`living_artist_impersonation = False`, `QC7`); translate school aesthetics into `NC96`-clean acoustic/maqam descriptors.
- Run `--verify-history` (`verify_historical_narratives`) against authentic Maqtal sources (*Al-Irshad*, *Al-Luhuf*, *Nafas al-Mahmum*) checking 11 historical/doctrinal rules (e.g., 1900 wounds, Ghuluw guard, Abbas water chronology, Ruqayyah Sham vs Karbala, Sajjad combat) and preserving poet attribution.
- **Golden Architecture & Diaphragmatic Pedagogy:** *Mustahal* ("father of the poem" — Abdul-Shaheed Al-Thawr) -> Narrative/Dramatic verses -> *Kasra / Ribat* -> *Qafla*; diaphragmatic breathing + `Qarar -> Wasat -> Jawab` register control (Hussein Sahwan), `Lyria 4` Song Plan Linter (`lint_poem`), and Multi-Meter Muwashah analysis (`analyze_multi_meter_muwashah_structure`).
