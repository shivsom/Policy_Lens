// PolicyLens background service worker (Manifest V3)
// Responsibilities:
// - Receive page signals from the content script
// - Call the backend /privacy-check API
// - Cache last result per tab
// - Serve results to the popup on demand

const DEFAULT_BACKEND_BASE_URL = "http://127.0.0.1:8000"; // TODO: replace with real FastAPI URL
const BACKEND_URL_KEY = "policylens_backend_url";

// In-memory per-session cache keyed by tabId
const tabAnalysisCache = new Map();

chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (!message || typeof message !== "object") {
    return;
  }

  if (message.type === "POLICYLENS_PAGE_SIGNALS") {
    const tabId = sender.tab?.id;
    if (typeof tabId !== "number") {
      return;
    }
    handlePageSignals(tabId, message.payload);
  }

  if (message.type === "POLICYLENS_GET_ANALYSIS") {
    const tabId = message.tabId;
    if (typeof tabId !== "number") {
      sendResponse({ error: "Invalid tab id" });
      return true;
    }

    const cached = tabAnalysisCache.get(tabId);
    if (cached) {
      sendResponse({ ok: true, data: cached });
      return true;
    }

    // No cached result yet; trigger a lightweight re-analysis flow
    chrome.tabs.get(tabId, (tab) => {
      if (chrome.runtime.lastError || !tab || !tab.url) {
        sendResponse({ error: "Could not access tab" });
        return;
      }
      const url = new URL(tab.url);
      const domain = url.hostname;
      requestBackendAnalysis(tabId, {
        url: tab.url,
        domain,
        trackers: [],
        trackersCount: 0,
        fingerprinting: { canvasElementsCount: 0, hints: [] }
      }).then((result) => {
        sendResponse({ ok: true, data: result });
      }).catch((err) => {
        sendResponse({ error: err?.message || "Backend request failed" });
      });
    });

    // indicate async response
    return true;
  }
});

chrome.tabs.onRemoved.addListener((tabId) => {
  tabAnalysisCache.delete(tabId);
});

async function handlePageSignals(tabId, payload) {
  try {
    const result = await requestBackendAnalysis(tabId, payload);
    // Optionally, could send a runtime message to update an open popup
    chrome.runtime.sendMessage({
      type: "POLICYLENS_ANALYSIS_UPDATED",
      tabId,
      payload: result
    });
  } catch (err) {
    console.warn("PolicyLens backend failed", err);
  }
}

async function requestBackendAnalysis(tabId, pageSignals) {
  const backendBaseUrl = await getBackendBaseUrl();

  const body = {
    domain: pageSignals.domain,
    url: pageSignals.url,
    trackers: pageSignals.trackers,
    trackersCount: pageSignals.trackersCount,
    fingerprinting: pageSignals.fingerprinting
  };

  const response = await fetch(`${backendBaseUrl}/privacy-check`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify(body)
  });

  if (!response.ok) {
    throw new Error(`Backend HTTP ${response.status}`);
  }

  const result = await response.json();

  // Normalized analysis object the popup expects
  const normalized = {
    domain: pageSignals.domain,
    url: pageSignals.url,
    privacyScore: result.privacy_score ?? null,
    riskLevel: result.risk_level ?? null,
    trackers: result.trackers ?? pageSignals.trackers ?? [],
    trackersCount:
      typeof result.trackers_count === "number"
        ? result.trackers_count
        : pageSignals.trackersCount ?? 0,
    fingerprinting: {
      detected: Boolean(result.fingerprinting ?? false),
      techniques: result.fingerprinting_techniques ?? [],
      hints: pageSignals.fingerprinting?.hints ?? []
    },
    summary: result.summary ?? null,
    dataCollected: result.data_collected ?? [],
    dataSharedWith: result.data_shared_with ?? [],
    reasons: result.reasons ?? [],
    lastUpdated: result.analysis_timestamp ?? null
  };

  tabAnalysisCache.set(tabId, normalized);
  return normalized;
}

function getBackendBaseUrl() {
  return new Promise((resolve) => {
    try {
      chrome.storage.sync.get([BACKEND_URL_KEY], (result) => {
        const stored = result[BACKEND_URL_KEY];
        if (stored && typeof stored === "string" && stored.trim()) {
          resolve(stored.trim());
        } else {
          resolve(DEFAULT_BACKEND_BASE_URL);
        }
      });
    } catch {
      resolve(DEFAULT_BACKEND_BASE_URL);
    }
  });
}


