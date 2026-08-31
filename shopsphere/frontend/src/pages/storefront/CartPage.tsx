import { Helmet } from "react-helmet-async"
import { Link, useNavigate } from "react-router-dom"
import { Minus, Plus, Trash2, ShoppingBag } from "lucide-react"
import { useCart } from "@/hooks/useCart"
import { Button } from "@/components/ui/Button"
import { PageSpinner } from "@/components/ui/Spinner"
import { formatCurrency } from "@/lib/format"

export function CartPage() {
  const { cart, isLoading, updateItem, removeItem } = useCart()
  const navigate = useNavigate()

  if (isLoading) return <PageSpinner />

  const items = cart?.items ?? []

  return (
    <div className="mx-auto max-w-4xl px-4 py-8 sm:px-6">
      <Helmet>
        <title>Your Cart — ShopSphere</title>
      </Helmet>

      <h1 className="mb-6 font-display text-3xl font-semibold text-ink">Your Cart</h1>

      {items.length === 0 ? (
        <div className="rounded-2xl border border-dashed border-ink/15 py-16 text-center">
          <ShoppingBag className="mx-auto mb-3 text-ink-soft" size={40} />
          <p className="text-ink-soft">Your cart is empty.</p>
          <Link to="/shop">
            <Button className="mt-4">Start shopping</Button>
          </Link>
        </div>
      ) : (
        <div className="grid gap-8 md:grid-cols-3">
          <div className="space-y-3 md:col-span-2">
            {items.map((item) => (
              <div
                key={item.id}
                className="flex items-center gap-4 rounded-xl border border-ink/10 bg-paper-raised p-4"
              >
                <div className="flex-1">
                  <p className="font-medium text-ink">{item.product_name}</p>
                  <p className="font-mono text-sm text-ink-soft">{formatCurrency(item.unit_price)}</p>
                  {!item.in_stock && <p className="mt-1 text-xs text-coral-dark">Not enough stock available</p>}
                </div>

                <div className="flex items-center rounded-lg border border-ink/10">
                  <button
                    onClick={() => updateItem.mutate({ itemId: item.id, quantity: Math.max(1, item.quantity - 1) })}
                    className="p-2 text-harbor hover:bg-harbor/5"
                    aria-label="Decrease quantity"
                  >
                    <Minus size={14} />
                  </button>
                  <span className="w-6 text-center font-mono text-sm">{item.quantity}</span>
                  <button
                    onClick={() => updateItem.mutate({ itemId: item.id, quantity: item.quantity + 1 })}
                    className="p-2 text-harbor hover:bg-harbor/5"
                    aria-label="Increase quantity"
                  >
                    <Plus size={14} />
                  </button>
                </div>

                <p className="w-24 text-right font-mono font-medium text-harbor-dark">
                  {formatCurrency(item.line_total)}
                </p>

                <button
                  onClick={() => removeItem.mutate(item.id)}
                  className="p-2 text-ink-soft hover:text-coral-dark"
                  aria-label="Remove item"
                >
                  <Trash2 size={18} />
                </button>
              </div>
            ))}
          </div>

          <div className="h-fit rounded-2xl border border-ink/10 bg-paper-raised p-5">
            <h2 className="mb-4 font-display text-lg font-semibold text-ink">Order Summary</h2>
            <div className="space-y-1.5 text-sm">
              <div className="flex justify-between text-ink-soft">
                <span>Subtotal</span>
                <span className="font-mono">{formatCurrency(cart?.subtotal ?? 0)}</span>
              </div>
              <div className="flex justify-between text-ink-soft">
                <span>Delivery</span>
                <span className="font-mono">{formatCurrency(cart?.estimated_delivery_fee ?? 0)}</span>
              </div>
              <div className="flex justify-between border-t border-ink/10 pt-1.5 font-medium text-ink">
                <span>Total</span>
                <span className="font-mono">{formatCurrency(cart?.estimated_total ?? 0)}</span>
              </div>
            </div>
            <Button className="mt-5 w-full" size="lg" onClick={() => navigate("/checkout")}>
              Proceed to checkout
            </Button>
          </div>
        </div>
      )}
    </div>
  )
}
