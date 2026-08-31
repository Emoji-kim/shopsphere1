import { useState } from "react"
import { Helmet } from "react-helmet-async"
import { Link, useNavigate } from "react-router-dom"
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"
import { Plus, Pencil, Trash2, Archive, CheckCircle2 } from "lucide-react"
import { productsApi } from "@/api/products"
import { categoriesApi } from "@/api/categories"
import { Table, Thead, Th, Tbody, Td } from "@/components/admin/Table"
import { Button } from "@/components/ui/Button"
import { Badge } from "@/components/ui/Badge"
import { PageSpinner } from "@/components/ui/Spinner"
import { formatCurrency } from "@/lib/format"
import { useToast } from "@/context/ToastContext"
import { ApiError } from "@/types/api"
import type { ProductStatus } from "@/types/models"

export function AdminProductsPage() {
  const [status, setStatus] = useState<ProductStatus | "">("")
  const [categoryId, setCategoryId] = useState("")
  const [page, setPage] = useState(1)
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const { showToast } = useToast()

  const { data: categories } = useQuery({ queryKey: ["admin", "categories"], queryFn: categoriesApi.adminList })

  const { data, isLoading } = useQuery({
    queryKey: ["admin", "products", { status, categoryId, page }],
    queryFn: () =>
      productsApi.adminList({
        status: status || undefined,
        category_id: categoryId || undefined,
        page,
        per_page: 20,
      }),
  })

  const invalidate = () => queryClient.invalidateQueries({ queryKey: ["admin", "products"] })

  const removeMutation = useMutation({
    mutationFn: productsApi.remove,
    onSuccess: invalidate,
    onError: (err) => showToast("error", err instanceof ApiError ? err.message : "Could not delete product."),
  })
  const archiveMutation = useMutation({ mutationFn: productsApi.archive, onSuccess: invalidate })
  const publishMutation = useMutation({ mutationFn: productsApi.publish, onSuccess: invalidate })

  return (
    <div>
      <Helmet>
        <title>Products — ShopSphere Admin</title>
      </Helmet>

      <div className="mb-6 flex items-center justify-between">
        <h1 className="font-display text-2xl font-semibold text-ink">Products</h1>
        <Button onClick={() => navigate("/admin/products/new")}>
          <Plus size={16} /> New product
        </Button>
      </div>

      <div className="mb-4 flex gap-3">
        <select
          value={status}
          onChange={(e) => {
            setStatus(e.target.value as ProductStatus | "")
            setPage(1)
          }}
          className="rounded-lg border border-ink/10 bg-paper-raised px-3 py-2 text-sm"
        >
          <option value="">All statuses</option>
          <option value="draft">Draft</option>
          <option value="published">Published</option>
          <option value="archived">Archived</option>
        </select>
        <select
          value={categoryId}
          onChange={(e) => {
            setCategoryId(e.target.value)
            setPage(1)
          }}
          className="rounded-lg border border-ink/10 bg-paper-raised px-3 py-2 text-sm"
        >
          <option value="">All categories</option>
          {categories?.map((c) => (
            <option key={c.id} value={c.id}>
              {c.name}
            </option>
          ))}
        </select>
      </div>

      {isLoading ? (
        <PageSpinner />
      ) : (
        <>
          <Table>
            <Thead>
              <Th>Product</Th>
              <Th>SKU</Th>
              <Th>Price</Th>
              <Th>Stock</Th>
              <Th>Status</Th>
              <Th className="text-right">Actions</Th>
            </Thead>
            <Tbody>
              {data?.items.map((product) => (
                <tr key={product.id}>
                  <Td className="font-medium text-ink">{product.name}</Td>
                  <Td className="font-mono text-xs text-ink-soft">{product.sku}</Td>
                  <Td className="font-mono">{formatCurrency(product.effective_price)}</Td>
                  <Td>
                    {product.stock_quantity}
                    {product.is_low_stock && <Badge tone="marigold">Low</Badge>}
                  </Td>
                  <Td>
                    <Badge tone={product.status === "published" ? "jade" : product.status === "draft" ? "marigold" : "neutral"}>
                      {product.status}
                    </Badge>
                  </Td>
                  <Td className="text-right">
                    <Link to={`/admin/products/${product.id}`} className="inline-block rounded-md p-1.5 text-harbor hover:bg-harbor/5">
                      <Pencil size={15} />
                    </Link>
                    {product.status !== "published" && (
                      <button
                        onClick={() => publishMutation.mutate(product.id)}
                        className="ml-1 rounded-md p-1.5 text-jade-dark hover:bg-jade/5"
                        title="Publish"
                      >
                        <CheckCircle2 size={15} />
                      </button>
                    )}
                    {product.status !== "archived" && (
                      <button
                        onClick={() => archiveMutation.mutate(product.id)}
                        className="ml-1 rounded-md p-1.5 text-ink-soft hover:bg-ink/5"
                        title="Archive"
                      >
                        <Archive size={15} />
                      </button>
                    )}
                    <button
                      onClick={() => {
                        if (confirm(`Delete "${product.name}"?`)) removeMutation.mutate(product.id)
                      }}
                      className="ml-1 rounded-md p-1.5 text-coral-dark hover:bg-coral/5"
                      title="Delete"
                    >
                      <Trash2 size={15} />
                    </button>
                  </Td>
                </tr>
              ))}
            </Tbody>
          </Table>

          {data && data.pagination.total_pages > 1 && (
            <div className="mt-4 flex justify-center gap-2">
              <Button variant="outline" size="sm" disabled={!data.pagination.has_prev} onClick={() => setPage((p) => p - 1)}>
                Previous
              </Button>
              <span className="flex items-center px-2 text-sm text-ink-soft">
                Page {data.pagination.page} of {data.pagination.total_pages}
              </span>
              <Button variant="outline" size="sm" disabled={!data.pagination.has_next} onClick={() => setPage((p) => p + 1)}>
                Next
              </Button>
            </div>
          )}
        </>
      )}
    </div>
  )
}
