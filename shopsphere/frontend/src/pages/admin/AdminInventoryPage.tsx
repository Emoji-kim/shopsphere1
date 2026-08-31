import { useState } from "react"
import { Helmet } from "react-helmet-async"
import { useQuery } from "@tanstack/react-query"
import { AlertTriangle, XCircle } from "lucide-react"
import { inventoryApi } from "@/api/inventory"
import { Table, Thead, Th, Tbody, Td } from "@/components/admin/Table"
import { StockAdjustmentModal } from "@/components/admin/StockAdjustmentModal"
import { PageSpinner } from "@/components/ui/Spinner"
import type { Product } from "@/types/models"

function ProductStockTable({ products, emptyLabel, onSelect }: { products: Product[]; emptyLabel: string; onSelect: (p: Product) => void }) {
  if (products.length === 0) {
    return <p className="rounded-xl border border-dashed border-ink/15 py-8 text-center text-sm text-ink-soft">{emptyLabel}</p>
  }

  return (
    <Table>
      <Thead>
        <Th>Product</Th>
        <Th>SKU</Th>
        <Th>Stock</Th>
        <Th className="text-right">.</Th>
      </Thead>
      <Tbody>
        {products.map((product) => (
          <tr key={product.id}>
            <Td className="text-ink">{product.name}</Td>
            <Td className="font-mono text-xs text-ink-soft">{product.sku}</Td>
            <Td className="font-mono">{product.stock_quantity}</Td>
            <Td className="text-right">
              <button onClick={() => onSelect(product)} className="text-sm font-medium text-harbor hover:underline">
                Adjust / history
              </button>
            </Td>
          </tr>
        ))}
      </Tbody>
    </Table>
  )
}

export function AdminInventoryPage() {
  const [selectedProduct, setSelectedProduct] = useState<Product | null>(null)

  const { data: lowStock, isLoading: lowStockLoading } = useQuery({
    queryKey: ["admin", "inventory", "low-stock"],
    queryFn: inventoryApi.lowStock,
  })
  const { data: outOfStock, isLoading: outOfStockLoading } = useQuery({
    queryKey: ["admin", "inventory", "out-of-stock"],
    queryFn: inventoryApi.outOfStock,
  })

  return (
    <div>
      <Helmet>
        <title>Inventory — ShopSphere Admin</title>
      </Helmet>

      <h1 className="mb-6 font-display text-2xl font-semibold text-ink">Inventory</h1>

      <section className="mb-8">
        <h2 className="mb-3 flex items-center gap-2 font-display text-lg font-semibold text-ink">
          <AlertTriangle size={18} className="text-marigold-dark" /> Low stock
        </h2>
        {lowStockLoading ? <PageSpinner /> : (
          <ProductStockTable products={lowStock ?? []} emptyLabel="Nothing low on stock." onSelect={setSelectedProduct} />
        )}
      </section>

      <section>
        <h2 className="mb-3 flex items-center gap-2 font-display text-lg font-semibold text-ink">
          <XCircle size={18} className="text-coral-dark" /> Out of stock
        </h2>
        {outOfStockLoading ? <PageSpinner /> : (
          <ProductStockTable products={outOfStock ?? []} emptyLabel="Nothing out of stock." onSelect={setSelectedProduct} />
        )}
      </section>

      {selectedProduct && <StockAdjustmentModal product={selectedProduct} onClose={() => setSelectedProduct(null)} />}
    </div>
  )
}
