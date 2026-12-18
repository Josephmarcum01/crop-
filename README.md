# Hydro Studio GitHub Update Pack

## Included Files
- `command-hud.html` — Standalone Cultivation Command Ticker & Tent Overview HUD (Water: pH, EC, Temp | Tent: PPFD, Temp, Humidity, VPD). Reads live JSON from `http://localhost:8765/latest`.
- `phc493_bridge1.py` — Unified Python bridge polling both the Gain Express PHC-493 (TinyTuya) and AC Infinity Controller 79 (Cloud API).
- `start_hydro_bridge.bat` — Windows auto-restart launcher for `phc493_bridge1.py`.
- `hydro_bridge_hidden.vbs` — Silent background wrapper for your Windows Startup folder (`shell:startup`).

## Upload to GitHub
1. Extract this ZIP file.
2. Go to your **Hydro Studio** repository on github.com.
3. Click **Add file → Upload files**.
4. Drag and drop `command-hud.html` (and any bridge files you want backed up).
   *Note: Do NOT upload `devices.json` to a public repo since it contains your Tuya `local_key`.*
5. Click **Commit changes**.
