# Module 04 — The 15 Maqams (`24-EDO`), Atwar, Muharram Calendar, Gireez, Hosa & 5 Rubato Nai Forms

## 1. The 15 Eastern Maqams (`24-EDO`), Adherence Matrix & Hybrid Fusions

### `24-EDO` Reference Frequencies (`MAQAM_FREQS`) & `NC36` Compatibility
| Group | Maqams (`15` Total) | `Lyria 4` Adherence & `NC36` Orchestral Rule |
| :--- | :--- | :--- |
| **Quarter-Tone Pure Eastern (`QUARTER_TONE_EASTERN_MAQAMS`)** | `saba`, `bayati`, `bayati_shuri`, `husseini`, `sikah`, `rast`, `suznak` | **NEVER pair with 12-TET chords/piano/guitar** (`50c` clash). Upload a `48 kHz` `24-EDO` vocal-free Guide Stem (`--export-lyria4-guide-stem`) to anchor microtonal intervals (`min_quarter_tone_30_50c_pct >= 13.37%`). |
| **12-TET Orchestral-Safe (`ORCHESTRAL_12TET_SAFE_MAQAMS`)** | `nahawand`, `kurd`, `hijaz`, `hijaz_kar`, `nawa_athar`, `lami`, `saba_zamzam`, `ajam` | Harmonically compatible with dignified `Legato` strings, woodwinds, brass, and solemn studio accompaniment (`lami` & `saba_zamzam` also benefit from a `48 kHz` guide stem to lock Iraqi diminished-4th/5th cadences). |

### Common Jins Transitions (`COMMON_JINS_GRAPH`) & Four Creative Hybrid Fusions
- **Common Jins Modulation (`build_four_stage_latmiya_plan`, `build_multi_tor_melodic_bridge`):** Stage 1 (`Saba Zamzam` / `Kurd` / `Saba`) -> Stage 2 (`Lami` / `Hijaz`) -> Stage 3 Jawab Climax (`Saba Zamzam + Hijaz`) -> Stage 4 Kasra Finale (`Lami` / `Saba`).
- **Four Hybrid Maqam Fusions:** (1) *Faizi Inflection* (`Bayati` Qarar -> `Saba` Jawab at 4th degree), (2) *Karbalai Majesty* (`Hijaz` Qarar -> `Rast` Jawab at 5th degree), (3) *Compound Grief* (`Saba` Qarar -> `Kurd` Jawab at 4th degree), (4) *Hizami Longing* (`Sikah` -> `Hijaz` -> `Bayati` Qafla), plus the *Ajam Trichord Flash* (`عزة وأمل`) on the 3rd/6th degree.

---

## 2. Muharram & Safar `10-Night` Compass, Gireez, Hosa & Performance Atwar

### Muharram & Safar Compass (`10-Night Calendar`)
- **Nights 1–3:** Caravan departure & arrival in Karbala — `Hijaz & Bayati`, *Al-Hadi / Rukbani* (`60–68 BPM`).
- **Nights 4–5:** Muslim ibn Aqil & Al-Hurr — `Bayati & Rast`, *Thaqeel / Darj* (`58–64 BPM`).
- **Night 6:** Habib ibn Madhahir & Ansar — `Bayati & Hijaz`, *Keadia / Hosa* (`68–76 BPM`).
- **Night 7 (Al-Abbas):** Dual-Tor — `Hijaz & Rast` heroic charge (`80–105 BPM`) -> `Saba & Lami` collapse (`56–58 BPM`).
- **Night 8 (Al-Qasim):** `Kurd, Bayati & Saba` — *Bandariya `6/8`* (`88 BPM`) or narrative *Muthakkal* (`60 BPM`).
- **Night 9 (Ali Al-Akbar):** `Kurd, Saba & Lami` — Youth farewell triplets (`58–62 BPM`).
- **Night 10 (Al-Radee' & Ashura):** `Pure Saba, Saba Zamzam & Lami` — *Muthakkal / Ashouri* (`56–60 BPM`) & *Shoor* (`132 BPM`).
- **Night 11 (Wahsha) & Arbaeen:** `Lami, Saba & Dashti` (`free_rubato` or `54–58 BPM`); Arbaeen *Mashaya* `Bayati, Sikah & Hijaz` (`72–84 BPM`).

### Gireez, Hosa, Qarid & Popular Heritage Atwar (`QARID_AND_POPULAR_ATWAR`, `PERFORMANCE_ATWAR_CATALOG`)
- **Art of Gireez (`الفن المنبري للگريز`):** Semantic pivot word bridging praise/narrative into Karbala tragedy + abrupt Maqam & tempo collapse (`Rast/Bayati -> Saba/Lami` or choked pause).
- **Iraqi Tribal Hosa (`3+1 Arjooza`):** `3` rapid rhyming *Rajaz/Mutaqarib* hemistichs (`AAA`) + `1` explosive crowd *Ribat* refrain (`115–130 BPM`).
- **Classical Qarid & Heritage Atwar:** *Al-Muthakkal Qarid* (`56–64 BPM`), *Al-Hadi* (`64–72 BPM`), *Al-Qazwini*, *Al-Faezi*, *Al-Rukbani*, *Al-Zurayji*, *Al-Janubi*, *Al-Mullai*, *Al-Jamarat* (Bahrain), *Al-Maymar/Nayel*, *Al-Jalwat*, *Ushshaq*, *Huwaizawi*, *Shushtari*, *Dashti*, and *Al-Ta'deed*.

---

## 3. Pulpit Free-Meter Rubato Nai: Five Validated Forms & Eight Minbar Masters

- **Tempo & Duration Law (`NC89`):** Never emit numeric zero-tempo tokens (or integer zero `bpm`) in `Lyria 4` prompts/JSON (`bpm: null`, `tempo_mode: "free_rubato"`). Frame free-meter rubato positively (`"أداء فردي منبري مرسل حرّ الوزن بدون إيقاع منتظم — free-meter unmeasured rubato recitative without steady rhythmic pulse"`) with `6s` closed-mouth Wannah breath + solo verse + `10s` closed-mouth hum decay (`>= 48s` total to prevent tail padding).
- **Five Validated Nai Forms (`scripts/arabic_makharij.py`):**
  1. **الأبوذية (`--validate-abudhiyah`):** `4` lines — `3` homophonous *Jinas* lines + `4th` ending in `-يَّه` (`10–12` syllables, *Lami / Huwaizawi / Zaarijawi*).
  2. **الدارمي (`--validate-darmi`):** `2` balanced rhyming colloquial hemistichs (*Zarijawi / Saba / Bayati*).
  3. **الميمر (`--validate-mimar`):** `4`-line lyrical quatrain (`AAAA / AAAB`).
  4. **الزهيري (`--validate-zuhayri`):** `7`-line *Mawal* (`AAA B AAA` or `AAA BBB A` with 4th-line *Arq* pivot, `11–14` syllables).
  5. **الفائزي (`--validate-faizi`):** `4` hemistichs/lines (`AAAX` or `AABB`, `8–16` syllables/hemistich) pivoting `Bayati -> Saba` (or `Hijaz -> Saba`) with signature 3rd-word microtonal throat vibrato.
- **The 8 Minbar Khutaba Masters (`free_rubato`):** Al-Kashi (*Hijaz*), Al-Waeli (*Fusha Bayati*), Al-Tuwairjawi (*Saba* weeping), Qambar (*Bahrani Faizi*), Al-Hasnawi (*Iraqi Lami/Abudhiyah*), Qashaqish (*Saba dramatic*), Al-Mawla (*Bayati melodic*), Al-Uqabi (*Southern Lami rural*).
