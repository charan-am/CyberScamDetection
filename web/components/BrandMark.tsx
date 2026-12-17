import { CgLogo } from "./CgLogo";

export function BrandMark({
  size = 46,
  className,
}: {
  size?: number;
  className?: string;
}) {
  // The visible wordmark carries the product name; the shield is decorative.
  return <CgLogo size={size} className={className} />;
}
