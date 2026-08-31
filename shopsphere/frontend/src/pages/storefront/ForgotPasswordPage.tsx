import { useState } from "react"
import { Helmet } from "react-helmet-async"
import { useForm } from "react-hook-form"
import { Link } from "react-router-dom"
import { useMutation } from "@tanstack/react-query"
import { CheckCircle2 } from "lucide-react"
import { AuthCard } from "@/components/layout/AuthCard"
import { Input } from "@/components/ui/Input"
import { Button } from "@/components/ui/Button"
import { authApi } from "@/api/auth"

interface ForgotPasswordForm {
  email: string
}

export function ForgotPasswordPage() {
  const [submittedEmail, setSubmittedEmail] = useState<string | null>(null)
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<ForgotPasswordForm>()

  const mutation = useMutation({
    mutationFn: (data: ForgotPasswordForm) => authApi.forgotPassword(data.email),
    onSuccess: (_, variables) => setSubmittedEmail(variables.email),
  })

  return (
    <AuthCard title="Reset your password" subtitle="We'll send a reset link if the account exists">
      <Helmet>
        <title>Forgot password — ShopSphere</title>
      </Helmet>

      {submittedEmail ? (
        <div className="text-center">
          <CheckCircle2 className="mx-auto mb-3 text-jade-dark" size={36} />
          <p className="text-ink">
            If an account exists for <span className="font-medium">{submittedEmail}</span>, a reset link is on its way.
          </p>
        </div>
      ) : (
        <form onSubmit={handleSubmit((data) => mutation.mutate(data))} className="space-y-4">
          <Input
            label="Email"
            type="email"
            error={errors.email?.message}
            {...register("email", { required: "Email is required" })}
          />
          <Button type="submit" className="w-full" size="lg" isLoading={mutation.isPending}>
            Send reset link
          </Button>
        </form>
      )}

      <p className="mt-5 text-center text-sm text-ink-soft">
        <Link to="/login" className="font-medium text-harbor hover:underline">
          Back to login
        </Link>
      </p>
    </AuthCard>
  )
}
