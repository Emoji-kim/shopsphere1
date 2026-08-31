import axios, { type AxiosError, type InternalAxiosRequestConfig } from "axios"
import { tokenStorage, guestCartToken } from "./storage"
import { ApiError } from "@/types/api"
import type { ApiResponse } from "@/types/api"

const BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:5000/api/v1"

export const apiClient = axios.create({
  baseURL: BASE_URL,
  headers: { "Content-Type": "application/json" },
})

apiClient.interceptors.request.use((config) => {
  const accessToken = tokenStorage.getAccessToken()
  if (accessToken) {
    config.headers.Authorization = `Bearer ${accessToken}`
  }
  const guestToken = guestCartToken.get()
  if (guestToken) {
    config.headers["X-Guest-Cart-Token"] = guestToken
  }
  return config
})

interface RetriableConfig extends InternalAxiosRequestConfig {
  _retried?: boolean
}

let refreshPromise: Promise<string> | null = null

async function refreshAccessToken(): Promise<string> {
  const refreshToken = tokenStorage.getRefreshToken()
  if (!refreshToken) throw new Error("No refresh token available")

  const response = await axios.post<ApiResponse<{ access_token: string }>>(
    `${BASE_URL}/auth/refresh`,
    {},
    { headers: { Authorization: `Bearer ${refreshToken}` } },
  )
  const newAccessToken = response.data.data.access_token
  tokenStorage.setAccessToken(newAccessToken)
  return newAccessToken
}

apiClient.interceptors.response.use(
  (response) => response,
  async (error: AxiosError<ApiResponse<unknown>>) => {
    const config = error.config as RetriableConfig | undefined

    if (error.response?.status === 401 && config && !config._retried && !config.url?.includes("/auth/")) {
      config._retried = true
      try {
        // Multiple concurrent 401s should share one refresh call, not fire
        // a refresh request per failed request.
        refreshPromise = refreshPromise ?? refreshAccessToken()
        const newToken = await refreshPromise
        refreshPromise = null
        config.headers.Authorization = `Bearer ${newToken}`
        return apiClient.request(config)
      } catch {
        refreshPromise = null
        tokenStorage.clear()
        window.dispatchEvent(new CustomEvent("shopsphere:session-expired"))
      }
    }

    const message = error.response?.data?.message || error.message || "Something went wrong."
    const errors = error.response?.data?.errors ?? null
    return Promise.reject(new ApiError(message, error.response?.status ?? 0, errors))
  },
)

/** Unwraps the {success, message, data, errors} envelope down to just `data`. */
export async function unwrap<T>(promise: Promise<{ data: ApiResponse<T> }>): Promise<T> {
  const response = await promise
  return response.data.data
}
