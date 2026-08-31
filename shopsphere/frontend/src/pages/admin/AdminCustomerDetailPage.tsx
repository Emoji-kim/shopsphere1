import { Helmet } from "react-helmet-async"
import { useParams, Link } from "react-router-dom"
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"
import { ArrowLeft } from "lucide-react"
import { customersApi } from "@/api/customers"
import { Button } from "@/components/ui/Button"
import { Badge } from "@/components/ui/Badge"
import { PageSpinner } from "@/components/ui/Spinner"
import { OrderStatusBadge } from "@/components/order/OrderStatusBadge"
import { formatCurrency } from "@/lib/format"

export function AdminCustomerDetailPage() {
  const { id } = useParams<{ id: string }>()
  const queryClient = useQueryClient()

  const { data: customer, isLoading } = useQuery({
    queryKey: ["admin", "customer", id],
    queryFn: () => customersApi.get(id as string),
  })

  const statusMutation = useMutation({
    mutationFn: (isActive: boolean) => customersApi.updateStatus(id as string, isActive),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["admin", "customer", id] })
      queryClient.invalidateQueries({ queryKey: ["admin", "customers"] })
    },
  })

  if (isLoading || !customer) return <PageSpinner />

  return (
    <div className="mx-auto max-w-2xl">
      <Helmet>
        <title>{customer.name} — ShopSphere Admin</title>
      </Helmet>

      <Link to="/admin/customers" className="mb-4 inline-flex items-center gap-1 text-sm text-ink-soft hover:text-harbor">
        <ArrowLeft size={15} /> Back to customers
      </Link>

      <div className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="font-display text-2xl font-semibold text-ink">{customer.name}</h1>
          <p className="text-sm text-ink-soft">{customer.email}</p>
        </div>
        <Badge tone={customer.is_active ? "jade" : "coral"}>{customer.is_active ? "Active" : "Suspended"}</Badge>
      </div>

      <div className="mb-6 grid grid-cols-2 gap-4">
        <div className="rounded-2xl border border-ink/10 bg-paper-raised p-5">
          <p className="font-mono text-2xl font-semibold text-ink">{customer.order_count}</p>
          <p className="text-sm text-ink-soft">Total orders</p>
        </div>
        <div className="rounded-2xl border border-ink/10 bg-paper-raised p-5">
          <p className="font-mono text-2xl font-semibold text-harbor-dark">{formatCurrency(customer.total_spent)}</p>
          <p className="text-sm text-ink-soft">Total spent (paid orders)</p>
        </div>
      </div>

      <div className="mb-6 rounded-2xl border border-ink/10 bg-paper-raised p-5">
        <h2 className="mb-3 font-display text-sm font-semibold text-ink">Contact</h2>
        <dl className="space-y-1.5 text-sm">
          <div className="flex justify-between">
            <dt className="text-ink-soft">Phone</dt>
            <dd className="font-mono text-ink">{customer.phone ?? "—"}</dd>
          </div>
          <div className="flex justify-between">
            <dt className="text-ink-soft">Joined</dt>
            <dd className="text-ink">{new Date(customer.created_at).toLocaleDateString()}</dd>
          </div>
        </dl>
        <Button
          variant={customer.is_active ? "danger" : "secondary"}
          size="sm"
          className="mt-4"
          isLoading={statusMutation.isPending}
          onClick={() => statusMutation.mutate(!customer.is_active)}
        >
          {customer.is_active ? "Suspend account" : "Reactivate account"}
        </Button>
      </div>

      <div className="rounded-2xl border border-ink/10 bg-paper-raised p-5">
        <h2 className="mb-3 font-display text-sm font-semibold text-ink">Recent orders</h2>
        {customer.recent_orders.length === 0 && <p className="text-sm text-ink-soft">No orders yet.</p>}
        <div className="space-y-2">
          {customer.recent_orders.map((order) => (
            <Link
              key={order.id}
              to={`/admin/orders/${order.id}`}
              className="flex items-center justify-between rounded-lg border border-ink/5 px-3 py-2 hover:bg-ink/[0.02]"
            >
              <span className="font-mono text-xs text-ink">{order.order_number}</span>
              <div className="flex items-center gap-2">
                <span className="font-mono text-sm text-harbor-dark">{formatCurrency(order.total_amount)}</span>
                <OrderStatusBadge status={order.order_status} />
              </div>
            </Link>
          ))}
        </div>
      </div>
    </div>
  )
}
