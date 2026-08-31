import { Helmet } from "react-helmet-async"
import { useForm } from "react-hook-form"
import { useMutation } from "@tanstack/react-query"
import { CheckCircle2 } from "lucide-react"
import { contactApi } from "@/api/misc"
import { Input, TextArea } from "@/components/ui/Input"
import { Button } from "@/components/ui/Button"

interface ContactForm {
  name: string
  email: string
  phone?: string
  subject?: string
  message: string
}

export function ContactPage() {
  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<ContactForm>()

  const submitMutation = useMutation({
    mutationFn: (data: ContactForm) => contactApi.submit(data),
    onSuccess: () => reset(),
  })

  return (
    <div className="mx-auto max-w-xl px-4 py-10 sm:px-6">
      <Helmet>
        <title>Contact us — ShopSphere</title>
      </Helmet>

      <h1 className="mb-2 font-display text-3xl font-semibold text-ink">Get in touch</h1>
      <p className="mb-6 text-ink-soft">Questions about an order or a product? Send us a message.</p>

      {submitMutation.isSuccess ? (
        <div className="rounded-2xl border border-jade/20 bg-jade-light/20 p-6 text-center">
          <CheckCircle2 className="mx-auto mb-2 text-jade-dark" size={32} />
          <p className="font-medium text-ink">Message sent — we'll get back to you soon.</p>
          <Button variant="ghost" size="sm" className="mt-3" onClick={() => submitMutation.reset()}>
            Send another message
          </Button>
        </div>
      ) : (
        <form onSubmit={handleSubmit((data) => submitMutation.mutate(data))} className="space-y-4">
          <Input label="Name" error={errors.name?.message} {...register("name", { required: "Name is required" })} />
          <Input
            label="Email"
            type="email"
            error={errors.email?.message}
            {...register("email", { required: "Email is required" })}
          />
          <Input label="Phone (optional)" {...register("phone")} />
          <Input label="Subject (optional)" {...register("subject")} />
          <TextArea
            label="Message"
            rows={4}
            error={errors.message?.message}
            {...register("message", { required: "Message is required" })}
          />
          <Button type="submit" className="w-full" size="lg" isLoading={submitMutation.isPending}>
            Send message
          </Button>
        </form>
      )}
    </div>
  )
}
