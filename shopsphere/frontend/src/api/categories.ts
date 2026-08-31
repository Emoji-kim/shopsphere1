import { apiClient, unwrap } from "./client"
import type { Category, AttributeSchemaField } from "@/types/models"

export interface CategoryWriteInput {
  name?: string
  slug?: string
  parent_id?: string | null
  image_url?: string | null
  display_order?: number
  attribute_schema?: AttributeSchemaField[]
  seo_title?: string | null
  seo_description?: string | null
  is_active?: boolean
}

export const categoriesApi = {
  tree: () => unwrap<Category[]>(apiClient.get("/categories")),

  bySlug: (slug: string) => unwrap<Category>(apiClient.get(`/categories/${slug}`)),

  adminList: () => unwrap<Category[]>(apiClient.get("/admin/categories")),

  create: (input: CategoryWriteInput) => unwrap<Category>(apiClient.post("/admin/categories", input)),

  update: (id: string, input: CategoryWriteInput) =>
    unwrap<Category>(apiClient.put(`/admin/categories/${id}`, input)),

  remove: (id: string) => unwrap<null>(apiClient.delete(`/admin/categories/${id}`)),

  reorder: (items: { id: string; display_order: number }[]) =>
    unwrap<null>(apiClient.patch("/admin/categories/reorder", { items })),
}
