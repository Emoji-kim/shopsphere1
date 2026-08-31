import { useMemo } from "react"
import { Helmet } from "react-helmet-async"
import { useSearchParams } from "react-router-dom"
import { useProducts, useCategoryTree } from "@/hooks/useCatalog"
import { ProductGrid } from "@/components/product/ProductGrid"
import { PageSpinner } from "@/components/ui/Spinner"
import { Button } from "@/components/ui/Button"
import { cn } from "@/lib/cn"

const SORT_OPTIONS = [
  { value: "newest", label: "Newest" },
  { value: "price_asc", label: "Price: Low to High" },
  { value: "price_desc", label: "Price: High to Low" },
  { value: "name", label: "Name" },
] as const

export function ShopPage() {
  const [searchParams, setSearchParams] = useSearchParams()
  const { data: categories } = useCategoryTree()

  const filters = useMemo(
    () => ({
      category: searchParams.get("category") || undefined,
      search: searchParams.get("search") || undefined,
      sort: (searchParams.get("sort") as (typeof SORT_OPTIONS)[number]["value"]) || "newest",
      page: Number(searchParams.get("page") || 1),
      per_page: 20,
    }),
    [searchParams],
  )

  const { data, isLoading } = useProducts(filters)

  const updateParam = (key: string, value: string | undefined) => {
    const next = new URLSearchParams(searchParams)
    if (value) next.set(key, value)
    else next.delete(key)
    next.delete("page")
    setSearchParams(next)
  }

  return (
    <>
      <Helmet>
        <title>Shop — ShopSphere</title>
      </Helmet>

      <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6">
        <h1 className="mb-6 font-display text-3xl font-semibold text-ink">
          {filters.search ? `Results for "${filters.search}"` : "Shop"}
        </h1>

        <div className="flex flex-col gap-8 md:flex-row">
          <aside className="shrink-0 md:w-56">
            <h3 className="mb-2 font-display text-sm font-semibold text-ink">Categories</h3>
            <ul className="space-y-1">
              <li>
                <button
                  onClick={() => updateParam("category", undefined)}
                  className={cn(
                    "w-full rounded-lg px-2 py-1.5 text-left text-sm",
                    !filters.category ? "bg-harbor/10 font-medium text-harbor" : "text-ink-soft hover:bg-ink/5",
                  )}
                >
                  All products
                </button>
              </li>
              {categories?.map((cat) => (
                <li key={cat.id}>
                  <button
                    onClick={() => updateParam("category", cat.slug)}
                    className={cn(
                      "w-full rounded-lg px-2 py-1.5 text-left text-sm",
                      filters.category === cat.slug
                        ? "bg-harbor/10 font-medium text-harbor"
                        : "text-ink-soft hover:bg-ink/5",
                    )}
                  >
                    {cat.name}
                  </button>
                </li>
              ))}
            </ul>
          </aside>

          <div className="flex-1">
            <div className="mb-4 flex items-center justify-between">
              <p className="text-sm text-ink-soft">
                {data ? `${data.pagination.total_items} products` : ""}
              </p>
              <select
                value={filters.sort}
                onChange={(e) => updateParam("sort", e.target.value)}
                className="rounded-lg border border-ink/10 bg-paper-raised px-3 py-1.5 text-sm focus:border-harbor focus:outline-none"
              >
                {SORT_OPTIONS.map((opt) => (
                  <option key={opt.value} value={opt.value}>
                    {opt.label}
                  </option>
                ))}
              </select>
            </div>

            {isLoading ? (
              <PageSpinner />
            ) : (
              <>
                <ProductGrid products={data?.items ?? []} />

                {data && data.pagination.total_pages > 1 && (
                  <div className="mt-8 flex justify-center gap-2">
                    <Button
                      variant="outline"
                      size="sm"
                      disabled={!data.pagination.has_prev}
                      onClick={() => updateParam("page", String(filters.page - 1))}
                    >
                      Previous
                    </Button>
                    <span className="flex items-center px-2 text-sm text-ink-soft">
                      Page {data.pagination.page} of {data.pagination.total_pages}
                    </span>
                    <Button
                      variant="outline"
                      size="sm"
                      disabled={!data.pagination.has_next}
                      onClick={() => updateParam("page", String(filters.page + 1))}
                    >
                      Next
                    </Button>
                  </div>
                )}
              </>
            )}
          </div>
        </div>
      </div>
    </>
  )
}
