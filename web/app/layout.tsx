import type { Metadata, Viewport } from "next";
import type { ReactNode } from "react";
import "./globals.css";
import { SiteFooter } from "@/components/SiteFooter";
import { SiteHeader } from "@/components/SiteHeader";

export const metadata: Metadata = {
  title: {
    default: "CG Smart Shield — CyberScamDetection V3.2",
    template: "%s · CG Smart Shield",
  },
  description:
    "Check a message, link, screenshot or QR code before you pay or share a code. Local-first checks, an English SMS model, and honest limits.",
  applicationName: "CG Smart Shield",
  icons: {
    icon: [
      { url: "/favicon.png", sizes: "64x64", type: "image/png" },
      { url: "/cg-shield.svg", type: "image/svg+xml" },
    ],
    apple: [{ url: "/cg-shield.png", sizes: "512x512", type: "image/png" }],
  },
  openGraph: {
    title: "CG Smart Shield — CyberScamDetection V3.2",
    description:
      "Stay alert. Stay protected. Check a message, link, screenshot or QR code before you act.",
    type: "website",
  },
  robots: { index: true, follow: true },
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  themeColor: "#050b14",
  colorScheme: "dark",
};

const ACCESSIBILITY_BOOTSTRAP = `
try {
  var large = localStorage.getItem('cg-large-type') === 'true';
  var contrast = localStorage.getItem('cg-high-contrast') === 'true';
  if (large) document.documentElement.setAttribute('data-large-type', 'true');
  if (contrast) document.documentElement.setAttribute('data-high-contrast', 'true');
} catch (error) {}
`;

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: ACCESSIBILITY_BOOTSTRAP }} />
      </head>
      <body>
        <SiteHeader />
        <main>{children}</main>
        <SiteFooter />
      </body>
    </html>
  );
}
