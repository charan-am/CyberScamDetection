"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { CgLogo } from "@/components/CgLogo";
import { LanguageSelect, readSiteLanguage, type SiteLanguage } from "@/components/LanguageSelect";
import {
  fallbackFor,
  LANGUAGE_CODES,
  VIDEOS,
  VIDEO_TOPICS,
  type VideoItem,
} from "@/lib/videos";

function languageLabel(language: SiteLanguage): "English" | "Kannada" | "Hindi" {
  return language;
}

export function VideoLibrary({ compact = false }: { compact?: boolean }) {
  const [language, setLanguage] = useState<SiteLanguage>("English");
  const [topic, setTopic] = useState("all");
  const [active, setActive] = useState<string | null>(null);
  const [failed, setFailed] = useState<Record<string, boolean>>({});

  useEffect(() => {
    setLanguage(readSiteLanguage());
    const onChange = (event: Event) => {
      const detail = (event as CustomEvent<string>).detail;
      if (detail === "English" || detail === "Kannada" || detail === "Hindi") {
        setLanguage(detail);
        setActive(null);
      }
    };
    window.addEventListener("cg-language-change", onChange);
    return () => window.removeEventListener("cg-language-change", onChange);
  }, []);

  const selectedLanguage = languageLabel(language);
  const allForLanguage = VIDEOS.items.filter(
    (item) => item.language === selectedLanguage,
  );
  const matching = allForLanguage.filter(
    (item) => topic === "all" || item.topic === topic,
  );
  const visible = compact ? allForLanguage.slice(0, 3) : matching;
  const fallbackTopic = topic === "all" ? "reporting" : topic;
  const fallback = fallbackFor(fallbackTopic, selectedLanguage);

  function renderVideo(item: VideoItem) {
    const isActive = active === item.id;
    return (
      <article key={item.id} className={`video-card ${isActive ? "is-active" : ""}`}>
        <div className="video-preview" aria-hidden="true">
          <span className="video-language">{item.language}</span>
          <CgLogo size={54} />
          <span className="video-play">▶</span>
        </div>
        <div className="video-body">
          <p className="video-topic">
            {VIDEO_TOPICS.find((entry) => entry.id === item.topic)?.label ??
              "Cyber safety"}
          </p>
          <h3>{item.title}</h3>
          <p className="video-source">
            {item.source} · {item.size_mb.toFixed(1)} MB
          </p>

          {isActive ? (
            <div className="video-player">
              {failed[item.id] ? (
                <div className="callout warn">
                  <strong>This file did not load</strong>
                  <p>
                    It is hosted by I4C. Open the official page to watch it there.
                  </p>
                  <a
                    className="btn btn-small"
                    href={item.page}
                    target="_blank"
                    rel="noopener noreferrer"
                  >
                    Open the official video page
                  </a>
                </div>
              ) : (
                <video
                  controls
                  autoPlay
                  playsInline
                  preload="metadata"
                  src={item.src}
                  aria-label={`${item.title} (${item.language})`}
                  onError={() =>
                    setFailed((current) => ({ ...current, [item.id]: true }))
                  }
                />
              )}
              <button
                type="button"
                className="link-btn"
                onClick={() => setActive(null)}
              >
                Close player
              </button>
            </div>
          ) : (
            <div className="video-actions">
              <button
                type="button"
                className="btn btn-primary btn-small"
                onClick={() => {
                  setActive(item.id);
                  setFailed((current) => ({ ...current, [item.id]: false }));
                }}
              >
                Watch video
              </button>
              <a
                className="link-btn"
                href={item.page}
                target="_blank"
                rel="noopener noreferrer"
              >
                Source
              </a>
            </div>
          )}

          <details className="video-detail">
            <summary>Language and source check</summary>
            <p>{item.language_basis}</p>
            <p>
              Official file:{" "}
              <a href={item.src} target="_blank" rel="noopener noreferrer">
                open directly on i4c.mha.gov.in
              </a>
              . No autoplay before you choose it.
            </p>
          </details>
        </div>
      </article>
    );
  }

  return (
    <div className={compact ? "video-library compact" : "video-library"}>
      <div className="video-controls">
        <div className="video-language-tabs" role="group" aria-label="Video language">
          {(["English", "Kannada", "Hindi"] as SiteLanguage[]).map((item) => (
            <button
              key={item}
              type="button"
              className="tab"
              aria-pressed={language === item}
              onClick={() => {
                setLanguage(item);
                setActive(null);
              }}
            >
              {item === "Kannada" ? "ಕನ್ನಡ" : item === "Hindi" ? "हिन्दी" : "English"}
            </button>
          ))}
        </div>

        {!compact ? (
          <label className="video-topic-filter">
            <span>Topic</span>
            <select value={topic} onChange={(event) => setTopic(event.target.value)}>
              <option value="all">All topics</option>
              {VIDEO_TOPICS.map((entry) => (
                <option key={entry.id} value={entry.id}>
                  {entry.label}
                </option>
              ))}
            </select>
          </label>
        ) : (
          <LanguageSelect compact />
        )}
      </div>

      {visible.length > 0 ? (
        <div className={compact ? "video-grid compact-grid" : "video-grid"}>
          {visible.map(renderVideo)}
        </div>
      ) : (
        <div className="video-empty">
          <h3>No verified {selectedLanguage} video for this topic yet</h3>
          <p>
            We do not relabel an English video as Kannada or Hindi. Use the short
            safety message below, or choose another topic or language.
          </p>
        </div>
      )}

      <div className="video-fallback">
        <p className="eyebrow">Essential message · {selectedLanguage}</p>
        <p>{fallback}</p>
        {selectedLanguage !== "English" ? (
          <p className="small muted">
            Project translation, pending native-speaker review. Official I4C videos
            above are in the language shown on the official page.
          </p>
        ) : null}
      </div>

      <p className="video-footnote">
        Videos are official I4C / Ministry of Home Affairs awareness material. They
        open from the Government of India server only after you press Watch. Video
        availability can change; the source link is always shown.
      </p>

      {compact ? (
        <p className="section-more">
          <Link className="btn" href="/resources#videos">
            Open the full video library
          </Link>
        </p>
      ) : (
        <p className="small muted">
          Last video check: {VIDEOS.last_verified}. Language codes used for read-aloud:{" "}
          {LANGUAGE_CODES[selectedLanguage]}.
        </p>
      )}
    </div>
  );
}
