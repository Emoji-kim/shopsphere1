import { useState } from "react"
import { Helmet } from "react-helmet-async"
import { useSearchParams } from "react-router-dom"
import { useMutation } from "@tanstack/react-query"
import { Search, MessageCircle } from "lucide-react"
import { ordersApi } from "@/api/orders"
import { Input } from "@/components/ui/Input"
import { Button } from "@/components/ui/Button"
import { OrderStatusBadge } from "@/components/order/OrderStatusBadge"
import { formatCurrency } from "@/lib/format"
import { ApiError } from "@/types/api"

const STATUS_STEPS = ["pending", "confirmed", "packed", "out_for_delivery", "delivered"] as const

export function OrderTrackingPage() {
  const [searchParams] = useSearchParams()
  const [orderNumber, setOrderNumber] = useState(searchParams.get("order") ?? "")
  const [phone, setPhone] = useState("")

  const trackMutation = useMutation({
    mutationFn: () => ordersApi.track(orderNumber, phone),
  })

  const order = trackMutation.data
  const currentStepIndex = order ? STATUS_STEPS.indexOf(order.order_status as (typeof STATUS_STEPS)[number]) : -1

  return (
    <div className="mx-auto max-w-xl px-4 py-10 sm:px-6">
      <Helmet>
        <title>Track your order — ShopSphere</title>
      </Helmet>

      <h1 className="mb-2 font-display text-3xl font-semibold text-ink">Track your order</h1>
      <p className="mb-6 text-ink-soft">Enter your order number and the phone number used at checkout.</p>

      <form
        onSubmit={(e) => {
          e.preventDefault()
          trackMutation.mutate()
        }}
        className="flex flex-col gap-3 sm:flex-row sm:items-end"
      >
        <div className="flex-1">
          <Input
            label="Order number"
            placeholder="SS-20260724-00123"
            value={orderNumber}
            onChange={(e) => setOrderNumber(e.target.value)}
          />
        </div>
        <div className="flex-1">
          <Input
            label="Phone number"
            placeholder="0712345678"
            value={phone}
            onChange={(e) => setPhone(e.target.value)}
          />
        </div>
        <Button type="submit" isLoading={trackMutation.isPending}>
          <Search size={16} />
          Track
        </Button>
      </form>

      {trackMutation.isError && (
        <p className="mt-4 text-sm text-coral-dark">
          {trackMutation.error instanceof ApiError ? trackMutation.error.message : "Couldn't find that order."}
        </p>
      )}

      {order && (
        <div className="mt-8 rounded-2xl border border-ink/10 bg-paper-raised p-5">
          <div className="mb-4 flex items-center justify-between">
            <p className="font-mono font-medium text-ink">{order.order_number}</p>
            <OrderStatusBadge status={order.order_status} />
          </div>

          {!["cancelled", "returned", "refunded"].includes(order.order_status) && (
            <div className="mb-5 flex items-center">
              {STATUS_STEPS.map((step, i) => (
                <div key={step} className="flex flex-1 items-center last:flex-none">
                  <div
                    className={`size-2.5 rounded-full ${i <= currentStepIndex ? "bg-jade" : "bg-ink/10"}`}
                  />
                  {i < STATUS_STEPS.length - 1 && (
                    <div className={`h-0.5 flex-1 ${i < currentStepIndex ? "bg-jade" : "bg-ink/10"}`} />
                  )}
                </div>
              ))}
            </div>
          )}

          <dl className="grid grid-cols-2 gap-y-2 text-sm">
            <dt className="text-ink-soft">Total</dt>
            <dd className="text-right font-mono font-medium text-harbor-dark">
              {formatCurrency(order.total_amount)}
            </dd>
            <dt className="text-ink-soft">Delivery to</dt>
            <dd className="text-right text-ink">
              {order.town}, {order.county}
            </dd>
            <dt className="text-ink-soft">Payment</dt>
            <dd className="text-right uppercase text-ink">
              {order.payment_method} · {order.payment_status}
            </dd>
          </dl>

          {order.assistance_whatsapp_link && (
            <a
              href={order.assistance_whatsapp_link}
              target="_blank"
              rel="noopener noreferrer"
              className="mt-4 flex items-center justify-center gap-2 rounded-xl border border-jade/30 bg-jade-light/10 py-2.5 text-sm font-medium text-jade-dark hover:bg-jade-light/20"
            >
              <MessageCircle size={16} />
              Need help with this order? Message us
            </a>
          )}
        </div>
      )}
    </div>
  )
}
