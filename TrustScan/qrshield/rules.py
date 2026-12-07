"""Rule-based analysis of QR contents (links, Wi-Fi, calls...). No UI code."""
from __future__ import annotations

import ipaddress
import re
from dataclasses import dataclass, field
from urllib.parse import urlparse

SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd", "cutt.ly", "rb.gy",
              "shorturl.at", "tiny.cc", "buff.ly", "rebrand.ly"}
RISKY_TLDS = {"zip", "mov", "xyz", "top", "click", "tk", "ml", "ga", "cf", "gq", "icu", "cyou",
              "buzz", "rest", "country", "loan", "work", "support"}
KEYWORDS = ["login", "signin", "verify", "verification", "secure", "account", "update", "wallet",
            "claim", "prize", "winner", "reward", "gift", "free", "bonus", "suspend", "unlock",
            "confirm", "otp", "password", "refund", "airdrop", "recovery", "seed"]
BRANDS = {"paypal": ["paypal.com"], "gcash": ["gcash.com"], "maya": ["maya.ph", "paymaya.com"],
          "bdo": ["bdo.com.ph"], "bpi": ["bpi.com.ph"], "metrobank": ["metrobank.com.ph"],
          "unionbank": ["unionbank.com"], "amazon": ["amazon.com"], "apple": ["apple.com"],
          "microsoft": ["microsoft.com"], "google": ["google.com"], "facebook": ["facebook.com"],
          "instagram": ["instagram.com"], "netflix": ["netflix.com"],
          "lazada": ["lazada.com", "lazada.com.ph"], "shopee": ["shopee.ph", "shopee.com"],
          "lbc": ["lbcexpress.com"], "dhl": ["dhl.com"], "fedex": ["fedex.com"],
          "binance": ["binance.com"], "metamask": ["metamask.io"], "coinbase": ["coinbase.com"]}
TRUSTED_DOMAINS = {"google.com", "youtube.com", "wikipedia.org", "github.com", "python.org", "linkedin.com", "x.com", "twitter.com",
                   "whatsapp.com", "tiktok.com", "zoom.us", "dropbox.com", "spotify.com", "reddit.com", "gle", "forms.gle", "goo.gle"}
TRUSTED_SUFFIXES = (".gov.ph", ".edu.ph", ".gov", ".edu")
BRAND_SUFFIXES = {"com", "net", "org", "ph", "com.ph", "co.uk", "ca", "com.au", "de", "fr", "jp", "co.jp", "in", "co.in", "sg", "com.sg"}
LABELS = {"ok": "Valid", "warn": "Suspicious", "bad": "Scam"}
HEADLINES = {"ok": "Valid and looks safe", "warn": "Suspicious: proceed with care",
             "bad": "Likely scam: do not open"}
SUMMARIES = {"ok": "No scam indicators were found in this QR code.",
             "warn": "Some warning signs were detected. Verify the source first.",
             "bad": "Multiple serious red flags were found. Do not enter details or pay."}


@dataclass
class Check:
    status: str  # pass | warn | fail
    title: str
    detail: str


@dataclass
class Result:
    raw: str
    kind: str = "Text"
    score: int = 0
    verdict: str = "ok"  # ok | warn | bad
    checks: list[Check] = field(default_factory=list)
    info: dict[str, str] = field(default_factory=dict)
    source: str = "Rule-based checks"

    def as_text(self) -> str:
        lines = ["QR Shield report", f"Verdict: {LABELS[self.verdict]} ({self.score}/100)",
                 f"Content: {self.raw}", f"Analysed by: {self.source}", ""]
        lines += [f"[{c.status.upper()}] {c.title}: {c.detail}" for c in self.checks]
        lines += ["", "Automated estimate, not a guarantee of safety."]
        return "\n".join(lines)


def _registered_domain(host: str) -> str:
    parts = host.split(".")
    if len(parts) <= 2:
        return host
    two_level = parts[-2] in {"com", "co", "org", "net", "gov", "edu"} and len(parts[-1]) == 2
    return ".".join(parts[-3:] if two_level else parts[-2:])


def _is_trusted(host: str) -> bool:
    """Well-known site: an official brand domain (any normal country suffix) or a government/education domain."""
    reg = _registered_domain(host)
    if reg in TRUSTED_DOMAINS or host.endswith(TRUSTED_SUFFIXES) or any(reg in d for d in BRANDS.values()):
        return True
    label, _, suffix = reg.partition(".")
    return label in BRANDS and suffix in BRAND_SUFFIXES


def _impersonated_brand(host: str):
    """Brand name used as a whole word in a domain that is not that brand's own."""
    if _is_trusted(host):
        return None
    tokens = re.split(r"[.\-]", host)
    return next((b for b in BRANDS if any(t == b or (len(b) >= 5 and t.startswith(b)) for t in tokens)), None)


def analyze(raw: str) -> Result:
    text = raw.strip()
    res = Result(raw=text)
    score = 0

    def add(status: str, title: str, detail: str, pts: int = 0) -> None:
        nonlocal score
        res.checks.append(Check(status, title, detail))
        score += pts

    m = re.match(r"^([a-z][a-z0-9+.-]*):", text, re.I)
    scheme = m.group(1).lower() if m else ""
    url = None
    if scheme in ("http", "https"):
        url, res.kind = urlparse(text), "Website link"
    elif not scheme and re.match(r"^[\w-]+(\.[\w-]+)+(/\S*)?$", text):
        url, res.kind = urlparse("http://" + text), "Website link (no protocol)"
        add("warn", "No protocol given", "The link has no https:// prefix, so the connection type is unknown.", 8)

    if url is not None and url.hostname:
        host = url.hostname.lower()
        res.info = {"Type": res.kind, "Host": host, "Path": (url.path + ("?" + url.query if url.query else "")) or "/",
                    "Protocol": url.scheme}
        if url.scheme == "https":
            add("pass", "Encrypted connection", "The link uses HTTPS.")
        elif res.kind == "Website link":
            add("warn", "Not encrypted", "The link uses plain HTTP, so data can be intercepted.", 15)
        try:
            ipaddress.ip_address(host)
            add("fail", "Raw IP address", "Legitimate services rarely use a bare IP address as a link.", 35)
        except ValueError:
            pass
        if url.username or url.password:
            add("fail", "Hidden login credentials in link", "An @ in the address can disguise the real destination.", 35)
        if "xn--" in host or not host.isascii():
            add("fail", "Look-alike characters", "The domain uses international characters often used to imitate real brands.", 30)
        if _registered_domain(host) in SHORTENERS:
            add("warn", "Shortened link", "The real destination is hidden behind a link shortener.", 25)
        tld = host.rsplit(".", 1)[-1]
        if tld in RISKY_TLDS:
            add("warn", "Risky domain ending", f".{tld} domains are heavily used for throwaway scam sites.", 18)
        subs = len(host.split(".")) - 2
        if subs >= 3 and not (url.scheme == 'https' and _is_trusted(host)):
            add("warn", "Many subdomains", f"The address stacks {subs} subdomains, a common way to hide the real domain.", 15)
        if host.count("-") >= 3:
            add("warn", "Many hyphens in domain", "Domains with several hyphens are common in imitation sites.", 12)
        trusted = url.scheme == "https" and _is_trusted(host)
        found = [] if trusted else [k for k in KEYWORDS if k in text.lower()]
        if trusted:
            add("pass", "Well-known site", "The domain belongs to a recognised organisation.")
        if found:
            add("warn", "Pressure or account keywords", f"Found: {', '.join(found[:5])}. Scams often use these to rush you.", min(15, 5 * len(found)))
        brand = _impersonated_brand(host)
        if brand:
            add("fail", "Possible brand impersonation", f"The address mentions “{brand}” but does not belong to its official domain.", 45)
        if re.search(r"\.(apk|exe|msi|scr|bat|dmg|jar)(\?|$)", url.path, re.I):
            add("fail", "Direct file download", "The link downloads a program file, which can install malware.", 40)
        if len(text) > 200:
            add("warn", "Unusually long link", "Very long links can hide the true destination.", 8)
        if not any(c.status != "pass" for c in res.checks):
            add("pass", "No red flags found", "None of the common scam patterns were detected.")
        elif not any(c.status == "fail" for c in res.checks):
            add("pass", "No critical red flags", "Nothing severe was detected, but review the warnings.")
    elif scheme == "wifi":
        res.kind, res.info = "Wi-Fi network", {"Type": "Wi-Fi network"}
        add("warn", "Joins a Wi-Fi network", "Only connect to networks you recognise.", 12)
    elif scheme in ("tel", "sms", "smsto"):
        res.kind = "Phone call" if scheme == "tel" else "Text message"
        res.info = {"Type": res.kind, "Target": text.split(":", 1)[1].split("?")[0]}
        add("warn", "Starts a call or message", "Scam codes can trigger premium-rate calls or texts.", 22)
    elif scheme == "mailto":
        res.kind, res.info = "Email", {"Type": "Email", "To": text[7:].split("?")[0]}
        add("warn", "Opens an email draft", "Check the recipient before sending anything.", 10)
    elif re.match(r"^(bitcoin|ethereum|litecoin|monero|solana):", text, re.I):
        res.kind, res.info = "Crypto payment", {"Type": "Crypto payment"}
        add("fail", "Cryptocurrency payment request", "Crypto payments cannot be reversed. Verify the recipient first.", 45)
    elif re.match(r"^(BEGIN:VCARD|MECARD:)", text, re.I):
        res.kind, res.info = "Contact card", {"Type": "Contact card"}
        add("pass", "Contact card", "Review details before saving.")
    elif scheme:
        res.kind, res.info = "Custom app link", {"Type": "Custom app link", "Scheme": scheme + ":"}
        add("warn", "Opens another app", "Unknown app links can trigger unwanted actions.", 25)
    else:
        res.info = {"Type": "Text", "Length": f"{len(text)} characters"}
        add("pass", "Plain text", "This code holds text only and cannot open anything by itself.")
        if re.search(r"otp|password|pin|seed|recovery", text, re.I):
            add("warn", "Sensitive words", "The text mentions credentials. Never share those.", 15)

    res.score = min(100, score)
    res.verdict = "bad" if res.score >= 50 else "warn" if res.score >= 20 else "ok"
    return res
