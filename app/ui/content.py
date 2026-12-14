"""Static presentation copy shared by the eight sections."""

from __future__ import annotations

#: Size of the automated Python suite at this release. Updated only after the
#: full suite has actually been run.
TEST_COUNT = 415

EXAMPLES = (
    {
        "key": "lottery",
        "label": "Fake lottery",
        "text": (
            "Congratulations! Your mobile number won Rs 25,00,000 in the KBC "
            "lucky draw. To claim the prize, pay Rs 6,500 processing fee and "
            "send your bank details and OTP on WhatsApp within 24 hours."
        ),
    },
    {
        "key": "otp",
        "label": "OTP request",
        "text": (
            "Dear customer, your SBI account will be blocked today. Share the "
            "6-digit OTP sent to your phone with our verification officer to "
            "complete your KYC immediately."
        ),
    },
    {
        "key": "upi",
        "label": "UPI payment",
        "text": (
            "Your electricity bill of Rs 1,899 is overdue. Pay immediately "
            "through this UPI collect request to avoid disconnection tonight: "
            "upi://pay?pa=electricity-help@okaxis"
        ),
    },
    {
        "key": "ordinary",
        "label": "Ordinary SMS",
        "text": "Hi, I will be home late tonight. Please start dinner without me.",
    },
    {
        "key": "kannada",
        "label": "Kannada message",
        "text": (
            "à²¨à²¿à²®à³à²® à²¬à³à²¯à²¾à²‚à²•à³ à²–à²¾à²¤à³† à²¬à³à²²à²¾à²•à³ à²†à²—à²¿à²¦à³†. à²µà²¿à²µà²°à²—à²³à²¨à³à²¨à³ à²¨à²µà³€à²•à²°à²¿à²¸à²²à³ à²ˆ à²²à²¿à²‚à²•à³ "
            "à²’à²¤à³à²¤à²¿à²°à²¿. OTP à²…à²¨à³à²¨à³ à²¯à²¾à²°à²¿à²—à³‚ à²¹à²‚à²šà²¿à²•à³Šà²³à³à²³à²¬à³‡à²¡à²¿."
        ),
    },
    {
        "key": "mixed",
        "label": "Mixed script",
        "text": "Your KYC à²®à³à²—à²¿à²¦à²¿à²²à³à²². Update immediately or your account will be blocked.",
    },
)

FEATURES = (
    {
        "slug": "detection",
        "icon": "search",
        "title": "AI message detection",
        "body": (
            "Paste or share an SMS. A TF-IDF logistic-regression model gives a "
            "flagged / not-flagged result and shows the exact words behind it."
        ),
        "cta": "Analyze a message",
        "page": "Message Detection",
    },
    {
        "slug": "awareness",
        "icon": "book",
        "title": "Cyber awareness",
        "body": (
            "Seven curated Indian scam categories with warning signs, prevention "
            "steps and reporting guidance in English and Kannada."
        ),
        "cta": "Explore awareness",
        "page": "Cyber Awareness",
    },
    {
        "slug": "mobile",
        "icon": "phone",
        "title": "Android mobile protection",
        "body": (
            "Share a suspicious SMS straight from Android to the app. Nothing is "
            "read from your inbox and nothing is monitored in the background."
        ),
        "cta": "See mobile protection",
        "page": "Mobile Protection",
    },
    {
        "slug": "performance",
        "icon": "chart",
        "title": "Model analytics",
        "body": (
            "Held-out accuracy, precision, recall, F1, ROC-AUC, PR-AUC, a "
            "confusion matrix and honest baseline comparisons."
        ),
        "cta": "View model performance",
        "page": "Model Performance",
    },
)
