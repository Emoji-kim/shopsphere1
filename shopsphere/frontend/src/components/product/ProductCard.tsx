import { Link } from "react-router-dom"
import { ShoppingCart } from "lucide-react"
import { motion } from "framer-motion"
import { Badge, PriceTag } from "@/components/ui/Badge"
import { useCart } from "@/hooks/useCart"
import { productCardImage } from "@/lib/cloudinary"
import type { Product } from "@/types/models"

export function ProductCard({ product }: { product: Product }) {
  const { addItem } = useCart()

  const handleQuickAdd = (e: React.MouseEvent) => {
    e.preventDefault()
    e.stopPropagation()
    addItem.mutate({ productId: product.id, quantity: 1 })
  }

  const hasDiscount = product.discount_price != null && product.discount_price < product.price

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, margin: "-40px" }}
      transition={{ duration: 0.35 }}
    >
      <Link
        to={`/products/${product.slug}`}
        className="group block overflow-hidden rounded-2xl border border-ink/5 bg-paper-raised transition-shadow hover:shadow-lg hover:shadow-ink/5"
      >
        <div className="relative aspect-square overflow-hidden bg-ink/5">
          {product.main_image_url ? (
            <img
              src={productCardImage(product.main_image_url) ?? undefined}
              alt={product.alt_text || product.name}
              loading="lazy"
              className="size-full object-cover transition-transform duration-300 group-hover:scale-105"
            />
          ) : (
            <div className="flex size-full items-center justify-center">
              <div className="sphere-blob size-16 bg-gradient-to-br from-marigold-light to-harbor-light/40" />
            </div>
          )}

          <div className="absolute left-2 top-2 flex flex-col gap-1">
            {hasDiscount && <Badge tone="coral">Sale</Badge>}
            {!product.is_in_stock && <Badge tone="neutral">Out of stock</Badge>}
            {product.is_in_stock && product.is_low_stock && <Badge tone="marigold">Low stock</Badge>}
          </div>

          {product.is_in_stock && (
            <button
              onClick={handleQuickAdd}
              disabled={addItem.isPending}
              className="absolute bottom-2 right-2 flex size-10 items-center justify-center rounded-full bg-harbor text-paper opacity-0 shadow-md transition-opacity group-hover:opacity-100 disabled:opacity-50"
              aria-label={`Add ${product.name} to cart`}
            >
              <ShoppingCart size={16} />
            </button>
          )}
        </div>

        <div className="p-3.5">
          {product.brand && <p className="mb-0.5 text-xs font-medium uppercase tracking-wide text-ink-soft">{product.brand}</p>}
          <h3 className="mb-1.5 line-clamp-2 font-sans text-sm font-medium text-ink">{product.name}</h3>
          <PriceTag price={product.price} discountPrice={product.discount_price} />
        </div>
      </Link>
    </motion.div>
  )
}
