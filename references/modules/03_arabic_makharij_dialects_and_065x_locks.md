# Module 03 — Arabic Makharij, Iraqi/Bahrani/Qatifi/Fusha Dialect Isolation & `0.65x` Phoneme Microscope Locks

## 1. Dialect Isolation & Comparative Phonology (`Iraqi`, `Bahrani`, `Qatifi`, `Fusha`)

1. **Pure Dialect Vocal-Tract Isolation (`NC10` / `NC66`):**
   - Never mix Classical Fusha case endings (`ً ٌ ٍ`, final short vowels `َ ُ ِ`) with Iraqi, Bahrani, or Qatifi colloquial lyrics (except explicit dialect-hybrid historical operettas).
   - **Fusha Qaf (`ق`) Firewall (`NC66`):** When `dialect == "fusha"` (`tawashih`, `ibtihalat`, `muwashah`, Fusha `nasheed`), strictly protect uvular `[q]` from colloquial `[g]` (`گ`) substitution.
2. **Regional Phonological Profiles:**
   - **Iraqi (Karbalaei & Euphrates):** Velar voiced `گ [g]`, affricate `چ /tʃ/`, emphatic `ظ [ðˤ]` unifying `ض/ظ` (`مَا ظَل`, `بْظْلُوعِي`), open Alif *Tafkheem* (`طَاحْ، رَاحْ`), `CVC` Damma/Kasra (`گَلُبْ، صَبُرْ، جَمُرْ، چَبِدْ، دَمِعْ`), open feminine `-ه` (`بُويَه، خُويَه، غَرِيبَه` without Sukun), and selective prosthetic `إِCْ` (`إِحْسَينْ، إِعْلَه، إِبْچَفَّكْ، إِعْيُونِي، إِبْگَلْبِي، إِبْگَاعْ`, keeping `خِيَامْ` un-prefixed `QC33`).
   - **Bahrani (Gulf / Matam):** Soft *Imala* on open vowels, `CVC` Kasra/Sukun (`گَلِبْ، صَبِرْ، دَرِبْ`), `-ي` vocative (`بُويِي، خُويِي`), *Kashkasha* (`كِ -> ش`: `إِشْحَالِشْ، عْيُونِشْ، گَلْبِشْ`), diphthong monophthongization (`ـَيْـ -> ـێـ`, `ـَوْـ -> ـۈـ`), folk `ذ->د` / `ظ->ض`, and `3rd-word` Faizi microtonal throat vibrato.
   - **Qatifi-Hasawi (`NC35`):** Shares mother dialect + *Kashkasha* with Bahrani alongside Qatifi markers (`غَنَاتِي، هَدَاوِيشْ، لَاوِيَّه، عَفَرْ، إِهْنِي، أَمْبَى، چِدِي، وَاجِدْ، هَلْ حَزَّه، إِشْحْوَالِشْ`); keeps `چَبْدي / چِذي` (preventing prefix-`ت` verb homographs), Sukun on `هـ` in `إهْني`, explicit `غَنَاتِي`, and `بالرَّمْضى`.

---

## 2. `0.65x` Phoneme Microscope (`atempo=0.65`) & Verified `G2P` Locks (`NC3–NC102`)

Every generated track MUST be audited at **`0.65x` speed** (`ffmpeg -af atempo=0.65`) inspecting: (1) initial stem vowel (`Fatha [a]` vs `Damma [u]` / prosthetic `أَ`), (2) `Shadda` gemination, (3) exact *makhraj* (`[g]/[q]/[k]`, `ح/ع`, `ظ/ض/ص`), (4) pause softening (`-ah` vs `-ti/-tu`), and (5) zero cut syllables.

### Seven Empirical Wave-1 `0.65x` Iraqi Locks (`NC102`)
1. **Feminine `-ه/ة` Name + `الـ` Construct Liaison (`100%` error rate if unhealed):** `<feminine name> + الليله/بليل` triggers Fusha `-ti l-laylah` or `-an` Tanween (`NC86`). Auto-heal to **`<name> هالليله`** (consonant `هـ` blocks both construct `-ti` and Tanween).
2. **`مكان` Labialization (`100%` error rate):** Unvoweled `هالمكان / المكان / مكان` labializes to `هالمُكان` -> lock explicit Fatha **`هالمَكان / المَكان / مَكان / بمَكان`**.
3. **`دخان` Regressive Devoicing (`89%` error rate):** Unvoweled `دخان / ودخان` devoices `[dkh]` to `تْخان` -> lock explicit Damma **`دُخان / ودُخان`**.
4. **Voiced `[g]` Before Emphatic `[ṭ]`:** Bare `مگطوع` devoices toward `[kṭ]` -> lock open Fatha **`مَگطوع / مَگطوعه / گَطعت`** (also heals `مقطوعه الزنود -> مَگطوع الزنود` `NC86`).
5. **Double-Waw Split on `وياي`:** Unvoweled `وياي/وياك/وياه/وياها` splits into `wa-wyāy` -> lock **`وِيّاي / وِيّاك / وِيّاه / وِيّاها / وِيّانا / وِيّاهم`**.
6. **Lunar Kunyah `يَبو الـ` Syllable Duplication:** Fused `يَبو + <lunar الـ>` stretches into `يَبو لُو الجود` -> split to **`يا بو الـ`** (`يا بو الجود`, `يا بو الفضل`) while preserving `يَبو اليِمّه` and solar `يَبو السَجّاد`.
7. **Enclitic `-ي` Before Solar Noun:** `ما ظلّي صيوان` assimilates into `الصّيوان` -> split cleanly to **`ما ظَل لي صِيوان`**.

### Additional Active Iraqi & Fusha Orthoepy Locks (`scripts/arabic_makharij.py`)
- **Word De-Cliticization (`WORD_SEPARATION_MAP`, `QC11`):** `ياحسين -> يَا إِحْسَينْ`, `عالباب -> إِعْلَه البَابْ`, `هالحچايه -> هَلْ حِچَايَه`, `شصار -> إِشْ صَارْ`, `بأحزان -> وبروحي أحزان` (`NC63-A` prefix-glottal firewall).
- **Word-Final Short-Vowel Ban & Surgical Homographs (`NC56/NC59/NC70/NC81/NC86`):** Zero word-final `َ ُ ِ` in colloquial Iraqi (`0` diacritics on clear stems; `1` internal vowel on homographs: `عالغَبره`, `الرَمضى`, `بَعدك`, `شِفتك`, `الصَدُر`, `والهَمّ`, `دَلّالي`, `المَشْرَعه`). Ban medial Kasra `CِC` in slow `CVCC` nouns (`الخدر`, `الجَرح`, `الدَمع` — prevents `الخدير/الجريح/الدميع`), ban `دِما + نـ` Tanween (`دِمَنْ نَحرك`), replace `جِسمك` (`چِسمك` homophone) with `طايح / مَرمي`, replace `أَرِدّ -> أَرجَع`, `سهرانه -> ذَبلانَه`, `مسفوح -> مفضوح/مجروح`.
- **Clitic & Homograph Integrity (`QC20–QC34`, `NC3–NC13`):** `ـنَا` upright Alif (`مَآتِمْنَا`), upright Alif Maqsura (`أَبْطَا، أَنْعَا، المُعَزَّا`), `انْگِسَمْ`, `رِدَتْ نَشْدَه`, `إِبِنْ حَذْلَمْ`, `أُمّ البَنِينْ` (un-dammad `NC24`), `أَشْكَالْ / وَدَّعْتَكْ` (`k` vs `g`), open feminine `ـه` without Sukun, and dialectal mid-line Tanween (`عَينِنْ تِسِيلْ`).
- **Fusha Tajweed & `NC37-A..E` (`--audit-orthoepy`):** Preserve author Fusha short vowels/I'rab diacritics in `format_clean_lyrics_for_lyria4(..., dialect="fusha")` (never strip Fusha Tashkeel like colloquial Iraqi `NC70`) and auto-disambiguate high-risk unvocalized Fusha homographs/constructs (e.g. `أَمْناً` vs `أُمَّنا`, `الدُّنا` vs `الدَّنا`, `سَماءِ الطُّهرِ`). Anchor Shadda-heavy lines (`عَجِّلْ، رَبِّي، فَإِنَّ، الأَكُفَّ`) on solo lead, never place `،` right after Sukun, avoid trailing `(...)` echoes before `>= 4`-word lines, normalize `الِا -> الإِ`, protect Fusha `[q]` (`NC66`), and audit via `10s` vocal-isolated slices.
- **Cross-Word Phonotactics (`--audit-phonotactics`):** Detect & heal consonant assimilation (`ن+ل/ر/م`, `د+ت`, `ت+ط`), bilabial `[b+m -> m]` assimilation (`بمحجر -> في محجر`), labial glides, and `CVVC+CC` clusters (`NC76`).

---

## 3. Canonical `Lyria 4` Orthography & Section Structure (`format_clean_lyrics_for_lyria4`)

- **Recognized Tags Only (`NC99`):** `[Intro]`, `[Chorus]`, `[Verse 1..N]`, `[Bridge]`, `[Outro]` (never `[Bridge 2]` or raw `{...}` JSON braces inside Compose Lyrics).
- **Parentheses Rule (`NC63-B/NC99/NC103`):** **Zero outer `(...)`** on unison `[Chorus]` lines (`(...)` triggers backing-vocal echoes/ad-libs in `Lyria 4`). Lock **every** `[Chorus]` including the final climax `[Chorus]` to `100%` simultaneous unison, and lock `[Outro]` to closed-lip humming (`ممم`).
- **Balance & Anti-Overload (`QC32/NC89`):** Keep vertical hemistichs balanced (`6–11` syllables, zero `1`-word orphan lines), budget `<= 28` lines for a single `Lyria 4` `5:00` pass (`audit_single_pass_poem_overload`), and route `> 28`-line poems via `outpaint_extend`.
