import { useState } from "react"
import { Helmet } from "react-helmet-async"
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"
import { Trash2 } from "lucide-react"
import { contactApi } from "@/api/misc"
import { Button } from "@/components/ui/Button"
import { Badge } from "@/components/ui/Badge"
import { Modal } from "@/components/ui/Modal"
import { PageSpinner } from "@/components/ui/Spinner"
import { cn } from "@/lib/cn"
import type { ContactMessage } from "@/types/models"

export function AdminContactMessagesPage() {
  const [page, setPage] = useState(1)
  const [selected, setSelected] = useState<ContactMessage | null>(null)
  const queryClient = useQueryClient()

  const { data, isLoading } = useQuery({
    queryKey: ["admin", "contact-messages", page],
    queryFn: () => contactApi.adminList({ page, per_page: 20 }),
  })

  const openMutation = useMutation({
    mutationFn: contactApi.adminGet,
    onSuccess: (message) => {
      setSelected(message)
      queryClient.invalidateQueries({ queryKey: ["admin", "contact-messages"] })
    },
  })

  const deleteMutation = useMutation({
    mutationFn: contactApi.adminDelete,
    onSuccess: () => {
      setSelected(null)
      queryClient.invalidateQueries({ queryKey: ["admin", "contact-messages"] })
    },
  })

  if (isLoading) return <PageSpinner />

  return (
    <div>
      <Helmet>
        <title>Messages — ShopSphere Admin</title>
      </Helmet>

      <h1 className="mb-6 font-display text-2xl font-semibold text-ink">Contact Messages</h1>

      <div className="overflow-hidden rounded-2xl border border-ink/10 bg-paper-raised">
        {data?.items.length === 0 && <p className="p-8 text-center text-sm text-ink-soft">No messages yet.</p>}
        {data?.items.map((message) => (
          <button
            key={message.id}
            onClick={() => openMutation.mutate(message.id)}
            className={cn(
              "flex w-full items-center justify-between border-b border-ink/5 px-5 py-4 text-left last:border-0 hover:bg-ink/[0.02]",
              !message.is_read && "bg-harbor/[0.03]",
            )}
          >
            <div>
              <div className="flex items-center gap-2">
                <p className="font-medium text-ink">{message.name}</p>
                {!message.is_read && <Badge tone="marigold">New</Badge>}
              </div>
              <p className="text-sm text-ink-soft">{message.subject || message.message.slice(0, 60)}</p>
            </div>
            <span className="text-xs text-ink-soft">{new Date(message.created_at).toLocaleDateString()}</span>
          </button>
        ))}
      </div>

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

      {selected && (
        <Modal title={selected.name} onClose={() => setSelected(null)}>
          <dl className="mb-4 space-y-1 text-sm">
            <div className="flex justify-between">
              <dt className="text-ink-soft">Email</dt>
              <dd className="text-ink">{selected.email}</dd>
            </div>
            {selected.phone && (
              <div className="flex justify-between">
                <dt className="text-ink-soft">Phone</dt>
                <dd className="font-mono text-ink">{selected.phone}</dd>
              </div>
            )}
            {selected.subject && (
              <div className="flex justify-between">
                <dt className="text-ink-soft">Subject</dt>
                <dd className="text-ink">{selected.subject}</dd>
              </div>
            )}
          </dl>
          <p className="mb-5 whitespace-pre-line rounded-lg bg-ink/5 p-4 text-sm text-ink">{selected.message}</p>
          <Button variant="danger" size="sm" onClick={() => deleteMutation.mutate(selected.id)}>
            <Trash2 size={14} /> Delete message
          </Button>
        </Modal>
      )}
    </div>
  )
}
