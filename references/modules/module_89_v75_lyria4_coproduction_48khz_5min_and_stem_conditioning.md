# Module 89 (`V75.0–V76.0 OMNI-ARCHITECT`): Live-Verified Google DeepMind `Lyria 4` (`lyria-4`) Co-Production, Arabic-First Zero-Inversion Prompting, Dual `v1beta` APIs (`Interactions` & `generateContent`), `48 kHz` WAV, `5-Minute` Song Plan & Single-Stem Surgery (`NC89–NC100`)

## 1. Live-Verified `Lyria 4` Model Catalog & Capabilities (`music-generation` & `lyria-prompt-guide`)

| Model ID | Inputs | Duration Window | Native Output | Editing & State | Flat Pricing |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`lyria-4`** (Default) | Text + `1` instrumental audio clip (`WAV/MP3`, `3s–307s`) | `~45s` to `5:00` (`307s`) | `48 kHz` stereo MP3 (`192 kbps`) or `16-bit PCM WAV` | Multi-turn inpaint, outpaint (`prepend/insert/extend`) & `1`-stem/turn surgery | **`$0.10` / request** (Paid Tier only; `$0.10` per edit turn) |
| **`lyria-3.5`** | Text + up to `10` images | Up to `~3:00` | `44.1 kHz` MP3 or WAV | Single-turn only (no `thought_signature`) | `$0.08` / song |
| **`lyria-3-clip-preview`** | Text + image | `30s` fixed | `44.1 kHz` MP3 | Single-turn only | `$0.04` / clip |
| **`lyria-realtime-exp`** | Live WebSocket (`BidiGenerateMusic` / `live.music.connect`) | **Shut down 2026-12-15** | Fails with no auto-rerouting | Permanently retired | N/A |

## 2. Core Prompting, Orthography & Structure Laws (`NC89, NC95, NC96, NC99, NC100`)

1. **Arabic-First Prompt Language Adaptation (`NC95`):**
   - Official Google AI Studio `Non-English vocals` guidance explicitly states: *"Lyria 4 and Lyria 3.5 generate lyrics in the language of your prompt and adapt vocal style and pronunciation to match... Tip: Write your prompt in the language you want for the lyrics."*
   - `build_lyria4_arabic_positive_prompts` authors `Sound` prompts predominantly in eloquent Arabic musical terminology (retaining only canonical markers `a cappella`, `Male Baritone`, `BPM`, and `Structure: [Intro] -> ...`) so `Lyria 4` activates Arabic pharyngeal/interdental Makharij rather than English singing priors.
2. **Zero Forbidden-Instrument Keywords in Prompts & JSON (`NC1 + NC39 + NC96`):**
   - `lyria-4` has **no `negative_prompt` parameter**, and neither official doc uses `"no piano, no guitar, no drum kit"` lists during initial generation; listing recognized `Lyria` instrument keywords injects them into the model's attention window.
   - All initial `Sound` prompts, `Step-0` bootstrap JSON, and `Stage-1` Poem Production JSON contain **`0` forbidden instrument keywords** (`BANNED_LYRIA_INSTRUMENT_KEYWORDS`), occupying all 5 spectral bands (`40 Hz – 16 kHz`) exclusively with positive human vocal `a cappella` and muffled bare-chest latm descriptions. Explicit `"Remove ..."` verbs are reserved strictly for post-generation **Single-Stem Edit** turns (`NC91`), and `"Instrumental only, no vocals"` is reserved for silent instrumental cues.
3. **Canonical Section Tags & Parentheses Semantics (`NC89 + NC99 + NC100`):**
   - Full `2–3` stanza poems (`<= 28` lines, `~04:20–04:50`) compile into one unified non-truncated Song Plan across `primary_compose_ready`, `secondary_json_ready`, and `gemini_api_v1beta_ready` with **zero duplicated `Step 0` JSON** and **zero leaked `Lyria 3.5` strings** (`NC100`).
   - Only recognized section tags (`[Intro]`, `[Chorus]`, `[Verse 1..N]`, `[Bridge]`, `[Outro]`) are emitted — never invented `[Bridge 2]`; `[Bridge]` is reserved for the pre-finale weeping breakdown (`NC72 + NC99`).
   - In `lyria-prompt-guide`, `(...)` parentheses denote **backing-vocal echoes or ad-libs** (e.g., `We keep moving on (moving on)`), confirming why full unison `[Chorus]` lines must use **zero outer `(...)` parentheses** (`NC63-B`).
   - Short `0-BPM` Nai (Abudhiyah, Darmi, Mimar, Zuhayri) and Ibtihalat enforce a **`>= 48s` duration floor** (`6s` closed-mouth Wannah breath intro + solo Rubato verse + `10s` closed-mouth hum decay) so `Lyria 4`'s `~45s` minimum song length never triggers improvised tail padding (`NC89`).

## 3. Dual `Gemini API v1beta` Contracts, Guide Stems & Block Diagnostics (`NC90–NC94, NC97, NC98`)

- **Mandatory Client Config & Unsupported Parameters (`NC94`):**
  - Pin `api_version="v1beta"` and `timeout=300_000` (`300s`).
  - Never pass `system_instruction`, `image` inputs, `audio/l16`, `thinking_config` (`thinking_level`, `thinking_budget`, `thinking_summaries`), `tools`, `google_search`, `Batch API`, `Context caching`, or `Flex/Priority` on `lyria-4`. Streaming (`stream=True` / `streamGenerateContent`) buffers until generation completes.
- **Contract A — `Interactions API` (`NC97`):**
  - `POST https://generativelanguage.googleapis.com/v1beta/interactions` with required header **`Api-Revision: 2026-05-20`**, `store: true`, and `response_format: {"type": "audio", "mime_type": "audio/wav"}` (`48 kHz 16-bit PCM WAV`).
  - Iterate over `interaction.steps` (`step.type == "model_output"`) to read all interleaved `text` (Song Plan + Lyrics) and `audio` blocks (`interaction.output_audio` / `output_text` return only the final block).
  - Chain multi-turn edits via `previous_interaction_id`. Stored interactions persist **55 days**, EXCEPT chains referencing `Files API` URIs which expire after **48 hours** — pass **inline base64 audio `data`** for full 55-day editability.
- **Contract B — `generateContent` (`NC98`):**
  - `POST https://generativelanguage.googleapis.com/v1beta/models/lyria-4:generateContent`.
  - Request `48 kHz WAV` via REST `generationConfig: {"responseModalities": ["AUDIO", "TEXT"], "responseFormat": {"audio": {"mimeType": "AUDIO_WAV"}}}` (REST-only override; Python SDK `part.inline_data.data` returns raw `bytes`, REST returns base64).
  - Chain multi-turn edits by forwarding the signed audio `Part` carrying **`Part.thought_signature`** (`thoughtSignature`, up to `~5 MB` for 5-minute tracks, no 48h expiry).
- **`0-Credit` `48 kHz` Instrumental Guide Stems & Dual Block Diagnostics (`NC90, NC91, NC92, NC94`):**
  - Raw API audio uploads accept **one purely instrumental `WAV` or `MP3` (`3s–307s`)**; any singing, speech, or humming triggers `400 "prohibited_content"` (`Interactions API`) or `HTTP 200 prompt_feedback.block_reason == "PROHIBITED_CONTENT"` (`generateContent`). `--export-lyria4-guide-stem` synthesizes a `0-credit` `48 kHz` vocal-free `24-EDO Maqam + Bare-Chest Latm` WAV safe on both Flow Music UI and Gemini API.
  - `--diagnose-lyria-response` (`diagnose_lyria_api_response`) handles lowercase `Interactions API` block codes (`prohibited_content`, `recitation`, `safety`, `blocklist`, `content_blocked`) and uppercase `generateContent` `block_reason` / `candidates[].finish_reason` (`RECITATION`, `PROHIBITED_CONTENT`, `SAFETY` — `$0.00` charge on blocked calls), while recognizing `total_output_tokens == 0` as normal flat-rate billing (`$0.10`).
  - Single-stem edits (`stem_remove`, `stem_isolate`, `stem_swap`, `stem_add` — `1` stem/turn), Back-to-Front `>= 10s` (`10–18s`) `lyric_inpaint`, and `outpaint_prepend / insert / extend` preserve `48 kHz` WAV + `SynthID` + `C2PA` provenance through `karbalaei_studio_master`.
