import { useEffect } from "react"
import { Helmet } from "react-helmet-async"
import { useForm, Controller } from "react-hook-form"
import { useNavigate, Link } from "react-router-dom"
import { useMutation, useQueryClient } from "@tanstack/react-query"
import { Smartphone, Banknote } from "lucide-react"
import { useCart } from "@/hooks/useCart"
import { useAuth } from "@/context/AuthContext"
import { ordersApi, type CheckoutInput } from "@/api/orders"
import { Input, TextArea } from "@/components/ui/Input"
import { Button } from "@/components/ui/Button"
import { PageSpinner } from "@/components/ui/Spinner"
import { formatCurrency } from "@/lib/format"
import { cn } from "@/lib/cn"
import { ApiError } from "@/types/api"

export function CheckoutPage() {
  const { cart, isLoading: cartLoading } = useCart()
  const { user } = useAuth()
  const navigate = useNavigate()
  const queryClient = useQueryClient()

  const {
    register,
    handleSubmit,
    control,
    setError,
    formState: { errors },
  } = useForm<CheckoutInput>({
    defaultValues: {
      customer_name: user?.name ?? "",
      customer_phone: user?.phone ?? "",
      customer_email: user?.email ?? "",
      payment_method: "cod",
    },
  })

  const checkoutMutation = useMutation({
    mutationFn: (data: CheckoutInput) => ordersApi.checkout(data),
    onSuccess: (order) => {
      queryClient.invalidateQueries({ queryKey: ["cart"] })
      navigate(`/order-confirmation/${order.order_number}`, { state: { order } })
    },
    onError: (err) => {
      if (err instanceof ApiError) {
        setError("root", { message: err.message })
      }
    },
  })

  // Bounce back to cart if it's empty — nothing to check out.
  useEffect(() => {
    if (!cartLoading && cart && cart.items.length === 0) {
      navigate("/cart", { replace: true })
    }
  }, [cartLoading, cart, navigate])

  if (cartLoading || !cart) return <PageSpinner />

  return (
    <div className="mx-auto max-w-4xl px-4 py-8 sm:px-6">
      <Helmet>
        <title>Checkout — ShopSphere</title>
      </Helmet>

      <h1 className="mb-6 font-display text-3xl font-semibold text-ink">Checkout</h1>

      <form
        onSubmit={handleSubmit((data) => checkoutMutation.mutate(data))}
        className="grid gap-8 md:grid-cols-3"
      >
        <div className="space-y-4 md:col-span-2">
          <h2 className="font-display text-lg font-semibold text-ink">Delivery details</h2>

          <Input
            label="Full name"
            error={errors.customer_name?.message}
            {...register("customer_name", { required: "Name is required" })}
          />
          <div className="grid gap-4 sm:grid-cols-2">
            <Input
              label="Phone number"
              placeholder="0712345678"
              error={errors.customer_phone?.message}
              {...register("customer_phone", { required: "Phone number is required" })}
            />
            <Input
              label="Email (optional)"
              type="email"
              error={errors.customer_email?.message}
              {...register("customer_email")}
            />
          </div>
          <div className="grid gap-4 sm:grid-cols-2">
            <Input label="County" error={errors.county?.message} {...register("county", { required: "County is required" })} />
            <Input label="Town" error={errors.town?.message} {...register("town", { required: "Town is required" })} />
          </div>
          <Input
            label="Delivery address"
            placeholder="Street, building, landmark..."
            error={errors.address?.message}
            {...register("address", { required: "Address is required" })}
          />
          <TextArea label="Delivery notes (optional)" rows={2} {...register("delivery_notes")} />

          <h2 className="pt-2 font-display text-lg font-semibold text-ink">Payment method</h2>
          <Controller
            control={control}
            name="payment_method"
            rules={{ required: true }}
            render={({ field }) => (
              <div className="grid gap-3 sm:grid-cols-2">
                <button
                  type="button"
                  onClick={() => field.onChange("mpesa")}
                  className={cn(
                    "flex items-center gap-3 rounded-xl border-2 p-4 text-left transition-colors",
                    field.value === "mpesa" ? "border-jade bg-jade-light/30" : "border-ink/10 hover:border-ink/20",
                  )}
                >
                  <Smartphone className="text-jade-dark" size={22} />
                  <div>
                    <p className="font-medium text-ink">M-Pesa</p>
                    <p className="text-xs text-ink-soft">Pay now via STK push</p>
                  </div>
                </button>
                <button
                  type="button"
                  onClick={() => field.onChange("cod")}
                  className={cn(
                    "flex items-center gap-3 rounded-xl border-2 p-4 text-left transition-colors",
                    field.value === "cod" ? "border-marigold bg-marigold-light/30" : "border-ink/10 hover:border-ink/20",
                  )}
                >
                  <Banknote className="text-marigold-dark" size={22} />
                  <div>
                    <p className="font-medium text-ink">Cash on Delivery</p>
                    <p className="text-xs text-ink-soft">Pay when it arrives</p>
                  </div>
                </button>
              </div>
            )}
          />

          {errors.root && <p className="text-sm text-coral-dark">{errors.root.message}</p>}
        </div>

        <div className="h-fit rounded-2xl border border-ink/10 bg-paper-raised p-5">
          <h2 className="mb-4 font-display text-lg font-semibold text-ink">Order Summary</h2>
          <ul className="mb-3 space-y-2 text-sm">
            {cart.items.map((item) => (
              <li key={item.id} className="flex justify-between text-ink-soft">
                <span className="line-clamp-1 pr-2">
                  {item.product_name} × {item.quantity}
                </span>
                <span className="font-mono shrink-0">{formatCurrency(item.line_total)}</span>
              </li>
            ))}
          </ul>
          <div className="space-y-1.5 border-t border-ink/10 pt-3 text-sm">
            <div className="flex justify-between text-ink-soft">
              <span>Subtotal</span>
              <span className="font-mono">{formatCurrency(cart.subtotal)}</span>
            </div>
            <div className="flex justify-between text-ink-soft">
              <span>Delivery</span>
              <span className="font-mono">{formatCurrency(cart.estimated_delivery_fee)}</span>
            </div>
            <div className="flex justify-between border-t border-ink/10 pt-1.5 font-medium text-ink">
              <span>Total</span>
              <span className="font-mono">{formatCurrency(cart.estimated_total)}</span>
            </div>
          </div>

          <Button type="submit" size="lg" className="mt-5 w-full" isLoading={checkoutMutation.isPending}>
            Place order
          </Button>
          <p className="mt-3 text-center text-xs text-ink-soft">
            <Link to="/cart" className="hover:underline">
              ← Back to cart
            </Link>
          </p>
        </div>
      </form>
    </div>
  )
}
