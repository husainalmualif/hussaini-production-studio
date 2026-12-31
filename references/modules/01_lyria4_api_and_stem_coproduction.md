# Module 01 — Official `Lyria 4` (`lyria-4`) API Contracts, `Flow Music` Co-Production, `NC96` Zero-Priming & Single-Stem Surgery

## 1. Official `Lyria 4` (`lyria-4`, `v1beta`) Platform & Model Contract

- **Model ID:** Strictly `lyria-4` on `api_version = "v1beta"` (no fast-tier alias exists; real-time streaming music endpoints retired `2026-12-15`).
- **Native Output & Provenance:** `48 kHz` stereo `16-bit PCM WAV` (`audio/wav`) or `192 kbps` MP3 with embedded `SynthID` + `C2PA` provenance.
- **Duration & Tempo Contract:** `~45s` minimum song floor up to `5:00` (`307s`) single-pass Song Plan ceiling (`<= 28` vertical lines, `~12–16s/bayt`). Never emit numeric zero-tempo tokens (`zero-BPM` / integer zero BPM) in prompts or JSON payloads (`tempo_mode: "free_rubato"`, `bpm: null`).
- **Pricing & Timeout Governance (`GATE 2`):** Paid Tier flat `$0.10` per generation or edit turn (`--estimate-lyria4-cost`); blocked safety calls that return zero audio are unbilled (`$0.00`), and `total_output_tokens == 0` is normal flat billing. Pin HTTP `timeout >= 300_000` ms (`300s`).
- **Audio Reference Window:** `1` **purely instrumental** WAV or MP3 (`>= 3s`, `<= 307s`; `~30s` style conditioning window or timeline-locked arrangement). Any vocals/humming uploaded to Gemini API trigger `400 prohibited_content` / `PROHIBITED_CONTENT`. Prepare `48 kHz` vocal-free guide WAVs via `--export-lyria4-guide-stem` or GPU `Demucs` (`--extract-safe-guide`).

---

## 2. Dual `Gemini API v1beta` Contracts (`scripts/lyria4_contracts.py`)

### Contract A — `Interactions API` (`NC97`)
- **Endpoint:** `POST https://generativelanguage.googleapis.com/v1beta/interactions`
- **Required Headers:** `Content-Type: application/json`, **`Api-Revision: 2026-05-20`**, `x-goog-api-key: $GEMINI_API_KEY`.
- **Body & Retention:** `model: "lyria-4"`, `store: true`, `response_format: {"type": "audio", "mime_type": "audio/wav"}`. Pass inline `base64` audio data for full **55-day** `previous_interaction_id` edit-chain retention (Files API URIs expire after `48h`).
- **Response Parsing:** Iterate `interaction.steps` (`step.type == "model_output"`) to extract all interleaved Song Plan `text` and `audio` blocks (`output_audio` / `output_text` only return the final block).

### Contract B — `generateContent` REST (`NC98`)
- **Endpoint:** `POST https://generativelanguage.googleapis.com/v1beta/models/lyria-4:generateContent`
- **Audio Config:** Request `48 kHz WAV` strictly via `"generationConfig": {"responseFormat": {"audio": {"mimeType": "AUDIO_WAV"}}}` **WITHOUT** mixing deprecated modality-list overrides.
- **Multi-Turn Chaining:** Forward the signed audio `Part` carrying `Part.thought_signature` (`thoughtSignature`, up to `~5 MB` for 5-minute tracks, zero `48h` expiry) alongside the edit text `Part`.
- **Diagnostics (`--diagnose-lyria-response`):** Handles lowercase `Interactions` codes (`prohibited_content`, `recitation`, `safety`, `blocklist`, `content_blocked`) and uppercase `generateContent` `prompt_feedback.block_reason` / `candidates[].finish_reason` (`PROHIBITED_CONTENT`, `RECITATION`, `SAFETY`, `BLOCKLIST`).

### Strictly Forbidden Parameters (`FORBIDDEN_LYRIA4_API_PARAMS`)
Never pass `system_instruction`, `image` / `image_inputs`, `audio/l16`, `thinking_config` (`thinking_level`, `thinking_budget`, `thinking_summaries`), `tools`, `google_search`, `Batch`, `Flex/Priority`, `Context caching`, or deprecated modality-array overrides. Streaming buffers until completion rather than yielding incremental audio chunks.

---

## 3. Mandatory 5-Step `Flow Music` & `Lyria 4` Production Pipeline

1. **Step 0 — Mandatory Session Pre-Conditioning (`NC85`):**
   - Open a **New session** (`flowmusic.google` / `flowmusic.app`, Model = **`Lyria 4`**), set **`Memories = OFF`** (`NC64`), verify **`Instrumental = OFF`**, and load the **genre-matched Custom Instructions** (`get_flowmusic_custom_instructions(genre, latmiya_style, nasheed_style)` — NEVER force Pure A Cappella instructions onto `modern_studio` or `accompanied` Nasheed).
   - Optionally prepare & attach a `48 kHz` vocal-free `24-EDO Maqam` Guide Stem (`--export-lyria4-guide-stem` or GPU `Demucs` `--extract-safe-guide`).
   - Send `step_0_preconditioning_prompt_ready` (`"action": "INITIALIZE_AND_LOCK_STATE_ONLY_DO_NOT_GENERATE"`) in **`Producer Chat` FIRST** and wait for the 3-bullet confirmation.
2. **Step 1 — Makharij, Dialect, Maqam Modulation & Prosody Preflight:**
   - Run `--audit-makharij` / `--audit-iraqi-preflight` / `--audit-orthoepy` / `--verify-history` / `--check-orchestration` / `--maqam-modulation-guide` before generation.
3. **Step 2 — Single-Pass `Lyria 4` Song-Planned Generation (`NC84/NC89/NC95/NC96/NC99/NC100`):**
   - Author initial `Sound` prompts in **Arabic first** (`NC95`) containing **ZERO** `BANNED_LYRIA_INSTRUMENT_KEYWORDS` (`NC96`) so `Lyria 4` never token-primes unwanted pop/piano/strings. Use **style/groove/mood negatives** where instrumentation is intentional (`modern_studio`, `accompanied` Nasheed) and pure positive unaccompanied phrasing for `traditional_majlis`, `nai`, `tawashih`/`ibtihalat`, and `acapella` Nasheed.
   - Use canonical tags only (`[Intro]`, `[Chorus]`, `[Verse 1..N]`, `[Bridge]`, `[Outro]` — zero `[Bridge 2]`), **zero outer `(...)`** on unison `[Chorus]` (`(...)` denotes backing-vocal echoes/ad-libs `NC63-B/NC99`), `100%` simultaneous unison across all `[Chorus]` blocks including the climax `[Chorus]` (`NC78/NC103`), and closed-lip `[Outro]` hum (`ممم`).
   - Submit the full `<= 28`-line poem (`~45s–5:00`) via **`Compose > Lyrics` (`primary_compose_ready`)** or **`Producer Chat Song Plan JSON` (`secondary_json_ready`, `inherit_master_state: true`)**.
4. **Step 3 — Full-Track `1.0x` + `0.65x` Audit, Single-Stem Surgery & `>= 10s` Inpaint (`NC91/NC92`):**
   - Audit end-to-end at `1.0x`, `10s` vocal-isolated slices, `0.65x` Phoneme Microscope, and `--audit-six-pillars` before any edit.
   - **`plan_lyria4_edit` (`--plan-lyria4-edit`):**
     - **Single-Stem Surgery (`1` stem/turn `NC91`):** `stem_remove` (e.g., `"drum kit, snare, rimshot, and string instruments"`), `stem_isolate` (`"lead and backing vocals"`), `stem_swap`, `stem_add` (or `More options -> Download -> As stems`). Explicit instrument nouns are reserved strictly for these post-generation rescue turns.
     - **`lyric_inpaint` (`>= 10s`, `10–18s` `NC42/NC92`):** Target full named sections or `10–18s` phrase windows in Back-to-Front descending timestamp order.
     - **3-Mode Outpainting (`NC92`):** `outpaint_prepend` (before `0:00`), `outpaint_insert` (between sections), `outpaint_extend` (for `> 28`-line poems up to `307s`).
5. **Step 4 — Native `48 kHz` Mastering (`Module 05`):**
   - Master approved `48 kHz` WAV (`SynthID`/`C2PA` preserved) via `karbalaei_studio_master` / `vocal_pure_master` (`-14 / -16 / -18 / -23 LUFS`, `-1.0 dBTP`).
