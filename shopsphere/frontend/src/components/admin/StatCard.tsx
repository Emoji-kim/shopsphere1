import type { LucideIcon } from "lucide-react"
import { cn } from "@/lib/cn"

export function StatCard({
  label,
  value,
  icon: Icon,
  tone = "harbor",
}: {
  label: string
  value: string
  icon: LucideIcon
  tone?: "harbor" | "marigold" | "jade" | "coral"
}) {
  const toneClasses = {
    harbor: "bg-harbor/10 text-harbor",
    marigold: "bg-marigold-light/50 text-marigold-dark",
    jade: "bg-jade-light text-jade-dark",
    coral: "bg-coral/10 text-coral-dark",
  }[tone]

  return (
    <div className="rounded-2xl border border-ink/10 bg-paper-raised p-5">
      <div className={cn("mb-3 flex size-9 items-center justify-center rounded-xl", toneClasses)}>
        <Icon size={18} />
      </div>
      <p className="font-mono text-2xl font-semibold text-ink">{value}</p>
      <p className="text-sm text-ink-soft">{label}</p>
    </div>
  )
}
