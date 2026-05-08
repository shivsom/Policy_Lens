from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from typing import Optional

import httpx
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from . import ai_analyzer, policy_extractor, policy_finder, tracker_analyzer
from .database import PolicyAnalysis, get_db, init_db
from .schemas import PrivacyCheckRequest, PrivacyCheckResponse


app = FastAPI(
  title="PolicyLens Backend",
  description="Backend API for the PolicyLens AI Privacy Guardian browser extension.",
  version="0.1.0",
)


app.add_middleware(
  CORSMiddleware,
  allow_origins=["*"],
  allow_credentials=True,
  allow_methods=["*"],
  allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
  init_db()


def _root_domain(domain: str) -> str:
  parts = domain.lower().split(".")
  if len(parts) <= 2:
    return domain.lower()
  return ".".join(parts[-2:])


def _hash_text(text: str) -> str:
  return hashlib.sha256(text.encode("utf-8")).hexdigest()


async def _analyze_domain(
  payload: PrivacyCheckRequest,
  db: Session,
  http_client: httpx.AsyncClient,
) -> PolicyAnalysis:
  root = _root_domain(payload.domain)

  existing: Optional[PolicyAnalysis] = (
    db.query(PolicyAnalysis)
    .filter(PolicyAnalysis.root_domain == root)
    .order_by(PolicyAnalysis.analysis_timestamp.desc())
    .first()
  )

  policy_url: Optional[str] = existing.policy_url if existing else None
  policy_text: Optional[str] = None
  policy_hash: Optional[str] = None

  if not policy_url:
    policy_url = await policy_finder.discover_policy_url(str(payload.url), http_client)

  if policy_url:
    policy_text = await policy_extractor.fetch_and_extract_policy_text(
      policy_url, http_client
    )
    if policy_text:
      policy_hash = _hash_text(policy_text)

  # If we have existing data and hash did not change, reuse AI analysis and score
  if (
    existing
    and policy_hash
    and existing.policy_hash
    and existing.policy_hash == policy_hash
  ):
    existing.analysis_timestamp = datetime.now(timezone.utc)

    # Update runtime-only signals (trackers & fingerprinting) but keep previous AI reasoning
    normalized_trackers = tracker_analyzer.normalize_tracker_list(payload.trackers)
    existing.trackers = normalized_trackers
    existing.trackers_count = (
      payload.trackersCount or len(normalized_trackers)
    )

    fingerprinting_detected = bool(
      payload.fingerprinting.canvasElementsCount > 0
      or payload.fingerprinting.hints
    )
    _, extra_reasons, fp_techniques = tracker_analyzer.compute_score_adjustments(
      existing.privacy_score or 5.0,
      normalized_trackers,
      fingerprinting_detected,
      payload.fingerprinting.hints,
    )
    if extra_reasons:
      existing.reasons = (existing.reasons or []) + extra_reasons
    existing.fingerprinting_detected = fingerprinting_detected
    existing.fingerprinting_techniques = fp_techniques

    db.add(existing)
    db.commit()
    db.refresh(existing)
    return existing

  # No cache or changed policy: run AI analysis
  ai_result = ai_analyzer.analyze_policy(policy_text or "")

  normalized_trackers = tracker_analyzer.normalize_tracker_list(payload.trackers)
  fingerprinting_detected = bool(
    payload.fingerprinting.canvasElementsCount > 0
    or payload.fingerprinting.hints
  )

  combined_score, tracker_reasons, fp_techniques = tracker_analyzer.compute_score_adjustments(
    base_score=ai_result["base_privacy_score"],
    trackers=normalized_trackers,
    fingerprinting_detected=fingerprinting_detected,
    fingerprinting_hints=payload.fingerprinting.hints,
  )

  all_reasons = ai_result["reasons"] + tracker_reasons
  risk_level = tracker_analyzer.score_to_risk_level(combined_score)

  if existing is None:
    record = PolicyAnalysis(
      domain=payload.domain.lower(),
      root_domain=root,
      policy_url=policy_url,
      policy_hash=policy_hash,
      privacy_score=combined_score,
      risk_level=risk_level,
      trackers=normalized_trackers,
      trackers_count=payload.trackersCount or len(normalized_trackers),
      fingerprinting_detected=fingerprinting_detected,
      fingerprinting_techniques=fp_techniques,
      data_collected=ai_result["data_collected"],
      data_shared_with=ai_result["data_shared_with"],
      reasons=all_reasons,
      summary=ai_result["summary"],
      analysis_timestamp=datetime.now(timezone.utc),
    )
    db.add(record)
  else:
    existing.domain = payload.domain.lower()
    existing.policy_url = policy_url
    existing.policy_hash = policy_hash
    existing.privacy_score = combined_score
    existing.risk_level = risk_level
    existing.trackers = normalized_trackers
    existing.trackers_count = payload.trackersCount or len(normalized_trackers)
    existing.fingerprinting_detected = fingerprinting_detected
    existing.fingerprinting_techniques = fp_techniques
    existing.data_collected = ai_result["data_collected"]
    existing.data_shared_with = ai_result["data_shared_with"]
    existing.reasons = all_reasons
    existing.summary = ai_result["summary"]
    existing.analysis_timestamp = datetime.now(timezone.utc)
    db.add(existing)
    record = existing

  db.commit()
  db.refresh(record)
  return record


@app.post("/privacy-check", response_model=PrivacyCheckResponse)
async def privacy_check(
  payload: PrivacyCheckRequest,
  db: Session = Depends(get_db),
) -> PrivacyCheckResponse:
  try:
    async with httpx.AsyncClient() as client:
      record = await _analyze_domain(payload, db, client)
  except Exception as exc:
    raise HTTPException(status_code=500, detail=str(exc)) from exc

  return PrivacyCheckResponse(
    domain=record.domain,
    url=str(payload.url),
    privacy_score=record.privacy_score or 5.0,
    risk_level=record.risk_level or tracker_analyzer.score_to_risk_level(
      record.privacy_score or 5.0
    ),
    trackers=record.trackers or [],
    trackers_count=record.trackers_count or 0,
    fingerprinting=bool(record.fingerprinting_detected),
    fingerprinting_techniques=record.fingerprinting_techniques or [],
    data_collected=record.data_collected or [],
    data_shared_with=record.data_shared_with or [],
    reasons=record.reasons or [],
    summary=record.summary,
    analysis_timestamp=record.analysis_timestamp,
  )


@app.get("/health")
async def health() -> dict:
  return {"status": "ok"}

