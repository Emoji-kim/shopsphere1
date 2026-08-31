import { useState } from "react"
import { Helmet } from "react-helmet-async"
import { Link } from "react-router-dom"
import { useQuery } from "@tanstack/react-query"
import { ordersApi } from "@/api/orders"
import { Table, Thead, Th, Tbody, Td } from "@/components/admin/Table"
import { Button } from "@/components/ui/Button"
import { PageSpinner } from "@/components/ui/Spinner"
import { OrderStatusBadge } from "@/components/order/OrderStatusBadge"
import { formatCurrency } from "@/lib/format"
import type { OrderStatus, PaymentStatus } from "@/types/models"

const ORDER_STATUSES: OrderStatus[] = [
  "pending",
  "confirmed",
  "packed",
  "out_for_delivery",
  "delivered",
  "cancelled",
  "returned",
  "refunded",
]
const PAYMENT_STATUSES: PaymentStatus[] = ["pending", "paid", "failed", "refunded"]

export function AdminOrdersPage() {
  const [orderStatus, setOrderStatus] = useState<OrderStatus | "">("")
  const [paymentStatus, setPaymentStatus] = useState<PaymentStatus | "">("")
  const [page, setPage] = useState(1)

  const { data, isLoading } = useQuery({
    queryKey: ["admin", "orders", { orderStatus, paymentStatus, page }],
    queryFn: () =>
      ordersApi.adminList({
        order_status: orderStatus || undefined,
        payment_status: paymentStatus || undefined,
        page,
        per_page: 20,
      }),
  })

  return (
    <div>
      <Helmet>
        <title>Orders — ShopSphere Admin</title>
      </Helmet>

      <h1 className="mb-6 font-display text-2xl font-semibold text-ink">Orders</h1>

      <div className="mb-4 flex gap-3">
        <select
          value={orderStatus}
          onChange={(e) => {
            setOrderStatus(e.target.value as OrderStatus | "")
            setPage(1)
          }}
          className="rounded-lg border border-ink/10 bg-paper-raised px-3 py-2 text-sm"
        >
          <option value="">All order statuses</option>
          {ORDER_STATUSES.map((s) => (
            <option key={s} value={s}>
              {s.replace(/_/g, " ")}
            </option>
          ))}
        </select>
        <select
          value={paymentStatus}
          onChange={(e) => {
            setPaymentStatus(e.target.value as PaymentStatus | "")
            setPage(1)
          }}
          className="rounded-lg border border-ink/10 bg-paper-raised px-3 py-2 text-sm"
        >
          <option value="">All payment statuses</option>
          {PAYMENT_STATUSES.map((s) => (
            <option key={s} value={s}>
              {s}
            </option>
          ))}
        </select>
      </div>

      {isLoading ? (
        <PageSpinner />
      ) : (
        <>
          <Table>
            <Thead>
              <Th>Order</Th>
              <Th>Customer</Th>
              <Th>Total</Th>
              <Th>Payment</Th>
              <Th>Status</Th>
              <Th>Placed</Th>
              <Th className="text-right">.</Th>
            </Thead>
            <Tbody>
              {data?.items.map((order) => (
                <tr key={order.id}>
                  <Td className="font-mono text-xs font-medium text-ink">{order.order_number}</Td>
                  <Td className="text-ink">{order.customer_name}</Td>
                  <Td className="font-mono">{formatCurrency(order.total_amount)}</Td>
                  <Td className="text-xs uppercase text-ink-soft">
                    {order.payment_method} · {order.payment_status}
                  </Td>
                  <Td>
                    <OrderStatusBadge status={order.order_status} />
                  </Td>
                  <Td className="text-xs text-ink-soft">{new Date(order.created_at).toLocaleDateString()}</Td>
                  <Td className="text-right">
                    <Link to={`/admin/orders/${order.id}`} className="text-sm font-medium text-harbor hover:underline">
                      View
                    </Link>
                  </Td>
                </tr>
              ))}
            </Tbody>
          </Table>

          {data && data.pagination.total_pages > 1 && (
            <div className="mt-4 flex justify-center gap-2">
              <Button variant="outline" size="sm" disabled={!data.pagination.has_prev} onClick={() => setPage((p) => p - 1)}>
                Previous
              </Button>
              <span className="flex items-center px-2 text-sm text-ink-soft">
                Page {data.pagination.page} of {data.pagination.total_pages}
              </span>
              <Button variant="outline" size="sm" disabled={!data.pagination.has_next} onClick={() => setPage((p) => p + 1)}>
                Next
              </Button>
            </div>
          )}
        </>
      )}
    </div>
  )
}
