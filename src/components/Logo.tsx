import { useId } from "react";

interface LogoProps {
  size?: number;
  className?: string;
}

/** Lambang LexBrawijaya: buku terbuka dengan percikan, gradien ungu ke cyan. */
export function Logo({ size = 32, className }: LogoProps) {
  const gradId = useId();
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 32 32"
      fill="none"
      className={className}
      role="img"
      aria-label="LexBrawijaya"
    >
      <defs>
        <linearGradient id={gradId} x1="4" y1="4" x2="28" y2="28" gradientUnits="userSpaceOnUse">
          <stop stopColor="#B79CF0" />
          <stop offset="0.55" stopColor="#6B41C7" />
          <stop offset="1" stopColor="#73FAEC" />
        </linearGradient>
      </defs>
      <rect x="1" y="1" width="30" height="30" rx="9" fill={`url(#${gradId})`} opacity="0.2" />
      <rect x="1" y="1" width="30" height="30" rx="9" stroke={`url(#${gradId})`} strokeWidth="1.2" />
      {/* buku terbuka */}
      <path
        d="M16 11.5c-1.8-1.3-4.2-1.8-6.5-1.5v10.2c2.3-.3 4.7.2 6.5 1.5 1.8-1.3 4.2-1.8 6.5-1.5V10c-2.3-.3-4.7.2-6.5 1.5Z"
        stroke="#F5F3EE"
        strokeWidth="1.4"
        strokeLinejoin="round"
      />
      <path d="M16 11.5v10.2" stroke="#F5F3EE" strokeWidth="1.4" />
      {/* percikan AI */}
      <path
        d="M24.5 5.5l.7 1.8 1.8.7-1.8.7-.7 1.8-.7-1.8-1.8-.7 1.8-.7.7-1.8Z"
        fill="#B3EF2B"
      />
    </svg>
  );
}
