from __future__ import annotations

from typing import Any, Dict, List, Tuple


def normalize_tracker_list(raw_trackers: List[Any]) -> List[str]:
  """
  Normalizes tracker entries from the extension into human-readable labels.
  """
  labels: List[str] = []
  for item in raw_trackers:
    if isinstance(item, str):
      labels.append(item)
    elif isinstance(item, dict):
      src = item.get("src") or item.get("url") or ""
      if src:
        labels.append(src)
  return labels


def compute_score_adjustments(
  base_score: float,
  trackers: List[str],
  fingerprinting_detected: bool,
  fingerprinting_hints: List[str],
) -> Tuple[float, List[str], List[str]]:
  """
  Combines tracker count and fingerprinting into score adjustments and reasons.
  """
  score = base_score
  reasons: List[str] = []
  fp_techniques: List[str] = []

  tracker_count = len(trackers)

  if tracker_count >= 1:
    reasons.append(f"{tracker_count} trackers detected on this page.")
  if tracker_count > 5:
    score -= 1.0
  if tracker_count > 10:
    score -= 1.0

  if fingerprinting_detected or fingerprinting_hints:
    fp_techniques = list(fingerprinting_hints)
    score -= 1.5
    reasons.append("Possible browser fingerprinting behaviour detected.")

  score = max(1.0, min(10.0, score))
  return score, reasons, fp_techniques


def score_to_risk_level(score: float) -> str:
  if score <= 3:
    return "high"
  if score <= 6:
    return "medium"
  return "low"

