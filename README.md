# Hydro Studio GitHub Update Pack (v3)

## What's New in v3
- **Independent sensor health & stale-data detection:** PHC-493 (`phc`) and AC Infinity (`aci`) now each track their own `mode`, `lastUpdated`, `lastUpdatedEpoch`, and `lastError`. The Command HUD displays separate status dots and dims any sensor group whose readings are older than 3 minutes.
- **AC Infinity token caching:** Logs in once and reuses the session token, only re-authenticating if the API rejects or expires it.
- **Graceful startup:** If `devices.json` or the PHC-493 entry is missing, the bridge logs the error and continues polling AC Infinity instead of crashing.

## Included Files
- `command-hud.html` — Sticky **Cultivation Command Center** HUD docked above an 8-slot favorites bar with per-sensor live/stale/offline indicators.
- `phc493_bridge1.py` — Unified PHC-493 + AC Infinity Controller 79 bridge (v2 protocol).
- `start_hydro_bridge.bat` — Windows auto-restart launcher.
- `hydro_bridge_hidden.vbs` — Silent background wrapper for `shell:startup`.
