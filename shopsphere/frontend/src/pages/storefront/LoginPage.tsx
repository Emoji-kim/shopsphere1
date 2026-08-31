import { useState } from "react"
import { Helmet } from "react-helmet-async"
import { useForm } from "react-hook-form"
import { Link, useNavigate, useLocation } from "react-router-dom"
import { AuthCard } from "@/components/layout/AuthCard"
import { Input } from "@/components/ui/Input"
import { Button } from "@/components/ui/Button"
import { useAuth } from "@/context/AuthContext"
import { ApiError } from "@/types/api"

interface LoginForm {
  email: string
  password: string
}

export function LoginPage() {
  const { login } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const [serverError, setServerError] = useState<string | null>(null)

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<LoginForm>()

  const explicitRedirect = (location.state as { from?: string })?.from

  const onSubmit = async (data: LoginForm) => {
    setServerError(null)
    try {
      const user = await login(data.email, data.password)
      const destination = explicitRedirect ?? (user.role === "admin" ? "/admin" : "/account")
      navigate(destination, { replace: true })
    } catch (err) {
      setServerError(err instanceof ApiError ? err.message : "Login failed. Please try again.")
    }
  }

  return (
    <AuthCard title="Welcome back" subtitle="Log in to track orders and check out faster">
      <Helmet>
        <title>Log in — ShopSphere</title>
      </Helmet>

      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
        <Input
          label="Email"
          type="email"
          autoComplete="email"
          error={errors.email?.message}
          {...register("email", { required: "Email is required" })}
        />
        <Input
          label="Password"
          type="password"
          autoComplete="current-password"
          error={errors.password?.message}
          {...register("password", { required: "Password is required" })}
        />
        <p className="-mt-2 text-right">
          <Link to="/forgot-password" className="text-xs font-medium text-harbor hover:underline">
            Forgot password?
          </Link>
        </p>

        {serverError && <p className="text-sm text-coral-dark">{serverError}</p>}

        <Button type="submit" className="w-full" size="lg" isLoading={isSubmitting}>
          Log in
        </Button>
      </form>

      <p className="mt-5 text-center text-sm text-ink-soft">
        Don't have an account?{" "}
        <Link to="/register" className="font-medium text-harbor hover:underline">
          Sign up
        </Link>
      </p>
    </AuthCard>
  )
}
