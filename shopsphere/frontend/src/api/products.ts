import { apiClient, unwrap } from "./client"
import type { PaginatedData } from "@/types/api"
import type { Product, ProductStatus } from "@/types/models"

export interface ProductListFilters {
  category?: string
  search?: string
  brand?: string
  min_price?: number
  max_price?: number
  sort?: "newest" | "price_asc" | "price_desc" | "name"
  page?: number
  per_page?: number
}

export interface AdminProductListFilters {
  status?: ProductStatus
  category_id?: string
  page?: number
  per_page?: number
}

export interface ProductWriteInput {
  name?: string
  slug?: string
  description?: string | null
  short_description?: string | null
  price?: number
  discount_price?: number | null
  sku?: string
  brand?: string | null
  stock_quantity?: number
  low_stock_threshold?: number | null
  category_id?: string
  attributes?: Record<string, string | number | boolean>
  main_image_url?: string | null
  status?: ProductStatus
  is_featured?: boolean
  seo_title?: string | null
  seo_description?: string | null
  meta_keywords?: string | null
  alt_text?: string | null
}

export const productsApi = {
  list: (filters: ProductListFilters = {}) =>
    unwrap<PaginatedData<Product>>(apiClient.get("/products", { params: filters })),

  bySlug: (slug: string) => unwrap<Product>(apiClient.get(`/products/${slug}`)),

  featured: (limit = 12) => unwrap<Product[]>(apiClient.get("/products/featured", { params: { limit } })),

  latest: (limit = 12) => unwrap<Product[]>(apiClient.get("/products/latest", { params: { limit } })),

  related: (slug: string, limit = 8) =>
    unwrap<Product[]>(apiClient.get(`/products/${slug}/related`, { params: { limit } })),

  adminList: (filters: AdminProductListFilters = {}) =>
    unwrap<PaginatedData<Product>>(apiClient.get("/admin/products", { params: filters })),

  adminGet: (id: string) => unwrap<Product>(apiClient.get(`/admin/products/${id}`)),

  create: (input: ProductWriteInput) => unwrap<Product>(apiClient.post("/admin/products", input)),

  update: (id: string, input: ProductWriteInput) =>
    unwrap<Product>(apiClient.put(`/admin/products/${id}`, input)),

  remove: (id: string) => unwrap<null>(apiClient.delete(`/admin/products/${id}`)),

  archive: (id: string) => unwrap<Product>(apiClient.post(`/admin/products/${id}/archive`)),

  publish: (id: string) => unwrap<Product>(apiClient.post(`/admin/products/${id}/publish`)),
}
