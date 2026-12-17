"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { BrandMark } from "./BrandMark";
import { LanguageSelect } from "./LanguageSelect";

const LINKS = [
  { href: "/", label: "Home" },
  { href: "/scan", label: "Scan" },
  { href: "/download", label: "Get Protected", cta: true },
  { href: "/protection", label: "Protection" },
  { href: "/resources", label: "Resources" },
];

export function SiteHeader() {
  const pathname = usePathname();
  return (
    <header className="site-header">
      <div className="shell header-row">
        <Link href="/" className="brand">
          <BrandMark size={40} />
          <span className="brand-text">
            <span className="brand-name">CG Smart Shield</span>
            <span className="brand-sub">AI CyberGuardian</span>
            <span className="sr-only"> home</span>
          </span>
        </Link>

        <nav className="nav" aria-label="Primary">
          {LINKS.map((link) => {
            const active =
              link.href === "/" ? pathname === "/" : pathname.startsWith(link.href);
            return (
              <Link
                key={link.href}
                href={link.href}
                className={link.cta ? "nav-cta" : undefined}
                aria-current={active ? "page" : undefined}
              >
                {link.label}
              </Link>
            );
          })}
        </nav>

        <div className="header-actions">
          <LanguageSelect compact />
          <Link className="btn btn-emergency btn-small" href="/protection#emergency">
            Emergency
          </Link>
        </div>
      </div>
    </header>
  );
}
