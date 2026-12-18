"""Curated, grounded knowledge base for the CG Smart Shield assistant.

Every answer is written by hand and bundled with the project. Nothing here is
generated at request time, and no entry promises that a message, link or app is
safe. Sources point at official Indian or international safety pages.

Translations in ``assistant_kb_locales`` are machine-drafted, marked
unreviewed, and do not extend the English SMS model's validated language scope.
"""

from __future__ import annotations

from dataclasses import replace

from .assistant_kb_locales import LOCALES
from .assistant_types import Action, KnowledgeEntry, LocalizedEntry, Source

__all__ = [
    "KNOWLEDGE_VERSION",
    "CORE_SOURCES",
    "ENTRIES",
    "BY_ID",
    "entry_locale",
    "localized_entry",
]

KNOWLEDGE_VERSION = "2026-12-18"

CORE_SOURCES = (
    Source("National Cyber Crime Reporting Portal", "https://cybercrime.gov.in/"),
    Source(
        "National cyber-fraud helpline",
        "tel:1930",
        "Call 1930 immediately if money has left your account.",
    ),
)

_CERT_IN = Source("CERT-In", "https://www.cert-in.org.in/")
_RBI = Source("RBI Sachet", "https://sachet.rbi.org.in/")
_NPCI = Source("NPCI - UPI safety", "https://www.npci.org.in/what-we-do/upi/upi-safety")
_SEBI = Source("SEBI investor education", "https://investor.sebi.gov.in/")
_WHATSAPP = Source("WhatsApp security", "https://www.whatsapp.com/security/")
_CISA_PASSWORDS = Source(
    "CISA - strong passwords", "https://www.cisa.gov/secure-our-world/use-strong-passwords"
)
_UCI = Source(
    "UCI SMS Spam Collection",
    "https://archive.ics.uci.edu/dataset/228/sms+spam+collection",
)
_SKLEARN = Source(
    "scikit-learn LogisticRegression",
    "https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html",
)
_REPO = Source("CG Smart Shield source and docs", "https://github.com/charan-am/CyberScamDetection")
_SITE = Source("CG Smart Shield", "https://cg-shield.vercel.app/")

_REPORT_ACTIONS = (
    Action("Open emergency help", "/protection#emergency", "internal"),
    Action("Report at cybercrime.gov.in", "https://cybercrime.gov.in/", "external"),
)

_SCAN_SMS = Action("Scan an SMS", "/scan?group=messages&mode=sms", "internal")
_SCAN_WHATSAPP = Action("Scan a WhatsApp message", "/scan?group=messages&mode=whatsapp", "internal")
_SCAN_EMAIL = Action("Scan an email", "/scan?group=messages&mode=email", "internal")
_SCAN_URL = Action("Check a link", "/scan?group=links&mode=url", "internal")
_SCAN_QR = Action("Scan a QR screenshot", "/scan?group=images&mode=qr", "internal")
_SCAN_SCREENSHOT = Action("Scan a screenshot", "/scan?group=images&mode=screenshot", "internal")

_FOLLOW_UPS = ("Give an example", "How do I prevent this?", "What should I do?")


def _entry(
    id: str,
    title: str,
    keywords: tuple[str, ...],
    summary: str,
    steps: tuple[str, ...],
    sources: tuple[Source, ...],
    related: tuple[str, ...] = (),
    *,
    example: str = "",
    prevention: tuple[str, ...] = (),
    simple: str = "",
    why: str = "",
    actions: tuple[Action, ...] = (),
    quick_replies: tuple[str, ...] = _FOLLOW_UPS,
) -> KnowledgeEntry:
    return KnowledgeEntry(
        id=id,
        title=title,
        keywords=keywords,
        summary=summary,
        steps=steps,
        sources=sources,
        related=related,
        example=example,
        prevention=prevention,
        simple=simple,
        why=why,
        actions=actions,
        quick_replies=quick_replies,
    )


_CORE_ENTRIES: tuple[KnowledgeEntry, ...] = (
    _entry(
        "otp",
        "Someone is asking for an OTP, PIN or password",
        (
            "otp",
            "one time password",
            "verification code",
            "code",
            "pin",
            "cvv",
            "password",
            "share otp",
            "asked for otp",
            "asked for password",
            "asking for password",
            "asked for pin",
            "asked for cvv",
            "share password",
            "shared my password",
            "shared my cvv",
        ),
        "No genuine bank, delivery company, government office or support agent needs your OTP, PIN, CVV or password. Anyone who asks is trying to take over your account or payment.",
        (
            "Do not share the code with anyone, including a caller who claims to be from your bank.",
            "Hang up and contact your bank only through the number printed on your card or its official app.",
            "If you already shared a code, change your password, freeze the card or account and call 1930 if money moved.",
            "Report the message at cybercrime.gov.in and to your bank's fraud desk.",
        ),
        CORE_SOURCES,
        ("banking", "account_hacked", "upi", "password"),
        example=(
            "A caller says a parcel is stuck and asks you to read out the six-digit code sent to your phone. "
            "That code authorises a payment or login. No delivery agent needs it."
        ),
        prevention=(
            "Treat every OTP as a one-time key to your money, never as an identity check.",
            "Read the SMS carefully: genuine OTP messages often say what the code is for.",
            "Use the official app to check activity instead of trusting a caller.",
            "Never install a screen-sharing app because a support agent asked you to.",
        ),
        simple="Never tell anyone your OTP, PIN, CVV or password. If someone has it, call your bank and 1930.",
        why=(
            "A scammer with your OTP can approve a login or payment as if they were you. "
            "Banks send OTPs to you, not to their staff, so a request to share one is always a warning sign."
        ),
        actions=(_SCAN_SMS, Action("Open emergency help", "/protection#emergency", "internal")),
    ),
    _entry(
        "upi",
        "A UPI collect request or QR payment looks suspicious",
        (
            "upi",
            "gpay",
            "google pay",
            "phonepe",
            "paytm",
            "collect request",
            "payment request",
            "scan qr",
            "qr code",
            "vpa",
            "upi id",
            "approve payment",
        ),
        "A UPI collect request asks you to approve a debit from your account. Approving it can take money out. A QR code or payee name is not proof that the recipient is genuine.",
        (
            "Do not approve a collect request you did not initiate.",
            "Check the payee name and UPI ID inside your own payment app before paying.",
            "Remember: receiving money never requires you to scan a QR code or enter a PIN.",
            "If money left your account, call 1930 and inform your bank immediately.",
        ),
        (_NPCI, *CORE_SOURCES),
        ("otp", "banking", "phishing", "account_hacked"),
        example=(
            "A buyer on an online marketplace says they will send money and shares a QR code. "
            "Scanning it and entering your PIN sends money to them instead."
        ),
        prevention=(
            "Use UPI only inside your own payment app and check the payee before confirming.",
            "Never approve a request that says you must pay to receive a refund or prize.",
            "Do not install remote-access apps for a buyer, seller or 'bank officer'.",
            "Keep daily UPI limits low on accounts you use for online purchases.",
        ),
        simple="Receiving money never needs your PIN or a QR scan. A collect request takes money out, so do not approve one you did not create.",
        why=(
            "UPI collect requests and QR codes are real payment instructions. Fraudsters disguise a debit as a refund, "
            "so approving without reading the direction of the payment can empty an account."
        ),
        actions=(_SCAN_QR, Action("Open emergency help", "/protection#emergency", "internal")),
    ),
    _entry(
        "phishing",
        "A link looks like a bank, delivery or government site",
        (
            "phishing",
            "link",
            "url",
            "website",
            "fake website",
            "click",
            "login page",
            "verify account",
            "short link",
            "bitly",
            "domain",
            "suspicious link",
        ),
        "Links in unexpected messages are the most common way to reach a fake login page. The visible text and the real domain can differ, and short links hide the destination.",
        (
            "Do not open the link. Open the official app or type the organisation's known address yourself.",
            "Read the registered domain from right to left, including the part before .com or .in.",
            "Never enter an OTP, password or card details after following a link in a message.",
            "A padlock or HTTPS does not prove the site is genuine.",
        ),
        (_CERT_IN, Source("National Cyber Crime Reporting Portal", "https://cybercrime.gov.in/")),
        ("banking", "otp", "upi", "sms_phishing", "email_phishing"),
        example=(
            "An SMS says your electricity will be cut tonight and links to 'pay now'. The page copies the power "
            "company's logo but the domain is unrelated, and it asks for card details."
        ),
        prevention=(
            "Navigate to services from a bookmark or the official app, not from a message link.",
            "Hover or long-press a link to preview the full address before tapping.",
            "Check the domain carefully; extra words, hyphens or unusual endings are warning signs.",
            "Enable two-factor authentication so a stolen password is not enough on its own.",
        ),
        simple="Do not open the link. Open the official app instead. A lock icon does not prove the site is real.",
        why=(
            "A fake page can copy colours and logos exactly. What it cannot fake is the registered domain, "
            "which is why checking the address is more reliable than judging by appearance."
        ),
        actions=(_SCAN_URL, _SCAN_SMS),
    ),
    _entry(
        "banking",
        "A bank or KYC message says the account will be blocked",
        (
            "bank",
            "kyc",
            "account blocked",
            "account suspended",
            "net banking",
            "debit card",
            "credit card",
            "ifsc",
            "aadhaar",
            "update kyc",
            "bank message",
        ),
        "Banks do not ask you to update KYC or unblock an account through a link in an SMS, WhatsApp message or email. Urgency is used to stop you checking.",
        (
            "Open your bank's official app or visit a branch; do not use the link in the message.",
            "Call the number on the back of your card, not the number in the message.",
            "Never share your card number, CVV, PIN, OTP or net-banking password.",
            "Report the message to your bank and at cybercrime.gov.in.",
        ),
        CORE_SOURCES,
        ("otp", "phishing", "upi"),
        example=(
            "A message says 'Dear customer, your KYC expires today, click here or the account will be frozen'. "
            "The link opens a page that asks for net-banking credentials."
        ),
        prevention=(
            "Check your account in the bank's official app before believing any warning.",
            "Call the bank using the number on your card or passbook.",
            "Do not forward Aadhaar, PAN or card photos to anyone who contacts you first.",
            "Remember that real banks never ask for an OTP over a call.",
        ),
        simple="A real bank does not send a link to unblock your account. Open the bank app or go to a branch.",
        why=(
            "KYC and account-blocking stories create panic. The link leads to a credential page, "
            "and the details you type are used to take over the account."
        ),
        actions=(_SCAN_SMS, Action("Open emergency help", "/protection#emergency", "internal")),
    ),
    _entry(
        "digital_arrest",
        "A caller claims to be police, CBI or customs and demands money",
        (
            "digital arrest",
            "police",
            "cbi",
            "customs",
            "arrest",
            "warrant",
            "narcotics",
            "money laundering",
            "video call",
            "court notice",
            "government officer",
        ),
        "There is no real 'digital arrest'. Police and government agencies do not conduct investigations over a video call, demand secrecy from your family, or ask you to transfer money to a government account.",
        (
            "Disconnect the call. Do not stay on the video call.",
            "Do not transfer money or share bank details, Aadhaar, PAN or passwords.",
            "Tell a family member or friend immediately; isolation is part of the fraud.",
            "Verify any notice through the official website of the named agency, then report at cybercrime.gov.in or call 1930.",
        ),
        CORE_SOURCES,
        ("banking", "phishing", "reporting"),
        example=(
            "A caller in a police uniform appears on a video call and says a parcel in your name contained drugs. "
            "They demand a 'verification deposit' and warn you not to tell anyone."
        ),
        prevention=(
            "No agency arrests or clears you over a video call or a messaging app.",
            "Never keep such a call secret from your family; secrecy is the fraud's main tool.",
            "Do not send money to a 'government account' or share screen access.",
            "Verify the officer and case only through the agency's official number or website.",
        ),
        simple="There is no digital arrest. Police do not demand money on a video call. Hang up and tell someone.",
        why=(
            "The fraud works through fear and isolation. A fake uniform, a fake notice and a threat of arrest "
            "stop the victim from checking the story with family or the real agency."
        ),
        actions=(Action("Open emergency help", "/protection#emergency", "internal"), _SCAN_SMS),
    ),
    _entry(
        "job",
        "A work-from-home or task job asks for a fee",
        (
            "job",
            "work from home",
            "part time",
            "task",
            "telegram",
            "registration fee",
            "joining fee",
            "data entry",
            "daily payout",
            "like and earn",
            "job offer",
        ),
        "Genuine employers do not ask candidates to pay a registration, training or deposit fee. Task-based 'like and earn' schemes often begin with small payouts to build trust, then demand larger deposits.",
        (
            "Do not pay any joining, registration, training or deposit fee.",
            "Do not move the conversation to Telegram or WhatsApp at a stranger's request.",
            "Check the company's official careers page and registered address independently.",
            "Stop sending money if a task asks you to 'top up' or 'unlock' a payout; report it.",
        ),
        CORE_SOURCES,
        ("investment", "phishing", "lottery"),
        example=(
            "A recruiter pays you 150 rupees for liking videos, then asks you to deposit 5,000 rupees "
            "for a 'premium task' that promises a much larger return. The withdrawal then gets blocked."
        ),
        prevention=(
            "Apply through the company's own careers page, not a forwarded message.",
            "Never pay to get a job, training, uniform or laptop.",
            "Be wary of interviews conducted only on Telegram or WhatsApp.",
            "Check the company's registration and talk to a person you can verify independently.",
        ),
        simple="A real job pays you; it does not ask you to pay first. Stop as soon as a task needs a deposit.",
        why=(
            "Small early payouts are bait. Once trust is built, the 'tasks' require deposits, and the platform "
            "invents fees or blocks withdrawals so the money cannot be recovered."
        ),
        actions=(_SCAN_WHATSAPP, _SCAN_SMS),
    ),
    _entry(
        "investment",
        "An investment or trading offer promises guaranteed high returns",
        (
            "investment",
            "trading",
            "crypto",
            "forex",
            "guaranteed return",
            "double money",
            "portfolio",
            "signal group",
            "stock tips",
            "trading app",
        ),
        "Guaranteed high returns do not exist. Fake trading apps and Telegram 'signal groups' often show invented profits and block withdrawals once you deposit more.",
        (
            "Do not invest through a link or app recommended in an unsolicited message.",
            "Check whether the entity is registered with SEBI or the relevant regulator.",
            "Never share your trading login, OTP or bank credentials with an adviser.",
            "If withdrawals are blocked or a 'tax' is demanded before payout, stop and report.",
        ),
        (_SEBI, _RBI, *CORE_SOURCES),
        ("job", "phishing", "lottery"),
        example=(
            "A WhatsApp group shows members earning 30% daily. The app displays a growing balance, "
            "but when you try to withdraw, support asks for a 20% 'tax' first."
        ),
        prevention=(
            "Verify the entity with SEBI or the relevant regulator before sending money.",
            "Treat screenshots of profits as unverified; they are easy to fabricate.",
            "Never let an adviser trade on your behalf or access your account.",
            "Use only official exchange and broker apps you installed yourself.",
        ),
        simple="Nobody can guarantee high returns. A fake app can show profits that do not exist. Check the regulator first.",
        why=(
            "The app is often a simulation controlled by the fraudster. Deposits are real, but the balance and "
            "profits are numbers on a screen, and withdrawals are blocked with invented fees."
        ),
        actions=(_SCAN_URL, _SCAN_WHATSAPP),
    ),
    _entry(
        "lottery",
        "You won a lottery or prize you never entered",
        (
            "lottery",
            "prize",
            "winner",
            "won",
            "lucky draw",
            "jackpot",
            "reward",
            "cash prize",
            "you have won",
            "claim prize",
            "won money",
            "win money",
            "prize money",
        ),
        "A genuine prize does not require a processing fee, registration fee, tax payment, OTP or bank details before it is released. Unexpected winnings are a standard advance-fee fraud.",
        (
            "Do not pay any processing fee, registration fee, tax or courier charge to receive a prize.",
            "Do not share bank details or an OTP.",
            "Verify the claim only through the organiser's official website, not the contact in the message.",
            "Delete and report the message.",
        ),
        CORE_SOURCES,
        ("phishing", "job", "upi"),
        example=(
            "A message says you won 25 lakh rupees in a draw you never entered and asks for a 5,000 rupee "
            "'GST payment' before the prize is transferred."
        ),
        prevention=(
            "Ask yourself whether you actually entered the draw.",
            "Never pay a fee, tax or courier charge to claim a prize.",
            "Verify the organiser through an official website you type yourself.",
            "Do not share bank details, Aadhaar or an OTP with the 'claims agent'.",
        ),
        simple="A real prize never asks you to pay first. Do not send money or bank details.",
        why=(
            "The prize does not exist. Each fee leads to another request, and the bank details or OTP "
            "can also be used to take money from your account."
        ),
        actions=(_SCAN_SMS, _SCAN_WHATSAPP),
    ),
    _entry(
        "parcel",
        "A delivery or parcel message asks for a fee or address",
        (
            "parcel",
            "courier",
            "delivery",
            "shipment",
            "india post",
            "speed post",
            "customs duty",
            "redelivery fee",
            "address confirmation",
        ),
        "Delivery scams copy real courier branding and claim a parcel is held, failed or needs a small fee. The link usually leads to a credential or payment page.",
        (
            "Track the parcel only in the courier's official app or website using a reference you already have.",
            "Do not pay a 'customs duty' or 'redelivery fee' through a link in a message.",
            "Do not enter your address, card or OTP on a page reached from the message.",
            "Report the message and the sender to the courier and at cybercrime.gov.in.",
        ),
        CORE_SOURCES,
        ("phishing", "banking", "otp"),
        example=(
            "An SMS says a parcel is held at customs and asks for 25 rupees. The payment page collects "
            "card number, expiry and CVV, then the card is used for larger purchases."
        ),
        prevention=(
            "Use the tracking link in the courier's official app, not one from an SMS.",
            "Check whether you are actually expecting a parcel from that courier.",
            "Never enter card or OTP details to pay a small delivery fee.",
            "Report the sender to the courier and at cybercrime.gov.in.",
        ),
        simple="Check the parcel in the courier's official app. Do not pay through a link in a message.",
        why=(
            "The small fee is bait. The page is built to capture card and OTP details, "
            "which are then used for bigger transactions."
        ),
        actions=(_SCAN_SMS, _SCAN_URL),
    ),
    _entry(
        "account_hacked",
        "My account or phone has been taken over",
        (
            "hacked",
            "account hacked",
            "sim swap",
            "lost phone",
            "unauthorised",
            "unknown transaction",
            "email hacked",
            "instagram hacked",
            "account compromise",
            "someone logged in",
        ),
        "Act quickly. Preserve evidence, regain control through official recovery channels and tell your bank if money or payment access may be affected.",
        (
            "If money moved, call 1930 and your bank immediately; ask them to freeze the account or card.",
            "Change passwords from a different, trusted device and enable two-factor authentication.",
            "For a SIM problem, contact your mobile operator and ask about a SIM-swap block.",
            "Keep screenshots, transaction IDs, phone numbers and timestamps for the complaint.",
        ),
        CORE_SOURCES,
        ("otp", "reporting", "password"),
        example=(
            "You stop receiving calls and messages, then see a bank alert for a transfer you did not make. "
            "Someone may have ported or cloned your SIM."
        ),
        prevention=(
            "Use a unique password and two-factor authentication on your main accounts.",
            "Set a SIM PIN and ask your operator about port-out protection.",
            "Review active sessions and connected apps regularly.",
            "Never share codes or install remote-access apps for unknown callers.",
        ),
        simple="Change your password from another device, tell your bank, and call 1930 if money moved.",
        why=(
            "The first minutes matter. Attackers try to change recovery details and move money quickly, "
            "so freezing access and preserving evidence early limits the damage."
        ),
        actions=(Action("Open emergency help", "/protection#emergency", "internal"), _REPORT_ACTIONS[1]),
    ),
    _entry(
        "sextortion",
        "Someone threatens to share private images or chats",
        (
            "sextortion",
            "private photo",
            "private video",
            "video call recording",
            "blackmail",
            "nude",
            "screenshot threat",
            "share my photos",
            "morphed photo",
        ),
        "Do not pay and do not send more images. Payment usually increases the demands. This is a crime and official reporting channels exist.",
        (
            "Stop responding and do not pay any money.",
            "Save evidence (profile URL, messages, payment details) without re-sharing the private image.",
            "Report and seek help through cybercrime.gov.in or call 1930.",
            "Tell someone you trust; you are not responsible for the blackmail.",
        ),
        CORE_SOURCES,
        ("reporting", "social_engineering"),
        example=(
            "A video call ends with a recording of you, and the caller threatens to send it to your contacts "
            "unless you pay. Paying is followed by another demand."
        ),
        prevention=(
            "Do not accept video calls from strangers or move to private apps at their request.",
            "Cover your camera and check which app has camera permission.",
            "Never send private images to someone you have not met in person.",
            "Report and block immediately; do not negotiate.",
        ),
        simple="Do not pay. Save the messages, block the person, and report at cybercrime.gov.in or call 1930.",
        why=(
            "Blackmailers rely on shame and isolation. Paying proves you will pay again, while reporting "
            "and telling someone you trust removes their main leverage."
        ),
        actions=_REPORT_ACTIONS,
    ),
    _entry(
        "reporting",
        "How and where do I report cyber fraud in India?",
        (
            "report",
            "complaint",
            "1930",
            "helpline",
            "cybercrime",
            "fraud",
            "money lost",
            "where to report",
            "file complaint",
        ),
        "Report early. For money already lost, call the national helpline 1930 first, then file a complaint online with the National Cyber Crime Reporting Portal and inform your bank.",
        (
            "Call 1930 immediately if money has left your account.",
            "File a complaint at https://cybercrime.gov.in/ and keep the acknowledgement number.",
            "Inform your bank and request a freeze or transaction dispute.",
            "Keep screenshots, transaction references, phone numbers and the exact timeline.",
        ),
        CORE_SOURCES,
        ("account_hacked", "upi", "banking"),
        example=(
            "You approve a fake UPI request and 8,000 rupees leaves your account. Call 1930, tell the bank, "
            "and file the portal complaint with the transaction ID and the caller's number."
        ),
        prevention=(
            "Save 1930 and cybercrime.gov.in before an incident so you do not search under pressure.",
            "Keep a note of the exact times and transaction references.",
            "Do not delete the fraudulent messages; they are evidence.",
            "Never pay a 'recovery agent' who promises to get your money back.",
        ),
        simple="Call 1930 if money is gone, then file at cybercrime.gov.in and tell your bank. Keep screenshots.",
        why=(
            "Early reporting lets the bank and authorities try to freeze the receiving account. "
            "A clear timeline and transaction ID make the complaint actionable."
        ),
        actions=_REPORT_ACTIONS,
    ),
)

_EXTRA_ENTRIES: tuple[KnowledgeEntry, ...] = (
    _entry(
        "money_lost",
        "Money has already left my account",
        (
            "lost money",
            "money lost",
            "money gone",
            "money deducted",
            "amount debited",
            "fraud transaction",
            "unauthorised transaction",
            "unauthorized transaction",
            "scammed money",
            "i paid a scammer",
        ),
        "Treat this as urgent. Call 1930 and your bank now, before reporting online. Early action gives the bank a chance to freeze the receiving account.",
        (
            "Call 1930 immediately and note the complaint or reference number.",
            "Call your bank's fraud desk and ask them to freeze the card or account and dispute the transaction.",
            "File a complaint at https://cybercrime.gov.in/ with the transaction ID, amount and time.",
            "Keep screenshots, receipts, caller numbers and messages. Do not pay anyone who promises recovery.",
        ),
        CORE_SOURCES,
        ("reporting", "upi", "account_hacked"),
        example=(
            "A fake support agent talks you into a transfer. Within minutes you can call 1930, "
            "ask the bank to freeze the account, and file the portal complaint with the UTR number."
        ),
        prevention=(
            "Act in the first hour; delayed reports are much harder to recover.",
            "Never pay a 'recovery agent' or share your OTP with one.",
            "Ask the bank to block cards and reset net-banking access if credentials were shared.",
            "Record the exact timeline while it is fresh.",
        ),
        simple="Call 1930 now, tell your bank, then file at cybercrime.gov.in. Keep every receipt and message.",
        why=(
            "Fraudsters move money through several accounts quickly. A fast helpline call and bank freeze "
            "can catch a transfer before it is withdrawn."
        ),
        actions=_REPORT_ACTIONS,
    ),
    _entry(
        "suspicious_message",
        "A message looks suspicious and I am not sure what to do",
        (
            "suspicious message",
            "strange message",
            "weird message",
            "unknown message",
            "unexpected message",
            "got a message",
            "received a message",
            "is this a scam",
            "scam message",
            "message looks suspicious",
            "doubtful message",
            "someone messaged me",
        ),
        "Do not reply, tap links or send money. Check the sender through a channel you already trust, and treat urgency, prizes and payment requests as warning signs.",
        (
            "Stop engaging. Do not reply, call back or open attachments.",
            "Check the organisation through its official app or a number you find yourself.",
            "Never share an OTP, PIN, password, card number or Aadhaar details.",
            "Save the message, then report and block the sender.",
        ),
        CORE_SOURCES,
        ("whatsapp_scam", "sms_phishing", "phishing", "reporting"),
        example=(
            "An unknown number says your account will be closed unless you confirm details today. "
            "The sender is not your bank, and the link goes to an unrelated domain."
        ),
        prevention=(
            "Judge the request, not the logo: urgency plus payment or credentials is a scam pattern.",
            "Verify through an official app or printed number, never through the message.",
            "Do not forward the message to friends before removing your personal details.",
            "Report and block; do not argue with the sender.",
        ),
        simple="Do not reply or click. Check with the real organisation using its official app, then report and block.",
        why=(
            "Most message scams rely on a quick reaction. Pausing to verify through a separate, "
            "trusted channel breaks the fraud before money or credentials are shared."
        ),
        actions=(_SCAN_SMS, _SCAN_WHATSAPP, _SCAN_SCREENSHOT),
        quick_replies=("It was on WhatsApp", "It was an SMS", "It was an email", "What should I do?"),
    ),
    _entry(
        "whatsapp_scam",
        "A WhatsApp message, group or call looks like a scam",
        (
            "whatsapp",
            "whats app",
            "whatsapp scam",
            "whatsapp message",
            "whatsapp call",
            "unknown group",
            "telegram group",
            "forwarded message",
            "wrong number message",
        ),
        "WhatsApp scams use forwarded offers, fake support, investment groups and 'wrong number' chats. The app is genuine; the sender may not be. Verify outside WhatsApp and never share codes or money.",
        (
            "Do not reply to unknown numbers or join groups you did not expect.",
            "Do not share the six-digit code that WhatsApp sends you; it transfers your account.",
            "Turn on two-step verification in WhatsApp settings.",
            "Report and block the sender, then report fraud at cybercrime.gov.in or call 1930.",
        ),
        (_WHATSAPP, *CORE_SOURCES),
        ("suspicious_message", "job", "investment", "otp"),
        example=(
            "A 'wrong number' starts a friendly chat, then invites you to an investment group with "
            "guaranteed profits. The app shows fake gains and blocks withdrawals."
        ),
        prevention=(
            "Enable two-step verification and review linked devices.",
            "Never share the registration code, even with someone claiming to be WhatsApp support.",
            "Leave groups that promise guaranteed returns or paid tasks.",
            "Verify businesses through their official website, not a forwarded link.",
        ),
        simple="Do not share your WhatsApp code or money. Enable two-step verification, then report and block.",
        why=(
            "A WhatsApp account is tied to your phone number. Whoever has the registration code can take over "
            "the account and message your contacts as you."
        ),
        actions=(_SCAN_WHATSAPP, Action("WhatsApp setup help", "/download#whatsapp-setup-title", "internal")),
        quick_replies=("It said I won money", "It offered a work-from-home job", "Give an example"),
    ),
    _entry(
        "sms_phishing",
        "An SMS contains a link, a threat or a payment request",
        (
            "sms",
            "text message",
            "sms scam",
            "sms link",
            "bulk sms",
            "text scam",
            "message on my phone",
            "smishing",
        ),
        "SMS is easy to spoof: the sender name can look like a bank even when the message is fake. Do not use links in unexpected texts; open the official app instead.",
        (
            "Do not tap the link or call the number in the SMS.",
            "Open the organisation's official app or type its address yourself.",
            "Forward the SMS to 1909 to report spam, and report fraud at cybercrime.gov.in.",
            "If you already shared details, call your bank and 1930.",
        ),
        (_CERT_IN, *CORE_SOURCES),
        ("phishing", "banking", "parcel", "otp"),
        example=(
            "An SMS appears under the name of a bank and says the debit card is blocked. "
            "The link opens a lookalike page asking for card and OTP details."
        ),
        prevention=(
            "Treat sender names as unverified; they can be spoofed.",
            "Do not install apps from links in SMS.",
            "Report spam to 1909 and delete the message.",
            "Check your account in the official bank app if you are worried.",
        ),
        simple="Do not tap links in unexpected SMS. Open the official app and report the message.",
        why=(
            "SMS sender IDs are not a reliable proof of identity. Scammers rent or spoof them, "
            "so the same message can look exactly like a real bank alert."
        ),
        actions=(_SCAN_SMS, _SCAN_URL),
    ),
    _entry(
        "email_phishing",
        "An email asks me to sign in, pay or open an attachment",
        (
            "email",
            "e-mail",
            "gmail",
            "email scam",
            "mail attachment",
            "invoice attachment",
            "email link",
            "phishing email",
            "mail from bank",
        ),
        "Email phishing copies logos, signatures and reply addresses. Check the real sender domain, and never sign in through a link in an unexpected email.",
        (
            "Do not open attachments or click links in unexpected email.",
            "Check the sender's full address, not just the display name.",
            "Open the service in a new tab by typing its address, then check the message there.",
            "Report the email to your provider and at cybercrime.gov.in if money or data was lost.",
        ),
        (_CERT_IN, *CORE_SOURCES),
        ("phishing", "banking", "password", "suspicious_message"),
        example=(
            "An email that looks like a bank statement says a password expires today. The reply-to address "
            "is a free mail account, and the link leads to a credential page."
        ),
        prevention=(
            "Hover over links to see the real destination before clicking.",
            "Do not open unexpected invoices or archives, even from known contacts.",
            "Use two-factor authentication on email and banking accounts.",
            "Report phishing to your email provider so others are protected.",
        ),
        simple="Do not click. Check the sender's real address, then open the bank or service yourself in a new tab.",
        why=(
            "Display names and logos are trivial to copy. The sender domain and the link destination "
            "are much harder to disguise, so they are the details worth checking."
        ),
        actions=(_SCAN_EMAIL, _SCAN_URL),
    ),
    _entry(
        "password",
        "How do I keep passwords and logins safe?",
        (
            "password",
            "passphrase",
            "strong password",
            "password manager",
            "two factor",
            "two step verification",
            "2fa",
            "login security",
            "change password",
            "password safety",
        ),
        "Use a long, unique password for every important account, store them in a password manager, and turn on two-factor authentication. Never reuse your bank password anywhere else.",
        (
            "Make passwords at least 12-16 characters; length matters more than symbols.",
            "Use a different password for email, banking and social accounts.",
            "Turn on two-factor authentication, preferably an authenticator app rather than SMS.",
            "If a password may be exposed, change it immediately and review active sessions.",
        ),
        (_CISA_PASSWORDS, _CERT_IN),
        ("otp", "account_hacked", "privacy"),
        example=(
            "The same password is used for email, shopping and banking. One shopping-site breach lets "
            "an attacker try the same login on your bank and email."
        ),
        prevention=(
            "Use a reputable password manager to generate and store unique passwords.",
            "Enable two-factor authentication on email first; it is the recovery key for other accounts.",
            "Do not share passwords in chat, email or calls, even with 'support'.",
            "Check haveibeenpwned.com for known breaches and change exposed passwords.",
        ),
        simple="Use a long, different password for each account and turn on two-factor authentication.",
        why=(
            "Attackers reuse leaked passwords across sites. A unique password limits one breach to one account, "
            "and two-factor authentication blocks a login even when the password is stolen."
        ),
        actions=(Action("Learn password safety", "/resources#academy", "internal"), _SCAN_URL),
    ),
    _entry(
        "social_engineering",
        "Someone is pressuring or pretending to be someone I trust",
        (
            "social engineering",
            "pretending to be",
            "impersonation",
            "pressure",
            "urgency",
            "acting as support",
            "fake officer",
            "fake friend",
            "someone is manipulating me",
            "trust me",
        ),
        "Social engineering attacks your trust, not your software. Urgency, authority, secrecy and a request for money or codes are the recurring pattern.",
        (
            "Slow down and verify the person through a channel you already know.",
            "Do not let anyone rush you into a transfer, code or install.",
            "Ask a family member or friend before acting on a large request.",
            "Report impersonation to the real organisation and at cybercrime.gov.in.",
        ),
        (_CERT_IN, *CORE_SOURCES),
        ("digital_arrest", "otp", "account_hacked", "suspicious_message"),
        example=(
            "A caller claims to be from your bank's fraud team and warns that your account is at risk. "
            "They ask you to move money to a 'safe account' while the call continues."
        ),
        prevention=(
            "Hang up and call the organisation on its official number.",
            "Remember that no real support agent needs your OTP or remote access.",
            "Do not keep the call secret or act while frightened.",
            "Verify unusual requests with someone you trust before paying.",
        ),
        simple="Stop and check the person through an official number. Urgency and secrecy are warning signs.",
        why=(
            "Fraudsters imitate authority and create a deadline so you act before thinking. "
            "Independent verification breaks the story they are trying to keep you inside."
        ),
        actions=(Action("Open emergency help", "/protection#emergency", "internal"), _SCAN_SMS),
    ),
    _entry(
        "privacy",
        "What happens to my messages and personal data?",
        (
            "privacy",
            "my data",
            "do you store",
            "do you save",
            "personal information",
            "tracking",
            "what happens to my message",
            "is this private",
            "data protection",
            "delete my data",
        ),
        "The website scans are processed for the request and the assistant keeps only short-lived routing context in memory, never your raw message. The Chrome extension works locally by default.",
        (
            "Do not paste real OTPs, passwords, card numbers or private documents into any assistant.",
            "Use the Chrome extension for local checks; hosted answers need explicit consent each time.",
            "Session memory holds topic, language and channel only, and is cleared on reset or expiry.",
            "Read the privacy page for the exact data flow and retention limits.",
        ),
        (
            Source("Extension privacy", "https://cg-shield.vercel.app/extension-privacy"),
            Source("Privacy and security documentation", "https://github.com/charan-am/CyberScamDetection"),
        ),
        ("project", "extension_help", "password"),
        example=(
            "You paste a suspicious SMS with your name in it. The scan returns a result, and the assistant "
            "remembers only that the topic was an SMS scam, not the message text."
        ),
        prevention=(
            "Remove names, account numbers and codes before sharing a message for analysis.",
            "Use the local extension when you do not want to send text anywhere.",
            "Clear the chat when you are finished.",
            "Check the privacy page before enabling any hosted feature.",
        ),
        simple="The assistant keeps only topic and language in memory, not your raw message. Never paste real codes.",
        why=(
            "Short-lived, non-content context makes follow-ups work without building a profile of the user. "
            "Raw messages are not needed after a reply is produced."
        ),
        actions=(Action("Privacy and permissions", "/extension-privacy", "internal"),),
    ),
    _entry(
        "website_help",
        "How do I use the CG Smart Shield website?",
        (
            "website",
            "how to use",
            "use the website",
            "scanner",
            "scan page",
            "scan a message",
            "scan sms",
            "scan a link",
            "scan",
            "where do i scan",
            "cg smart shield website",
            "check a message",
            "check a link",
        ),
        "Open Scan, choose the message, link or image tab, then paste the text or upload a screenshot. The result separates the trained SMS model's evidence from rule-based warning signs.",
        (
            "Go to /scan and choose Messages, Links or Images.",
            "Paste the message text or upload a screenshot; do not include real OTPs or passwords.",
            "Read the warning signs and the guidance separately from the model score.",
            "Use the emergency page if money has already moved.",
        ),
        (_SITE, _REPO),
        ("extension_help", "project", "phishing"),
        example=(
            "To check an SMS, open Scan, select Messages and SMS, paste the text, and press Scan. "
            "The result shows the model's label and the rule indicators it found."
        ),
        prevention=(
            "Remove personal details before pasting a message.",
            "Use the right tab: SMS text, a URL, or an image screenshot.",
            "Treat every result as guidance, not a guarantee.",
            "Open links from the result only if you trust the destination.",
        ),
        simple="Open Scan, pick Messages, Links or Images, add the content and read the result.",
        why=(
            "The website runs the same validation and explanation code as the API, so the page, the API "
            "and the extension describe warning signs consistently."
        ),
        actions=(Action("Open the scanner", "/scan", "internal"), _SCAN_SMS, _SCAN_URL),
        quick_replies=("How do I scan an SMS?", "How do I check a link?", "What do the results mean?"),
    ),
    _entry(
        "extension_help",
        "How do I install and use the Chrome extension?",
        (
            "extension",
            "chrome extension",
            "browser extension",
            "addon",
            "install extension",
            "install the extension",
            "toolbar",
            "side panel",
            "cg smart protection",
            "chrome",
            "edge",
            "brave",
        ),
        "CG Smart Protection is a developer-preview extension for desktop Chrome 116+ (and Chromium browsers). Download the ZIP, verify its SHA-256, extract it, then load the folder from chrome://extensions with Developer mode on.",
        (
            "Open Get Protected and download the Chrome ZIP from the Chrome section.",
            "Verify the SHA-256 shown on the page, then extract the ZIP.",
            "Open chrome://extensions, enable Developer mode, choose Load unpacked and select the extracted folder.",
            "Pin CG from the toolbar. Link warnings require your permission; clean results are not guarantees.",
        ),
        (_SITE, _REPO),
        ("download_help", "website_help", "privacy"),
        example=(
            "After loading the folder, select text on a page and use the CG menu, or open the side panel "
            "from the toolbar. The local analyzer explains warning signs without uploading the page."
        ),
        prevention=(
            "Download only from the official CG Smart Shield download page.",
            "Check the checksum before loading the extension.",
            "Keep the extracted folder in place; Chrome loads it from there.",
            "Do not disable browser security warnings to install any extension.",
        ),
        simple="Download the ZIP from Get Protected, extract it, then load the folder in chrome://extensions with Developer mode.",
        why=(
            "The preview is distributed as an unpacked developer build, so Chrome needs the folder rather "
            "than a store install. Verifying the checksum confirms the file matches the published build."
        ),
        actions=(
            Action("Chrome download and setup", "/download#download-chrome", "internal"),
            Action("Privacy and permissions", "/extension-privacy", "internal"),
        ),
        quick_replies=("Where is the Chrome download?", "What permissions does it need?", "How do I check a link?"),
    ),
    _entry(
        "android_help",
        "How do I install the Android app?",
        (
            "android",
            "android app",
            "apk",
            "mobile app",
            "phone app",
            "install on android",
            "android download",
        ),
        "The Android build is a developer-preview APK on the Get Protected page. Download it on the phone, allow installation for that file, and keep Play Protect enabled.",
        (
            "Open Get Protected, expand Other browsers and Android, and choose Android.",
            "Download the APK on the phone and open it from Downloads.",
            "Allow installs from that source only when the system asks, then finish the install.",
            "Do not disable Play Protect; revoke the installer permission afterwards if you granted it.",
        ),
        (_SITE, _REPO),
        ("download_help", "extension_help", "privacy"),
        example=(
            "On an Android phone, the download page detects Android and recommends the APK. "
            "The guide walks through the install and the permission prompt."
        ),
        prevention=(
            "Install only the APK linked from the official download page.",
            "Compare the published checksum when you can.",
            "Keep Play Protect on and do not install from unknown sites.",
            "Remove the installer permission after installation.",
        ),
        simple="Download the APK from Get Protected on your phone, open it, and allow the install when asked.",
        why=(
            "The app is not distributed through a store in this preview, so Android asks you to confirm "
            "installing from the browser or file manager. That permission can be revoked afterwards."
        ),
        actions=(Action("Android download and setup", "/download#download-android", "internal"),),
        quick_replies=("Where is the Android download?", "Is the APK safe to install?", "What does the app do?"),
    ),
    _entry(
        "download_help",
        "Which download should I choose?",
        (
            "download",
            "downloads",
            "install",
            "setup",
            "which file",
            "zip",
            "checksum",
            "version",
            "get protected",
            "download option",
        ),
        "Get Protected lists the Chrome developer build first, then other browsers and Android. Choose the package for your device, verify the SHA-256, and follow the matching setup guide.",
        (
            "Use the recommended card for your browser or phone, or expand Other browsers and Android.",
            "Download the ZIP or APK and compare its SHA-256 with the published value.",
            "Follow the step-by-step guide for that platform.",
            "Keep the original download until the install is confirmed.",
        ),
        (_SITE, _REPO),
        ("extension_help", "android_help", "privacy"),
        example=(
            "On Chrome desktop, use the Chrome card. On Android, expand Other browsers and Android "
            "and choose the Android card. Firefox needs its own package."
        ),
        prevention=(
            "Download only from cg-shield.vercel.app, not from forwarded links.",
            "Verify the checksum before installing.",
            "Do not disable browser or device security to force an install.",
            "Read the permissions page before enabling link checks.",
        ),
        simple="Open Get Protected, pick your browser or Android, check the checksum, and follow the steps.",
        why=(
            "Browsers package extensions differently and Android uses an APK, so each platform has its own "
            "file and install steps. The checksum confirms the file was not altered."
        ),
        actions=(Action("Open downloads", "/download", "internal"),),
        quick_replies=("Chrome setup", "Android setup", "How do I verify the checksum?"),
    ),
    _entry(
        "project",
        "What is CG Smart Shield and how is it built?",
        (
            "project",
            "cg smart shield",
            "what is cg smart shield",
            "what is this",
            "architecture",
            "tech stack",
            "how does this work",
            "about this site",
            "who built this",
            "system design",
        ),
        "CG Smart Shield is a local-first cyber-safety project: a Next.js website, a FastAPI service, a trained English SMS classifier, a Chrome extension and an Android app. Scanners combine model evidence with transparent rules.",
        (
            "The website provides scan, download, protection and resource pages.",
            "The API validates input, runs the SMS model or rule checks and returns explanations.",
            "The Chrome extension analyzes locally by default; hosted answers need explicit consent.",
            "The Android app provides the mobile guidance experience.",
        ),
        (_REPO, _SITE),
        ("ml_methodology", "website_help", "extension_help", "privacy"),
        example=(
            "A message pasted into the website is validated by the API, scored by the SMS model when the "
            "channel is SMS, and combined with rule indicators such as OTP or payment requests."
        ),
        prevention=(
            "Use the official site and downloads only.",
            "Treat results as guidance, not a guarantee.",
            "Read the model card before relying on scores.",
            "Keep the extension and app updated from the official page.",
        ),
        simple="It is a website, API, SMS model, Chrome extension and Android app that explain scam warning signs.",
        why=(
            "The project keeps the model small and inspectable, runs the same service behind the website "
            "and API, and avoids sending data to third parties by default."
        ),
        actions=(Action("Explore the project", "/", "internal"), Action("Read the docs", "https://github.com/charan-am/CyberScamDetection", "external")),
        quick_replies=("How does the model work?", "How accurate is it?", "What can the assistant do?"),
    ),
    _entry(
        "ml_methodology",
        "How was the SMS model trained?",
        (
            "machine learning",
            "ml model",
            "dataset",
            "which dataset",
            "what dataset",
            "training data",
            "tf-idf",
            "tfidf",
            "train test split",
            "training split",
            "split",
            "data split",
            "threshold",
            "decision threshold",
            "f2",
            "seed",
            "how was the model trained",
            "methodology",
            "sms spam collection",
            "uci dataset",
        ),
        "The model is trained on the UCI SMS Spam Collection: 5,574 raw English SMS messages, 430 exact duplicates removed, leaving 5,144 unique messages split 4,115 train, 514 validation and 515 test with seed 42.",
        (
            "Text is converted with TF-IDF word 1-2 grams, min_df 2, max_features 20,000 and sublinear_tf.",
            "Logistic Regression uses liblinear, class_weight balanced, C=10 and max_iter 1000.",
            "The decision threshold 0.27 was chosen on the validation set to maximise F2, then the model was refit on train plus validation.",
            "The held-out test set was used once for the reported metrics.",
        ),
        (_UCI, _SKLEARN, _REPO),
        ("model_performance", "logistic_regression", "model_limits", "project"),
        example=(
            "A message such as 'Congratulations! You won a cash prize, call now' becomes TF-IDF features, "
            "and the model returns a spam probability that is compared with the 0.27 threshold."
        ),
        prevention=(
            "Do not treat the score as proof; read the rule indicators and guidance.",
            "Remember the model is validated only for English SMS.",
            "Check the model card for the exact split and metrics.",
            "Report obvious errors so the limitations stay visible.",
        ),
        simple="It learned from 5,144 unique English SMS messages using TF-IDF and Logistic Regression, then was tested once on 515 held-out messages.",
        why=(
            "Deduplication prevents near-identical messages from leaking across splits, and a validation-only "
            "threshold keeps the test set independent for an honest final estimate."
        ),
        actions=(Action("Read the model card", "https://github.com/charan-am/CyberScamDetection", "external"),),
        quick_replies=("What are the metrics?", "Why Logistic Regression?", "Does it work for WhatsApp?"),
    ),
    _entry(
        "model_performance",
        "How accurate is the SMS model?",
        (
            "accuracy",
            "precision",
            "recall",
            "f1",
            "f1 score",
            "metrics",
            "how accurate",
            "what is the accuracy",
            "model performance",
            "confusion matrix",
            "roc auc",
            "test results",
        ),
        "On the 515 held-out English SMS test messages, the model reached 98.45% accuracy, 89.86% precision, 98.41% recall and 93.94% F1. These numbers apply only to that dataset and channel.",
        (
            "Accuracy 98.45%, precision 89.86%, recall 98.41%, F1 93.94%.",
            "ROC-AUC 99.81% and PR-AUC 98.89%.",
            "Confusion matrix: 445 true negatives, 7 false positives, 1 false negative, 62 true positives.",
            "A keyword baseline reached 68.42% F1, so the model is a clear improvement but not perfect.",
        ),
        (_REPO, _UCI),
        ("ml_methodology", "model_limits", "logistic_regression"),
        example=(
            "Of 515 test messages, the model missed one spam message and flagged seven legitimate messages "
            "as spam. That is why the assistant never calls a message definitely safe."
        ),
        prevention=(
            "Read precision and recall together; accuracy alone can hide errors.",
            "Use the rule indicators as a second signal.",
            "Do not transfer these numbers to WhatsApp, email, screenshots or links.",
            "Treat a clean result as 'no known warning signs', not proof of safety.",
        ),
        simple="It is 98.45% accurate on 515 held-out English SMS messages, but it still misses some spam and flags some normal messages.",
        why=(
            "The test set was untouched during training and threshold selection, so the metrics estimate "
            "performance on similar English SMS. Other channels use different rules and were not validated."
        ),
        actions=(Action("Read the model card", "https://github.com/charan-am/CyberScamDetection", "external"),),
        quick_replies=("What dataset was used?", "What are its limits?", "Why these metrics?"),
    ),
    _entry(
        "logistic_regression",
        "Why use Logistic Regression for the SMS model?",
        (
            "logistic regression",
            "why logistic",
            "why logistic regression",
            "algorithm",
            "classifier choice",
            "why not neural",
            "why not deep learning",
            "model choice",
        ),
        "Logistic Regression is small, fast on a CPU, interpretable through its TF-IDF coefficients and well suited to a few thousand labelled SMS messages. It needs no GPU, paid API or large training corpus.",
        (
            "It produces calibrated probabilities that support a tunable threshold.",
            "class_weight balanced handles the ham/spam imbalance without discarding data.",
            "The linear weights can be inspected, which supports honest explanations.",
            "A larger model would add cost and complexity without evidence of better performance on this dataset.",
        ),
        (_SKLEARN, _REPO),
        ("ml_methodology", "model_performance", "model_limits"),
        example=(
            "Words such as 'prize', 'claim' and 'urgent' can carry positive spam weights, while ordinary "
            "conversation words carry negative weights, and the sigmoid turns the sum into a probability."
        ),
        prevention=(
            "Choose a model that matches the data size and deployment constraints.",
            "Evaluate against a simple baseline before adding complexity.",
            "Keep the test set independent of model selection.",
            "Document limitations alongside the metrics.",
        ),
        simple="It is small, fast, explainable and works well on a few thousand SMS messages without a GPU.",
        why=(
            "With roughly 5,000 unique messages, a simple linear model is easier to validate and deploy than a "
            "deep model, and its coefficients make the warning signs inspectable."
        ),
        actions=(Action("Read the model card", "https://github.com/charan-am/CyberScamDetection", "external"),),
        quick_replies=("What are the metrics?", "What dataset was used?", "What are its limits?"),
    ),
    _entry(
        "model_limits",
        "What the SMS model can and cannot tell you",
        (
            "every spam",
            "all spam",
            "spam mean scam",
            "is every spam message a scam",
            "spam message a scam",
            "model limitation",
            "false positive",
            "language support",
            "language",
            "languages",
            "kannada",
            "hindi",
            "kannada sms",
            "hindi sms",
            "work in kannada",
            "work in hindi",
            "whatsapp accuracy",
            "email accuracy",
            "does it work for whatsapp",
            "does it work for email",
        ),
        "No. 'Spam' is a message category, not a legal verdict: some spam is annoying marketing, and some scams look like ordinary conversation. The model is validated only for English SMS and can miss or misclassify messages.",
        (
            "Use the score as one signal among several, never as proof.",
            "Read the rule indicators and the guidance for the specific channel.",
            "Do not assume WhatsApp, email, screenshots, QR codes or URLs have the same accuracy.",
            "If money or credentials are involved, act on the warning signs regardless of the score.",
        ),
        (_REPO, _UCI),
        ("model_performance", "ml_methodology", "suspicious_message"),
        example=(
            "A legitimate offer from a shop may be labelled spam, while a polite scam message with no typical "
            "spam words may be missed. The rules and your own verification still matter."
        ),
        prevention=(
            "Never rely on a single automated label for a financial decision.",
            "Check the sender and the request independently.",
            "Remember that translated guidance does not make the model multilingual.",
            "Report clear errors and keep the limitations documented.",
        ),
        simple="No. Spam is not always a crime, and a scam can look normal. The model only understands English SMS and can be wrong.",
        why=(
            "The training labels describe bulk or unwanted SMS, not criminal intent, and the model has only "
            "seen English SMS. Other channels and languages fall outside its validated scope."
        ),
        actions=(Action("Scan a message", "/scan?group=messages&mode=sms", "internal"), Action("Read the model card", "https://github.com/charan-am/CyberScamDetection", "external")),
        quick_replies=("What are the metrics?", "Does it work in Kannada?", "What should I do instead?"),
    ),
)

def _with_locales(entry: KnowledgeEntry) -> KnowledgeEntry:
    translations = LOCALES.get(entry.id, {})
    pairs = tuple(
        (code, translations[code])
        for code in ("kn", "hi")
        if code in translations
    )
    if not pairs:
        return entry
    return replace(entry, locales=pairs)


ENTRIES: tuple[KnowledgeEntry, ...] = tuple(
    _with_locales(entry) for entry in _CORE_ENTRIES + _EXTRA_ENTRIES
)
BY_ID = {entry.id: entry for entry in ENTRIES}


def entry_locale(entry: KnowledgeEntry, language: str) -> LocalizedEntry | None:
    for code, localized in entry.locales:
        if code == language:
            return localized
    return None


def localized_entry(entry: KnowledgeEntry, language: str) -> KnowledgeEntry:
    """Return an entry whose main text is translated, keeping the same sources."""
    localized = entry_locale(entry, language)
    if localized is None:
        return entry
    return replace(
        entry,
        summary=localized.summary,
        steps=localized.steps,
        simple=localized.simple or entry.simple,
        locales=entry.locales,
    )
