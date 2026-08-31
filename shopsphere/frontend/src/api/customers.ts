import { apiClient, unwrap } from "./client"
import type { PaginatedData } from "@/types/api"
import type { User, CustomerDetail } from "@/types/models"

export const customersApi = {
  list: (filters: { search?: string; page?: number; per_page?: number } = {}) =>
    unwrap<PaginatedData<User>>(apiClient.get("/admin/customers", { params: filters })),

  get: (id: string) => unwrap<CustomerDetail>(apiClient.get(`/admin/customers/${id}`)),

  updateStatus: (id: string, is_active: boolean) =>
    unwrap<User>(apiClient.patch(`/admin/customers/${id}/status`, { is_active })),
}
