// PolicyLens popup script
// Responsibilities:
// - Request latest analysis for the active tab
// - Render privacy score, trackers, fingerprinting, and AI summary

function getActiveTabId() {
  return new Promise((resolve) => {
    chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
      const [tab] = tabs;
      resolve(tab?.id ?? null);
    });
  });
}

function classifyRisk(score) {
  if (typeof score !== "number") return "unknown";
  if (score <= 3) return "high";
  if (score <= 6) return "medium";
  return "low";
}

function setMeterState(riskLevel, score) {
  const meter = document.getElementById("riskMeter");
  const scoreValue = document.getElementById("scoreValue");
  const label = meter.querySelector(".pl-meter-label");

  meter.classList.remove(
    "pl-meter--low",
    "pl-meter--medium",
    "pl-meter--high",
    "pl-meter--unknown"
  );

  const normalizedScore =
    typeof score === "number" && !Number.isNaN(score) ? score : null;
  scoreValue.textContent =
    normalizedScore !== null ? `${normalizedScore} / 10` : "– / 10";

  const risk = riskLevel || classifyRisk(normalizedScore);

  if (risk === "low") {
    meter.classList.add("pl-meter--low");
    label.textContent = "Privacy risk: Low";
  } else if (risk === "medium") {
    meter.classList.add("pl-meter--medium");
    label.textContent = "Privacy risk: Medium";
  } else if (risk === "high") {
    meter.classList.add("pl-meter--high");
    label.textContent = "Privacy risk: High";
  } else {
    label.textContent = "Privacy risk: Unknown";
  }
}

function renderList(elementId, items) {
  const el = document.getElementById(elementId);
  el.innerHTML = "";
  if (!items || items.length === 0) {
    const li = document.createElement("li");
    li.textContent = "No clear signals.";
    el.appendChild(li);
    return;
  }

  items.forEach((item) => {
    const li = document.createElement("li");
    li.textContent = typeof item === "string" ? item : item.label || String(item);
    el.appendChild(li);
  });
}

function renderAnalysis(analysis) {
  const domainEl = document.getElementById("domainValue");
  const lastUpdatedEl = document.getElementById("lastUpdated");
  const trackersCountEl = document.getElementById("trackersCount");
  const trackersListEl = document.getElementById("trackersList");
  const fpStatusEl = document.getElementById("fingerprintingStatus");
  const fpListEl = document.getElementById("fingerprintingList");
  const dataCollectedList = document.getElementById("dataCollectedList");
  const dataSharedList = document.getElementById("dataSharedList");
  const summaryText = document.getElementById("summaryText");
  const reasonsList = document.getElementById("reasonsList");

  domainEl.textContent = analysis.domain || "Unknown site";

  if (analysis.lastUpdated) {
    lastUpdatedEl.textContent = `Analyzed: ${analysis.lastUpdated}`;
  } else {
    lastUpdatedEl.textContent = "";
  }

  setMeterState(analysis.riskLevel, analysis.privacyScore);

  trackersCountEl.textContent =
    typeof analysis.trackersCount === "number"
      ? String(analysis.trackersCount)
      : "–";

  // Render trackers
  trackersListEl.innerHTML = "";
  const trackers = analysis.trackers || [];
  if (trackers.length === 0) {
    const li = document.createElement("li");
    li.textContent = "No known trackers detected yet.";
    trackersListEl.appendChild(li);
  } else {
    trackers.slice(0, 4).forEach((tracker) => {
      const li = document.createElement("li");
      if (typeof tracker === "string") {
        li.textContent = tracker;
      } else if (tracker.src) {
        li.textContent = tracker.src;
      } else {
        li.textContent = JSON.stringify(tracker);
      }
      trackersListEl.appendChild(li);
    });
    if (trackers.length > 4) {
      const li = document.createElement("li");
      li.textContent = `+${trackers.length - 4} more…`;
      trackersListEl.appendChild(li);
    }
  }

  // Fingerprinting
  const fp = analysis.fingerprinting || {};
  fpStatusEl.classList.remove(
    "pl-chip--ok",
    "pl-chip--warn",
    "pl-chip--danger",
    "pl-chip--muted"
  );

  if (fp.detected) {
    fpStatusEl.textContent = "Detected";
    fpStatusEl.classList.add("pl-chip--danger");
  } else if ((fp.hints || []).length > 0) {
    fpStatusEl.textContent = "Suspicious activity";
    fpStatusEl.classList.add("pl-chip--warn");
  } else {
    fpStatusEl.textContent = "Not detected";
    fpStatusEl.classList.add("pl-chip--ok");
  }

  fpListEl.innerHTML = "";
  const techniques = fp.techniques || fp.hints || [];
  if (techniques.length === 0) {
    const li = document.createElement("li");
    li.textContent = "No fingerprinting techniques observed yet.";
    fpListEl.appendChild(li);
  } else {
    techniques.forEach((t) => {
      const li = document.createElement("li");
      li.textContent = t;
      fpListEl.appendChild(li);
    });
  }

  // Data collected / shared
  renderList("dataCollectedList", analysis.dataCollected);
  renderList("dataSharedList", analysis.dataSharedWith);

  // Summary & reasons
  summaryText.textContent =
    analysis.summary ||
    "The backend has not yet provided a detailed AI summary for this site.";

  reasonsList.innerHTML = "";
  (analysis.reasons || []).forEach((r) => {
    const li = document.createElement("li");
    li.textContent = r;
    reasonsList.appendChild(li);
  });
}

async function loadAnalysis() {
  const tabId = await getActiveTabId();
  if (tabId === null) {
    return;
  }

  chrome.runtime.sendMessage(
    {
      type: "POLICYLENS_GET_ANALYSIS",
      tabId
    },
    (response) => {
      if (!response || response.error) {
        console.warn("PolicyLens error:", response?.error);
        document.getElementById("summaryText").textContent =
          "Could not reach the PolicyLens backend. Please check your connection or backend URL.";
        return;
      }
      renderAnalysis(response.data);
    }
  );
}

document.addEventListener("DOMContentLoaded", () => {
  loadAnalysis();

  const refreshButton = document.getElementById("refreshButton");
  refreshButton.addEventListener("click", () => {
    loadAnalysis();
  });

  // Listen for push updates from background when analysis finishes
  chrome.runtime.onMessage.addListener((message) => {
    if (message.type === "POLICYLENS_ANALYSIS_UPDATED") {
      getActiveTabId().then((tabId) => {
        if (tabId === message.tabId) {
          renderAnalysis(message.payload);
        }
      });
    }
  });
});

