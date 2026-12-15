HYDRO STUDIO ELITE v9.2 — FREE-TIER & PAID-TIER HYBRID STRAIN LOOKUP FIX
========================================================================
New in v9.2:
- Fixed "You exceeded your current quota" during Strain Lookup on Google AI Studio Free-Tier API keys:
  * Google AI Studio restricts Grounding with Google Search (`google_search` tool) to Paid-Tier billing accounts, returning a 429 quota error on Free-Tier keys.
  * Hydro Studio v9.2 now automatically detects when your key is on the Free Tier and immediately falls back to standard free-tier Gemini generation (`gemini-3.5-flash-lite` / `gemini-3.8-flash` / `gemini-4-hydrogen`) so cultivar lookups succeed at $0 with no billing account required, while Paid-Tier keys continue to use live Google Search Grounding.
- Bumped Service Worker cache to hydro-studio-elite-9-2.
