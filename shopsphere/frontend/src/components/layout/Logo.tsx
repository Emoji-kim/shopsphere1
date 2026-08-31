import { Link } from "react-router-dom"

export function Logo({ className }: { className?: string }) {
  return (
    <Link to="/" className={`flex items-center gap-2.5 ${className ?? ""}`}>
      <svg width="30" height="30" viewBox="0 0 30 30" aria-hidden="true">
        <defs>
          <linearGradient id="sphere-gradient" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stopColor="#f2a93b" />
            <stop offset="100%" stopColor="#163a4d" />
          </linearGradient>
        </defs>
        <circle cx="15" cy="15" r="14" fill="url(#sphere-gradient)" />
        <path
          d="M4 15a11 11 0 0 0 22 0"
          stroke="#f6f4ee"
          strokeWidth="1.5"
          fill="none"
          opacity="0.8"
        />
        <ellipse cx="15" cy="15" rx="6" ry="14" stroke="#f6f4ee" strokeWidth="1.5" fill="none" opacity="0.6" />
      </svg>
      <span className="font-display text-xl font-semibold tracking-tight text-harbor-dark">ShopSphere</span>
    </Link>
  )
}
