import Image from "next/image";

import { IconGlobe } from "@/components/icons";

export function LogoMark({ size = 28, className }: { size?: number; className?: string }) {
  return (
    <svg
      className={className ? `mark ${className}` : "mark"}
      width={size}
      height={size}
      viewBox="0 0 28 28"
      fill="none"
      aria-hidden="true"
      focusable="false"
    >
      <rect width="28" height="28" rx="8" fill="#1D5FA8" />
      <path d="M8 10h9M8 14h6M8 18h3.5" stroke="#fff" strokeWidth={2} strokeLinecap="round" />
      <path
        d="m15 18.5 2.5 2.5 4.5-5"
        stroke="#fff"
        strokeWidth={2}
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

export function SiteMark({
  faviconUrl,
  size = 16,
  className,
}: {
  faviconUrl?: string | null;
  size?: number;
  className?: string;
}) {
  const classes = className ? `mark ${className}` : "mark";
  if (!faviconUrl) {
    return <IconGlobe size={size} className={classes} />;
  }
  return (
    <Image className={classes} src={faviconUrl} width={size} height={size} alt="" unoptimized />
  );
}
