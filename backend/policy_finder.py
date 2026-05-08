from __future__ import annotations

from typing import Optional, Dict
from urllib.parse import urljoin, urlparse

import httpx
import re
from bs4 import BeautifulSoup


# ---------- Cache ----------
POLICY_CACHE: Dict[str, str] = {}


# ---------- Headers ----------
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0 Safari/537.36"
    )
}


# ---------- Known large websites ----------
KNOWN_POLICIES = {
  "facebook.com": "https://www.facebook.com/privacy/policy/",
  "instagram.com": "https://privacycenter.instagram.com/policy",
  "google.com": "https://policies.google.com/privacy",
  "youtube.com": "https://policies.google.com/privacy",
  "twitter.com": "https://twitter.com/en/privacy",
  "x.com": "https://twitter.com/en/privacy",
  "amazon.com": "https://www.amazon.com/gp/help/customer/display.html?nodeId=GX7NJQ4ZB8MHFRNJ",
  "apple.com": "https://www.apple.com/legal/privacy/",
  "microsoft.com": "https://www.microsoft.com/en-us/privacy/privacystatement",
  "linkedin.com": "https://www.linkedin.com/legal/privacy-policy",
  "netflix.com": "https://help.netflix.com/legal/privacy",
  "tiktok.com": "https://www.tiktok.com/legal/privacy-policy",
  "reddit.com": "https://www.redditinc.com/policies/privacy-policy",
  "wikipedia.org": "https://foundation.wikimedia.org/wiki/Policy:Privacy_policy",
  "yahoo.com": "https://legal.yahoo.com/us/en/yahoo/privacy/index.html",
  "bing.com": "https://privacy.microsoft.com/en-us/privacystatement",
  "ebay.com": "https://www.ebay.com/help/policies/member-behaviour-policies/user-privacy-notice-privacy-policy?id=4260",
  "pinterest.com": "https://policy.pinterest.com/en/privacy-policy",
  "spotify.com": "https://www.spotify.com/us/legal/privacy-policy/",
  "discord.com": "https://discord.com/privacy",
  "twitch.tv": "https://www.twitch.tv/p/legal/privacy-policy/",
  "paypal.com": "https://www.paypal.com/us/legalhub/privacy-full",
  "aliexpress.com": "https://sale.aliexpress.com/__pc/privacy_policy.htm",
  "aliexpress.us": "https://sale.aliexpress.com/__pc/privacy_policy.htm",
  "nytimes.com": "https://www.nytimes.com/privacy",
  "cnn.com": "https://www.cnn.com/privacy",
  "bbc.co.uk": "https://www.bbc.co.uk/usingthebbc/your-data-matters/",
  "theguardian.com": "https://www.theguardian.com/help/privacy-policy",
  "walmart.com": "https://www.walmart.com/help/privacy",
  "target.com": "https://www.target.com/c/privacy-policy/-/N-4sr7l",
  "etsy.com": "https://www.etsy.com/legal/privacy/",
  "shopify.com": "https://www.shopify.com/legal/privacy",
  "zoom.us": "https://zoom.us/privacy",
  "whatsapp.com": "https://www.whatsapp.com/legal/privacy-policy",
  "telegram.org": "https://telegram.org/privacy",
  "snapchat.com": "https://values.snap.com/privacy/privacy-policy",
  "uber.com": "https://www.uber.com/legal/en/document/?name=privacy-notice&country=united-states&lang=en",
  "lyft.com": "https://www.lyft.com/privacy",
  "airbnb.com": "https://www.airbnb.com/help/article/2908",
  "booking.com": "https://www.booking.com/content/privacy.html",
  "indeed.com": "https://www.indeed.com/legal/privacy",
  "glassdoor.com": "https://www.glassdoor.com/about/privacy.htm",
  "stackoverflow.com": "https://stackoverflow.com/legal/privacy-policy",
  "github.com": "https://docs.github.com/en/site-policy/privacy-policies/github-privacy-statement",
  "gitlab.com": "https://about.gitlab.com/privacy/",
  "adobe.com": "https://www.adobe.com/privacy/policy.html",
  "canva.com": "https://www.canva.com/policies/privacy-policy/",
  "dropbox.com": "https://www.dropbox.com/privacy",
  "mega.nz": "https://mega.io/privacy",
  "icloud.com": "https://www.apple.com/legal/privacy/",
  "outlook.com": "https://privacy.microsoft.com/en-us/privacystatement",
  "hotmail.com": "https://privacy.microsoft.com/en-us/privacystatement",
  "aol.com": "https://legal.aol.com/privacy/",
  "baidu.com": "https://www.baidu.com/duty/privacy.html",
  "yandex.com": "https://yandex.com/legal/confidential/",
  "naver.com": "https://policy.naver.com/policy/privacy_en.html",
  "weibo.com": "https://weibo.com/privacy",
  "vk.com": "https://vk.com/privacy",
  "ok.ru": "https://ok.ru/privacy",
  "quora.com": "https://www.quora.com/about/privacy",
  "medium.com": "https://policy.medium.com/medium-privacy-policy-f03bf92035c9",
  "tumblr.com": "https://www.tumblr.com/policy/en/privacy",
  "flickr.com": "https://www.flickr.com/help/privacy",
  "imdb.com": "https://www.imdb.com/privacy",
  "rottentomatoes.com": "https://www.rottentomatoes.com/policies/privacy-policy",
  "hulu.com": "https://www.hulu.com/privacy",
  "disneyplus.com": "https://privacy.thewaltdisneycompany.com/en/",
  "primevideo.com": "https://www.amazon.com/gp/help/customer/display.html?nodeId=GX7NJQ4ZB8MHFRNJ",
  "hbo.com": "https://www.hbomax.com/privacy",
  "paramountplus.com": "https://www.paramount.com/privacy-policy",
  "espn.com": "https://disneyprivacycenter.com/",
  "foxnews.com": "https://www.foxnews.com/privacy-policy",
  "msn.com": "https://privacy.microsoft.com/en-us/privacystatement",
  "weather.com": "https://weather.com/en-IN/privacy",
  "accuweather.com": "https://www.accuweather.com/en/privacy",
  "zillow.com": "https://www.zillow.com/z/corp/privacy.htm",
  "realtor.com": "https://www.realtor.com/privacy-policy",
  "craigslist.org": "https://www.craigslist.org/about/privacy.policy",
  "poshmark.com": "https://poshmark.com/privacy",
  "depop.com": "https://www.depop.com/privacy/",
  "mercadolibre.com": "https://www.mercadolibre.com/privacidad/",
  "flipkart.com": "https://www.flipkart.com/pages/privacypolicy",
  "jd.com": "https://en.jd.com/privacy",
  "taobao.com": "https://terms.alicdn.com/legal-agreement/terms/suit_bu1_taobao/suit_bu1_taobao201703241622_61002.html",
  "tmall.com": "https://terms.alicdn.com/legal-agreement/terms/suit_bu1_taobao/suit_bu1_taobao201703241622_61002.html",
  "bestbuy.com": "https://www.bestbuy.com/site/help-topics/privacy-policy/pcmcat204400050001.c?id=pcmcat204400050001",
  "costco.com": "https://www.costco.com/privacy-policy.html",
  "homedepot.com": "https://www.homedepot.com/privacy/privacy-and-security-statement",
  "lowes.com": "https://www.lowes.com/l/privacy-and-security-statement",
  "ikea.com": "https://www.ikea.com/us/en/customer-service/privacy-policy/",
  "nike.com": "https://agreementservice.svs.nike.com/rest/agreement?agreementType=privacyPolicy&country=US&language=en&requestType=redirect",
  "adidas.com": "https://www.adidas.com/us/help/privacy-policy",
  "zara.com": "https://www.zara.com/us/en/help-center/Privacy-Policies",
  "hm.com": "https://www2.hm.com/en_us/customer-service/legal/privacy.html"
}


# ---------- Common policy paths ----------
COMMON_PRIVACY_PATHS = [
    "/privacy",
    "/privacy-policy",
    "/privacy_policy",
    "/privacy/policy",
    "/legal/privacy",
    "/policies/privacy",
    "/privacy-policy.html",
    "/privacy-notice",
    "/privacy-center",
    "/privacy.html",
]


LINK_KEYWORDS = [
    "privacy",
    "privacy policy",
    "privacy notice",
    "data policy",
    "data protection",
    "privacy center",
]


# ======================================================
# MAIN FUNCTION
# ======================================================

async def discover_policy_url(page_url: str, client: httpx.AsyncClient) -> Optional[str]:

    base_url = _get_origin(page_url)
    domain = urlparse(base_url).netloc.lower()

    # ---------- Cache ----------
    if domain in POLICY_CACHE:
        return POLICY_CACHE[domain]

    # ---------- Known domains ----------
    for known_domain, policy_url in KNOWN_POLICIES.items():
        if known_domain in domain:
            POLICY_CACHE[domain] = policy_url
            return policy_url

    try:
        response = await client.get(
            page_url,
            headers=HEADERS,
            follow_redirects=True,
            timeout=15,
            
        )
    except Exception:
        response = None

    # ---------- HTML scanning ----------
    if response and response.status_code < 400:

        html = response.text

        policy = _find_policy_link_in_html(html, base_url)
        if policy:
            POLICY_CACHE[domain] = policy
            return policy

        policy = _find_policy_in_footer(html, base_url)
        if policy:
            POLICY_CACHE[domain] = policy
            return policy

    # ---------- robots.txt ----------
    policy = await _find_from_robots(base_url, client)
    if policy:
        POLICY_CACHE[domain] = policy
        return policy

    # ---------- sitemap.xml ----------
    policy = await _find_from_sitemap(base_url, client)
    if policy:
        POLICY_CACHE[domain] = policy
        return policy

    # ---------- common paths ----------
    for path in COMMON_PRIVACY_PATHS:

        candidate = urljoin(base_url, path)

        try:
            r = await client.get(
                candidate,
                headers=HEADERS,
                timeout=8,
                follow_redirects=True
            )

            if r.status_code < 400 and len(r.text or "") > 800:
                POLICY_CACHE[domain] = str(r.url)
                return str(r.url)

        except Exception:
            continue

    return None


# ======================================================
# HELPERS
# ======================================================

def _get_origin(url: str) -> str:
    parsed = urlparse(url)
    scheme = parsed.scheme or "https"
    netloc = parsed.netloc
    return f"{scheme}://{netloc}"


def _find_policy_link_in_html(html: str, base_url: str) -> Optional[str]:

    soup = BeautifulSoup(html, "html.parser")

    for a in soup.find_all("a", href=True):

        text = (a.get_text() or "").strip().lower()
        href = a["href"].lower()

        for kw in LINK_KEYWORDS:
            if kw in text or kw in href:
                return urljoin(base_url, a["href"])

    return None


def _find_policy_in_footer(html: str, base_url: str) -> Optional[str]:

    soup = BeautifulSoup(html, "html.parser")

    for footer in soup.find_all("footer"):

        for a in footer.find_all("a", href=True):

            text = a.get_text().lower()
            href = a["href"].lower()

            if "privacy" in text or "privacy" in href:
                return urljoin(base_url, a["href"])

    return None


async def _find_from_robots(base_url: str, client: httpx.AsyncClient) -> Optional[str]:

    try:

        r = await client.get(
            f"{base_url}/robots.txt",
            headers=HEADERS,
            timeout=6
        )

        if r.status_code < 400:

            for line in r.text.lower().splitlines():

                if "privacy" in line:

                    parts = line.split(":")
                    if len(parts) > 1:
                        return urljoin(base_url, parts[1].strip())

    except Exception:
        pass

    return None


async def _find_from_sitemap(base_url: str, client: httpx.AsyncClient) -> Optional[str]:

    try:

        r = await client.get(
            f"{base_url}/sitemap.xml",
            headers=HEADERS,
            timeout=8
        )

        if r.status_code < 400:

            matches = re.findall(r"<loc>(.*?)</loc>", r.text.lower())

            for url in matches:

                if "privacy" in url:
                    return url

    except Exception:
        pass

    return None