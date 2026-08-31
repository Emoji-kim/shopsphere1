import { apiClient, unwrap } from "./client"
import { guestCartToken } from "./storage"
import type { ApiResponse } from "@/types/api"
import type { Cart } from "@/types/models"

/** Cart responses may include a fresh guest_token (first-time visitor) —
 * persist it immediately so the next request is recognized as the same cart. */
async function unwrapAndPersistGuestToken(promise: Promise<{ data: ApiResponse<Cart> }>): Promise<Cart> {
  const cart = await unwrap(promise)
  if (cart.guest_token) guestCartToken.set(cart.guest_token)
  return cart
}

export const cartApi = {
  get: () => unwrapAndPersistGuestToken(apiClient.get("/cart")),

  addItem: (product_id: string, quantity: number) =>
    unwrapAndPersistGuestToken(apiClient.post("/cart/items", { product_id, quantity })),

  updateItem: (itemId: string, quantity: number) =>
    unwrap<Cart>(apiClient.put(`/cart/items/${itemId}`, { quantity })),

  removeItem: (itemId: string) => unwrap<Cart>(apiClient.delete(`/cart/items/${itemId}`)),

  clear: () => unwrap<null>(apiClient.delete("/cart")),

  mergeAfterLogin: () => unwrap<Cart>(apiClient.post("/cart/merge")),
}
