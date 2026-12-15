export function BrandMark({
  size = 46,
  className,
}: {
  size?: number;
  className?: string;
}) {
  return (
    // The monogram is decorative next to the text label; the label carries the
    // name for assistive technology.
    <img
      src="/cg-shield.svg"
      alt=""
      aria-hidden="true"
      width={size}
      height={size}
      className={className}
      style={{ display: "block", flex: "none" }}
    />
  );
}
