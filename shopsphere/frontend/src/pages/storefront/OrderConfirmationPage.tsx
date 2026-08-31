import { Helmet } from "react-helmet-async"
import { useLocation, useParams, Link } from "react-router-dom"
import { CheckCircle2, MessageCircle } from "lucide-react"
import { Button } from "@/components/ui/Button"
import { OrderStatusBadge } from "@/components/order/OrderStatusBadge"
import { formatCurrency } from "@/lib/format"
import type { Order } from "@/types/models"

export function OrderConfirmationPage() {
  const { orderNumber } = useParams<{ orderNumber: string }>()
  const location = useLocation()
  const order = (location.state as { order?: Order } | null)?.order

  if (!order) {
    // Direct navigation/refresh without the order in router state — we
    // don't have their phone number to re-fetch it, so point them to
    // tracking instead of guessing.
    return (
      <div className="mx-auto max-w-lg px-4 py-24 text-center">
        <h1 className="font-display text-2xl font-semibold text-ink">Order {orderNumber}</h1>
        <p className="mt-2 text-ink-soft">
          To view this order's details, track it with your phone number.
        </p>
        <Link to="/track-order">
          <Button className="mt-5">Track this order</Button>
        </Link>
      </div>
    )
  }

  return (
    <div className="mx-auto max-w-2xl px-4 py-12 sm:px-6">
      <Helmet>
        <title>Order confirmed — ShopSphere</title>
      </Helmet>

      <div className="rounded-2xl border border-jade/20 bg-jade-light/20 p-6 text-center">
        <CheckCircle2 className="mx-auto mb-3 text-jade-dark" size={44} />
        <h1 className="font-display text-2xl font-semibold text-ink">Order placed!</h1>
        <p className="mt-1 text-ink-soft">
          Order <span className="font-mono font-medium text-ink">{order.order_number}</span> has been received.
        </p>
      </div>

      <div className="mt-6 rounded-2xl border border-ink/10 bg-paper-raised p-5">
        <div className="mb-4 flex items-center justify-between">
          <OrderStatusBadge status={order.order_status} />
          <span className="font-mono text-lg font-semibold text-harbor-dark">
            {formatCurrency(order.total_amount)}
          </span>
        </div>
        <dl className="grid grid-cols-2 gap-y-2 text-sm">
          <dt className="text-ink-soft">Payment method</dt>
          <dd className="text-right font-medium uppercase text-ink">{order.payment_method}</dd>
          <dt className="text-ink-soft">Delivery to</dt>
          <dd className="text-right text-ink">{order.town}, {order.county}</dd>
        </dl>

        {order.payment_method === "mpesa" && order.payment_status === "pending" && (
          <p className="mt-4 rounded-lg bg-marigold-light/40 p-3 text-sm text-marigold-dark">
            Check your phone for the M-Pesa STK push prompt to complete payment.
          </p>
        )}
      </div>

      {order.support_whatsapp_link && (
        <a
          href={order.support_whatsapp_link}
          target="_blank"
          rel="noopener noreferrer"
          className="mt-4 flex items-center justify-center gap-2 rounded-xl border border-jade/30 bg-jade-light/10 py-3 text-sm font-medium text-jade-dark hover:bg-jade-light/20"
        >
          <MessageCircle size={16} />
          Questions about your order? Message us on WhatsApp
        </a>
      )}

      <div className="mt-6 flex justify-center gap-3">
        <Link to="/shop">
          <Button variant="outline">Continue shopping</Button>
        </Link>
        <Link to={`/track-order?order=${order.order_number}`}>
          <Button variant="ghost">Track this order</Button>
        </Link>
      </div>
    </div>
  )
}
