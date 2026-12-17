"use client";

import { useState } from "react";
import { analyseText, analyseUrl } from "@/public/downloads/analyzer.mjs";
import { findLocalAnswer } from "@/public/downloads/assistant-kb.mjs";
import { CgLogo } from "./CgLogo";
import styles from "./ChromeEntry.module.css";

const samples = [
  {name:"Bank", text:"Your bank account will be blocked. Share your OTP immediately to verify KYC."},
  {name:"Lottery", text:"You won a lottery! Pay a processing fee to claim your prize now."},
  {name:"Everyday", text:"See you at the library at three. I will bring your book."},
  {name:"Link", text:"https://sbi-kyc.example/login"},
];

export default function ProtectionDemo() {
  const [sample, setSample] = useState(samples[0]);
  const [open, setOpen] = useState(true);
  const [result, setResult] = useState<ReturnType<typeof analyseText>>();
  const [assistant, setAssistant] = useState(false);
  const [question, setQuestion] = useState("");
  const [reply, setReply] = useState<ReturnType<typeof findLocalAnswer>>();
  const [outcome, setOutcome] = useState("");
  const link = sample.name === "Link";
  function choose(item:typeof sample) {
    setSample(item);
    setOpen(true);
    setAssistant(false);
    setQuestion("");
    setReply(undefined);
    setResult(undefined);
    setOutcome("");
  }
  function scan() {
    setOutcome("");
    setReply(undefined);
    setResult(link ? analyseUrl(sample.text) : analyseText(sample.text));
  }
  function ask(value:string) {
    if (!value.trim()) return;
    const reason = result?.findings[0];
    setReply(reason && /flagged|warning|why/i.test(value)
      ? {answer:reason.detail, steps:result.safetyAdvice}
      : findLocalAnswer(value));
  }
  return <>
    <p>Choose a sample. Only the example is checked, never your browser.</p>
    <div className={styles.window}>
      <div className={styles.row}>
        {samples.map(item => <button key={item.name} className="btn btn-small"
          aria-pressed={sample === item} onClick={() => choose(item)}>{item.name}</button>)}
        <button className="btn btn-small" aria-label="Toggle CG popup" aria-expanded={open}
          onClick={() => setOpen(!open)}><CgLogo size={30}/></button>
      </div>
      <p>{sample.text}</p>
      {open && <div className={styles.popup}>
        <strong>CG Smart Protection</strong>
        <p className="small">Local rules · Demo</p>
        <div className={styles.row}>
          <button className="btn btn-primary" onClick={scan}>{link ? "Scan Current Link" : "Analyse Selected Text"}</button>
          <button className="btn" aria-expanded={assistant} onClick={() => setAssistant(!assistant)}>Ask CG</button>
        </div>
        <div aria-live="polite">
          {result && <>
            {link && result.warning && <h3>Possible risky link detected</h3>}
            <p>{result.summary}</p>
            {result.findings.length > 0 && <details key={sample.name}>
              <summary>Why flagged?</summary>
              {result.findings.map(item => <p key={item.label}><strong>{item.label}</strong> — {item.detail}</p>)}
            </details>}
            <p><strong>Next step:</strong> {result.safetyAdvice[0]}</p>
            {link && result.warning && <div className={styles.row}>
              <button className="btn btn-primary" onClick={() => { setResult(undefined); setOutcome("You stayed on the page. No link opened."); }}>Go Back</button>
              <button className="btn" onClick={() => setOutcome("Demo only. No destination opened.")}>Continue Anyway</button>
            </div>}
          </>}
          {outcome && <p>{outcome}</p>}
        </div>
        {assistant && <form onSubmit={event => {event.preventDefault(); ask(question);}}>
          <p>Ask CG · Curated local advice. Leave out personal information.</p>
          <div className={styles.row}>
            <input aria-label="Question for Ask CG" autoComplete="off" maxLength={500} required placeholder="Should I open this link?"
              value={question} onChange={event => setQuestion(event.target.value)}/>
            <button className="btn btn-primary">Ask</button>
            <button className="btn" type="button" onClick={() => {
              const prompt = result?.findings.length ? "Why was this flagged?" : "How can I report fraud?";
              setQuestion(prompt); ask(prompt);
            }}>{result?.findings.length ? "Why was this flagged?" : "How can I report fraud?"}</button>
          </div>
          <div role="status">{reply && <><p>{reply.answer}</p>{reply.steps.slice(0,2).map(step => <p key={step}>{step}</p>)}</>}</div>
        </form>}
      </div>}
    </div>
    <button className="btn" onClick={() => choose(samples[0])}>Reset demonstration</button>
  </>;
}
