import { useState } from "react"
import { Helmet } from "react-helmet-async"
import { useParams, Link } from "react-router-dom"
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"
import { ArrowLeft, MessageCircle, FileText } from "lucide-react"
import { ordersApi } from "@/api/orders"
import { paymentsApi } from "@/api/payments"
import { Button } from "@/components/ui/Button"
import { Badge } from "@/components/ui/Badge"
import { PageSpinner } from "@/components/ui/Spinner"
import { OrderStatusBadge } from "@/components/order/OrderStatusBadge"
import { formatCurrency } from "@/lib/format"
import { useToast } from "@/context/ToastContext"
import { ApiError } from "@/types/api"
import type { OrderStatus, PaymentStatus } from "@/types/models"

const ORDER_STATUSES: OrderStatus[] = [
  "pending",
  "confirmed",
  "packed",
  "out_for_delivery",
  "delivered",
  "cancelled",
  "returned",
]

export function AdminOrderDetailPage() {
  const { id } = useParams<{ id: string }>()
  const queryClient = useQueryClient()
  const { showToast } = useToast()
  const [invoiceOpen, setInvoiceOpen] = useState(false)

  const { data: order, isLoading } = useQuery({
    queryKey: ["admin", "order", id],
    queryFn: () => ordersApi.adminGet(id as string),
  })

  const { data: payments } = useQuery({
    queryKey: ["admin", "payments", "order", id],
    queryFn: () => paymentsApi.forOrder(id as string),
  })

  const { data: invoice } = useQuery({
    queryKey: ["admin", "order", id, "invoice"],
    queryFn: () => ordersApi.invoice(id as string),
    enabled: invoiceOpen,
  })

  const invalidate = () => {
    queryClient.invalidateQueries({ queryKey: ["admin", "order", id] })
    queryClient.invalidateQueries({ queryKey: ["admin", "payments", "order", id] })
    queryClient.invalidateQueries({ queryKey: ["admin", "orders"] })
  }

  const statusMutation = useMutation({
    mutationFn: (input: { order_status?: OrderStatus; payment_status?: PaymentStatus }) =>
      ordersApi.updateStatus(id as string, input),
    onSuccess: invalidate,
    onError: (err) => showToast("error", err instanceof ApiError ? err.message : "Could not update order."),
  })

  const markPaidMutation = useMutation({
    mutationFn: paymentsApi.markCodPaid,
    onSuccess: invalidate,
    onError: (err) => showToast("error", err instanceof ApiError ? err.message : "Could not mark as paid."),
  })

  const refundMutation = useMutation({
    mutationFn: (paymentId: string) => paymentsApi.refund(paymentId),
    onSuccess: invalidate,
    onError: (err) => showToast("error", err instanceof ApiError ? err.message : "Could not process refund."),
  })

  if (isLoading || !order) return <PageSpinner />

  return (
    <div className="mx-auto max-w-3xl">
      <Helmet>
        <title>Order {order.order_number} — ShopSphere Admin</title>
      </Helmet>

      <Link to="/admin/orders" className="mb-4 inline-flex items-center gap-1 text-sm text-ink-soft hover:text-harbor">
        <ArrowLeft size={15} /> Back to orders
      </Link>

      <div className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="font-mono text-xl font-semibold text-ink">{order.order_number}</h1>
          <p className="text-sm text-ink-soft">{new Date(order.created_at).toLocaleString()}</p>
        </div>
        <div className="flex items-center gap-2">
          <OrderStatusBadge status={order.order_status} />
          <span className="font-mono text-lg font-semibold text-harbor-dark">{formatCurrency(order.total_amount)}</span>
        </div>
      </div>

      <div className="grid gap-6 sm:grid-cols-2">
        <div className="rounded-2xl border border-ink/10 bg-paper-raised p-5">
          <h2 className="mb-3 font-display text-sm font-semibold text-ink">Customer</h2>
          <dl className="space-y-1.5 text-sm">
            <div className="flex justify-between">
              <dt className="text-ink-soft">Name</dt>
              <dd className="text-ink">{order.customer_name}</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-ink-soft">Phone</dt>
              <dd className="font-mono text-ink">{order.customer_phone}</dd>
            </div>
            {order.customer_email && (
              <div className="flex justify-between">
                <dt className="text-ink-soft">Email</dt>
                <dd className="text-ink">{order.customer_email}</dd>
              </div>
            )}
            <div className="flex justify-between">
              <dt className="text-ink-soft">Delivery</dt>
              <dd className="text-right text-ink">
                {order.address}, {order.town}, {order.county}
              </dd>
            </div>
            {order.delivery_notes && (
              <div className="flex justify-between">
                <dt className="text-ink-soft">Notes</dt>
                <dd className="text-right text-ink">{order.delivery_notes}</dd>
              </div>
            )}
          </dl>

          {order.whatsapp_link && (
            <a
              href={order.whatsapp_link}
              target="_blank"
              rel="noopener noreferrer"
              className="mt-4 flex items-center justify-center gap-2 rounded-lg border border-jade/30 bg-jade-light/10 py-2 text-sm font-medium text-jade-dark hover:bg-jade-light/20"
            >
              <MessageCircle size={15} />
              Message customer about "{order.order_status.replace(/_/g, " ")}"
            </a>
          )}
        </div>

        <div className="rounded-2xl border border-ink/10 bg-paper-raised p-5">
          <h2 className="mb-3 font-display text-sm font-semibold text-ink">Update status</h2>
          <label className="mb-1 block text-xs text-ink-soft">Order status</label>
          <select
            value={order.order_status}
            onChange={(e) => statusMutation.mutate({ order_status: e.target.value as OrderStatus })}
            className="mb-3 w-full rounded-lg border border-ink/10 px-3 py-2 text-sm"
          >
            {ORDER_STATUSES.map((s) => (
              <option key={s} value={s}>
                {s.replace(/_/g, " ")}
              </option>
            ))}
          </select>

          <h2 className="mb-2 mt-4 font-display text-sm font-semibold text-ink">Payments</h2>
          <div className="space-y-2">
            {payments?.map((payment) => (
              <div key={payment.id} className="rounded-lg border border-ink/10 p-3 text-sm">
                <div className="flex items-center justify-between">
                  <span className="uppercase text-ink-soft">{payment.method}</span>
                  <Badge tone={payment.status === "success" ? "jade" : payment.status === "failed" ? "coral" : "marigold"}>
                    {payment.status}
                  </Badge>
                </div>
                <p className="mt-1 font-mono text-ink">{formatCurrency(payment.amount)}</p>
                {payment.mpesa_receipt_number && (
                  <p className="text-xs text-ink-soft">Receipt: {payment.mpesa_receipt_number}</p>
                )}
                <div className="mt-2 flex gap-2">
                  {payment.method === "cod" && payment.status === "pending" && (
                    <Button size="sm" variant="outline" isLoading={markPaidMutation.isPending} onClick={() => markPaidMutation.mutate(payment.id)}>
                      Mark paid
                    </Button>
                  )}
                  {payment.status === "success" && (
                    <Button
                      size="sm"
                      variant="danger"
                      isLoading={refundMutation.isPending}
                      onClick={() => {
                        if (confirm("Record this payment as refunded?")) refundMutation.mutate(payment.id)
                      }}
                    >
                      Refund
                    </Button>
                  )}
                </div>
              </div>
            ))}
          </div>

          <button
            onClick={() => setInvoiceOpen((v) => !v)}
            className="mt-4 flex items-center gap-1.5 text-sm font-medium text-harbor hover:underline"
          >
            <FileText size={14} /> {invoiceOpen ? "Hide" : "View"} invoice
          </button>
        </div>
      </div>

      <div className="mt-6 rounded-2xl border border-ink/10 bg-paper-raised p-5">
        <h2 className="mb-3 font-display text-sm font-semibold text-ink">Items</h2>
        <table className="w-full text-sm">
          <tbody className="divide-y divide-ink/5">
            {order.items?.map((item) => (
              <tr key={item.id}>
                <td className="py-2 text-ink">{item.product_name}</td>
                <td className="py-2 text-center text-ink-soft">× {item.quantity}</td>
                <td className="py-2 text-right font-mono text-ink">{formatCurrency(item.line_total)}</td>
              </tr>
            ))}
          </tbody>
        </table>
        <div className="mt-3 space-y-1 border-t border-ink/10 pt-3 text-sm">
          <div className="flex justify-between text-ink-soft">
            <span>Subtotal</span>
            <span className="font-mono">{formatCurrency(order.subtotal)}</span>
          </div>
          <div className="flex justify-between text-ink-soft">
            <span>Delivery</span>
            <span className="font-mono">{formatCurrency(order.delivery_fee)}</span>
          </div>
          <div className="flex justify-between font-medium text-ink">
            <span>Total</span>
            <span className="font-mono">{formatCurrency(order.total_amount)}</span>
          </div>
        </div>
      </div>

      {invoiceOpen && invoice && (
        <div className="mt-6 rounded-2xl border border-ink/10 bg-paper-raised p-5">
          <h2 className="mb-2 font-display text-sm font-semibold text-ink">Invoice data</h2>
          <pre className="overflow-x-auto rounded-lg bg-ink/5 p-3 text-xs text-ink-soft">
            {JSON.stringify(invoice, null, 2)}
          </pre>
        </div>
      )}
    </div>
  )
}
