import { apiClient, unwrap } from "./client"
import type { PaginatedData } from "@/types/api"
import type { Order, OrderStatus, PaymentStatus, PaymentMethod } from "@/types/models"

export interface CheckoutInput {
  customer_name: string
  customer_phone: string
  customer_email?: string
  county: string
  town: string
  address: string
  delivery_notes?: string
  payment_method: PaymentMethod
}

export interface AdminOrderListFilters {
  order_status?: OrderStatus
  payment_status?: PaymentStatus
  page?: number
  per_page?: number
}

export const ordersApi = {
  checkout: (input: CheckoutInput) => unwrap<Order>(apiClient.post("/orders", input)),

  track: (orderNumber: string, phone: string) =>
    unwrap<Order>(apiClient.get(`/orders/${orderNumber}`, { params: { phone } })),

  myOrders: (page = 1, per_page = 20) =>
    unwrap<PaginatedData<Order>>(apiClient.get("/orders/my", { params: { page, per_page } })),

  adminList: (filters: AdminOrderListFilters = {}) =>
    unwrap<PaginatedData<Order>>(apiClient.get("/admin/orders", { params: filters })),

  adminGet: (id: string) => unwrap<Order>(apiClient.get(`/admin/orders/${id}`)),

  updateStatus: (id: string, input: { order_status?: OrderStatus; payment_status?: PaymentStatus }) =>
    unwrap<Order>(apiClient.patch(`/admin/orders/${id}/status`, input)),

  invoice: (id: string) => unwrap<{ business: unknown; order: Order }>(apiClient.get(`/admin/orders/${id}/invoice`)),
}
