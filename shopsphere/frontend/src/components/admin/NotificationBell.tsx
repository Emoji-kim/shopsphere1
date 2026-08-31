import { useState, useRef, useEffect } from "react"
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"
import { Link } from "react-router-dom"
import { Bell } from "lucide-react"
import { notificationsApi } from "@/api/misc"
import { cn } from "@/lib/cn"

export function NotificationBell() {
  const [open, setOpen] = useState(false)
  const containerRef = useRef<HTMLDivElement>(null)
  const queryClient = useQueryClient()

  const { data } = useQuery({
    queryKey: ["notifications", { is_read: false }],
    queryFn: () => notificationsApi.list({ per_page: 6 }),
    refetchInterval: 60 * 1000,
  })

  const markReadMutation = useMutation({
    mutationFn: notificationsApi.markRead,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["notifications"] }),
  })

  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (containerRef.current && !containerRef.current.contains(e.target as Node)) setOpen(false)
    }
    document.addEventListener("mousedown", handleClickOutside)
    return () => document.removeEventListener("mousedown", handleClickOutside)
  }, [])

  const unreadCount = data?.unread_count ?? 0

  return (
    <div ref={containerRef} className="relative">
      <button
        onClick={() => setOpen((v) => !v)}
        className="relative rounded-lg p-2 text-ink-soft hover:bg-ink/5"
        aria-label="Notifications"
      >
        <Bell size={19} />
        {unreadCount > 0 && (
          <span className="absolute -right-0.5 -top-0.5 flex size-4 items-center justify-center rounded-full bg-coral text-[10px] font-bold text-white">
            {unreadCount > 9 ? "9+" : unreadCount}
          </span>
        )}
      </button>

      {open && (
        <div className="absolute right-0 z-50 mt-2 w-80 rounded-xl border border-ink/10 bg-paper-raised shadow-lg">
          <div className="border-b border-ink/10 px-4 py-3">
            <p className="font-medium text-ink">Notifications</p>
          </div>
          <div className="max-h-80 overflow-y-auto">
            {data?.items.length === 0 && <p className="px-4 py-6 text-center text-sm text-ink-soft">All caught up.</p>}
            {data?.items.map((n) => (
              <button
                key={n.id}
                onClick={() => markReadMutation.mutate(n.id)}
                className={cn(
                  "block w-full border-b border-ink/5 px-4 py-3 text-left text-sm hover:bg-ink/5",
                  !n.is_read && "bg-harbor/5",
                )}
              >
                <p className="font-medium text-ink">{n.title}</p>
                {n.body && <p className="mt-0.5 line-clamp-2 text-xs text-ink-soft">{n.body}</p>}
                <p className="mt-1 text-[11px] text-ink-soft">{new Date(n.created_at).toLocaleString()}</p>
              </button>
            ))}
          </div>
          <Link
            to="/admin/notifications"
            onClick={() => setOpen(false)}
            className="block px-4 py-2.5 text-center text-sm font-medium text-harbor hover:bg-ink/5"
          >
            View all
          </Link>
        </div>
      )}
    </div>
  )
}
