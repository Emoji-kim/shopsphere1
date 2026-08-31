import { Helmet } from "react-helmet-async"
import { Link } from "react-router-dom"
import { useQuery } from "@tanstack/react-query"
import { TrendingUp, ShoppingBag, Clock, Users, PackageCheck, AlertTriangle } from "lucide-react"
import { dashboardApi } from "@/api/dashboard"
import { StatCard } from "@/components/admin/StatCard"
import { PageSpinner } from "@/components/ui/Spinner"
import { OrderStatusBadge } from "@/components/order/OrderStatusBadge"
import { formatCurrency } from "@/lib/format"

export function AdminDashboardPage() {
  const { data, isLoading } = useQuery({
    queryKey: ["admin", "dashboard"],
    queryFn: dashboardApi.overview,
    refetchInterval: 60 * 1000,
  })

  if (isLoading || !data) return <PageSpinner />

  return (
    <div>
      <Helmet>
        <title>Dashboard — ShopSphere Admin</title>
      </Helmet>

      <h1 className="mb-6 font-display text-2xl font-semibold text-ink">Dashboard</h1>

      <div className="mb-8 grid grid-cols-2 gap-4 lg:grid-cols-4">
        <StatCard label="Today's sales" value={formatCurrency(data.todays_sales)} icon={TrendingUp} tone="jade" />
        <StatCard label="Monthly revenue" value={formatCurrency(data.monthly_revenue)} icon={TrendingUp} tone="harbor" />
        <StatCard label="Orders today" value={String(data.orders_today)} icon={ShoppingBag} tone="marigold" />
        <StatCard label="Pending orders" value={String(data.pending_orders)} icon={Clock} tone="coral" />
        <StatCard label="Total customers" value={String(data.total_customers)} icon={Users} tone="harbor" />
        <StatCard label="In stock" value={String(data.products_in_stock)} icon={PackageCheck} tone="jade" />
        <StatCard label="Low stock" value={String(data.low_stock_products)} icon={AlertTriangle} tone="marigold" />
        <StatCard label="Out of stock" value={String(data.out_of_stock_products)} icon={AlertTriangle} tone="coral" />
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2">
          <div className="mb-3 flex items-center justify-between">
            <h2 className="font-display text-lg font-semibold text-ink">Recent orders</h2>
            <Link to="/admin/orders" className="text-sm font-medium text-harbor hover:underline">
              View all
            </Link>
          </div>
          <div className="overflow-hidden rounded-2xl border border-ink/10 bg-paper-raised">
            {data.recent_orders.length === 0 && <p className="p-5 text-center text-sm text-ink-soft">No orders yet.</p>}
            {data.recent_orders.map((order) => (
              <Link
                key={order.id}
                to={`/admin/orders/${order.id}`}
                className="flex items-center justify-between border-b border-ink/5 px-4 py-3 last:border-0 hover:bg-ink/[0.02]"
              >
                <div>
                  <p className="font-mono text-sm font-medium text-ink">{order.order_number}</p>
                  <p className="text-xs text-ink-soft">{order.customer_name}</p>
                </div>
                <div className="text-right">
                  <p className="font-mono text-sm font-medium text-harbor-dark">{formatCurrency(order.total_amount)}</p>
                  <OrderStatusBadge status={order.order_status} />
                </div>
              </Link>
            ))}
          </div>

          <h2 className="mb-3 mt-6 font-display text-lg font-semibold text-ink">Best sellers</h2>
          <div className="overflow-hidden rounded-2xl border border-ink/10 bg-paper-raised">
            {data.best_selling_products.length === 0 && (
              <p className="p-5 text-center text-sm text-ink-soft">No sales yet.</p>
            )}
            {data.best_selling_products.map((p) => (
              <div key={p.product_id} className="flex items-center justify-between border-b border-ink/5 px-4 py-3 last:border-0">
                <p className="text-sm text-ink">{p.product_name}</p>
                <div className="text-right text-sm">
                  <span className="font-mono font-medium text-harbor-dark">{formatCurrency(p.total_revenue)}</span>
                  <span className="ml-2 text-xs text-ink-soft">({p.total_quantity} sold)</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div>
          <h2 className="mb-3 font-display text-lg font-semibold text-ink">Recent customers</h2>
          <div className="mb-6 overflow-hidden rounded-2xl border border-ink/10 bg-paper-raised">
            {data.recent_customers.length === 0 && <p className="p-5 text-center text-sm text-ink-soft">None yet.</p>}
            {data.recent_customers.map((c) => (
              <div key={c.id} className="border-b border-ink/5 px-4 py-3 last:border-0">
                <p className="text-sm font-medium text-ink">{c.name}</p>
                <p className="text-xs text-ink-soft">{c.email}</p>
              </div>
            ))}
          </div>

          <h2 className="mb-3 font-display text-lg font-semibold text-ink">Recent activity</h2>
          <div className="overflow-hidden rounded-2xl border border-ink/10 bg-paper-raised">
            {data.recent_activity.length === 0 && <p className="p-5 text-center text-sm text-ink-soft">Nothing yet.</p>}
            {data.recent_activity.map((a) => (
              <div key={a.id} className="border-b border-ink/5 px-4 py-2.5 text-xs last:border-0">
                <p className="text-ink">{a.action}</p>
                <p className="text-ink-soft">{new Date(a.created_at).toLocaleString()}</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
