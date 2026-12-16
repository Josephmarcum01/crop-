HYDRO STUDIO ELITE v11.0 — MODULAR ES ARCHITECTURE
==================================================
Decomposed from the single-file monolith into clean, decoupled ES modules & stylesheets:

├── index.html                    # Clean semantic layout shell (no inline CSS or JS monolith)
├── styles/
│   ├── theme.css                 # Dark Botanical Command Center palette, layout & widgets
│   └── print.css                 # Letter landscape print & continuous grow summary
├── js/
│   ├── app.js                    # ES module entry point & global event bridge
│   ├── state/
│   │   ├── store.js              # Schema validation, localStorage persistence & tab-conflict guard
│   │   └── journal-db.js         # IndexedDB photo, video & equipment maintenance store
│   ├── engines/
│   │   ├── calculations.js       # 4-digit EC/µS/PPM converter, VPD/DLI, GH 3-part dosing & crop steering
│   │   └── diagnostics.js        # pH-lockout gatekeeper, 12-nutrient matrix & multi-photo Gemini Vision
│   ├── ui/
│   │   ├── command-hub.js        # Welcome Command Hub, collapsible sidebar, Records dropdown & Executive Ticker
│   │   ├── daily-sheet.js        # Fast Check-In (<60s), full measurement log & tent footprint map
│   │   └── strains-ui.js         # 58-cultivar Strain Encyclopedia & live web/AI cultivar lookup
│   └── reporting/
│       └── exporters.js          # Daily/History/Brief CSV, Full Master Backup & QA Integrity Suite
├── manifest.webmanifest
└── sw.js                         # Offline-first PWA cache covering all CSS & ES modules

DEPLOYMENT NOTE:
Because native browser ES modules (`<script type="module">`) enforce CORS rules, serve the folder over HTTP/HTTPS (e.g., GitHub Pages, VS Code Live Server, or `python3 -m http.server`) rather than opening `file://` directly.
