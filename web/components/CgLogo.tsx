"use client";

import { useId } from "react";

export function CgLogo({
  size = 44,
  className,
  title,
}: {
  size?: number;
  className?: string;
  title?: string;
}) {
  const rawId = useId();
  const uid = rawId.replace(/[^a-zA-Z0-9_-]/g, "");
  const navy = `${uid}-navy`;
  const blue = `${uid}-blue`;
  const silver = `${uid}-silver`;
  const rim = `${uid}-rim`;
  const glow = `${uid}-glow`;

  return (
    <svg
      viewBox="0 0 128 128"
      width={size}
      height={size}
      className={className}
      role={title ? "img" : undefined}
      aria-label={title}
      aria-hidden={title ? undefined : true}
      focusable="false"
      style={{ display: "block", flex: "none" }}
    >
      <defs>
        <linearGradient id={navy} x1="18" y1="8" x2="110" y2="124" gradientUnits="userSpaceOnUse">
          <stop offset="0" stopColor="#1B3A63" />
          <stop offset="0.45" stopColor="#102745" />
          <stop offset="1" stopColor="#071529" />
        </linearGradient>
        <linearGradient id={blue} x1="32" y1="18" x2="100" y2="110" gradientUnits="userSpaceOnUse">
          <stop offset="0" stopColor="#3B82F6" />
          <stop offset="0.55" stopColor="#2563EB" />
          <stop offset="1" stopColor="#0891B2" />
        </linearGradient>
        <linearGradient id={silver} x1="40" y1="34" x2="92" y2="94" gradientUnits="userSpaceOnUse">
          <stop offset="0" stopColor="#FFFFFF" />
          <stop offset="0.45" stopColor="#DCEBFA" />
          <stop offset="0.75" stopColor="#9CC4E8" />
          <stop offset="1" stopColor="#EAF6FF" />
        </linearGradient>
        <linearGradient id={rim} x1="16" y1="20" x2="112" y2="118" gradientUnits="userSpaceOnUse">
          <stop offset="0" stopColor="#7DD3FC" />
          <stop offset="0.5" stopColor="#2563EB" />
          <stop offset="1" stopColor="#0E7490" />
        </linearGradient>
        <radialGradient id={glow} cx="0.5" cy="0.38" r="0.62">
          <stop offset="0" stopColor="#38BDF8" stopOpacity="0.5" />
          <stop offset="1" stopColor="#38BDF8" stopOpacity="0" />
        </radialGradient>
        <filter id={`${uid}-shadow`} x="-20%" y="-20%" width="140%" height="150%">
          <feDropShadow dx="0" dy="5" stdDeviation="5" floodColor="#071529" floodOpacity="0.35" />
        </filter>
      </defs>

      <path
        d="M64 4 L113 22 V62 C113 93 92 113 64 124 C36 113 15 93 15 62 V22 Z"
        fill="#071529"
        opacity="0.28"
        transform="translate(0 3)"
      />
      <path
        d="M64 4 L113 22 V62 C113 93 92 113 64 124 C36 113 15 93 15 62 V22 Z"
        fill={`url(#${navy})`}
        stroke={`url(#${rim})`}
        strokeWidth="2.5"
        filter={`url(#${uid}-shadow)`}
      />
      <path
        d="M64 13 L104 28 V62 C104 87 87 104 64 113 C41 104 24 87 24 62 V28 Z"
        fill={`url(#${blue})`}
        opacity="0.22"
      />
      <path
        d="M64 13 L104 28 V62 C104 87 87 104 64 113 C41 104 24 87 24 62 V28 Z"
        fill="none"
        stroke="#9BD8F5"
        strokeOpacity="0.45"
        strokeWidth="1.4"
      />
      <ellipse cx="64" cy="50" rx="37" ry="30" fill={`url(#${glow})`} />

      <path
        d="M64 22 V32 M64 104 V112 M28 60 H36 M92 60 H100"
        stroke="#67E8F9"
        strokeWidth="2.4"
        strokeLinecap="round"
        opacity="0.8"
      />
      <circle cx="64" cy="18" r="2.2" fill="#A5F3FC" />
      <circle cx="64" cy="114" r="2.2" fill="#A5F3FC" />
      <circle cx="23" cy="60" r="2.2" fill="#A5F3FC" />
      <circle cx="105" cy="60" r="2.2" fill="#A5F3FC" />

      <text
        x="63.5"
        y="81"
        textAnchor="middle"
        fontFamily="Manrope, 'Segoe UI', Arial, sans-serif"
        fontSize="40"
        fontWeight="800"
        letterSpacing="-3.5"
        fill={`url(#${silver})`}
        stroke="#0B1E36"
        strokeWidth="1.1"
        paintOrder="stroke"
      >
        CG
      </text>

      <path d="M39 91 H89" stroke="#7DD3FC" strokeWidth="2" strokeLinecap="round" opacity="0.85" />
      <circle cx="64" cy="91" r="3" fill="#67E8F9" stroke="#0B1E36" strokeWidth="1" />
    </svg>
  );
}
