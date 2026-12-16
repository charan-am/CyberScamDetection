export type PlatformId =
  | "chrome"
  | "edge"
  | "firefox"
  | "brave"
  | "opera"
  | "android"
  | "whatsapp";

/**
 * Simple, self-contained platform glyphs drawn inline so the page needs no
 * external image requests and keeps the site CSP intact. They are simplified
 * marks used decoratively next to the platform name, not official logos.
 */
export function PlatformIcon({ id, size = 34 }: { id: PlatformId; size?: number }) {
  const common = {
    width: size,
    height: size,
    viewBox: "0 0 24 24",
    "aria-hidden": true as const,
    focusable: "false" as const,
  };

  switch (id) {
    case "chrome":
      return (
        <svg {...common}>
          <circle cx="12" cy="12" r="10" fill="#ffffff" stroke="#d7dee8" />
          <path d="M12 2a10 10 0 0 1 8.66 5H12a5 5 0 0 0-4.33 2.5L4.34 5.34A10 10 0 0 1 12 2z" fill="#ea4335" />
          <path d="M20.66 7A10 10 0 0 1 12 22l4.33-7.5A5 5 0 0 0 12 7h8.66z" fill="#fbbc05" />
          <path d="M12 22A10 10 0 0 1 4.34 5.34L8.67 12.5A5 5 0 0 0 12 17l-4.33 5H12z" fill="#34a853" />
          <circle cx="12" cy="12" r="4.2" fill="#4285f4" stroke="#ffffff" strokeWidth="1.6" />
        </svg>
      );
    case "edge":
      return (
        <svg {...common}>
          <circle cx="12" cy="12" r="10" fill="#0b57d0" />
          <path d="M4.4 13.6c1.2-4.2 4.6-6.8 8.7-6.8 3.4 0 5.8 1.9 5.8 4.6 0 2.3-1.9 3.8-4.4 3.8H9.2c.5 2 2 3.3 4.2 3.3 1.7 0 3.1-.5 4.3-1.5-1.3 2.7-3.8 4.3-7 4.3-3.6 0-6.5-2.6-6.3-7.7z" fill="#33d6a6" />
          <circle cx="12.6" cy="11.6" r="2.6" fill="#ffffff" opacity="0.9" />
        </svg>
      );
    case "firefox":
      return (
        <svg {...common}>
          <circle cx="12" cy="12" r="10" fill="#3b1d6e" />
          <path d="M20.4 8.2c-1.4-2.2-4-3.6-6.8-3.6-1.1 0-2 .2-2.8.5 2.4.7 3.9 2.2 4.4 4.3-2.6-1.7-5.7-1.6-7.8.3-2.4 2.1-2.8 5.6-1.2 8.5-2.6-1.8-3.9-4.9-3.4-8 .4-2.6 2.2-4.9 4.6-6.2-2.6.4-5.1 2.1-6.3 4.8 1.3-3.9 5-6.8 9.3-6.8 3.9 0 7.2 2.3 8.6 5.7l1.4.5z" fill="#ff9500" />
          <path d="M15.2 13.2c2.7.4 4.5 2.3 4.5 4.9 0 1.1-.3 2.1-.8 3-1.3 2.3-3.8 3.6-6.5 3.6-3.2 0-6-1.8-7.2-4.6 1.6 1.2 3.5 1.8 5.5 1.6 3.1-.3 5.4-2.6 5.4-5.3 0-1.2-.4-2.3-1-3.2z" fill="#ff4f00" />
          <circle cx="12.4" cy="13.4" r="2.6" fill="#ffea00" />
        </svg>
      );
    case "brave":
      return (
        <svg {...common}>
          <path d="M12 2.4 20 5l1.2 9.4-4 3.6L12 22l-5.2-4-4-3.6L4 5l8-2.6z" fill="#fb542b" />
          <path d="M8.4 8.5 9.8 7l2.2 2 2.2-2 1.4 1.5-1.8 6.3-1.8 1.7-1.8-1.7-1.8-6.3z" fill="#ffffff" />
          <path d="M10.2 11.4h1.5l.3.9.3-.9h1.5l-.7 2.3-1.1 1-1.1-1-.7-2.3z" fill="#fb542b" />
        </svg>
      );
    case "opera":
      return (
        <svg {...common}>
          <circle cx="12" cy="12" r="10" fill="#ff1b2d" />
          <ellipse cx="12" cy="12" rx="4.6" ry="6.4" fill="#ffffff" />
          <ellipse cx="12" cy="12" rx="2.9" ry="4.6" fill="#ff1b2d" />
        </svg>
      );
    case "android":
      return (
        <svg {...common}>
          <rect x="2.5" y="3" width="19" height="18" rx="4" fill="#3ddc84" />
          <path d="M7 9.5a5 5 0 0 1 10 0v.5H7v-.5z" fill="#ffffff" />
          <circle cx="9.6" cy="8.4" r="0.9" fill="#1b5e20" />
          <circle cx="14.4" cy="8.4" r="0.9" fill="#1b5e20" />
          <rect x="6" y="11.2" width="12" height="6.4" rx="2.2" fill="#ffffff" />
          <circle cx="6.6" cy="6.6" r="0.8" fill="#ffffff" />
          <circle cx="17.4" cy="6.6" r="0.8" fill="#ffffff" />
        </svg>
      );
    case "whatsapp":
      return (
        <svg {...common}>
          <circle cx="12" cy="12" r="10" fill="#25d366" />
          <path d="M12 5.2a6.8 6.8 0 0 0-5.8 10.3L5.2 18.8l3.4-1a6.8 6.8 0 1 0 3.4-12.6zm0 2a4.8 4.8 0 1 1-2.4 8.9l-.5-.3-1.5.4.4-1.4-.3-.5A4.8 4.8 0 0 1 12 7.2zm-2.1 2.3c-.2 0-.5.1-.6.4-.2.4-.2.9.1 1.5.4.8 1 1.5 1.8 2 .7.4 1.4.6 2 .5.4-.1.7-.4.8-.7.1-.3.1-.5 0-.6l-1-.5c-.2-.1-.4 0-.5.1l-.3.4c-.1.1-.2.1-.4 0-.4-.2-.8-.5-1.1-1-.2-.3-.3-.5-.1-.7l.3-.4c.1-.2.1-.4 0-.5l-.4-.4c-.2-.1-.4-.1-.6-.1z" fill="#ffffff" />
        </svg>
      );
  }
}