import { Link } from "react-router-dom"
import { useQuery } from "@tanstack/react-query"
import { settingsApi } from "@/api/settings"
import { Logo } from "./Logo"

export function StorefrontFooter() {
  const { data: settings } = useQuery({
    queryKey: ["settings", "public"],
    queryFn: settingsApi.public,
    staleTime: 10 * 60 * 1000,
  })

  return (
    <footer className="mt-20 border-t border-ink/5 bg-harbor-dark text-paper">
      <div className="mx-auto grid max-w-7xl grid-cols-2 gap-8 px-4 py-12 sm:px-6 md:grid-cols-4">
        <div className="col-span-2 md:col-span-1">
          <Logo className="[&_span]:text-paper" />
          <p className="mt-3 text-sm text-paper/60">
            {settings?.business_name ?? "ShopSphere"} — quality products, delivered.
          </p>
        </div>

        <div>
          <h4 className="mb-3 font-display text-sm font-semibold text-marigold">Shop</h4>
          <ul className="space-y-2 text-sm text-paper/70">
            <li><Link to="/shop" className="hover:text-paper">All products</Link></li>
            <li><Link to="/shop?sort=newest" className="hover:text-paper">New arrivals</Link></li>
          </ul>
        </div>

        <div>
          <h4 className="mb-3 font-display text-sm font-semibold text-marigold">Support</h4>
          <ul className="space-y-2 text-sm text-paper/70">
            <li><Link to="/contact" className="hover:text-paper">Contact us</Link></li>
            <li><Link to="/track-order" className="hover:text-paper">Track an order</Link></li>
          </ul>
        </div>

        <div>
          <h4 className="mb-3 font-display text-sm font-semibold text-marigold">Get in touch</h4>
          <ul className="space-y-2 text-sm text-paper/70">
            {settings?.phone && <li>{settings.phone}</li>}
            {settings?.business_hours && <li>{settings.business_hours}</li>}
          </ul>
        </div>
      </div>

      <div className="border-t border-paper/10 py-4 text-center text-xs text-paper/40">
        © {new Date().getFullYear()} {settings?.business_name ?? "ShopSphere"}. All rights reserved.
      </div>
    </footer>
  )
}
