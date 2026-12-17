import raw from "@/data/videos.json";

export type VideoLanguage = "English" | "Kannada" | "Hindi";

export interface VideoItem {
  id: string;
  title: string;
  language: VideoLanguage;
  topic: string;
  source: string;
  page: string;
  src: string;
  size_mb: number;
  language_basis: string;
  verified: boolean;
}

export interface VideoDataset {
  last_verified: string;
  note: string;
  languages: VideoLanguage[];
  items: VideoItem[];
}

export const VIDEOS = raw as VideoDataset;

export const VIDEO_TOPICS: { id: string; label: string }[] = [
  { id: "otp", label: "OTP & PIN" },
  { id: "upi", label: "UPI & refunds" },
  { id: "banking", label: "Banking & KYC" },
  { id: "whatsapp", label: "WhatsApp" },
  { id: "digital-arrest", label: "Digital arrest" },
  { id: "phishing", label: "Phishing & links" },
  { id: "fake-jobs", label: "Fake jobs" },
  { id: "investment", label: "Investment fraud" },
  { id: "malicious-apk", label: "Malicious apps" },
  { id: "customer-care", label: "Customer care" },
  { id: "qr", label: "QR fraud" },
  { id: "fake-loans", label: "Fake loans" },
  { id: "reporting", label: "Reporting" },
];

export const LANGUAGE_CODES: Record<VideoLanguage, string> = {
  English: "en-IN",
  Kannada: "kn-IN",
  Hindi: "hi-IN",
};

/**
 * Short, project-authored safety messages. The Kannada and Hindi versions are
 * simple translations and are labelled as pending native review in the UI; they
 * are never presented as reviewed government copy.
 */
export const SAFETY_FALLBACKS: Record<
  string,
  { English: string; Kannada: string; Hindi: string }
> = {
  otp: {
    English:
      "No bank, police officer or company will ask for your OTP. Never share it. If you already did, call 1930 and your bank now.",
    Kannada:
      "ನಿಮ್ಮ OTP ಅನ್ನು ಯಾವುದೇ ಬ್ಯಾಂಕ್, ಪೊಲೀಸ್ ಅಧಿಕಾರಿ ಅಥವಾ ಕಂಪನಿ ಕೇಳುವುದಿಲ್ಲ. ಅದನ್ನು ಎಂದಿಗೂ ಹಂಚಿಕೊಳ್ಳಬೇಡಿ. ಹಂಚಿಕೊಂಡಿದ್ದರೆ, ಈಗಲೇ 1930 ಮತ್ತು ನಿಮ್ಮ ಬ್ಯಾಂಕ್ಗೆ ಕರೆ ಮಾಡಿ.",
    Hindi:
      "आपका OTP कोई बैंक, पुलिस अधिकारी या कंपनी नहीं मांगती। इसे कभी साझा न करें। अगर साझा कर दिया है, तो अभी 1930 और अपने बैंक को कॉल करें।",
  },
  whatsapp: {
    English:
      "Verify the sender through another channel. Do not install APKs or open links sent by unknown contacts.",
    Kannada:
      "ಕಳುಹಿಸಿದವರನ್ನು ಬೇರೆ ಮಾರ್ಗದಲ್ಲಿ ಪರಿಶೀಲಿಸಿ. ಅಪರಿಚಿತರಿಂದ ಬಂದ APK ಅಥವಾ ಲಿಂಕ್ ತೆರೆಯಬೇಡಿ.",
    Hindi:
      "भेजने वाले की पुष्टि किसी दूसरे माध्यम से करें। अनजान संपर्कों से आए APK या लिंक न खोलें।",
  },
  upi: {
    English:
      "A UPI PIN is only needed to send money, never to receive it. Do not approve a collect request you did not expect.",
    Kannada:
      "ಹಣ ಕಳುಹಿಸಲು ಮಾತ್ರ UPI PIN ಬೇಕು, ಸ್ವೀಕರಿಸಲು ಅಲ್ಲ. ನಿರೀಕ್ಷಿಸದ ಕಲೆಕ್ಟ್ ವಿನಂತಿಯನ್ನು ಅನುಮೋದಿಸಬೇಡಿ.",
    Hindi:
      "UPI PIN केवल पैसे भेजने के लिए होता है, प्राप्त करने के लिए नहीं। जिस collect request की उम्मीद नहीं है, उसे approve न करें।",
  },
  qr: {
    English:
      "Scan only QR codes you expected. Check the payee name and amount before paying; the name inside a QR is self-declared.",
    Kannada:
      "ನೀವು ನಿರೀಕ್ಷಿಸಿದ QR ಕೋಡ್ಗಳನ್ನು ಮಾತ್ರ ಸ್ಕ್ಯಾನ್ ಮಾಡಿ. ಪಾವತಿಸುವ ಮೊದಲು ಹಣ ಪಡೆಯುವವರ ಹೆಸರು ಮತ್ತು ಮೊತ್ತವನ್ನು ಪರಿಶೀಲಿಸಿ.",
    Hindi:
      "केवल अपेक्षित QR कोड ही स्कैन करें। भुगतान से पहले प्राप्तकर्ता का नाम और राशि जांचें।",
  },
  "customer-care": {
    English:
      "Find the company's number on its official website or app. Do not call a number from a search ad or a forwarded message.",
    Kannada:
      "ಕಂಪನಿಯ ಅಧಿಕೃತ ವೆಬ್ಸೈಟ್ ಅಥವಾ ಆ್ಯಪ್ನಿಂದ ಸಂಖ್ಯೆ ಪಡೆಯಿರಿ. ಹುಡುಕಾಟ ಜಾಹೀರಾತು ಅಥವಾ ಫಾರ್ವರ್ಡ್ ಸಂದೇಶದ ಸಂಖ್ಯೆಗೆ ಕರೆ ಮಾಡಬೇಡಿ.",
    Hindi:
      "कंपनी का नंबर उसकी आधिकारिक वेबसाइट या ऐप से लें। सर्च विज्ञापन या फॉरवर्ड संदेश के नंबर पर कॉल न करें।",
  },
  delivery: {
    English:
      "Check the parcel only in the delivery company's official app. Do not pay a customs or redelivery fee from an SMS link.",
    Kannada:
      "ಡೆಲಿವರಿ ಕಂಪನಿಯ ಅಧಿಕೃತ ಆ್ಯಪ್ನಲ್ಲಿ ಮಾತ್ರ ಪಾರ್ಸೆಲ್ ಪರಿಶೀಲಿಸಿ. SMS ಲಿಂಕ್ನಿಂದ ಕಸ್ಟಮ್ಸ್ ಅಥವಾ ಮರು-ಡೆಲಿವರಿ ಶುಲ್ಕ ಪಾವತಿಸಬೇಡಿ.",
    Hindi:
      "पार्सल की जांच केवल डिलीवरी कंपनी के आधिकारिक ऐप में करें। SMS लिंक से कस्टम या रीडिलीवरी शुल्क न दें।",
  },
  "fake-jobs": {
    English:
      "A real job does not ask you to pay a registration, training or deposit fee. Verify the employer independently.",
    Kannada:
      "ನಿಜವಾದ ಉದ್ಯೋಗವು ನೋಂದಣಿ, ತರಬೇತಿ ಅಥವಾ ಠೇವಣಿ ಶುಲ್ಕ ಕೇಳುವುದಿಲ್ಲ. ಉದ್ಯೋಗದಾತರನ್ನು ಸ್ವತಂತ್ರವಾಗಿ ಪರಿಶೀಲಿಸಿ.",
    Hindi:
      "असली नौकरी पंजीकरण, प्रशिक्षण या जमा शुल्क नहीं मांगती। नियोक्ता की स्वतंत्र रूप से पुष्टि करें।",
  },
  investment: {
    English:
      "Guaranteed high returns are a warning sign. Check the entity on SEBI's official site and never send money to a personal account.",
    Kannada:
      "ಖಾತರಿಯ ಹೆಚ್ಚಿನ ಲಾಭವು ಅಪಾಯದ ಸೂಚನೆ. SEBI ಅಧಿಕೃತ ಸೈಟ್ನಲ್ಲಿ ಪರಿಶೀಲಿಸಿ ಮತ್ತು ವೈಯಕ್ತಿಕ ಖಾತೆಗೆ ಹಣ ಕಳುಹಿಸಬೇಡಿ.",
    Hindi:
      "गारंटीड ऊंचा रिटर्न खतरे का संकेत है। SEBI की आधिकारिक साइट पर जांच करें और व्यक्तिगत खाते में पैसा न भेजें।",
  },
  "digital-arrest": {
    English:
      "No police or government agency arrests people over a video call or demands money to avoid arrest. Disconnect and call 1930.",
    Kannada:
      "ಯಾವುದೇ ಪೊಲೀಸ್ ಅಥವಾ ಸರ್ಕಾರಿ ಸಂಸ್ಥೆ ವೀಡಿಯೊ ಕರೆಯಲ್ಲಿ ಬಂಧಿಸುವುದಿಲ್ಲ ಅಥವಾ ಬಂಧನ ತಪ್ಪಿಸಲು ಹಣ ಕೇಳುವುದಿಲ್ಲ. ಕರೆ ಕಡಿತಗೊಳಿಸಿ 1930 ಗೆ ಕರೆ ಮಾಡಿ.",
    Hindi:
      "कोई पुलिस या सरकारी एजेंसी वीडियो कॉल पर गिरफ्तार नहीं करती या गिरफ्तारी से बचने के लिए पैसे नहीं मांगती। कॉल काटें और 1930 पर कॉल करें।",
  },
  phishing: {
    English:
      "Do not open the link. Check the registered domain before the first slash; a padlock only means the connection is encrypted.",
    Kannada:
      "ಲಿಂಕ್ ತೆರೆಯಬೇಡಿ. ಮೊದಲ ಸ್ಲಾಶ್ಗಿಂತ ಮೊದಲು ನೋಂದಾಯಿತ ಡೊಮೇನ್ ಪರಿಶೀಲಿಸಿ; ಪ್ಯಾಡ್ಲಾಕ್ ಎಂದರೆ ಸಂಪರ್ಕ ಮಾತ್ರ ಗೂಢಲಿಪೀಕರಣಗೊಂಡಿದೆ.",
    Hindi:
      "लिंक न खोलें। पहले स्लैश से पहले पंजीकृत डोमेन जांचें; पैडलॉक का मतलब केवल एन्क्रिप्टेड कनेक्शन है।",
  },
  "malicious-apk": {
    English:
      "Do not install apps sent as links or files. Use only the official app store, and never grant remote-access apps to a caller.",
    Kannada:
      "ಲಿಂಕ್ ಅಥವಾ ಫೈಲ್ ಆಗಿ ಬಂದ ಆ್ಯಪ್ಗಳನ್ನು ಇನ್ಸ್ಟಾಲ್ ಮಾಡಬೇಡಿ. ಅಧಿಕೃತ ಆ್ಯಪ್ ಸ್ಟೋರ್ ಮಾತ್ರ ಬಳಸಿ ಮತ್ತು ಕರೆ ಮಾಡಿದವರಿಗೆ ರಿಮೋಟ್ ಆ್ಯಕ್ಸೆಸ್ ನೀಡಬೇಡಿ.",
    Hindi:
      "लिंक या फाइल के रूप में भेजे गए ऐप इंस्टॉल न करें। केवल आधिकारिक ऐप स्टोर का उपयोग करें और कॉल करने वाले को रिमोट एक्सेस न दें।",
  },
  reporting: {
    English:
      "Call 1930 immediately and file at cybercrime.gov.in. Keep screenshots, transaction IDs and the caller's number.",
    Kannada:
      "ತಕ್ಷಣ 1930 ಗೆ ಕರೆ ಮಾಡಿ ಮತ್ತು cybercrime.gov.in ನಲ್ಲಿ ದೂರು ದಾಖಲಿಸಿ. ಸ್ಕ್ರೀನ್ಶಾಟ್, ವಹಿವಾಟು ಐಡಿ ಮತ್ತು ಕರೆ ಮಾಡಿದವರ ಸಂಖ್ಯೆ ಇಟ್ಟುಕೊಳ್ಳಿ.",
    Hindi:
      "तुरंत 1930 पर कॉल करें और cybercrime.gov.in पर शिकायत दर्ज करें। स्क्रीनशॉट, लेनदेन आईडी और कॉल करने वाले का नंबर रखें।",
  },
  banking: {
    English:
      "If money moved, call 1930 and your bank now. Never pay a recovery agent.",
    Kannada:
      "ಹಣ ಹೋಗಿದ್ದರೆ, ಈಗಲೇ 1930 ಮತ್ತು ನಿಮ್ಮ ಬ್ಯಾಂಕ್ಗೆ ಕರೆ ಮಾಡಿ. ರಿಕವರಿ ಏಜೆಂಟ್ಗೆ ಹಣ ಕೊಡಬೇಡಿ.",
    Hindi:
      "अगर पैसा चला गया है, तो अभी 1930 और अपने बैंक को कॉल करें। रिकवरी एजेंट को पैसा न दें।",
  },
  "fake-loans": {
    English:
      "Use only lenders regulated by RBI. An instant loan that asks for an upfront fee or access to your contacts is a trap.",
    Kannada:
      "RBI ನಿಯಂತ್ರಿತ ಸಾಲದಾತರನ್ನು ಮಾತ್ರ ಬಳಸಿ. ಮುಂಗಡ ಶುಲ್ಕ ಅಥವಾ ನಿಮ್ಮ ಸಂಪರ್ಕಗಳಿಗೆ ಪ್ರವೇಶ ಕೇಳುವ ತಕ್ಷಣದ ಸಾಲ ಮೋಸ.",
    Hindi:
      "केवल RBI-नियंत्रित ऋणदाताओं का उपयोग करें। तुरंत ऋण जो अग्रिम शुल्क या आपके संपर्कों तक पहुंच मांगे, वह जाल है।",
  },
};

export function fallbackFor(topic: string, language: VideoLanguage): string {
  const entry = SAFETY_FALLBACKS[topic];
  if (entry) return entry[language];
  return SAFETY_FALLBACKS.reporting[language];
}

export function videosFor(language: VideoLanguage, topic: string): VideoItem[] {
  return VIDEOS.items.filter(
    (item) => item.language === language && (topic === "all" || item.topic === topic),
  );
}
