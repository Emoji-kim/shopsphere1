import type { ReactNode } from "react"

export function Table({ children }: { children: ReactNode }) {
  return (
    <div className="overflow-x-auto rounded-2xl border border-ink/10 bg-paper-raised">
      <table className="w-full text-sm">{children}</table>
    </div>
  )
}

export function Thead({ children }: { children: ReactNode }) {
  return (
    <thead className="border-b border-ink/10 bg-ink/[0.03] text-left text-xs uppercase tracking-wide text-ink-soft">
      <tr>{children}</tr>
    </thead>
  )
}

export function Th({ children, className }: { children: ReactNode; className?: string }) {
  return <th className={`px-4 py-3 font-medium ${className ?? ""}`}>{children}</th>
}

export function Tbody({ children }: { children: ReactNode }) {
  return <tbody className="divide-y divide-ink/5">{children}</tbody>
}

export function Td({ children, className }: { children: ReactNode; className?: string }) {
  return <td className={`px-4 py-3 ${className ?? ""}`}>{children}</td>
}
