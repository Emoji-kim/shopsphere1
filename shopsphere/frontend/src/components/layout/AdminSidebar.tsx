import { NavLink } from "react-router-dom"
import { X } from "lucide-react"
import {
  LayoutDashboard,
  Package,
  FolderTree,
  ShoppingBag,
  CreditCard,
  Boxes,
  Users,
  BarChart3,
  Settings,
  Image,
  Bell,
  Mail,
} from "lucide-react"
import { Logo } from "./Logo"
import { cn } from "@/lib/cn"

const NAV_ITEMS = [
  { to: "/admin", label: "Dashboard", icon: LayoutDashboard, end: true },
  { to: "/admin/products", label: "Products", icon: Package },
  { to: "/admin/categories", label: "Categories", icon: FolderTree },
  { to: "/admin/orders", label: "Orders", icon: ShoppingBag },
  { to: "/admin/payments", label: "Payments", icon: CreditCard },
  { to: "/admin/inventory", label: "Inventory", icon: Boxes },
  { to: "/admin/customers", label: "Customers", icon: Users },
  { to: "/admin/reports", label: "Reports", icon: BarChart3 },
  { to: "/admin/banners", label: "Banners", icon: Image },
  { to: "/admin/notifications", label: "Notifications", icon: Bell },
  { to: "/admin/contact-messages", label: "Messages", icon: Mail },
  { to: "/admin/settings", label: "Settings", icon: Settings },
]

interface AdminSidebarProps {
  /** Controls the mobile off-canvas drawer. Ignored at md+ where the
   * sidebar is always visible as a static column. */
  mobileOpen: boolean
  onMobileClose: () => void
}

function NavLinks({ onNavigate }: { onNavigate?: () => void }) {
  return (
    <nav className="flex flex-1 flex-col gap-0.5">
      {NAV_ITEMS.map(({ to, label, icon: Icon, end }) => (
        <NavLink
          key={to}
          to={to}
          end={end}
          onClick={onNavigate}
          className={({ isActive }) =>
            cn(
              "flex items-center gap-2.5 rounded-lg px-3 py-2 text-sm font-medium transition-colors",
              isActive ? "bg-marigold text-harbor-dark" : "text-paper/70 hover:bg-paper/5 hover:text-paper",
            )
          }
        >
          <Icon size={17} />
          {label}
        </NavLink>
      ))}
    </nav>
  )
}

export function AdminSidebar({ mobileOpen, onMobileClose }: AdminSidebarProps) {
  return (
    <>
      {/* Desktop: always-visible static column */}
      <aside className="hidden w-60 shrink-0 flex-col border-r border-paper/10 bg-harbor-dark px-3 py-5 md:flex">
        <div className="mb-6 px-2">
          <Logo className="[&_span]:text-paper" />
        </div>
        <NavLinks />
      </aside>

      {/* Mobile: off-canvas drawer, only in the DOM while relevant so it
          never intercepts clicks/tab order when closed. */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 md:hidden">
          <button
            aria-label="Close menu"
            onClick={onMobileClose}
            className="absolute inset-0 bg-ink/50"
          />
          <aside className="relative flex h-full w-72 max-w-[80vw] flex-col bg-harbor-dark px-3 py-5 shadow-xl">
            <div className="mb-6 flex items-center justify-between px-2">
              <Logo className="[&_span]:text-paper" />
              <button onClick={onMobileClose} className="rounded-lg p-1.5 text-paper/70 hover:bg-paper/10" aria-label="Close menu">
                <X size={20} />
              </button>
            </div>
            <NavLinks onNavigate={onMobileClose} />
          </aside>
        </div>
      )}
    </>
  )
}
