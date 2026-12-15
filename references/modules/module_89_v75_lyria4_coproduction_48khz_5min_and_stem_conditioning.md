# Module 89 (`V75.0 OMNI-ARCHITECT`): Official Google DeepMind `Lyria 4` (`lyria-4`) Co-Production, `48 kHz` WAV, `5-Minute` Song Plan, `0-Credit` Instrumental Guide Stems & Single-Stem Surgery (`NC89–NC94`)

## 1. Architectural Shift (`Lyria 3.5` -> `Lyria 4`, Released 2026-12-15)

`Lyria 4` (`model="lyria-4"`) upgrades sacred vocal production across **Google Flow Music** (`https://flowmusic.google/` / `https://www.flowmusic.app/`), **Google AI Studio** (`/new_music?model=lyria-4`), and the **Gemini Interactions API (`v1beta`)** from single-turn clip generation to **stateful multi-turn studio co-production**:

1. **Pre-Generation Timestamped Song Plan (`~45s` to `5:00` / `307s` — `NC89`):**
   - Before synthesizing audio, `Lyria 4` builds an internal structured, timestamped **Song Plan** mapping sections (`[Intro]`, `[Chorus]`, `[Verse 1]`, `[Bridge]`, `[Verse 2]`, `[Outro]`), tempo (`50–200 BPM`), styling, and verbatim lyrics (`interaction.output_text`).
   - **Multi-Stanza Poems in One Coherent Pass:** Poems up to **`28` vertical lines (`2–3` Nazla stanzas, `~04:20–04:50`)** now fit cleanly inside one unified `Lyria 4` Song Plan (`build_lyria4_5min_full_song_plan`) without multi-part `Extend` seam drift (`--lyria-model lyria-3.5` retains the `<= 16`-line `~3:00` cap).
   - **Mandatory `>= 48s` Duration Floor on Short `0-BPM` Nai & Ibtihalat (`NC89`):** Because `Lyria 4` enforces a `~45-second` minimum song floor, short `2–4`-line Abudhiyah, Darmi, and Ibtihalat packages automatically allocate **`>= 48s`** (`6s` closed-mouth sorrowful Wannah breath intro + solo Rubato verse + `10s` closed-mouth hum decay to silence) so the model never pads the tail with improvised words.

2. **`0-Credit` `48 kHz` Vocal-Free `24-EDO Maqam + Bare-Chest Latm` Guide Stems (`NC90`):**
   - `Lyria 4` supports two prompt-steered audio reference modes (`WAV` or `MP3`, `3s` to `307s`):
     - **Style Conditioning (`style_ref`, `~30s` window):** Anchors Maqam microtonality, groove, and acoustic palette on a new structure.
     - **Timeline-Locked Direct Arrangement (`timeline_lock`, up to `307s`):** Locks the uploaded percussion/drone stem onto its exact timeline and layers vocals around it.
   - **Platform Boundary Guard:** While the **Flow Music Web UI** accepts vocal references (where regionally enabled), **raw Gemini API `lyria-4` uploads MUST be purely instrumental** — any detected singing, speech, or humming triggers HTTP `400` `"prohibited_content"`.
   - Use `--export-lyria4-guide-stem` (`export_lyria4_instrumental_guide_stem`) to synthesize a `0-credit`, `100%` vocal-free `48 kHz` `16-bit PCM` stereo WAV combining a `24-EDO` quarter-tone low-octave tonic/jins sub-drone (`Saba Zamzam`, `Lami`, `Bayati`, `Sikah`, `Hijaz`, `Kurd`) with muffled bare-chest Husseiniya Latm thuds (`< 240 Hz`) — `100%` safe in both Flow Music and Gemini API.

3. **Native Single-Stem Surgical Rescue (`1` Stem Operation per Turn — `NC91`):**
   - Instead of discarding a melodically moving Radood take when unwanted percussion or harmonic layers leak in, execute **one stem change per turn** via `--plan-lyria4-edit`:
     - `stem_remove`: Strip leaked drum kits, snares, rimshots, or string pads while keeping the Baritone lead vocal, unison chorus, Maqam, and chest thud untouched.
     - `stem_isolate`: Extract a clean `48 kHz` pure vocal stem directly from the model without phase-bleed source-separation artifacts.
     - `stem_swap` / `stem_add`: Replace percussion with bare-hand chest-latm or add low human `Qarar` Ahaat drones.

4. **`>= 10s` Melody-Preserving Lyric Inpainting & 3-Mode Outpainting (`NC92`):**
   - Official DeepMind `Lyria 4` guidance specifies targeting **a full named section or a `>= 10-second` (`10–18s`) window** for clean transitions rather than sub-5s micro-tweaks, and executing multi-window fixes **Back-to-Front (`NC42`)**.
   - Outpainting supports **`Prepend`** (adding a `10–15s` chest-latm/Zannah intro *before `0:00`* — never phrase as `"Replace the intro"`), **`Insert`** (adding a weeping `Lami` breakdown between sections), and **`Extend`** (appending up to `307s` total).

5. **Native `48 kHz` Uncompressed WAV Pipeline & Provenance (`NC93`):**
   - Request uncompressed **`48 kHz` stereo `16-bit PCM WAV`** (`response_format={"type": "audio", "mime_type": "audio/wav"}`) and preserve `48 kHz` end-to-end through `karbalaei_studio_master` (`-14 / -16 / -18 / -23 LUFS`), protecting Arabic pharyngeal/sibilant Makharij (`ح، ع، ص، ش، ظ`) and retaining `SynthID` + `C2PA` provenance.

6. **Gemini Interactions API (`v1beta`) Contract, Cost Governance & Uncompromising Arabic Makharij (`NC94`):**
   - Pin `api_version="v1beta"` and `timeout=300_000` (`300s`).
   - Never pass `system_instruction`, `thinking_level`, `thinking_summaries`, `image` inputs, or `audio/l16` to `lyria-4` (`400 INVALID_ARGUMENT`); `lyria-realtime-exp` was permanently shut down on `2026-12-15`.
   - Chain multi-turn vocal edits via `previous_interaction_id` (`store=True`, 55-day retention; pass inline base64 `data` rather than `48h`-expiring Files API URIs for persistent chains).
   - **Cost Governance (`GATE 2`):** Every `lyria-4` generation and every edit turn costs **`$0.10` flat** (`estimate_lyria4_production_cost`). Complete all `0-credit` preparation (`Step-0` pre-conditioning, `--audit-makharij`, `--export-lyria4-guide-stem`) first.
   - **Arabic Makharij Vigilance:** DeepMind explicitly notes subtle lyric pronunciation across certain languages remains active research on `Lyria 4`; therefore **100% of `NC56–NC88` Iraqi & Fusha Makharij laws and full-track ear + 6-Pillar DSP audits remain mandatory**.
