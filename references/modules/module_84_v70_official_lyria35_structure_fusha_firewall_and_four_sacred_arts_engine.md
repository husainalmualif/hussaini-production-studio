# Module 84 — V70.0 Official Google Lyria 3.5 Structure Law (`NC68`), Fusha Qaf Firewall (`NC66`), Self-Veto Deadlock Fix (`NC67`) & Unified Four-Sacred-Arts Engine (`NC69`)

## 1. Root-Cause Engineering Audit of `V69.0` & Official Google `Lyria 3.5` / `flowmusic.app` Specification

Cross-auditing `V69.0` (`Commit 2b6c2c3`) against Google's official `Lyria 3.5` / `flowmusic.app` prompting specification uncovered four subtle architectural defects across **Husseini Latmiya (`latmiya`), Husseini Minbar Na'i (`nai`), Islamic Nasheed (`nasheed`), and Tawashih/Ibtihalat (`tawashih` / `ibtihalat`)**:

1. **`NC66` — Dialect-Isolated Orthoepy Firewall (`Fusha` Qaf Sovereignty & Generalized `بـ+أ/إ` Glottal Healing):**
   - **Defect Caught:** In `V69.0`, `format_clean_lyrics_for_lyria35()` applied Iraqi `ق -> گ` lexical substitutions (`قلبي -> گلبي`, `قلبه -> گَلبه`, `يقول -> يگول`, `أقول -> أگول`, `أقدر -> أگدر`, `قبلك -> گبلك`, `حقه -> حگّه`, `أوقف -> أوگف`) unconditionally—even when `dialect="fusha"`! Passing Classical Arabic Tawashih, Ibtihalat, or Nasheed corrupted pure Fusha Qaf (`/q/`) into colloquial `/g/`. Furthermore, `NC63-A` (`بـ + أ/إ`) only auto-healed the single phrase `"مفجوعه بأحزان"`.
   - **Rule (`NC66`):** Strictly isolate `ق -> گ` lexical conversions out of `fusha` (`detected != "fusha"`), preserving 100% pure Classical Arabic Tajweed/Makharij for Tawashih, Ibtihalat, Muwashah, and Fusha Nasheed; and generalize `بـ + أ/إ` prefix-glottal healing (`بأحزاني -> وبروحي أحزاني`, `بإيدك -> بيدك`, `بإيدي -> بيدي`, `بإيده -> بيده`, `بألم -> وبأوجاع`, `بأنين -> وبحسره وأنين`).

2. **`NC67` — Resolution of the `NC63-B` vs `V64` Mustahal Parentheses Self-Veto Deadlock:**
   - **Defect Caught:** `NC63-B` (`V69.0`) unwrapped `(...)` from unison `[المستهل]` lines (`strip_chorus_parentheses=True`) to stop `Lyria 3.5` echo collisions, yet `audit_iraqi_latmiya_preflight_v64()` still required `(...)` via `missing_mustahal_choir`, making `nc63_v69_round5_ready` mathematically unreachable (`False` on 100% of unwrapped poems) and triggering a false `5.5/10` Pillar-1 veto inside `evaluate_six_pillars_hussaini_work_v65()`.
   - **Rule (`NC67`):** `nc63_v69_round5_ready` evaluates `core_passed and not prefix_glottal_warnings and not chorus_paren_risk` (`True` on clean unwrapped `V70.0` packages), and `evaluate_six_pillars_hussaini_work_v65()` sets `allow_unwrapped_mustahal=True`.

3. **`NC68` — Official Google `Lyria 3.5` Structure-Outline Law, Symmetric `34s` Mustahal Timeline & Clean `Extend` Sound Prompts:**
   - **Official `Lyria 3.5` Specification:**
     - Google's `Lyria 3.5` guide defines explicit arrow structure outlines (`Structure: [Intro] -> [Chorus] -> [Verse 1] -> [Bridge] -> [Chorus] -> [Outro]`) in the prompt description and states: *"Sections with nothing sung (an intro, a drop) go in the Structure outline only."*
     - `Lyria 3.5` has no separate negative-prompt channel; positive acoustic framing + canonical `[Chorus] / [Verse 1] / [Bridge]` tags in `Compose > Lyrics` prevent header vocalization.
   - **Timeline & `Extend` Fixes (`NC68`):**
     - Equalizes `[المستهل الأول]` (`00:04 - 00:38` = `34s`) and `[المستهل الثاني]` (`01:28 - 02:02` = `34s`, `8.5s/line` symmetry, eliminating the `1.54x` compression rush at `1:56–2:03` while maintaining `target_duration = "02:07"`).
     - Replaces Stage-1 `sound_master` inside `Part 2A..N` (`Remix > Extend`) with dedicated `sound_extend_solo` (zero `"4-second intro"` and zero `"ending around 2:05"` cues that previously caused `Extend` restarts/premature fades) and `sound_finale` for `Part_Final_Isolated_Grand_Mustahal`.

4. **`NC69` — Unified Four-Sacred-Arts Studio Package Engine (`--build-sacred-package`):**
   - Delivers zero-error `Producer Chat JSON` + `Compose` + `Orthoepy Audit` + `Local DSP Mastering` packages across all four canonical arts:
     1. **`latmiya` (اللطمية الحسينية):** Multi-part pure `Axis-1` Majlis Vocal Symphony (`54–140 BPM`).
     2. **`nai` (النعي الحسيني المنبري `0 BPM Rubato`):** Auto-validates **الأبوذية / الدارمي / الميمر / الزهيري**, honors exact requested Maqam (`Saba / Lami / Bayati / Husseini`), and locks exact Rubato duration (`~0:30–1:18`) so short 2–7 line Na'i pieces never spawn `120s` of post-poem gibberish.
     3. **`nasheed` / `mawlid` / `zafah` (الإنشاد الإسلامي والمواليد والزفات):** Pure `Fusha` / dialect orthoepy (`NC66`), dignified `Daf` + male choir harmonies, `Vocal-Forward >= +1.5 dB`.
     4. **`tawashih` / `ibtihalat` / `muwashah` (التواشيح والابتهالات):** Pure `Fusha` Tajweed/Makharij (`NC66`), antiphonal `Solo Munshid` vs unison `Bitanah` (`Matla' -> Dawr -> Khana -> Qafla`), `24-EDO` microtonal lock, zero melodic instruments.
