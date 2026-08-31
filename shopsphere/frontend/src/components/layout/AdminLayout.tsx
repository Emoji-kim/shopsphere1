import { useState } from "react"
import { Outlet } from "react-router-dom"
import { LogOut, Menu } from "lucide-react"
import { AdminSidebar } from "./AdminSidebar"
import { NotificationBell } from "@/components/admin/NotificationBell"
import { useAuth } from "@/context/AuthContext"

export function AdminLayout() {
  const { user, logout } = useAuth()
  const [mobileNavOpen, setMobileNavOpen] = useState(false)

  return (
    <div className="flex min-h-screen bg-paper">
      <AdminSidebar mobileOpen={mobileNavOpen} onMobileClose={() => setMobileNavOpen(false)} />
      <div className="flex flex-1 flex-col">
        <header className="flex items-center justify-between border-b border-ink/10 bg-paper-raised px-4 py-3 sm:px-6">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setMobileNavOpen(true)}
              className="rounded-lg p-2 text-ink-soft hover:bg-ink/5 md:hidden"
              aria-label="Open menu"
            >
              <Menu size={20} />
            </button>
            <p className="font-display text-sm text-ink-soft">Admin</p>
          </div>
          <div className="flex items-center gap-3">
            <NotificationBell />
            <div className="h-6 w-px bg-ink/10" />
            <span className="hidden text-sm text-ink-soft sm:inline">{user?.name}</span>
            <button
              onClick={() => logout()}
              className="rounded-lg p-2 text-ink-soft hover:bg-ink/5"
              aria-label="Log out"
            >
              <LogOut size={17} />
            </button>
          </div>
        </header>
        <main className="flex-1 p-4 sm:p-6">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
