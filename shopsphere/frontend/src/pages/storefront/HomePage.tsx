import { Helmet } from "react-helmet-async"
import { Link } from "react-router-dom"
import { motion } from "framer-motion"
import { ArrowRight } from "lucide-react"
import { useHomepage } from "@/hooks/useCatalog"
import { ProductGrid } from "@/components/product/ProductGrid"
import { PageSpinner } from "@/components/ui/Spinner"

export function HomePage() {
  const { data, isLoading } = useHomepage()

  if (isLoading) return <PageSpinner />

  const banner = data?.banners[0]

  return (
    <>
      <Helmet>
        <title>{data?.business.business_name ?? "ShopSphere"} — Shop online in Kenya</title>
      </Helmet>

      {/* Hero — the signature sphere motif bleeds off the edge of the section */}
      <section className="relative overflow-hidden bg-harbor-dark">
        <div className="sphere-blob absolute -right-24 -top-24 size-96 bg-gradient-to-br from-marigold/40 to-jade/20 blur-2xl" />
        <div className="sphere-blob absolute -bottom-32 -left-16 size-72 bg-gradient-to-tr from-harbor-light/40 to-transparent blur-xl" />

        <div className="relative mx-auto grid max-w-7xl gap-10 px-4 py-16 sm:px-6 md:grid-cols-2 md:py-24">
          <motion.div
            initial={{ opacity: 0, y: 16 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
            className="flex flex-col justify-center"
          >
            <p className="mb-3 font-mono text-xs uppercase tracking-widest text-marigold">
              {banner?.subtitle ?? "New season, new arrivals"}
            </p>
            <h1 className="font-display text-4xl font-semibold leading-tight text-paper sm:text-5xl">
              {banner?.title ?? "Everything you need, delivered to your door"}
            </h1>
            <p className="mt-4 max-w-md text-paper/70">
              Pay with M-Pesa or cash on delivery. Track every order in real time.
            </p>
            <div className="mt-8 flex gap-3">
              <Link
                to="/shop"
                className="inline-flex items-center gap-2 rounded-xl bg-marigold px-6 py-3 font-medium text-harbor-dark transition-transform hover:scale-[1.02]"
              >
                Start shopping <ArrowRight size={18} />
              </Link>
            </div>
          </motion.div>

          {banner?.image_url && (
            <motion.img
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.5, delay: 0.1 }}
              src={banner.image_url}
              alt={banner.title}
              className="hidden max-h-96 self-center rounded-3xl object-cover shadow-2xl md:block"
            />
          )}
        </div>
      </section>

      {/* Category shortcuts */}
      {data && data.categories.length > 0 && (
        <section className="mx-auto max-w-7xl px-4 py-12 sm:px-6">
          <div className="flex flex-wrap gap-3">
            {data.categories.map((category) => (
              <Link
                key={category.id}
                to={`/shop?category=${category.slug}`}
                className="rounded-full border border-harbor/15 px-4 py-2 text-sm font-medium text-harbor transition-colors hover:bg-harbor hover:text-paper"
              >
                {category.name}
              </Link>
            ))}
          </div>
        </section>
      )}

      {/* Featured products */}
      {data && data.featured_products.length > 0 && (
        <section className="mx-auto max-w-7xl px-4 py-8 sm:px-6">
          <div className="mb-5 flex items-end justify-between">
            <h2 className="font-display text-2xl font-semibold text-ink">Featured</h2>
            <Link to="/shop" className="text-sm font-medium text-harbor hover:underline">
              View all
            </Link>
          </div>
          <ProductGrid products={data.featured_products} />
        </section>
      )}

      {/* New arrivals */}
      {data && data.new_arrivals.length > 0 && (
        <section className="mx-auto max-w-7xl px-4 py-8 sm:px-6">
          <div className="mb-5 flex items-end justify-between">
            <h2 className="font-display text-2xl font-semibold text-ink">New arrivals</h2>
            <Link to="/shop?sort=newest" className="text-sm font-medium text-harbor hover:underline">
              View all
            </Link>
          </div>
          <ProductGrid products={data.new_arrivals} />
        </section>
      )}
    </>
  )
}
