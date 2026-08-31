import { apiClient, unwrap } from "./client"
import type { PaginatedData } from "@/types/api"
import type { Payment } from "@/types/models"

export const paymentsApi = {
  adminList: (filters: { status?: string; method?: string; page?: number; per_page?: number } = {}) =>
    unwrap<PaginatedData<Payment>>(apiClient.get("/admin/payments", { params: filters })),

  forOrder: (orderId: string) => unwrap<Payment[]>(apiClient.get(`/admin/payments/order/${orderId}`)),

  markCodPaid: (paymentId: string) => unwrap<Payment>(apiClient.post(`/admin/payments/${paymentId}/mark-paid`)),

  refund: (paymentId: string, note?: string) =>
    unwrap<Payment>(apiClient.post(`/admin/payments/${paymentId}/refund`, { note })),

  verifyMpesaStatus: (checkoutRequestId: string) =>
    unwrap<Record<string, unknown>>(apiClient.post(`/admin/payments/mpesa/${checkoutRequestId}/verify`)),
}
