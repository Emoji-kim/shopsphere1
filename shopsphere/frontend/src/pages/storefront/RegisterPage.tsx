import { useState } from "react"
import { Helmet } from "react-helmet-async"
import { useForm } from "react-hook-form"
import { Link, useNavigate } from "react-router-dom"
import { AuthCard } from "@/components/layout/AuthCard"
import { Input } from "@/components/ui/Input"
import { Button } from "@/components/ui/Button"
import { useAuth } from "@/context/AuthContext"
import { ApiError } from "@/types/api"

interface RegisterForm {
  name: string
  email: string
  phone: string
  password: string
}

export function RegisterPage() {
  const { register: registerUser } = useAuth()
  const navigate = useNavigate()
  const [serverError, setServerError] = useState<string | null>(null)

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<RegisterForm>()

  const onSubmit = async (data: RegisterForm) => {
    setServerError(null)
    try {
      await registerUser(data)
      navigate("/account", { replace: true })
    } catch (err) {
      setServerError(err instanceof ApiError ? err.message : "Registration failed. Please try again.")
    }
  }

  return (
    <AuthCard title="Create your account" subtitle="Track orders and check out faster next time">
      <Helmet>
        <title>Sign up — ShopSphere</title>
      </Helmet>

      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
        <Input label="Full name" error={errors.name?.message} {...register("name", { required: "Name is required" })} />
        <Input
          label="Email"
          type="email"
          autoComplete="email"
          error={errors.email?.message}
          {...register("email", { required: "Email is required" })}
        />
        <Input
          label="Phone number"
          placeholder="0712345678"
          error={errors.phone?.message}
          hint="Kenyan number — used for order updates and delivery"
          {...register("phone", { required: "Phone number is required" })}
        />
        <Input
          label="Password"
          type="password"
          autoComplete="new-password"
          error={errors.password?.message}
          hint="At least 8 characters, with letters and numbers"
          {...register("password", { required: "Password is required", minLength: { value: 8, message: "At least 8 characters" } })}
        />

        {serverError && <p className="text-sm text-coral-dark">{serverError}</p>}

        <Button type="submit" className="w-full" size="lg" isLoading={isSubmitting}>
          Create account
        </Button>
      </form>

      <p className="mt-5 text-center text-sm text-ink-soft">
        Already have an account?{" "}
        <Link to="/login" className="font-medium text-harbor hover:underline">
          Log in
        </Link>
      </p>
    </AuthCard>
  )
}
