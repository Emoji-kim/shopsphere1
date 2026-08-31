import { apiClient, unwrap } from "./client"
import type { PaginatedData } from "@/types/api"
import type { Product, InventoryLog } from "@/types/models"

export const inventoryApi = {
  lowStock: () => unwrap<Product[]>(apiClient.get("/admin/inventory/low-stock")),

  outOfStock: () => unwrap<Product[]>(apiClient.get("/admin/inventory/out-of-stock")),

  logsForProduct: (productId: string, page = 1, per_page = 20) =>
    unwrap<PaginatedData<InventoryLog>>(apiClient.get(`/admin/inventory/logs/${productId}`, { params: { page, per_page } })),

  adjust: (input: { product_id: string; quantity_change: number; note?: string }) =>
    unwrap<InventoryLog>(apiClient.post("/admin/inventory/adjust", input)),
}
