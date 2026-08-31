import { useState } from "react"
import { Helmet } from "react-helmet-async"
import { useForm } from "react-hook-form"
import { Link } from "react-router-dom"
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"
import { Package, LogOut } from "lucide-react"
import { useAuth } from "@/context/AuthContext"
import { usersApi } from "@/api/users"
import { ordersApi } from "@/api/orders"
import { Input } from "@/components/ui/Input"
import { Button } from "@/components/ui/Button"
import { PageSpinner } from "@/components/ui/Spinner"
import { OrderStatusBadge } from "@/components/order/OrderStatusBadge"
import { formatCurrency } from "@/lib/format"

interface ProfileForm {
  name: string
  phone: string
}

function ProfileTab() {
  const { user } = useAuth()
  const queryClient = useQueryClient()
  const [saved, setSaved] = useState(false)

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<ProfileForm>({ defaultValues: { name: user?.name, phone: user?.phone ?? "" } })

  const onSubmit = async (data: ProfileForm) => {
    setSaved(false)
    await usersApi.updateMe(data)
    queryClient.invalidateQueries({ queryKey: ["auth", "me"] })
    setSaved(true)
  }

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="max-w-md space-y-4">
      <Input label="Full name" error={errors.name?.message} {...register("name", { required: "Name is required" })} />
      <Input label="Phone number" error={errors.phone?.message} {...register("phone")} />
      <Input label="Email" value={user?.email} disabled className="opacity-60" />
      {saved && <p className="text-sm text-jade-dark">Profile updated.</p>}
      <Button type="submit" isLoading={isSubmitting}>
        Save changes
      </Button>
    </form>
  )
}

function OrderHistoryTab() {
  const { data, isLoading } = useQuery({ queryKey: ["orders", "my"], queryFn: () => ordersApi.myOrders() })

  if (isLoading) return <PageSpinner />

  const orders = data?.items ?? []

  if (orders.length === 0) {
    return (
      <div className="rounded-2xl border border-dashed border-ink/15 py-12 text-center">
        <Package className="mx-auto mb-3 text-ink-soft" size={36} />
        <p className="text-ink-soft">No orders yet.</p>
        <Link to="/shop" className="mt-3 inline-block text-harbor hover:underline">
          Start shopping
        </Link>
      </div>
    )
  }

  return (
    <div className="space-y-3">
      {orders.map((order) => (
        <div key={order.id} className="flex items-center justify-between rounded-xl border border-ink/10 bg-paper-raised p-4">
          <div>
            <p className="font-mono text-sm font-medium text-ink">{order.order_number}</p>
            <p className="text-xs text-ink-soft">{new Date(order.created_at).toLocaleDateString()}</p>
          </div>
          <div className="text-right">
            <p className="font-mono font-medium text-harbor-dark">{formatCurrency(order.total_amount)}</p>
            <OrderStatusBadge status={order.order_status} />
          </div>
        </div>
      ))}
    </div>
  )
}

export function AccountPage() {
  const { user, logout } = useAuth()
  const [tab, setTab] = useState<"profile" | "orders">("orders")

  const logoutMutation = useMutation({ mutationFn: logout })

  return (
    <div className="mx-auto max-w-3xl px-4 py-8 sm:px-6">
      <Helmet>
        <title>My Account — ShopSphere</title>
      </Helmet>

      <div className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="font-display text-3xl font-semibold text-ink">Hi, {user?.name.split(" ")[0]}</h1>
          <p className="text-sm text-ink-soft">{user?.email}</p>
        </div>
        <Button variant="outline" size="sm" onClick={() => logoutMutation.mutate()} isLoading={logoutMutation.isPending}>
          <LogOut size={15} /> Log out
        </Button>
      </div>

      <div className="mb-6 flex gap-1 border-b border-ink/10">
        {(["orders", "profile"] as const).map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            className={`px-4 py-2 text-sm font-medium capitalize ${
              tab === t ? "border-b-2 border-harbor text-harbor" : "text-ink-soft"
            }`}
          >
            {t === "orders" ? "Order history" : "Profile"}
          </button>
        ))}
      </div>

      {tab === "profile" ? <ProfileTab /> : <OrderHistoryTab />}
    </div>
  )
}
