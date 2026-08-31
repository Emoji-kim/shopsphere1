import { useState } from "react"
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"
import { inventoryApi } from "@/api/inventory"
import { Button } from "@/components/ui/Button"
import { Input } from "@/components/ui/Input"
import { Modal } from "@/components/ui/Modal"
import { ApiError } from "@/types/api"
import type { Product } from "@/types/models"

export function StockAdjustmentModal({ product, onClose }: { product: Product; onClose: () => void }) {
  const [quantityChange, setQuantityChange] = useState("")
  const [note, setNote] = useState("")
  const [error, setError] = useState<string | null>(null)
  const queryClient = useQueryClient()

  const { data: logs } = useQuery({
    queryKey: ["admin", "inventory", "logs", product.id],
    queryFn: () => inventoryApi.logsForProduct(product.id),
  })

  const adjustMutation = useMutation({
    mutationFn: () => inventoryApi.adjust({ product_id: product.id, quantity_change: Number(quantityChange), note }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["admin", "inventory"] })
      queryClient.invalidateQueries({ queryKey: ["admin", "products"] })
      setQuantityChange("")
      setNote("")
    },
    onError: (err) => setError(err instanceof ApiError ? err.message : "Could not adjust stock."),
  })

  return (
    <Modal title={product.name} onClose={onClose} maxWidthClassName="max-w-md">
      <p className="mb-4 text-sm text-ink-soft">Current stock: {product.stock_quantity}</p>

      <div className="mb-6 flex items-end gap-2">
        <Input
          label="Adjustment"
          type="number"
          placeholder="e.g. 10 or -5"
          value={quantityChange}
          onChange={(e) => setQuantityChange(e.target.value)}
          hint="Positive to add stock, negative to remove"
        />
        <Button isLoading={adjustMutation.isPending} onClick={() => adjustMutation.mutate()} disabled={!quantityChange}>
          Apply
        </Button>
      </div>
      <Input label="Note (optional)" value={note} onChange={(e) => setNote(e.target.value)} className="mb-4" />
      {error && <p className="mb-4 text-sm text-coral-dark">{error}</p>}

      <h3 className="mb-2 font-display text-sm font-semibold text-ink">History</h3>
      <div className="space-y-2">
        {logs?.items.length === 0 && <p className="text-sm text-ink-soft">No history yet.</p>}
        {logs?.items.map((log) => (
          <div key={log.id} className="flex items-center justify-between rounded-lg bg-ink/5 px-3 py-2 text-sm">
            <div>
              <p className="capitalize text-ink">{log.reason.replace(/_/g, " ")}</p>
              {log.note && <p className="text-xs text-ink-soft">{log.note}</p>}
            </div>
            <div className="text-right">
              <p className={`font-mono font-medium ${log.quantity_change < 0 ? "text-coral-dark" : "text-jade-dark"}`}>
                {log.quantity_change > 0 ? "+" : ""}
                {log.quantity_change}
              </p>
              <p className="text-xs text-ink-soft">→ {log.stock_after}</p>
            </div>
          </div>
        ))}
      </div>
    </Modal>
  )
}
