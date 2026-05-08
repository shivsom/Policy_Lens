// PolicyLens content script
// Responsibilities:
// - Detect current domain
// - Perform lightweight tracker/fingerprinting heuristics
// - Send data to the background script for analysis

const PolicyLensContent = (() => {
  const KNOWN_TRACKER_KEYWORDS = [
    "google-analytics",
    "analytics.js",
    "gtag/js",
    "ga.js",
    "googletagmanager",
    "meta.com",
    "facebook.net",
    "fbq(",
    "adsystem",
    "doubleclick",
    "adservice",
    "pixel.js",
    "hotjar",
    "segment",
    "amplitude",
    "mixpanel"
  ];

  function getDomain() {
    try {
      const { hostname } = window.location;
      // normalize to root domain where possible
      const parts = hostname.split(".");
      if (parts.length > 2) {
        return parts.slice(-2).join(".");
      }
      return hostname;
    } catch {
      return null;
    }
  }

  function detectScriptTrackers() {
    const scripts = Array.from(document.querySelectorAll("script[src]"));
    return scripts.map((script) => {
      const src = script.getAttribute("src") || "";
      const lowerSrc = src.toLowerCase();
      const matchedKeywords = KNOWN_TRACKER_KEYWORDS.filter((kw) =>
        lowerSrc.includes(kw)
      );
      return {
        src,
        matchedKeywords
      };
    }).filter((entry) => entry.matchedKeywords.length > 0);
  }

  function detectFingerprintingHeuristics() {
    const hints = [];

    // Simple canvas usage heuristic
    const canvasElements = document.querySelectorAll("canvas");
    if (canvasElements.length > 0) {
      hints.push("canvas-elements-present");
    }

    // WebGL extensions heuristic
    try {
      const canvas = document.createElement("canvas");
      const gl =
        canvas.getContext("webgl") || canvas.getContext("experimental-webgl");
      if (gl && typeof gl.getSupportedExtensions === "function") {
        const extensions = gl.getSupportedExtensions() || [];
        if (extensions.length > 0) {
          hints.push("webgl-extensions-query");
        }
      }
    } catch {
      // ignore
    }

    return {
      canvasElementsCount: canvasElements.length,
      hints
    };
  }

  function collectPageSignals() {
    const domain = getDomain();
    if (!domain) {
      return null;
    }

    const trackers = detectScriptTrackers();
    const fingerprinting = detectFingerprintingHeuristics();

    return {
      url: window.location.href,
      domain,
      trackers,
      trackersCount: trackers.length,
      fingerprinting
    };
  }

  function sendSignalsToBackground() {
    const payload = collectPageSignals();
    if (!payload) return;

    chrome.runtime.sendMessage({
      type: "POLICYLENS_PAGE_SIGNALS",
      payload
    });
  }

  // Run once on load
  if (document.readyState === "complete" || document.readyState === "interactive") {
    sendSignalsToBackground();
  } else {
    window.addEventListener("DOMContentLoaded", sendSignalsToBackground);
  }

  // Expose for potential future debugging
  return {
    collectPageSignals
  };
})();

