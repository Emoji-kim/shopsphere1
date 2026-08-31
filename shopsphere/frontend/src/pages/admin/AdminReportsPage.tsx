import { useState } from "react"
import { Helmet } from "react-helmet-async"
import { useQuery } from "@tanstack/react-query"
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from "recharts"
import { reportsApi } from "@/api/dashboard"
import { PageSpinner } from "@/components/ui/Spinner"
import { formatCurrency } from "@/lib/format"

const PERIODS = ["daily", "weekly", "monthly", "yearly"] as const
const PIE_COLORS = ["#163a4d", "#f2a93b", "#1f9d6b", "#e2574c"]

export function AdminReportsPage() {
  const [period, setPeriod] = useState<(typeof PERIODS)[number]>("daily")

  const { data: sales, isLoading: salesLoading } = useQuery({
    queryKey: ["admin", "reports", "sales", period],
    queryFn: () => reportsApi.sales(period),
    staleTime: 60_000,
  })

  const { data: paymentMethods, isLoading: methodsLoading } = useQuery({
    queryKey: ["admin", "reports", "payment-methods"],
    queryFn: () => reportsApi.paymentMethods(),
    staleTime: 60_000,
  })

  return (
    <div>
      <Helmet>
        <title>Reports — ShopSphere Admin</title>
      </Helmet>

      <h1 className="mb-6 font-display text-2xl font-semibold text-ink">Reports</h1>

      <div className="mb-8 rounded-2xl border border-ink/10 bg-paper-raised p-5">
        <div className="mb-4 flex items-center justify-between">
          <h2 className="font-display text-lg font-semibold text-ink">Sales over time</h2>
          <div className="flex gap-1 rounded-lg bg-ink/5 p-1">
            {PERIODS.map((p) => (
              <button
                key={p}
                onClick={() => setPeriod(p)}
                className={`rounded-md px-3 py-1 text-xs font-medium capitalize ${
                  period === p ? "bg-paper-raised text-harbor shadow-sm" : "text-ink-soft"
                }`}
              >
                {p}
              </button>
            ))}
          </div>
        </div>

        {salesLoading ? (
          <PageSpinner />
        ) : sales && sales.length > 0 ? (
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={sales}>
              <XAxis dataKey="period" tick={{ fontSize: 11, fill: "#4b5160" }} />
              <YAxis tick={{ fontSize: 11, fill: "#4b5160" }} tickFormatter={(v) => `${v / 1000}k`} />
              <Tooltip formatter={(value) => formatCurrency(Number(value))} />
              <Bar dataKey="revenue" fill="#163a4d" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        ) : (
          <p className="py-12 text-center text-sm text-ink-soft">No paid orders in this period yet.</p>
        )}
      </div>

      <div className="rounded-2xl border border-ink/10 bg-paper-raised p-5">
        <h2 className="mb-4 font-display text-lg font-semibold text-ink">Payment methods</h2>
        {methodsLoading ? (
          <PageSpinner />
        ) : paymentMethods && paymentMethods.length > 0 ? (
          <div className="flex flex-col items-center gap-6 sm:flex-row">
            <ResponsiveContainer width="100%" height={220} className="sm:max-w-xs">
              <PieChart>
                <Pie data={paymentMethods} dataKey="revenue" nameKey="method" innerRadius={50} outerRadius={80}>
                  {paymentMethods.map((_, i) => (
                    <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip formatter={(value) => formatCurrency(Number(value))} />
              </PieChart>
            </ResponsiveContainer>
            <div className="space-y-2">
              {paymentMethods.map((m, i) => (
                <div key={m.method} className="flex items-center gap-2 text-sm">
                  <span className="size-2.5 rounded-full" style={{ backgroundColor: PIE_COLORS[i % PIE_COLORS.length] }} />
                  <span className="uppercase text-ink">{m.method}</span>
                  <span className="font-mono text-ink-soft">{formatCurrency(m.revenue)}</span>
                  <span className="text-xs text-ink-soft">({m.order_count} orders)</span>
                </div>
              ))}
            </div>
          </div>
        ) : (
          <p className="py-12 text-center text-sm text-ink-soft">No paid orders yet.</p>
        )}
      </div>
    </div>
  )
}
