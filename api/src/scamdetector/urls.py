"""Safe, offline URL structure analysis.

Nothing in this module performs a network request. Submitted URLs are parsed,
normalised and inspected as text only: no DNS lookup, no HTTP request, no
redirect following and no content download. Reputation checks live in
:mod:`scamdetector.reputation` and require explicit configuration and consent.

A structural finding is not proof that a site is malicious, and HTTPS alone is
not proof that it is trustworthy.
"""

from __future__ import annotations

import ipaddress
import re
import unicodedata
from dataclasses import dataclass
from urllib.parse import unquote, urlsplit

__all__ = [
    "UrlFinding",
    "UrlReport",
    "analyze_url",
    "extract_urls",
    "is_probably_url",
    "DANGEROUS_SCHEMES",
    "SHORTENER_HOSTS",
]

DANGEROUS_SCHEMES = frozenset(
    {"javascript", "data", "vbscript", "file", "blob", "about", "chrome", "intent", "content"}
)

SHORTENER_HOSTS = frozenset(
    {
        "bit.ly",
        "tinyurl.com",
        "t.co",
        "goo.gl",
        "cutt.ly",
        "rb.gy",
        "is.gd",
        "ow.ly",
        "shorturl.at",
        "tiny.cc",
        "bit.do",
        "t.ly",
        "rebrand.ly",
        "buff.ly",
        "adf.ly",
        "shorte.st",
    }
)

#: Common official domains for brands frequently imitated in Indian scams.
BRAND_DOMAINS = {
    "sbi": {"sbi.co.in", "onlinesbi.sbi", "sbiyono.sbi"},
    "hdfc": {"hdfcbank.com"},
    "icici": {"icicibank.com"},
    "axis": {"axisbank.com"},
    "kotak": {"kotak.com"},
    "paytm": {"paytm.com"},
    "phonepe": {"phonepe.com"},
    "googlepay": {"google.com", "pay.google.com"},
    "amazon": {"amazon.in", "amazon.com"},
    "flipkart": {"flipkart.com"},
    "netflix": {"netflix.com"},
    "microsoft": {"microsoft.com", "live.com", "office.com"},
    "apple": {"apple.com", "icloud.com"},
    "whatsapp": {"whatsapp.com", "wa.me"},
    "instagram": {"instagram.com"},
    "facebook": {"facebook.com", "fb.com"},
    "irctc": {"irctc.co.in"},
    "epfo": {"epfindia.gov.in"},
    "incometax": {"incometax.gov.in"},
    "uidai": {"uidai.gov.in"},
    "rbi": {"rbi.org.in"},
    "npci": {"npci.org.in"},
    "indiapost": {"indiapost.gov.in"},
    "delhivery": {"delhivery.com"},
    "bluedart": {"bluedart.com"},
    "dtdc": {"dtdc.in"},
    "fedex": {"fedex.com"},
    "dhl": {"dhl.com"},
    "swiggy": {"swiggy.com"},
    "zomato": {"zomato.com"},
    "telegram": {"telegram.org", "t.me"},
    "openai": {"openai.com"},
}

#: Characters that are visually confusable with Latin letters.
_CONFUSABLES = str.maketrans(
    {
        "а": "a",
        "е": "e",
        "о": "o",
        "р": "p",
        "с": "c",
        "у": "y",
        "х": "x",
        "і": "i",
        "ј": "j",
        "ѕ": "s",
        "ԁ": "d",
        "ӏ": "l",
        "α": "a",
        "ε": "e",
        "ι": "i",
        "κ": "k",
        "ν": "v",
        "ο": "o",
        "ρ": "p",
        "τ": "t",
        "υ": "u",
        "χ": "x",
        "0": "o",
        "1": "l",
        "3": "e",
        "4": "a",
        "5": "s",
        "7": "t",
        "8": "b",
    }
)

#: Multi-label public suffixes used for a practical "registered domain".
_MULTI_SUFFIXES = frozenset(
    {
        "co.in",
        "com.in",
        "net.in",
        "org.in",
        "gen.in",
        "firm.in",
        "ind.in",
        "gov.in",
        "nic.in",
        "ac.in",
        "edu.in",
        "res.in",
        "co.uk",
        "org.uk",
        "ac.uk",
        "gov.uk",
        "com.au",
        "net.au",
        "org.au",
        "co.jp",
        "co.nz",
        "co.za",
        "com.sg",
        "com.br",
        "com.mx",
    }
)

_SUSPICIOUS_TLDS = frozenset(
    {
        ".zip",
        ".mov",
        ".top",
        ".xyz",
        ".click",
        ".live",
        ".shop",
        ".fit",
        ".work",
        ".gq",
        ".tk",
        ".ml",
        ".cf",
        ".ga",
        ".buzz",
        ".rest",
        ".cam",
        ".loan",
        ".win",
        ".bid",
        ".stream",
        ".download",
    }
)

_URL_RE = re.compile(r"(?:https?://|www\.)[^\s<>\"']+", re.IGNORECASE)
_SCHEME_RE = re.compile(r"^([a-zA-Z][a-zA-Z0-9+.-]*):")
_CONTROL_RE = re.compile(r"[\x00-\x1f\x7f]")
_ENCODED_HOST_RE = re.compile(r"%[0-9a-fA-F]{2}")
_LONG_TOKEN_RE = re.compile(r"[A-Za-z0-9-]{25,}")


@dataclass(frozen=True)
class UrlFinding:
    code: str
    label: str
    detail: str
    severity: str = "info"


@dataclass(frozen=True)
class UrlReport:
    """Structural analysis result. Never a reputation verdict by itself."""

    input: str
    normalized: str
    valid: bool
    scheme: str
    host: str
    registered_domain: str
    port: int | None
    path: str
    findings: tuple[UrlFinding, ...]
    is_shortened: bool
    is_ip: bool
    has_credentials: bool
    status: str
    note: str

    @property
    def high_severity(self) -> tuple[UrlFinding, ...]:
        return tuple(item for item in self.findings if item.severity == "high")


def _levenshtein(first: str, second: str, limit: int = 2) -> int:
    """Small bounded edit distance for lookalike comparison."""
    if abs(len(first) - len(second)) > limit:
        return limit + 1
    previous = list(range(len(second) + 1))
    for i, left in enumerate(first, start=1):
        current = [i]
        for j, right in enumerate(second, start=1):
            current.append(
                min(
                    previous[j] + 1,
                    current[j - 1] + 1,
                    previous[j - 1] + (left != right),
                )
            )
        previous = current
    return previous[-1]


def _skeleton(label: str) -> str:
    decomposed = unicodedata.normalize("NFKD", label.lower())
    asciiish = "".join(character for character in decomposed if not unicodedata.combining(character))
    return asciiish.translate(_CONFUSABLES)


def _registered_domain(host: str) -> str:
    labels = [label for label in host.split(".") if label]
    if len(labels) < 2:
        return host
    suffix = ".".join(labels[-2:])
    if suffix in _MULTI_SUFFIXES and len(labels) >= 3:
        return ".".join(labels[-3:])
    return suffix


def _official(domain: str, brand: str) -> bool:
    return domain in BRAND_DOMAINS.get(brand, set())


def _brand_confusion(host: str, registered: str) -> list[tuple[str, str]]:
    """Return ``(brand, suspicious_label)`` pairs that imitate a known brand."""
    matches: list[tuple[str, str]] = []
    labels = [label for label in host.split(".") if label]
    for brand, official in BRAND_DOMAINS.items():
        if registered in official:
            continue
        target = brand.replace(" ", "")
        for label in labels:
            skeleton = _skeleton(label)
            normalized = skeleton.replace("-", "").replace("_", "")
            # Whole hyphen/dot-separated parts catch "sbi-kyc-verify".
            parts = [part for part in re.split(r"[-_.]+", skeleton) if part]
            if target in parts or normalized == target:
                matches.append((brand, label))
                break
            if len(target) >= 4 and _levenshtein(normalized, target) <= 1:
                matches.append((brand, label))
                break
            if len(target) >= 4 and target in normalized and normalized != target:
                matches.append((brand, label))
                break
    return matches


def _normalise_input(value: str) -> tuple[str, bool, bool]:
    """Return ``(url, defanged, scheme_was_added)``."""
    text = value.strip()
    defanged = False
    if re.match(r"^hxxps?://", text, re.IGNORECASE):
        text = re.sub(r"^hxxp", "http", text, flags=re.IGNORECASE)
        defanged = True
    if "[.]" in text:
        text = text.replace("[.]", ".")
        defanged = True
    if "://" not in text and not text.lower().startswith(("mailto:", "tel:")):
        text = "https://" + text.lstrip("/")
        return text, defanged, True
    return text, defanged, False


def analyze_url(value: object) -> UrlReport:
    """Analyse one URL as text. Never visits it or performs DNS resolution."""
    if not isinstance(value, str) or not value.strip():
        return UrlReport(
            input="" if value is None else str(value)[:500],
            normalized="",
            valid=False,
            scheme="",
            host="",
            registered_domain="",
            port=None,
            path="",
            findings=(
                UrlFinding("empty", "No URL supplied", "Enter a full web address to inspect.", "info"),
            ),
            is_shortened=False,
            is_ip=False,
            has_credentials=False,
            status="invalid",
            note="Nothing was fetched.",
        )

    raw = value.strip()
    if len(raw) > 2048:
        raw = raw[:2048]
    if _CONTROL_RE.search(raw):
        return UrlReport(
            input=raw,
            normalized="",
            valid=False,
            scheme="",
            host="",
            registered_domain="",
            port=None,
            path="",
            findings=(
                UrlFinding(
                    "control_characters",
                    "Control characters in the URL",
                    "The address contains hidden control characters. Do not use it.",
                    "high",
                ),
            ),
            is_shortened=False,
            is_ip=False,
            has_credentials=False,
            status="invalid",
            note="Nothing was fetched.",
        )

    normalized, defanged, scheme_added = _normalise_input(raw)
    findings: list[UrlFinding] = []
    if defanged:
        findings.append(
            UrlFinding(
                "defanged",
                "Defanged link notation",
                "The link was written with hxxp or [.] so it could not be clicked. "
                "It was normalised for inspection only.",
                "info",
            )
        )
    if scheme_added:
        findings.append(
            UrlFinding(
                "scheme_missing",
                "No scheme supplied",
                "The address had no http:// or https:// prefix; https was assumed "
                "for structural inspection only.",
                "info",
            )
        )

    scheme_match = _SCHEME_RE.match(normalized)
    scheme = (scheme_match.group(1).lower() if scheme_match else "")
    if scheme in DANGEROUS_SCHEMES:
        return UrlReport(
            input=raw,
            normalized=normalized,
            valid=False,
            scheme=scheme,
            host="",
            registered_domain="",
            port=None,
            path="",
            findings=tuple(
                findings
                + [
                    UrlFinding(
                        "dangerous_scheme",
                        f"Unsupported or dangerous scheme: {scheme}:",
                        "This is not a normal web link. Do not open it.",
                        "high",
                    )
                ]
            ),
            is_shortened=False,
            is_ip=False,
            has_credentials=False,
            status="invalid",
            note="Nothing was fetched.",
        )

    try:
        split = urlsplit(normalized)
    except ValueError:
        split = None
    if split is None or not split.hostname:
        findings.append(
            UrlFinding(
                "no_host",
                "No valid host",
                "A host name is required before the structure can be checked.",
                "high",
            )
        )
        return UrlReport(
            input=raw,
            normalized=normalized,
            valid=False,
            scheme=scheme,
            host="",
            registered_domain="",
            port=None,
            path="",
            findings=tuple(findings),
            is_shortened=False,
            is_ip=False,
            has_credentials=False,
            status="invalid",
            note="Nothing was fetched.",
        )

    host = (split.hostname or "").rstrip(".").lower()
    try:
        port = split.port
    except ValueError:
        port = None
        findings.append(
            UrlFinding(
                "invalid_port",
                "Invalid port",
                "The port could not be parsed. Do not open the link.",
                "high",
            )
        )
    path = unquote(split.path or "")
    try:
        ascii_host = host.encode("idna").decode("ascii")
    except UnicodeError:
        ascii_host = host

    # Reject malformed host labels and port issues early.
    if any(len(label) == 0 for label in ascii_host.split(".")):
        findings.append(
            UrlFinding("malformed_host", "Malformed host name", "The host contains an empty label.", "high")
        )
    if port is not None and not (0 < port < 65536):
        findings.append(
            UrlFinding("invalid_port", "Invalid port", "The port number is outside the valid range.", "high")
        )
    elif port not in (None, 80, 443):
        findings.append(
            UrlFinding(
                "unusual_port",
                "Unusual network port",
                f"The link uses port {port}. Ordinary websites do not usually need one.",
                "warn",
            )
        )

    if scheme not in ("http", "https"):
        findings.append(
            UrlFinding(
                "other_scheme",
                f"Non-web scheme: {scheme or 'none'}",
                "Only http and https links are web addresses. Treat other schemes with caution.",
                "warn",
            )
        )
    elif scheme == "http":
        findings.append(
            UrlFinding(
                "plain_http",
                "No HTTPS encryption",
                "The address uses plain HTTP. HTTPS is not proof of trust, but HTTP "
                "means the connection is not encrypted.",
                "warn",
            )
        )

    if split.username or split.password:
        findings.append(
            UrlFinding(
                "embedded_credentials",
                "Credentials embedded in the link",
                "A username or password is present in the URL. This is a common "
                "way to disguise the real site. Do not open it.",
                "high",
            )
        )

    if defanged is False and _ENCODED_HOST_RE.search(ascii_host):
        findings.append(
            UrlFinding(
                "encoded_host",
                "Percent-encoded host",
                "The host contains encoded characters. Decode it before trusting it.",
                "high",
            )
        )

    is_ip = False
    try:
        ipaddress.ip_address(ascii_host.strip("[]"))
        is_ip = True
        findings.append(
            UrlFinding(
                "ip_address",
                "IP address instead of a domain",
                "Legitimate services rarely ask you to visit a raw IP address.",
                "high",
            )
        )
    except ValueError:
        pass

    registered = _registered_domain(ascii_host)
    tld = "." + ascii_host.rsplit(".", 1)[-1] if "." in ascii_host else ""

    if ascii_host.startswith("xn--") or ".xn--" in ascii_host:
        findings.append(
            UrlFinding(
                "punycode",
                "Internationalised (punycode) domain",
                "The domain uses encoded international characters and may visually "
                "imitate another site. Read the decoded form carefully.",
                "high",
            )
        )
    for label in ascii_host.split("."):
        if label.startswith("xn--"):
            try:
                decoded = label.encode("ascii").decode("idna")
            except UnicodeError:
                decoded = label
            if decoded != label:
                findings.append(
                    UrlFinding(
                        "idn_label",
                        f"Encoded label decodes to “{decoded}”",
                        "Check the decoded label for lookalike characters.",
                        "high",
                    )
                )

    if tld in _SUSPICIOUS_TLDS:
        findings.append(
            UrlFinding(
                "unusual_tld",
                f"Unusual top-level domain: {tld}",
                "This TLD is frequently used in low-cost scam campaigns. It is not "
                "proof of fraud by itself.",
                "warn",
            )
        )

    labels = [label for label in ascii_host.split(".") if label]
    if len(labels) >= 5:
        findings.append(
            UrlFinding(
                "many_subdomains",
                "Long subdomain chain",
                f"The host has {len(labels)} labels. Brands are frequently placed in "
                "a subdomain while the real registered domain is different.",
                "warn",
            )
        )
    if len(ascii_host) > 60:
        findings.append(
            UrlFinding(
                "long_host",
                "Very long host name",
                "Long or hyphen-heavy host names can hide the real domain.",
                "warn",
            )
        )

    brand_hits = _brand_confusion(ascii_host, registered)
    for brand, label in brand_hits[:3]:
        findings.append(
            UrlFinding(
                "brand_lookalike",
                f"Possible imitation of “{brand}”",
                f"The label “{label}” resembles the brand, but the registered domain "
                f"is “{registered}”, not an official {brand} domain.",
                "high",
            )
        )

    is_shortened = registered in SHORTENER_HOSTS or ascii_host in SHORTENER_HOSTS
    if is_shortened:
        findings.append(
            UrlFinding(
                "shortened",
                "Shortened link",
                "The real destination is hidden until the shortener redirects. This "
                "project will not follow it.",
                "warn",
            )
        )

    if "//" in path[1:] or "http" in path.lower():
        findings.append(
            UrlFinding(
                "nested_url",
                "Another address inside the path",
                "The link embeds a second address. That can disguise the destination.",
                "warn",
            )
        )

    if _LONG_TOKEN_RE.search(ascii_host):
        findings.append(
            UrlFinding(
                "long_label",
                "Long unbroken host label",
                "A very long label is unusual and can hide lookalike text.",
                "warn",
            )
        )

    if len(re.findall(r"%[0-9a-fA-F]{2}", raw)) >= 3:
        findings.append(
            UrlFinding(
                "encoded",
                "Heavy percent-encoding",
                "The address contains a lot of percent-encoding. Encoding can "
                "disguise the destination and the page path.",
                "warn",
            )
        )

    if not findings:
        findings.append(
            UrlFinding(
                "no_structural_flags",
                "No structural warning flags",
                "The address has no obvious structural warning sign. This is not a "
                "reputation check and does not prove the site is safe.",
                "info",
            )
        )

    has_high = any(item.severity == "high" for item in findings)
    status = "structural_warnings" if has_high or any(
        item.severity == "warn" for item in findings
    ) else "structural_only"

    return UrlReport(
        input=raw,
        normalized=normalized,
        valid=True,
        scheme=scheme,
        host=ascii_host,
        registered_domain=registered,
        port=port,
        path=path[:500],
        findings=tuple(findings),
        is_shortened=is_shortened,
        is_ip=is_ip,
        has_credentials=bool(split.username or split.password),
        status=status,
        note=(
            "Structural analysis only — reputation not checked. No network request "
            "was made and the link was not opened."
        ),
    )


def extract_urls(text: str, limit: int = 20) -> tuple[str, ...]:
    """Return web URLs found in text, without opening or resolving them."""
    if not isinstance(text, str):
        return ()
    seen: list[str] = []
    for match in _URL_RE.findall(text):
        candidate = match.rstrip(".,;:!?)]}\"'")
        if candidate and candidate not in seen:
            seen.append(candidate)
        if len(seen) >= limit:
            break
    return tuple(seen)


def is_probably_url(value: str) -> bool:
    """Heuristic used by scanners and the Android share flow."""
    if not isinstance(value, str):
        return False
    text = value.strip()
    if not text or " " in text or "\n" in text:
        return False
    if re.match(r"^(https?|upi)://", text, re.IGNORECASE):
        return True
    if text.lower().startswith("www."):
        return True
    return bool(re.match(r"^[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+(:\d+)?(/.*)?$", text))
