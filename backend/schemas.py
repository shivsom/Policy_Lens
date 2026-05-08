from datetime import datetime
from typing import Any, List, Optional

from pydantic import BaseModel, Field, HttpUrl


class FingerprintingSignals(BaseModel):
  canvasElementsCount: int = 0
  hints: List[str] = Field(default_factory=list)


class PrivacyCheckRequest(BaseModel):
  domain: str
  url: HttpUrl
  trackers: List[Any] = Field(default_factory=list)
  trackersCount: int = 0
  fingerprinting: FingerprintingSignals = Field(default_factory=FingerprintingSignals)


class PrivacyCheckResponse(BaseModel):
  domain: str
  url: HttpUrl

  privacy_score: float
  risk_level: str

  trackers: List[Any] = Field(default_factory=list)
  trackers_count: int = 0

  fingerprinting: bool = False
  fingerprinting_techniques: List[str] = Field(default_factory=list)

  data_collected: List[str] = Field(default_factory=list)
  data_shared_with: List[str] = Field(default_factory=list)

  reasons: List[str] = Field(default_factory=list)
  summary: Optional[str] = None

  analysis_timestamp: datetime

