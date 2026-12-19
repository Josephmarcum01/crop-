/**
 * Hydro Studio 107 — Unified Telemetry Engine
 * Single source of truth for PHC-493, AC Infinity Controller 79, and future sensors.
 */

const DEFAULT_CONFIG = {
  url: "http://localhost:8765/latest",
  pollIntervalMs: 5000,
  defaultStaleSec: 180,
  autoRefreshCooldownMs: 60000,
  requestTimeoutMs: 4000,
};

// Physically plausible bounds — flags disconnected probes or corrupt packets
const BOUNDS = {
  resPh:      { min: 0.0, max: 14.0 },
  resEc:      { min: 0.0, max: 10.0 },
  waterTempF: { min: 32.0, max: 120.0 },
  airTempF:   { min: 32.0, max: 130.0 },
  lungTempF:  { min: 32.0, max: 130.0 },
  rhPct:      { min: 0.0, max: 100.0 },
  vpdKpa:     { min: 0.0, max: 5.0 },
};

function sanitizeNumber(value, key) {
  if (value === null || value === undefined || value === "") return null;
  const num = Number(value);
  if (!Number.isFinite(num)) return null;
  const range = BOUNDS[key];
  if (range && (num < range.min || num > range.max)) return null;
  return num;
}

function evaluateSourceStatus(src, staleSec, nowEpoch) {
  if (!src || src.mode === "offline") return "offline";
  const lastEpoch = Number(src.lastUpdatedEpoch);
  const ageSec = Number.isFinite(lastEpoch) ? Math.max(0, nowEpoch - lastEpoch) : Infinity;

  if (ageSec > staleSec) return "stale";
  if (src.mode === "cached") return "cached";
  return "live";
}

export function createTelemetryStore(userConfig = {}) {
  const cfg = { ...DEFAULT_CONFIG, ...userConfig };
  const listeners = new Set();

  let state = {
    connected: false,
    lastFetchOk: null,
    lastFetchAttempt: null,
    lastError: null,
    staleAfterSeconds: cfg.defaultStaleSec,
    readings: {
      resPh: null,
      resEc: null,
      waterTempF: null,
      airTempF: null,
      lungTempF: null,
      rhPct: null,
      vpdKpa: null,
    },
    status: {
      phc: "offline",
      aci: "offline",
    },
    meta: {
      phc: null,
      aci: null,
      raw: null,
    },
  };

  let timerId = null;
  let inFlight = false;
  let lastAutoRefreshMs = 0;

  function notify() {
    for (const fn of listeners) {
      try {
        fn(state);
      } catch (err) {
        console.error("[TelemetryStore] Listener error:", err);
      }
    }
  }

  function normalizePayload(raw) {
    const r = raw?.readings || {};
    const staleSec = Number(raw?.staleAfterSeconds) || cfg.defaultStaleSec;
    const nowEpoch = Math.floor(Date.now() / 1000);

    const lungRaw = r.lungTempF ?? raw?.aci?.lungTempF ?? null;

    return {
      connected: true,
      lastFetchOk: Date.now(),
      lastFetchAttempt: Date.now(),
      lastError: null,
      staleAfterSeconds: staleSec,
      readings: {
        resPh:      sanitizeNumber(r.resPh, "resPh"),
        resEc:      sanitizeNumber(r.resEc, "resEc"),
        waterTempF: sanitizeNumber(r.waterTempF, "waterTempF"),
        airTempF:   sanitizeNumber(r.airTempF, "airTempF"),
        lungTempF:  sanitizeNumber(lungRaw, "lungTempF"),
        rhPct:      sanitizeNumber(r.rhPct, "rhPct"),
        vpdKpa:     sanitizeNumber(r.vpdKpa, "vpdKpa"),
      },
      status: {
        phc: evaluateSourceStatus(raw?.phc, staleSec, nowEpoch),
        aci: evaluateSourceStatus(raw?.aci, staleSec, nowEpoch),
      },
      meta: {
        phc: raw?.phc || null,
        aci: raw?.aci || null,
        raw,
      },
    };
  }

  async function fetchOnce(forceRefresh = false) {
    if (inFlight) return state;
    inFlight = true;
    state.lastFetchAttempt = Date.now();

    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), cfg.requestTimeoutMs);
    const url = forceRefresh ? `${cfg.url}?refresh=1` : cfg.url;

    try {
      const res = await fetch(url, {
        cache: "no-store",
        signal: controller.signal,
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const json = await res.json();
      state = normalizePayload(json);
      notify();

      // Auto-recover if either controller is stale/offline (with cooldown)
      const needsRefresh =
        state.status.phc === "stale" ||
        state.status.phc === "offline" ||
        state.status.aci === "stale" ||
        state.status.aci === "offline";

      const now = Date.now();
      if (!forceRefresh && needsRefresh && now - lastAutoRefreshMs > cfg.autoRefreshCooldownMs) {
        lastAutoRefreshMs = now;
        // Fire one background refresh without blocking current render
        fetch(`${cfg.url}?refresh=1`, { cache: "no-store" }).catch(() => {});
      }
    } catch (err) {
      state = {
        ...state,
        connected: false,
        lastError: err.name === "AbortError" ? "Bridge timeout" : err.message,
        status: { phc: "offline", aci: "offline" },
      };
      notify();
    } finally {
      clearTimeout(timeoutId);
      inFlight = false;
    }

    return state;
  }

  return {
    /** Subscribe a UI renderer. Immediately called with current state. */
    subscribe(fn) {
      listeners.add(fn);
      fn(state);
      return () => listeners.delete(fn);
    },

    /** Read the latest normalized state synchronously. */
    getState() {
      return state;
    },

    /** Manually trigger an immediate fetch (optionally forcing a bridge refresh). */
    refresh(force = true) {
      return fetchOnce(force);
    },

    /** Start the background polling loop. Safe to call multiple times. */
    start() {
      if (timerId) return;
      fetchOnce(false);
      timerId = setInterval(() => fetchOnce(false), cfg.pollIntervalMs);
    },

    /** Stop polling (useful for tests or cleanup). */
    stop() {
      if (timerId) {
        clearInterval(timerId);
        timerId = null;
      }
    },
  };
}

// Export a ready-to-use singleton for the dashboard
export const TelemetryStore = createTelemetryStore();
