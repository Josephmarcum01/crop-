HYDRO STUDIO ELITE v7.9 — GEMINI THINKING TOKEN BUDGET & FREE-TIER FIX
======================================================================
New in v7.9:
- Fixed "Empty response returned from Gemini API" on Gemini 4 Hydrogen: raised maxOutputTokens from 1000 to 4096 and set thinkingLevel: "low" so internal reasoning tokens do not consume the entire output budget before the diagnosis text is emitted.
- Added automatic retry and explicit finishReason / blockReason / thoughtsTokenCount diagnostics if an empty response ever occurs.
- Set Gemini 4 Hydrogen (Free Tier) as the default model and added Gemini 3.8 Flash and Gemini 3.5 Flash-Lite free-tier fallbacks.
- Bumped Service Worker cache to hydro-studio-elite-7-9.
