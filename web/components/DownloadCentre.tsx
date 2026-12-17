"use client";

import { useEffect, useRef, useState } from "react";
import { PlatformIcon, type PlatformId } from "./PlatformIcon";
import releaseJson from "@/public/downloads/release.json";

type ArtifactKey = "chrome" | "edge" | "firefox" | "brave" | "opera" | "android";

interface ArtifactRecord {
  file: string;
  bytes: number;
  sha256: string;
}

const RELEASE = releaseJson as {
  version: string;
  releaseLabel: string;
  artifacts: Record<string, ArtifactRecord>;
};

interface PlatformCard {
  id: ArtifactKey;
  icon: PlatformId;
  name: string;
  artifact: string;
  compatibility: string;
  storeStatus: string;
  extraNote?: string;
  instructions: string[];
  permissions: string[];
  privacy: string;
  releaseNotes: string[];
}

const PLATFORMS: PlatformCard[] = [
  {
    id: "chrome",
    icon: "chrome",
    name: "CG Shield for Chrome",
    artifact: "chrome",
    compatibility: "Google Chrome 116+ on Windows, macOS, Linux or ChromeOS (desktop).",
    storeStatus: "Developer Preview - manual installation. Not published in the Chrome Web Store.",
    instructions: [
      "Download the ZIP and extract it to a folder you can find again.",
      "Open chrome://extensions and switch on Developer mode.",
      "Choose Load unpacked and select the extracted folder that contains manifest.json.",
      "Click the puzzle-piece icon and pin CG Shield. Open the popup to run a manual check.",
    ],
    permissions: [
      "Install-time: activeTab, contextMenus, storage, scripting, sidePanel.",
      "Optional host access: requested for a tab, approved site or hosted service you select.",
      "No history, cookie, password, clipboard polling or always-on page access.",
    ],
    privacy:
      "Manual checks run locally and need no network. Optional hosted checks send only the reviewed text or question, after you tick consent, to the HTTPS endpoint you choose (including Vercel if you select the project service).",
    releaseNotes: [
      "Version 4.0.0: local rule engine aligned across extension, Android and Python.",
      "Optional per-tab and per-site link warnings; warning shows risk level, reasons and Ask CG.",
      "Ask CG curated guidance in a side panel (or separate window fallback).",
      "Protection dashboard with local-only counters and one-click clear.",
    ],
  },
  {
    id: "edge",
    icon: "edge",
    name: "CG Shield for Edge",
    artifact: "edge",
    compatibility: "Microsoft Edge 116+ on desktop (Chromium-based).",
    storeStatus: "Developer Preview - manual installation. Not published in Microsoft Edge Add-ons.",
    extraNote: "Same Chromium package as Chrome, packaged separately for a clear download name.",
    instructions: [
      "Download the ZIP and extract it to a folder.",
      "Open edge://extensions and enable Developer mode.",
      "Choose Load unpacked and select the extracted folder containing manifest.json.",
      "Pin CG Shield from the toolbar and open the popup to start a manual check.",
    ],
    permissions: [
      "Install-time: activeTab, contextMenus, storage, scripting, sidePanel.",
      "Optional host access: requested only for a tab or site you explicitly approve.",
      "No browsing-history or clipboard access.",
    ],
    privacy:
      "Same as Chrome: local by default, no silent collection, hosted checks only after explicit consent and only for the reviewed text or question.",
    releaseNotes: [
      "Version 4.0.0 shares the Chrome build and behaviour.",
      "Side panel is supported in current Edge; if unavailable, Ask CG opens in a separate window.",
    ],
  },
  {
    id: "firefox",
    icon: "firefox",
    name: "CG Shield for Firefox",
    artifact: "firefox",
    compatibility: "Mozilla Firefox 142+ on desktop (experimental).",
    storeStatus: "Developer Preview - unsigned temporary add-on. Not published on Firefox Add-ons (AMO).",
    extraNote:
      "Firefox requires temporary loading for unsigned builds and removes it when Firefox restarts. The side panel API is not available, so Ask CG opens in a separate window.",
    instructions: [
      "Download the ZIP and extract it to a folder.",
      "Open about:debugging#/runtime/this-firefox.",
      "Choose Load Temporary Add-on and select manifest.json inside the extracted folder.",
      "The add-on stays until Firefox restarts. Reload it the same way afterwards.",
    ],
    permissions: [
      "Install-time: activeTab, contextMenus, storage, scripting (no sidePanel).",
      "Optional host access requested only after you approve a tab or site.",
      "Hosted checks also require Firefox data-sharing permission for communications and web content.",
    ],
    privacy:
      "Local by default. Hosted checks require an explicit HTTPS endpoint and consent; only the reviewed text or question is sent.",
    releaseNotes: [
      "Version 4.0.0 uses a Firefox Manifest V3 event-page background with the same local rules.",
      "Runtime behaviour on Firefox is not yet live-tested in this release; treat it as experimental.",
    ],
  },
  {
    id: "brave",
    icon: "brave",
    name: "CG Shield for Brave",
    artifact: "brave",
    compatibility: "Brave 1.58+ on desktop (Chromium 116+).",
    storeStatus: "Experimental · manual installation only. Not listed in a store.",
    extraNote: "Same Chromium package as Chrome, packaged separately for a clear download name.",
    instructions: [
      "Download the ZIP and extract it to a folder.",
      "Open brave://extensions and enable Developer mode.",
      "Choose Load unpacked and select the extracted folder containing manifest.json.",
      "Pin CG Shield and open the popup to check a message or link.",
    ],
    permissions: [
      "Install-time: activeTab, contextMenus, storage, scripting, sidePanel.",
      "Optional host access: granted per tab or site only when you approve it.",
      "No history, cookie or clipboard permission.",
    ],
    privacy:
      "Local by default; no silent collection. Hosted analysis is opt-in and sends only what you review.",
    releaseNotes: [
      "Version 4.0.0 shares the Chrome build and behaviour.",
      "Brave Shields and this extension are independent; no Brave-specific data is accessed.",
    ],
  },
  {
    id: "opera",
    icon: "opera",
    name: "CG Shield for Opera",
    artifact: "chrome",
    compatibility: "Opera 102+ on desktop (Chromium 116+) where Chrome extensions are supported.",
    storeStatus: "Experimental · Chromium package. Not in Opera Add-ons.",
    extraNote: "Opera reuses the Chrome ZIP rather than duplicating the same bytes under another filename.",
    instructions: [
      "Download the Chrome ZIP and extract it to a folder.",
      "Open opera://extensions and enable Developer mode.",
      "Choose Load unpacked and select the extracted folder containing manifest.json.",
      "Pin CG Shield and open the popup to run a check.",
    ],
    permissions: [
      "Install-time: activeTab, contextMenus, storage, scripting, sidePanel (when Opera exposes it).",
      "Optional host access requested only after you approve a tab or site.",
      "No history, cookie or clipboard permission.",
    ],
    privacy:
      "Local by default; hosted checks only after explicit consent for the reviewed text or question.",
    releaseNotes: [
      "Version 4.0.0 uses the same Chromium build as Chrome and Edge.",
      "If Opera does not expose the side panel API, Ask CG falls back to a separate window.",
    ],
  },
  {
    id: "android",
    icon: "android",
    name: "CG Smart Shield for Android",
    artifact: "android",
    compatibility: "Android 7.0+ (API 24). Debug build for developer preview; not on Google Play.",
    storeStatus: "Developer Preview - debug APK, signed with a local debug key. Not published on Google Play.",
    extraNote:
      "Experimental: CG Notification Shield checks new notifications from apps you explicitly approve, using local rules only. It is off by default.",
    instructions: [
      "Download the APK, or install it with: adb install -r cyberguardian-android.apk",
      "Verify the hash. If permitted, allow Install unknown apps for your installer, open the APK, then revoke installer access. Keep Play Protect on.",
      "Share a message or screenshot into CG Smart Shield to use Share & Analyze offline.",
      "For Notification Shield: open the app, read the onboarding, allow notification access in Android Settings, enable the shield and pick apps individually. Allow warning notifications if prompted.",
    ],
    permissions: [
      "Internet - only for optional hosted checks after you confirm the preview.",
      "POST_NOTIFICATIONS - for the CG warning notification.",
      "No READ_SMS, RECEIVE_SMS, contacts, location, camera, accessibility or storage permissions.",
    ],
    privacy:
      "Share & Analyze and Notification Shield analyse locally. Notification content is never persisted, logged, uploaded or sent to telemetry. Hosted analysis happens only after you confirm the preview.",
    releaseNotes: [
      "Version 4.0.0: CG Notification Shield (experimental) with opt-in onboarding and per-app toggles.",
      "Warning notification has a private lock-screen version without message, OTP, account or sender previews.",
      "Local rules aligned with the browser extension and Python API (cg-local-rules-1.1.0).",
      "Share & Analyze preserved, including local preview and redaction.",
    ],
  },
];

const WHATSAPP_STEPS = [
  "Install the Chrome, Edge, Brave or Opera build and open the popup.",
  "Open https://web.whatsapp.com and sign in normally in your browser.",
  "Choose Always protect links on this site and approve access. Tab-only mode checks links without enabling the selection adapter.",
  "Select text in a message and click Check with CG Shield. On WhatsApp Web you can also enable a session-only link watch for newly visible messages.",
  "Links that look risky show a local, accessible warning with the destination hostname shown as plain text, before anything opens.",
];

const DETECTED_LABELS: Record<string, string> = {
  chrome: "Google Chrome",
  edge: "Microsoft Edge",
  firefox: "Mozilla Firefox",
  brave: "Brave",
  opera: "Opera",
  android: "Android",
};

function formatBytes(bytes: number): string {
  if (!Number.isFinite(bytes) || bytes <= 0) return "unknown";
  if (bytes >= 1024 * 1024) return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
  return `${(bytes / 1024).toFixed(1)} KB`;
}

const addresses = {
  chrome: "chrome://extensions", edge: "edge://extensions", brave: "brave://extensions",
  opera: "opera://extensions", firefox: "about:debugging#/runtime/this-firefox", android: "",
};

function SetupGuide({platform, close, downloaded}: {
  platform: PlatformCard; close: () => void; downloaded: boolean;
}) {
  const dialog = useRef<HTMLDialogElement>(null);
  const [step, setStep] = useState(downloaded && platform.id !== "android" ? 1 : 0);
  const [play, setPlay] = useState(false);
  const [copied, setCopied] = useState("");
  const id = platform.id;
  const address = addresses[id];
  const file = RELEASE.artifacts[platform.artifact].file;
  const chromium = id !== "android" && id !== "firefox";
  const steps = chromium ? [
    `Download ${file}. Find it in Downloads.`,
    "Right-click the ZIP and select Extract All, then Extract. On Mac, double-click it. On Linux, choose Extract Here.",
    `Open a new tab. Paste ${address} into the address bar and press Enter.`,
    "Turn on Developer mode. If your organisation manages this setting, ask its administrator.",
    "Select Load unpacked.",
    "Choose the extracted folder containing manifest.json. Keep this folder in place while CG Shield is installed.",
    "Open the extensions menu on the toolbar. Pin CG Shield or choose Show in toolbar.",
    "Open CG Shield. Paste “Please share your OTP now” and choose Check message. Look for the OTP warning.",
  ] : platform.instructions;
  const image = chromium ? ({3:"mode",4:"load",7:"check"} as Record<number,string>)[step] : "";
  useEffect(() => {
    dialog.current?.showModal();
  }, []);
  useEffect(() => {
    if (!play) return;
    const timer = window.setTimeout(() => {
      if (step < steps.length - 1) setStep(step + 1);
      else setPlay(false);
    }, 4500);
    return () => clearTimeout(timer);
  }, [play, step, steps.length]);
  function move(next: number) {
    setPlay(false);
    setStep(next);
    setCopied("");
  }
  return (
    <dialog className="setup" ref={dialog} onClose={close} aria-labelledby="setup-name">
      <div className="setup-row">
        <h2 id="setup-name">{platform.name}</h2>
        <button className="btn" onClick={() => dialog.current?.close()}>Close</button>
      </div>
      <p>{downloaded ? "Download requested. " : ""}Installation is manual. This website cannot check installation status.</p>
      <div className="setup-row">
        <strong>Step {step + 1} of {steps.length}</strong>
        <button className="btn" onClick={() => {
          if (!play && step === steps.length - 1) setStep(0);
          setPlay(!play);
        }}>{play ? "Pause demo" : "Play walkthrough"}</button>
      </div>
      <progress aria-label="Installation steps" value={step+1} max={steps.length} />
      <div aria-live="polite" aria-atomic="true" className="setup-instruction" key={step}>
        <p>{steps[step]}</p>
        {step === 0 && <a className="btn btn-primary" href={`/downloads/${file}`} download={file}
          onClick={() => move(1)}>Download {id === "android" ? "APK" : "ZIP"}</a>}
        {image && <figure><img src={`/setup/${image}.webp`} alt={`Chrome example: ${steps[step]}`} />
          <figcaption>Chrome example · other browsers may differ</figcaption></figure>}
        {address && step === (chromium ? 2 : 1) && <>
          <code>{address}</code>{" "}
          <button className="btn" onClick={async () => {
            setPlay(false);
            try { await navigator.clipboard.writeText(address); setCopied("Address copied."); }
            catch { setCopied("Select and copy the address above manually."); }
          }}>Copy address</button> <span role="status">{copied}</span>
        </>}
      </div>
      <div className="setup-row">
        <button className="btn" disabled={!step} onClick={() => move(step-1)}>Back</button>
        <button className="btn btn-primary" onClick={() => step+1 === steps.length ? dialog.current?.close() : move(step+1)}>
          {step+1 === steps.length ? "Finish guide" : "Next step"}
        </button>
      </div>
      <details><summary>Need help? See all steps</summary>
        <ol>{steps.map(s => <li key={s}>{s}</li>)}</ol>
        {id === "android" ? "If installation is blocked, check your device policy. Do not disable Play Protect. Revoke installer permission afterwards."
          : "Missing manifest? Extract first and open the inner folder. Keep the folder. If a browser policy blocks loading, ask the administrator. Never disable security tools."}
      </details>
    </dialog>
  );
}

export function DownloadCentre() {
  const [guide, setGuide] = useState<{platform:PlatformCard; downloaded:boolean} | null>(null);
  const [detected, setDetected] = useState<string | null>(null);

  useEffect(() => {
    const nav = navigator as Navigator & {
      brave?: { isBrave?: () => Promise<boolean> };
    };
    const ua = navigator.userAgent || "";
    if (/iPhone|iPad|iPod|Mobile.*Safari/i.test(ua) && !/Android/i.test(ua)) return;
    if (/Android/i.test(ua)) {
      setDetected("android");
      return;
    }
    if (nav.brave) {
      setDetected("brave");
      return;
    }
    if (/Edg\//.test(ua)) {
      setDetected("edge");
      return;
    }
    if (/OPR\//.test(ua)) {
      setDetected("opera");
      return;
    }
    if (/Firefox\//.test(ua)) {
      setDetected("firefox");
      return;
    }
    if (/Chrome\//.test(ua)) {
      setDetected("chrome");
    }
  }, []);

  const recommended = detected;

  return (
    <div className="download-centre">
      {guide && <SetupGuide {...guide} close={() => setGuide(null)} />}
      <div className="section-head">
        <p className="eyebrow">Download Centre</p>
        <h1 style={{ margin: 0, fontSize: "clamp(1.7rem, 3.4vw, 2.4rem)" }}>
          Get protected where you already read messages
        </h1>
        <p>
          Check messages and links locally. These developer previews require manual
          installation. No browser or app store listing is available yet.
        </p>
      </div>

      <div className="callout good" role="status" aria-live="polite">
        <strong>
          {recommended
            ? `Recommended for your device: ${DETECTED_LABELS[recommended] || recommended}`
            : "Choose your platform"}
        </strong>
        <p>
          {recommended ? <a href={`#download-${recommended}`}>Jump to your download and installation guide</a>
            : "Choose your browser or Android below."}
        </p>
      </div>

      <div className="download-grid">
        {PLATFORMS.map((platform) => {
          const artifact = RELEASE.artifacts[platform.artifact];
          const href = `/downloads/${artifact.file}`;
          const isRecommended = recommended === platform.id;
          return (
            <article
              key={platform.id}
              id={`download-${platform.id}`}
              className={`download-card${isRecommended ? " recommended" : ""}`}
              aria-labelledby={`download-${platform.id}-title`}
            >
              <div className="download-card-head">
                <PlatformIcon id={platform.icon} size={38} />
                <div>
                  <h2 id={`download-${platform.id}-title`}>{platform.name}</h2>
                  <p className="download-meta">
                    Version {RELEASE.version} &middot; {formatBytes(artifact.bytes)}
                  </p>
                </div>
              </div>

              {isRecommended && <span className="download-badge">Recommended for you</span>}

              <p className="download-compat">{platform.compatibility}</p>
              <p className="download-store">{platform.storeStatus}</p>

              <a
                className="btn btn-primary download-btn"
                href={href}
                download={artifact.file}
                aria-label={`Download ${platform.id === "android" ? "APK" : "ZIP"} for ${platform.name}`}
                onClick={() => setGuide({platform,downloaded:true})}
              >
                {platform.id === "android" ? "Download APK" : "Download ZIP"}
              </a>

              <button className="btn" onClick={() => setGuide({platform,downloaded:false})}>
                Installation guide
              </button>

              <details className="download-details">
                <summary>Verify SHA-256</summary>
                <p className="download-hash"><code>{artifact.sha256}</code></p>
              </details>

              <details className="download-details">
                <summary>Permissions</summary>
                <ul>
                  {platform.permissions.map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </ul>
              </details>

              <details className="download-details">
                <summary>Privacy</summary>
                <p>{platform.privacy}</p>
              </details>

              <details className="download-details">
                <summary>Release notes</summary>
                {platform.extraNote && <p>{platform.extraNote}</p>}
                <ul>
                  <li>{platform.id === "android" ? "More precise notification access status and private Ask CG input." : "First-run practice warning, improved look-alike checks and experimental Gmail support."}</li>
                  {platform.releaseNotes.map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </ul>
              </details>
            </article>
          );
        })}
      </div>

      <section className="section" aria-labelledby="whatsapp-setup-title">
        <div className="section-head">
          <p className="eyebrow">WhatsApp Web protection setup</p>
          <h2 id="whatsapp-setup-title">Optional protection on web.whatsapp.com</h2>
          <p>
            WhatsApp messages are end-to-end encrypted in transit, so the extension
            cannot read anything outside the visible page you already have open. It
            never exports chats, reads hidden data, uses unofficial APIs or extracts
            tokens, cookies or keys.
          </p>
        </div>
        <div className="card download-setup-card">
          <div className="download-setup-head">
            <PlatformIcon id="whatsapp" size={38} />
            <div>
              <h3>WhatsApp Web and Google Messages Web</h3>
              <p className="download-meta">
                Needs the Chrome, Edge, Brave or Opera extension &middot; explicit site approval
              </p>
            </div>
          </div>
          <ol>
            {WHATSAPP_STEPS.map((step) => (
              <li key={step}>{step}</li>
            ))}
          </ol>
          <p className="small muted">
            Supported adapters: WhatsApp Web selected-text checks and an optional
            session-only new-link watch; Google Messages Web and Gmail selected-text checks.
            Live messaging behaviour is experimental and not verified
            against a signed-in account in this release.
          </p>
        </div>
      </section>

      <section className="section" aria-labelledby="download-verify-title">
        <div className="section-head">
          <p className="eyebrow">Verify your download</p>
          <h2 id="download-verify-title">Check the SHA-256 before installing</h2>
          <p>
            The checksums above come from the built release files. Compare them locally
            after downloading:
          </p>
        </div>
        <div className="card">
          <p>
            Windows PowerShell:{" "}
            <code>Get-FileHash .\cyberguardian-chrome.zip -Algorithm SHA256</code>
          </p>
          <p>
            macOS: <code>shasum -a 256 cyberguardian-chrome.zip</code>. Linux: <code>sha256sum cyberguardian-chrome.zip</code>
          </p>
          <p className="small muted">
            Download links served by this website:{" "}
            <a href="/downloads/SHA256SUMS.txt" download>
              SHA256SUMS.txt
            </a>{" "}
            and{" "}
            <a href="/downloads/release.json" download>
              release.json
            </a>
            .
          </p>
        </div>
      </section>

      <section className="section" aria-labelledby="download-privacy-title">
        <div className="section-head">
          <p className="eyebrow">Privacy and safety</p>
          <h2 id="download-privacy-title">Local first, explicit consent, no silent collection</h2>
        </div>
        <div className="grid-2">
          <div className="card">
            <h3>What the browser extension does</h3>
            <ul>
              <li>Runs local structural checks on links and rule-based checks on text you select or paste.</li>
              <li>Warns you before an unexpected link opens only on tabs or sites you approve; never imitates a Chrome warning.</li>
              <li>Pause stops protection. Remove approved sites in the popup or revoke permissions in browser settings.</li>
              <li>Shows a local protection dashboard with counts only - no message text, URLs or history stored.</li>
            </ul>
          </div>
          <div className="card">
            <h3>What the Android app does</h3>
            <ul>
              <li>Share &amp; Analyze checks shared text locally and previews it so you can redact before any optional hosted check.</li>
              <li>CG Notification Shield is off by default, filters approved apps first, and analyses new notifications locally only.</li>
              <li>Warning notifications hide message, OTP, account and sender details on the lock screen.</li>
              <li>No SMS inbox, contacts, location, camera, accessibility scraping or background uploads.</li>
            </ul>
          </div>
        </div>
      </section>
    </div>
  );
}
