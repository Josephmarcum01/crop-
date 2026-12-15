HYDRO STUDIO ELITE v8.7 — GEMINI 3.5 FLASH-LITE / 3.8 FLASH / 4 HYDROGEN UPGRADE
================================================================================
New in v8.7:
- Removed all retired Gemini 2.x model IDs (gemini-2.5-flash, gemini-2.0-flash, gemini-2.5-pro) from both the Crop Diagnostics Vision selector and the AI Strain Researcher.
- Set Gemini 3.5 Flash-Lite (`gemini-3.5-flash-lite`) as the fast default with native JSON output (`responseMimeType: "application/json"`) and zero thinking budget for sub-2-second strain card lookups.
- Updated automatic fallback pool to `gemini-3.5-flash-lite` -> `gemini-3.8-flash` -> `gemini-4-hydrogen` (with `gemini-4-neon` selectable in Step 4).
- Bumped Service Worker cache to hydro-studio-elite-8-7.
