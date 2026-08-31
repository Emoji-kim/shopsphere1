import { useQuery } from "@tanstack/react-query"
import { homepageApi } from "@/api/misc"
import { productsApi, type ProductListFilters } from "@/api/products"
import { categoriesApi } from "@/api/categories"

export function useHomepage() {
  return useQuery({ queryKey: ["homepage"], queryFn: homepageApi.get, staleTime: 60 * 1000 })
}

export function useProducts(filters: ProductListFilters) {
  return useQuery({
    queryKey: ["products", filters],
    queryFn: () => productsApi.list(filters),
    placeholderData: (previousData) => previousData,
  })
}

export function useProduct(slug: string | undefined) {
  return useQuery({
    queryKey: ["product", slug],
    queryFn: () => productsApi.bySlug(slug as string),
    enabled: !!slug,
  })
}

export function useRelatedProducts(slug: string | undefined) {
  return useQuery({
    queryKey: ["product", slug, "related"],
    queryFn: () => productsApi.related(slug as string),
    enabled: !!slug,
  })
}

export function useCategoryTree() {
  return useQuery({ queryKey: ["categories", "tree"], queryFn: categoriesApi.tree, staleTime: 5 * 60 * 1000 })
}
