import { createContext, useContext, useEffect, type ReactNode } from "react"
import { useQuery, useQueryClient, useMutation } from "@tanstack/react-query"
import { authApi } from "@/api/auth"
import { usersApi } from "@/api/users"
import { cartApi } from "@/api/cart"
import { tokenStorage, guestCartToken } from "@/api/storage"
import type { User } from "@/types/models"

interface AuthContextValue {
  user: User | null
  isLoading: boolean
  isAuthenticated: boolean
  isAdmin: boolean
  login: (email: string, password: string) => Promise<User>
  register: (input: { name: string; email: string; phone: string; password: string }) => Promise<User>
  logout: () => Promise<void>
}

const AuthContext = createContext<AuthContextValue | null>(null)

const ME_QUERY_KEY = ["auth", "me"] as const

export function AuthProvider({ children }: { children: ReactNode }) {
  const queryClient = useQueryClient()

  const { data: user, isLoading } = useQuery({
    queryKey: ME_QUERY_KEY,
    queryFn: usersApi.me,
    enabled: !!tokenStorage.getAccessToken(),
    retry: false,
    staleTime: 5 * 60 * 1000,
  })

  useEffect(() => {
    const handleSessionExpired = () => {
      queryClient.setQueryData(ME_QUERY_KEY, null)
    }
    window.addEventListener("shopsphere:session-expired", handleSessionExpired)
    return () => window.removeEventListener("shopsphere:session-expired", handleSessionExpired)
  }, [queryClient])

  const mergeCartAfterLogin = async () => {
    if (guestCartToken.get()) {
      try {
        await cartApi.mergeAfterLogin()
      } catch {
        // Non-fatal — the customer's own cart still works even if the
        // merge fails (e.g. guest cart already expired/empty).
      } finally {
        guestCartToken.clear()
      }
    }
  }

  const loginMutation = useMutation({
    mutationFn: (input: { email: string; password: string }) => authApi.login(input),
    onSuccess: async (result) => {
      queryClient.setQueryData(ME_QUERY_KEY, result.user)
      await mergeCartAfterLogin()
      queryClient.invalidateQueries({ queryKey: ["cart"] })
    },
  })

  const registerMutation = useMutation({
    mutationFn: authApi.register,
    onSuccess: async (result) => {
      queryClient.setQueryData(ME_QUERY_KEY, result.user)
      await mergeCartAfterLogin()
      queryClient.invalidateQueries({ queryKey: ["cart"] })
    },
  })

  const logoutMutation = useMutation({
    mutationFn: authApi.logout,
    onSuccess: () => {
      queryClient.setQueryData(ME_QUERY_KEY, null)
      queryClient.clear()
    },
  })

  const value: AuthContextValue = {
    user: user ?? null,
    isLoading,
    isAuthenticated: !!user,
    isAdmin: user?.role === "admin",
    login: async (email, password) => (await loginMutation.mutateAsync({ email, password })).user,
    register: async (input) => (await registerMutation.mutateAsync(input)).user,
    logout: () => logoutMutation.mutateAsync(),
  }

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error("useAuth must be used within AuthProvider")
  return ctx
}
