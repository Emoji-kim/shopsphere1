import type { ReactNode } from "react"
import { cn } from "@/lib/cn"
import { formatCurrency } from "@/lib/format"

type BadgeTone = "harbor" | "marigold" | "jade" | "coral" | "neutral"

const toneClasses: Record<BadgeTone, string> = {
  harbor: "bg-harbor/10 text-harbor",
  marigold: "bg-marigold-light/60 text-marigold-dark",
  jade: "bg-jade-light text-jade-dark",
  coral: "bg-coral/10 text-coral-dark",
  neutral: "bg-ink/5 text-ink-soft",
}

export function Badge({ tone = "neutral", children }: { tone?: BadgeTone; children: ReactNode }) {
  return (
    <span className={cn("inline-flex items-center rounded-full px-2.5 py-1 text-xs font-medium", toneClasses[tone])}>
      {children}
    </span>
  )
}

export function PriceTag({
  price,
  discountPrice,
  size = "md",
}: {
  price: number
  discountPrice?: number | null
  size?: "sm" | "md" | "lg"
}) {
  const hasDiscount = discountPrice != null && discountPrice < price
  const sizeClass = size === "lg" ? "text-2xl" : size === "sm" ? "text-sm" : "text-lg"

  return (
    <div className="flex items-baseline gap-2 font-mono">
      <span className={cn(sizeClass, "font-medium text-harbor-dark")}>
        {formatCurrency(hasDiscount ? discountPrice! : price)}
      </span>
      {hasDiscount && <span className="text-sm text-ink-soft line-through">{formatCurrency(price)}</span>}
    </div>
  )
}
