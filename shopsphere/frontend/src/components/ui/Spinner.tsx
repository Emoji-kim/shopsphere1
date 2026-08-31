import { cn } from "@/lib/cn"

export function SphereSpinner({ className, size = 32 }: { className?: string; size?: number }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 32 32"
      className={cn("sphere-spinner", className)}
      role="status"
      aria-label="Loading"
    >
      <circle cx="16" cy="16" r="13" stroke="currentColor" strokeOpacity="0.15" strokeWidth="3" fill="none" />
      <path
        d="M16 3a13 13 0 0 1 13 13"
        stroke="currentColor"
        strokeWidth="3"
        strokeLinecap="round"
        fill="none"
      />
    </svg>
  )
}

export function PageSpinner() {
  return (
    <div className="flex h-64 w-full items-center justify-center text-harbor">
      <SphereSpinner size={40} />
    </div>
  )
}
