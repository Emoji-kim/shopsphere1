import { useEffect, useState } from "react"
import { Helmet } from "react-helmet-async"
import { useForm } from "react-hook-form"
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"
import { settingsApi } from "@/api/settings"
import { Input, TextArea } from "@/components/ui/Input"
import { Button } from "@/components/ui/Button"
import { PageSpinner } from "@/components/ui/Spinner"
import { ApiError } from "@/types/api"
import type { AdminSettings } from "@/types/models"

type SettingsForm = Omit<AdminSettings, "social_links">

export function AdminSettingsPage() {
  const queryClient = useQueryClient()
  const [saved, setSaved] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const { data: settings, isLoading } = useQuery({
    queryKey: ["admin", "settings"],
    queryFn: settingsApi.admin,
    staleTime: 60_000,
  })

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<SettingsForm>()

  useEffect(() => {
    if (settings) reset(settings)
  }, [settings, reset])

  const saveMutation = useMutation({
    mutationFn: (input: Partial<AdminSettings>) => settingsApi.update(input),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["admin", "settings"] })
      queryClient.invalidateQueries({ queryKey: ["settings", "public"] })
      setSaved(true)
      setTimeout(() => setSaved(false), 2000)
    },
    onError: (err) => setError(err instanceof ApiError ? err.message : "Could not save settings."),
  })

  if (isLoading) return <PageSpinner />

  return (
    <div className="mx-auto max-w-2xl">
      <Helmet>
        <title>Settings — ShopSphere Admin</title>
      </Helmet>

      <h1 className="mb-6 font-display text-2xl font-semibold text-ink">Business Settings</h1>

      <form
        onSubmit={handleSubmit((data) => {
          setError(null)
          saveMutation.mutate(data)
        })}
        className="space-y-4 rounded-2xl border border-ink/10 bg-paper-raised p-6"
      >
        <Input label="Business name" error={errors.business_name?.message} {...register("business_name", { required: "Required" })} />
        <Input label="Logo URL" {...register("logo_url")} />

        <div className="grid gap-4 sm:grid-cols-2">
          <Input label="Phone" {...register("phone")} />
          <Input label="Email" type="email" {...register("email")} />
        </div>

        <Input label="WhatsApp number" placeholder="0712345678" hint="Enables the floating WhatsApp button and order-message links storewide" {...register("whatsapp_number")} />

        <TextArea label="Address" rows={2} {...register("address")} />
        <Input label="Business hours" placeholder="Mon–Sat, 9am–6pm" {...register("business_hours")} />

        <div className="grid gap-4 sm:grid-cols-3">
          <Input label="Currency" {...register("currency")} />
          <Input label="Tax rate (%)" type="number" step="0.01" {...register("tax_rate_percent", { valueAsNumber: true })} />
          <Input label="Default delivery fee" type="number" step="0.01" {...register("default_delivery_fee", { valueAsNumber: true })} />
        </div>

        {error && <p className="text-sm text-coral-dark">{error}</p>}
        {saved && <p className="text-sm text-jade-dark">Settings saved.</p>}

        <Button type="submit" size="lg" isLoading={isSubmitting || saveMutation.isPending}>
          Save settings
        </Button>
      </form>
    </div>
  )
}
