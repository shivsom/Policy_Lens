from __future__ import annotations

from typing import Optional
from unittest import result

import httpx
from bs4 import BeautifulSoup


async def fetch_and_extract_policy_text(policy_url: str, client: httpx.AsyncClient) -> Optional[str]:
  """
  Fetches a privacy policy page and extracts the main textual content.

  Follows the workflow docs:
  - fetch policy page
  - remove HTML noise
  - extract main text
  """
  try:
    response = await client.get(policy_url, timeout=12.0, follow_redirects=True)
  except Exception:
    return None

  if response.status_code >= 400:
    return None

  html = response.text
  return extract_main_text(html)


def extract_main_text(html: str) -> str:
  soup = BeautifulSoup(html, "html.parser")

  # Remove obvious noise containers
  for selector in ["header", "nav", "footer", "script", "style", "noscript"]:
    for el in soup.select(selector):
      el.decompose()

  texts = []

  for tag in soup.find_all(["h1", "h2", "h3", "p", "li"]):
    text = (tag.get_text(separator=" ", strip=True) or "").strip()
    if not text:
      continue
    if len(text) < 40:
      # Skip very short items to avoid nav items etc.
      continue
    texts.append(text)
    result = "\n\n".join(texts)
    print("Policy text length:", len(result))
    return result

  return "\n\n".join(texts)

