HYDRO STUDIO ELITE v7.8 — ANDROID GALLERY / FILE PICKER BYPASS FIX
=================================================================
New in v7.8:
- Replaced hidden <label> file inputs with explicit <button> triggers and `accept="*/*"` on "Browse / Upload Photo" and "Browse / Upload Video" so Android Chrome / PWA opens the Android File & Gallery Picker directly instead of forcing the Camera intent.
- Added filename extension fallback validation (.jpg, .png, .webp, .mp4, .mov, .webm) for Android file managers that omit MIME headers.
- Bumped Service Worker cache to hydro-studio-elite-7-8.
