import { apiClient, unwrap } from "./client"
import { tokenStorage } from "./storage"
import type { User } from "@/types/models"

interface AuthResult {
  user: User
  access_token: string
  refresh_token: string
}

export const authApi = {
  register: (input: { name: string; email: string; phone: string; password: string }) =>
    unwrap<AuthResult>(apiClient.post("/auth/register", input)).then((result) => {
      tokenStorage.setTokens(result.access_token, result.refresh_token)
      return result
    }),

  login: (input: { email: string; password: string }) =>
    unwrap<AuthResult>(apiClient.post("/auth/login", input)).then((result) => {
      tokenStorage.setTokens(result.access_token, result.refresh_token)
      return result
    }),

  logout: async () => {
    const refreshToken = tokenStorage.getRefreshToken()
    try {
      await apiClient.post("/auth/logout", refreshToken ? { refresh_token: refreshToken } : {})
    } finally {
      tokenStorage.clear()
    }
  },

  forgotPassword: (email: string) => unwrap<null>(apiClient.post("/auth/forgot-password", { email })),

  resetPassword: (input: { token: string; new_password: string }) =>
    unwrap<null>(apiClient.post("/auth/reset-password", input)),
}
