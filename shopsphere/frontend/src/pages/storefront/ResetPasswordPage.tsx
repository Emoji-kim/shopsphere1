import { useState } from "react"
import { Helmet } from "react-helmet-async"
import { useForm } from "react-hook-form"
import { useSearchParams, useNavigate, Link } from "react-router-dom"
import { useMutation } from "@tanstack/react-query"
import { AuthCard } from "@/components/layout/AuthCard"
import { Input } from "@/components/ui/Input"
import { Button } from "@/components/ui/Button"
import { authApi } from "@/api/auth"
import { ApiError } from "@/types/api"

interface ResetPasswordForm {
  new_password: string
  confirm_password: string
}

export function ResetPasswordPage() {
  const [searchParams] = useSearchParams()
  const token = searchParams.get("token") ?? ""
  const navigate = useNavigate()
  const [serverError, setServerError] = useState<string | null>(null)

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<ResetPasswordForm>()

  const mutation = useMutation({
    mutationFn: (data: ResetPasswordForm) => authApi.resetPassword({ token, new_password: data.new_password }),
    onSuccess: () => navigate("/login", { replace: true, state: { justReset: true } }),
    onError: (err) => setServerError(err instanceof ApiError ? err.message : "Could not reset password."),
  })

  if (!token) {
    return (
      <AuthCard title="Invalid link">
        <p className="text-center text-sm text-ink-soft">
          This password reset link is missing its token. Please use the link from your email, or{" "}
          <Link to="/forgot-password" className="font-medium text-harbor hover:underline">
            request a new one
          </Link>
          .
        </p>
      </AuthCard>
    )
  }

  return (
    <AuthCard title="Set a new password">
      <Helmet>
        <title>Reset password — ShopSphere</title>
      </Helmet>

      <form onSubmit={handleSubmit((data) => mutation.mutate(data))} className="space-y-4">
        <Input
          label="New password"
          type="password"
          hint="At least 8 characters, with letters and numbers"
          error={errors.new_password?.message}
          {...register("new_password", { required: "Required", minLength: { value: 8, message: "At least 8 characters" } })}
        />
        <Input
          label="Confirm new password"
          type="password"
          error={errors.confirm_password?.message}
          {...register("confirm_password", {
            required: "Required",
            validate: (value, formValues) => value === formValues.new_password || "Passwords don't match",
          })}
        />

        {serverError && <p className="text-sm text-coral-dark">{serverError}</p>}

        <Button type="submit" className="w-full" size="lg" isLoading={mutation.isPending}>
          Reset password
        </Button>
      </form>
    </AuthCard>
  )
}
