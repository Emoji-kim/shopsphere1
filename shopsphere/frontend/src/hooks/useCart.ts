import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"
import { cartApi } from "@/api/cart"
import type { Cart } from "@/types/models"

const CART_QUERY_KEY = ["cart"] as const

function recomputeTotals(cart: Cart): Cart {
  const subtotal = cart.items.reduce((sum, item) => sum + item.line_total, 0)
  return { ...cart, subtotal, estimated_total: subtotal + cart.estimated_delivery_fee }
}

export function useCart() {
  const queryClient = useQueryClient()

  const cartQuery = useQuery({
    queryKey: CART_QUERY_KEY,
    queryFn: cartApi.get,
    staleTime: 30 * 1000,
  })

  const invalidate = () => queryClient.invalidateQueries({ queryKey: CART_QUERY_KEY })

  const addItem = useMutation({
    mutationFn: ({ productId, quantity }: { productId: string; quantity: number }) =>
      cartApi.addItem(productId, quantity),
    onSuccess: invalidate,
  })

  // updateItem/removeItem update the cache immediately (instant-feeling UI)
  // and roll back on failure — safe to do correctly here because we're
  // working from cart data we already know is right, not guessing at a
  // new item's name/price the way an optimistic addItem would have to.
  const updateItem = useMutation({
    mutationFn: ({ itemId, quantity }: { itemId: string; quantity: number }) => cartApi.updateItem(itemId, quantity),
    onMutate: async ({ itemId, quantity }) => {
      await queryClient.cancelQueries({ queryKey: CART_QUERY_KEY })
      const previousCart = queryClient.getQueryData<Cart>(CART_QUERY_KEY)

      if (previousCart) {
        const nextCart = recomputeTotals({
          ...previousCart,
          items: previousCart.items.map((item) =>
            item.id === itemId
              ? { ...item, quantity, line_total: item.unit_price * quantity }
              : item,
          ),
        })
        queryClient.setQueryData(CART_QUERY_KEY, nextCart)
      }

      return { previousCart }
    },
    onError: (_err, _vars, context) => {
      if (context?.previousCart) queryClient.setQueryData(CART_QUERY_KEY, context.previousCart)
    },
    onSettled: invalidate,
  })

  const removeItem = useMutation({
    mutationFn: (itemId: string) => cartApi.removeItem(itemId),
    onMutate: async (itemId) => {
      await queryClient.cancelQueries({ queryKey: CART_QUERY_KEY })
      const previousCart = queryClient.getQueryData<Cart>(CART_QUERY_KEY)

      if (previousCart) {
        const nextCart = recomputeTotals({
          ...previousCart,
          items: previousCart.items.filter((item) => item.id !== itemId),
        })
        queryClient.setQueryData(CART_QUERY_KEY, nextCart)
      }

      return { previousCart }
    },
    onError: (_err, _itemId, context) => {
      if (context?.previousCart) queryClient.setQueryData(CART_QUERY_KEY, context.previousCart)
    },
    onSettled: invalidate,
  })

  const clearCart = useMutation({
    mutationFn: cartApi.clear,
    onSuccess: invalidate,
  })

  const itemCount = cartQuery.data?.items.reduce((sum, item) => sum + item.quantity, 0) ?? 0

  return {
    cart: cartQuery.data,
    isLoading: cartQuery.isLoading,
    itemCount,
    addItem,
    updateItem,
    removeItem,
    clearCart,
  }
}
