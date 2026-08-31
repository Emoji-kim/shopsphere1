import { apiClient, unwrap } from "./client"
import type { PaginatedData } from "@/types/api"
import type { HomepageLayout, Banner, ContactMessage, AppNotification, ProductImage } from "@/types/models"

export const homepageApi = {
  get: () => unwrap<HomepageLayout>(apiClient.get("/homepage")),
}

export const bannersApi = {
  active: () => unwrap<Banner[]>(apiClient.get("/banners")),

  adminList: () => unwrap<Banner[]>(apiClient.get("/admin/banners")),

  create: (input: Partial<Banner>) => unwrap<Banner>(apiClient.post("/admin/banners", input)),

  update: (id: string, input: Partial<Banner>) => unwrap<Banner>(apiClient.put(`/admin/banners/${id}`, input)),

  remove: (id: string) => unwrap<null>(apiClient.delete(`/admin/banners/${id}`)),

  reorder: (items: { id: string; display_order: number }[]) =>
    unwrap<null>(apiClient.patch("/admin/banners/reorder", { items })),
}

export const contactApi = {
  submit: (input: { name: string; email: string; phone?: string; subject?: string; message: string }) =>
    unwrap<ContactMessage>(apiClient.post("/contact", input)),

  adminList: (filters: { is_read?: boolean; page?: number; per_page?: number } = {}) =>
    unwrap<PaginatedData<ContactMessage>>(apiClient.get("/admin/contact-messages", { params: filters })),

  adminGet: (id: string) => unwrap<ContactMessage>(apiClient.get(`/admin/contact-messages/${id}`)),

  adminDelete: (id: string) => unwrap<null>(apiClient.delete(`/admin/contact-messages/${id}`)),
}

export const whatsappApi = {
  supportLink: () => unwrap<{ link: string }>(apiClient.get("/whatsapp/support")),

  productShareLink: (slug: string) => unwrap<{ link: string }>(apiClient.get(`/whatsapp/product/${slug}`)),

  orderAssistanceLink: (orderNumber: string, phone: string) =>
    unwrap<{ link: string }>(apiClient.get(`/whatsapp/order/${orderNumber}/assistance`, { params: { phone } })),
}

export const notificationsApi = {
  list: (filters: { is_read?: boolean; page?: number; per_page?: number } = {}) =>
    unwrap<PaginatedData<AppNotification> & { unread_count: number }>(
      apiClient.get("/admin/notifications", { params: filters }),
    ),

  markRead: (id: string) => unwrap<AppNotification>(apiClient.patch(`/admin/notifications/${id}/read`)),

  markAllRead: () => unwrap<null>(apiClient.post("/admin/notifications/mark-all-read")),
}

export const productImagesApi = {
  list: (productId: string) => unwrap<ProductImage[]>(apiClient.get(`/admin/products/${productId}/images`)),

  upload: (productId: string, file: File, options: { altText?: string; isMain?: boolean } = {}) => {
    const form = new FormData()
    form.append("file", file)
    if (options.altText) form.append("alt_text", options.altText)
    if (options.isMain) form.append("is_main", "true")
    return unwrap<ProductImage>(
      apiClient.post(`/admin/products/${productId}/images`, form, {
        headers: { "Content-Type": "multipart/form-data" },
      }),
    )
  },

  remove: (imageId: string) => unwrap<null>(apiClient.delete(`/admin/product-images/${imageId}`)),

  reorder: (productId: string, items: { id: string; display_order: number }[]) =>
    unwrap<null>(apiClient.patch(`/admin/products/${productId}/images/reorder`, { items })),
}

export const analyticsApi = {
  config: () => unwrap<{ ga_measurement_id: string | null; ga_enabled: boolean }>(apiClient.get("/analytics/config")),
}
