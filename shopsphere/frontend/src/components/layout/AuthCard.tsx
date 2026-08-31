import type { ReactNode } from "react"
import { Logo } from "./Logo"

export function AuthCard({ title, subtitle, children }: { title: string; subtitle?: string; children: ReactNode }) {
  return (
    <div className="relative flex min-h-screen items-center justify-center overflow-hidden bg-harbor-dark px-4 py-12">
      <div className="sphere-blob absolute -right-20 -top-20 size-80 bg-gradient-to-br from-marigold/30 to-jade/10 blur-2xl" />
      <div className="sphere-blob absolute -bottom-24 -left-16 size-64 bg-gradient-to-tr from-harbor-light/30 to-transparent blur-xl" />

      <div className="relative w-full max-w-md rounded-3xl bg-paper-raised p-8 shadow-2xl">
        <div className="mb-6 flex justify-center">
          <Logo />
        </div>
        <h1 className="text-center font-display text-2xl font-semibold text-ink">{title}</h1>
        {subtitle && <p className="mt-1 text-center text-sm text-ink-soft">{subtitle}</p>}
        <div className="mt-6">{children}</div>
      </div>
    </div>
  )
}
