import { useState } from "react"
import { Helmet } from "react-helmet-async"
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"
import { CheckCheck } from "lucide-react"
import { notificationsApi } from "@/api/misc"
import { Button } from "@/components/ui/Button"
import { PageSpinner } from "@/components/ui/Spinner"
import { cn } from "@/lib/cn"

export function AdminNotificationsPage() {
  const [page, setPage] = useState(1)
  const queryClient = useQueryClient()

  const { data, isLoading } = useQuery({
    queryKey: ["admin", "notifications", "full", page],
    queryFn: () => notificationsApi.list({ page, per_page: 20 }),
  })

  const markReadMutation = useMutation({
    mutationFn: notificationsApi.markRead,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["admin", "notifications"] }),
  })

  const markAllReadMutation = useMutation({
    mutationFn: notificationsApi.markAllRead,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["admin", "notifications"] }),
  })

  if (isLoading) return <PageSpinner />

  return (
    <div>
      <Helmet>
        <title>Notifications — ShopSphere Admin</title>
      </Helmet>

      <div className="mb-6 flex items-center justify-between">
        <h1 className="font-display text-2xl font-semibold text-ink">
          Notifications {data && data.unread_count > 0 && <span className="text-marigold-dark">({data.unread_count} unread)</span>}
        </h1>
        {data && data.unread_count > 0 && (
          <Button variant="outline" size="sm" isLoading={markAllReadMutation.isPending} onClick={() => markAllReadMutation.mutate()}>
            <CheckCheck size={15} /> Mark all read
          </Button>
        )}
      </div>

      <div className="overflow-hidden rounded-2xl border border-ink/10 bg-paper-raised">
        {data?.items.length === 0 && <p className="p-8 text-center text-sm text-ink-soft">No notifications yet.</p>}
        {data?.items.map((n) => (
          <button
            key={n.id}
            onClick={() => !n.is_read && markReadMutation.mutate(n.id)}
            className={cn(
              "block w-full border-b border-ink/5 px-5 py-4 text-left last:border-0 hover:bg-ink/[0.02]",
              !n.is_read && "bg-harbor/[0.03]",
            )}
          >
            <div className="flex items-start justify-between">
              <p className="font-medium text-ink">{n.title}</p>
              <span className="shrink-0 text-xs text-ink-soft">{new Date(n.created_at).toLocaleString()}</span>
            </div>
            {n.body && <p className="mt-1 text-sm text-ink-soft">{n.body}</p>}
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
    </div>
  )
}
