import type { Metadata, Viewport } from "next";
import type { ReactNode } from "react";
import { Inter, Manrope, Noto_Sans_Devanagari, Noto_Sans_Kannada } from "next/font/google";
import "./globals.css";
import { SentryWidget } from "@/components/SentryWidget";
import { SiteFooter } from "@/components/SiteFooter";
import { SiteHeader } from "@/components/SiteHeader";

const manrope = Manrope({
  subsets: ["latin"],
  variable: "--font-display",
  display: "swap",
});

const inter = Inter({
  subsets: ["latin"],
  variable: "--font-body",
  display: "swap",
});

const kannada = Noto_Sans_Kannada({
  preload: false,
  subsets: ["kannada"],
  variable: "--font-kannada",
  display: "swap",
});

const devanagari = Noto_Sans_Devanagari({
  preload: false,
  subsets: ["devanagari"],
  variable: "--font-devanagari",
  display: "swap",
});

const SITE_URL = "https://cg-shield.vercel.app";

export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  title: {
    default: "AI CyberGuardian · CG Smart Shield",
    template: "%s · AI CyberGuardian",
  },
  description:
    "Detect. Understand. Protect. Check SMS, WhatsApp, email, links, screenshots and QR codes, learn in English, Kannada or Hindi, and reach official help fast.",
  applicationName: "CG Smart Shield",
  authors: [{ name: "Charan A M" }],
  keywords: [
    "cyber scam",
    "SMS spam",
    "UPI fraud",
    "phishing",
    "digital arrest",
    "cybercrime India",
    "CG Smart Shield",
  ],
  icons: {
    icon: [
      { url: "/favicon.png", sizes: "64x64", type: "image/png" },
      { url: "/icon-32.png", sizes: "32x32", type: "image/png" },
      { url: "/icon-16.png", sizes: "16x16", type: "image/png" },
      { url: "/cg-shield.svg", type: "image/svg+xml" },
    ],
    apple: [{ url: "/cg-shield.png", sizes: "512x512", type: "image/png" }],
  },
  openGraph: {
    title: "AI CyberGuardian · CG Smart Shield",
    description:
      "Think before you click. Detect suspicious messages, links and QR codes, understand the warning signs, and protect yourself and your family.",
    url: SITE_URL,
    siteName: "CG Smart Shield",
    type: "website",
    images: [{ url: "/cg-shield.png", width: 512, height: 512, alt: "CG Smart Shield" }],
  },
  twitter: {
    card: "summary",
    title: "AI CyberGuardian · CG Smart Shield",
    description: "Detect. Understand. Protect.",
    images: ["/cg-shield.png"],
  },
  robots: { index: true, follow: true },
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  themeColor: "#F7FAFD",
  colorScheme: "light",
};

const ACCESSIBILITY_BOOTSTRAP = `
try {
  var large = localStorage.getItem('cg-large-type') === 'true';
  var contrast = localStorage.getItem('cg-high-contrast') === 'true';
  var motion = localStorage.getItem('cg-reduced-motion') === 'true';
  if (large) document.documentElement.setAttribute('data-large-type', 'true');
  if (contrast) document.documentElement.setAttribute('data-high-contrast', 'true');
  if (motion) document.documentElement.setAttribute('data-reduced-motion', 'true');
} catch (error) {}
`;

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html
      lang="en"
      suppressHydrationWarning
      className={`${manrope.variable} ${inter.variable} ${kannada.variable} ${devanagari.variable}`}
    >
      <head>
        <script dangerouslySetInnerHTML={{ __html: ACCESSIBILITY_BOOTSTRAP }} />
      </head>
      <body>
        <a className="skip-link" href="#main">
          Skip to main content
        </a>
        <SiteHeader />
        <main id="main">{children}</main>
        <SiteFooter />
        <SentryWidget />
      </body>
    </html>
  );
}
