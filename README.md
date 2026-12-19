# Hydro Studio GitHub Update Pack (v3.1)

## Included Files
- `hud_embed_snippet.html` — Sticky **Cultivation Command Center** bottom HUD snippet designed to be pasted right before `</body>` in your `index.html` (pulls live `local-http-v2` telemetry from `localhost:8765`, separate `phc` and `aci` status badges, 180s stale threshold).
- `command-hud.html` — Standalone preview of the sticky **Cultivation Command Center** HUD.
- `phc493_bridge1.py` — Unified PHC-493 + AC Infinity Controller 79 bridge (`local-http-v2`).
- `start_hydro_bridge.bat` — Windows auto-restart launcher.
- `hydro_bridge_hidden.vbs` — Silent background wrapper for `shell:startup`.
