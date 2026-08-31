import { useState } from "react"
import { Helmet } from "react-helmet-async"
import { Link } from "react-router-dom"
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"
import { paymentsApi } from "@/api/payments"
import { Table, Thead, Th, Tbody, Td } from "@/components/admin/Table"
import { Badge } from "@/components/ui/Badge"
import { Button } from "@/components/ui/Button"
import { PageSpinner } from "@/components/ui/Spinner"
import { formatCurrency } from "@/lib/format"
import { useToast } from "@/context/ToastContext"
import { ApiError } from "@/types/api"

export function AdminPaymentsPage() {
  const [status, setStatus] = useState("")
  const [method, setMethod] = useState("")
  const [page, setPage] = useState(1)
  const queryClient = useQueryClient()
  const { showToast } = useToast()

  const { data, isLoading } = useQuery({
    queryKey: ["admin", "payments", "list", { status, method, page }],
    queryFn: () => paymentsApi.adminList({ status: status || undefined, method: method || undefined, page, per_page: 20 }),
  })

  const invalidate = () => queryClient.invalidateQueries({ queryKey: ["admin", "payments"] })

  const markPaidMutation = useMutation({
    mutationFn: paymentsApi.markCodPaid,
    onSuccess: invalidate,
    onError: (err) => showToast("error", err instanceof ApiError ? err.message : "Could not mark as paid."),
  })

  const refundMutation = useMutation({
    mutationFn: (id: string) => paymentsApi.refund(id),
    onSuccess: invalidate,
    onError: (err) => showToast("error", err instanceof ApiError ? err.message : "Could not process refund."),
  })

  return (
    <div>
      <Helmet>
        <title>Payments — ShopSphere Admin</title>
      </Helmet>

      <h1 className="mb-6 font-display text-2xl font-semibold text-ink">Payments</h1>

      <div className="mb-4 flex gap-3">
        <select value={status} onChange={(e) => { setStatus(e.target.value); setPage(1) }} className="rounded-lg border border-ink/10 bg-paper-raised px-3 py-2 text-sm">
          <option value="">All statuses</option>
          <option value="pending">Pending</option>
          <option value="success">Success</option>
          <option value="failed">Failed</option>
          <option value="refunded">Refunded</option>
        </select>
        <select value={method} onChange={(e) => { setMethod(e.target.value); setPage(1) }} className="rounded-lg border border-ink/10 bg-paper-raised px-3 py-2 text-sm">
          <option value="">All methods</option>
          <option value="mpesa">M-Pesa</option>
          <option value="cod">Cash on Delivery</option>
        </select>
      </div>

      {isLoading ? (
        <PageSpinner />
      ) : (
        <>
          <Table>
            <Thead>
              <Th>Order</Th>
              <Th>Method</Th>
              <Th>Amount</Th>
              <Th>Status</Th>
              <Th>Receipt</Th>
              <Th>Date</Th>
              <Th className="text-right">Actions</Th>
            </Thead>
            <Tbody>
              {data?.items.map((payment) => (
                <tr key={payment.id}>
                  <Td>
                    <Link to={`/admin/orders/${payment.order_id}`} className="font-mono text-xs text-harbor hover:underline">
                      View order
                    </Link>
                  </Td>
                  <Td className="uppercase text-ink-soft">{payment.method}</Td>
                  <Td className="font-mono">{formatCurrency(payment.amount)}</Td>
                  <Td>
                    <Badge tone={payment.status === "success" ? "jade" : payment.status === "failed" ? "coral" : "marigold"}>
                      {payment.status}
                    </Badge>
                  </Td>
                  <Td className="font-mono text-xs text-ink-soft">{payment.mpesa_receipt_number ?? "—"}</Td>
                  <Td className="text-xs text-ink-soft">{new Date(payment.created_at).toLocaleDateString()}</Td>
                  <Td className="text-right">
                    {payment.method === "cod" && payment.status === "pending" && (
                      <Button size="sm" variant="outline" onClick={() => markPaidMutation.mutate(payment.id)}>
                        Mark paid
                      </Button>
                    )}
                    {payment.status === "success" && (
                      <Button
                        size="sm"
                        variant="danger"
                        onClick={() => {
                          if (confirm("Record this payment as refunded?")) refundMutation.mutate(payment.id)
                        }}
                      >
                        Refund
                      </Button>
                    )}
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
