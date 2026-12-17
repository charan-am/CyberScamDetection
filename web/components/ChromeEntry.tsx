"use client";

import { useEffect, useRef, useState } from "react";
import dynamic from "next/dynamic";
import release from "@/public/downloads/release.json";
import { CgLogo } from "./CgLogo";
import styles from "./ChromeEntry.module.css";

const Demo = dynamic(() => import("./ProtectionDemo").catch(() => ({
  default: function Unavailable() {
    return <p role="alert">The demo could not load. Check your connection and reload this page.</p>;
  },
})), {
  loading: () => <p role="status">Opening local demo…</p>,
});
const zip = release.artifacts.chrome;
const address = "chrome://extensions";
// Unpacked public-key ID only. Store ID must be verified before adding it.
const previewId = "hiiinnhjkjjapkfanlbljeikoiddihni";
type Runtime = { sendMessage(id:string, message:object):Promise<{type:string; nonce:string}> };

export function ChromeEntry() {
  const modal = useRef<HTMLDialogElement>(null);
  const [demo, setDemo] = useState(false);
  const [installed, setInstalled] = useState(false);
  const [copy, setCopy] = useState("");
  useEffect(() => {
    let revision = 0;
    async function check() {
      const current = ++revision;
      const runtime = (window as Window & {chrome?:{runtime?:Runtime}}).chrome?.runtime;
      if (!runtime || location.origin !== "https://cg-shield.vercel.app" || window.top !== window) {
        setInstalled(false);
        return;
      }
      try {
        const nonce = crypto.randomUUID();
        const reply = await runtime.sendMessage(previewId, {type:"CG_PRESENT", nonce});
        if (current === revision) setInstalled(reply?.type === "CG_PRESENT" && reply.nonce === nonce);
      } catch { if (current === revision) setInstalled(false); }
    }
    function route() {
      if (location.hash === "#demo") {
        setDemo(true);
        modal.current?.showModal();
      } else modal.current?.close();
    }
    route();
    check();
    window.addEventListener("hashchange", route);
    window.addEventListener("focus", check);
    return () => {
      revision++;
      window.removeEventListener("hashchange", route);
      window.removeEventListener("focus", check);
    };
  }, []);
  return <section className={`card ${styles.entry}`} id="download-chrome">
    <div className={styles.row}>
      <CgLogo size={62}/>
      <div><p className="eyebrow">AI CyberGuardian · Chrome</p><h1>CG Smart Protection</h1></div>
    </div>
    <p>Check suspicious links and messages directly in Chrome.</p>
    <div className={styles.row}>
      <button className="btn btn-primary" onClick={() => {
        history.replaceState(history.state, "", "#demo");
        setDemo(true);
        modal.current?.showModal();
      }}>Try Live Demo</button>
      <details>
        <summary>How it works</summary>
        Select a message or scan the page address from the shield. CG checks local rules and explains warning signs. Link warnings require your permission. A clean result never guarantees safety.
      </details>
      <a href="/extension-privacy">Privacy &amp; Permissions</a>
    </div>
    <small role="status">{installed ? "Extension installed · Open CG from your toolbar." : "No installation needed for the demo. Not listed in the Chrome Web Store."}</small>
    {!installed && <details id="developer-install">
      <summary>Install Developer Version</summary>
      <p>Desktop Chrome 116+ · Preview {release.version} · {zip.bytes.toLocaleString("en-US")} bytes</p>
      <ol>
        <li><a className="btn" href={`/downloads/${zip.file}`} download={zip.file}>Download ZIP</a> Compare the checksum below, then extract the ZIP.</li>
        <li>Open a new tab, paste <code>{address}</code> and enable Developer mode.{" "}
          <button className="btn" onClick={async () => {
            try { await navigator.clipboard.writeText(address); setCopy("Copied."); }
            catch { setCopy("Select the address and copy it manually."); }
          }}>Copy address</button> <span role="status">{copy}</span>
        </li>
        <li>Choose <strong>Load unpacked</strong> and select the extracted folder containing <code>manifest.json</code>.</li>
      </ol>
      <div className={styles.photos}>
        <img loading="lazy" src="/setup/mode.webp" alt="Chrome extensions: Developer mode switch"/>
        <img loading="lazy" src="/setup/load.webp" alt="Chrome extensions: Load unpacked button"/>
      </div>
      <p>SHA-256: <code>{zip.sha256}</code></p>
      <a href="#download-verify-title">Verify checksum</a> · <a href="https://github.com/charan-am/CyberScamDetection/tree/chrome-v4.1.0-preview/browser-extension">View source on GitHub</a>
      <details><summary>Installation help</summary>Keep the extracted folder in place. If Chrome cannot find the manifest, check for a nested folder. On a managed device ask your administrator. Pin CG from Extensions to begin.</details>
    </details>}
    <dialog className={`setup ${styles.dialog}`} ref={modal} aria-labelledby="demo-title" onClose={() => {
      setDemo(false);
      if (location.hash === "#demo") history.replaceState(history.state, "", location.pathname + location.search);
    }}>
      <div className={styles.row}><h2 id="demo-title">Interactive Demo — No installation required</h2>
        <button className="btn" onClick={() => modal.current?.close()}>Close</button></div>
      {demo && <Demo/>}
    </dialog>
  </section>;
}
