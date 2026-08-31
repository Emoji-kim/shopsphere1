import { useState } from "react"
import { Link, useNavigate } from "react-router-dom"
import { Search, ShoppingCart, User, Menu, X } from "lucide-react"
import { Logo } from "./Logo"
import { useCart } from "@/hooks/useCart"
import { useAuth } from "@/context/AuthContext"
import { useCategoryTree } from "@/hooks/useCatalog"

export function StorefrontHeader() {
  const [mobileOpen, setMobileOpen] = useState(false)
  const [searchValue, setSearchValue] = useState("")
  const { itemCount } = useCart()
  const { isAuthenticated } = useAuth()
  const { data: categories } = useCategoryTree()
  const navigate = useNavigate()

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault()
    if (searchValue.trim()) {
      navigate(`/shop?search=${encodeURIComponent(searchValue.trim())}`)
      setMobileOpen(false)
    }
  }

  return (
    <header className="sticky top-0 z-40 border-b border-ink/5 bg-paper-raised/90 backdrop-blur">
      <div className="mx-auto flex max-w-7xl items-center gap-4 px-4 py-3 sm:px-6">
        <button
          className="rounded-lg p-2 text-harbor md:hidden"
          onClick={() => setMobileOpen((v) => !v)}
          aria-label="Toggle menu"
        >
          {mobileOpen ? <X size={22} /> : <Menu size={22} />}
        </button>

        <Logo />

        <nav className="hidden items-center gap-6 pl-6 font-sans text-sm font-medium text-ink-soft md:flex">
          <Link to="/shop" className="hover:text-harbor">
            Shop
          </Link>
          {categories?.slice(0, 4).map((cat) => (
            <Link key={cat.id} to={`/shop?category=${cat.slug}`} className="hover:text-harbor">
              {cat.name}
            </Link>
          ))}
          <Link to="/about" className="hover:text-harbor">
            About
          </Link>
          <Link to="/contact" className="hover:text-harbor">
            Contact
          </Link>
        </nav>

        <form onSubmit={handleSearch} className="ml-auto hidden max-w-xs flex-1 items-center sm:flex">
          <div className="relative w-full">
            <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-ink-soft" />
            <input
              type="search"
              value={searchValue}
              onChange={(e) => setSearchValue(e.target.value)}
              placeholder="Search products..."
              className="w-full rounded-full border border-ink/10 bg-paper py-2 pl-9 pr-3 text-sm focus:border-harbor focus:outline-none"
            />
          </div>
        </form>

        <div className="ml-auto flex items-center gap-1 sm:ml-0">
          <Link
            to={isAuthenticated ? "/account" : "/login"}
            className="rounded-lg p-2 text-harbor hover:bg-harbor/5"
            aria-label="Account"
          >
            <User size={20} />
          </Link>
          <Link to="/cart" className="relative rounded-lg p-2 text-harbor hover:bg-harbor/5" aria-label="Cart">
            <ShoppingCart size={20} />
            {itemCount > 0 && (
              <span className="absolute -right-0.5 -top-0.5 flex size-4 items-center justify-center rounded-full bg-marigold text-[10px] font-bold text-harbor-dark">
                {itemCount > 9 ? "9+" : itemCount}
              </span>
            )}
          </Link>
        </div>
      </div>

      {mobileOpen && (
        <nav className="flex flex-col gap-1 border-t border-ink/5 px-4 py-3 font-sans text-sm font-medium text-ink-soft md:hidden">
          <form onSubmit={handleSearch} className="relative mb-2">
            <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-ink-soft" />
            <input
              type="search"
              value={searchValue}
              onChange={(e) => setSearchValue(e.target.value)}
              placeholder="Search products..."
              className="w-full rounded-full border border-ink/10 bg-paper py-2 pl-9 pr-3 text-sm focus:border-harbor focus:outline-none"
            />
          </form>
          <Link to="/shop" className="rounded-lg px-2 py-2 hover:bg-harbor/5" onClick={() => setMobileOpen(false)}>
            Shop
          </Link>
          {categories?.map((cat) => (
            <Link
              key={cat.id}
              to={`/shop?category=${cat.slug}`}
              className="rounded-lg px-2 py-2 hover:bg-harbor/5"
              onClick={() => setMobileOpen(false)}
            >
              {cat.name}
            </Link>
          ))}
          <Link to="/about" className="rounded-lg px-2 py-2 hover:bg-harbor/5" onClick={() => setMobileOpen(false)}>
            About
          </Link>
          <Link to="/contact" className="rounded-lg px-2 py-2 hover:bg-harbor/5" onClick={() => setMobileOpen(false)}>
            Contact
          </Link>
        </nav>
      )}
    </header>
  )
}
