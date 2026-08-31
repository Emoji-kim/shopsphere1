import { useState } from "react"
import { Helmet } from "react-helmet-async"
import { useParams, Link } from "react-router-dom"
import { useQuery } from "@tanstack/react-query"
import { Minus, Plus, ShoppingCart, Share2 } from "lucide-react"
import { useProduct, useRelatedProducts } from "@/hooks/useCatalog"
import { useCart } from "@/hooks/useCart"
import { whatsappApi } from "@/api/misc"
import { productDetailImage, productThumbnailImage } from "@/lib/cloudinary"
import { PageSpinner } from "@/components/ui/Spinner"
import { Badge, PriceTag } from "@/components/ui/Badge"
import { Button } from "@/components/ui/Button"
import { ProductGrid } from "@/components/product/ProductGrid"

export function ProductDetailPage() {
  const { slug } = useParams<{ slug: string }>()
  const { data: product, isLoading } = useProduct(slug)
  const { data: related } = useRelatedProducts(slug)
  const { addItem } = useCart()
  const [quantity, setQuantity] = useState(1)
  const [activeImage, setActiveImage] = useState<string | null>(null)

  const shareQuery = useQuery({
    queryKey: ["whatsapp", "share", slug],
    queryFn: () => whatsappApi.productShareLink(slug as string),
    enabled: false,
  })

  if (isLoading) return <PageSpinner />
  if (!product) {
    return (
      <div className="mx-auto max-w-2xl px-4 py-20 text-center">
        <p className="text-ink-soft">Product not found.</p>
        <Link to="/shop" className="mt-3 inline-block text-harbor hover:underline">
          Back to shop
        </Link>
      </div>
    )
  }

  const displayImage = activeImage ?? product.main_image_url
  const gallery = product.gallery_images ?? []
  const hasDiscount = product.discount_price != null && product.discount_price < product.price

  const attributeEntries = Object.entries(product.attributes ?? {})

  return (
    <div className="mx-auto max-w-6xl px-4 py-8 sm:px-6">
      <Helmet>
        <title>{product.seo_title || product.name} — ShopSphere</title>
        {product.seo_description && <meta name="description" content={product.seo_description} />}
      </Helmet>

      <nav className="mb-6 text-sm text-ink-soft">
        <Link to="/shop" className="hover:text-harbor">
          Shop
        </Link>
        {" / "}
        <span className="text-ink">{product.name}</span>
      </nav>

      <div className="grid gap-10 md:grid-cols-2">
        <div>
          <div className="aspect-square overflow-hidden rounded-2xl bg-ink/5">
            {displayImage ? (
              <img src={productDetailImage(displayImage) ?? undefined} alt={product.alt_text || product.name} className="size-full object-cover" />
            ) : (
              <div className="flex size-full items-center justify-center">
                <div className="sphere-blob size-24 bg-gradient-to-br from-marigold-light to-harbor-light/40" />
              </div>
            )}
          </div>
          {gallery.length > 0 && (
            <div className="mt-3 flex gap-2">
              {[{ id: "main", url: product.main_image_url }, ...gallery]
                .filter((img) => img.url)
                .map((img) => (
                  <button
                    key={img.id}
                    onClick={() => setActiveImage(img.url as string)}
                    className="size-16 shrink-0 overflow-hidden rounded-lg border border-ink/10"
                  >
                    <img src={productThumbnailImage(img.url as string) ?? undefined} alt="" className="size-full object-cover" />
                  </button>
                ))}
            </div>
          )}
        </div>

        <div>
          {product.brand && <p className="mb-1 text-sm font-medium uppercase tracking-wide text-ink-soft">{product.brand}</p>}
          <h1 className="font-display text-3xl font-semibold text-ink">{product.name}</h1>

          <div className="mt-3 flex items-center gap-3">
            <PriceTag price={product.price} discountPrice={product.discount_price} size="lg" />
            {hasDiscount && <Badge tone="coral">Sale</Badge>}
          </div>

          <div className="mt-3">
            {product.is_in_stock ? (
              product.is_low_stock ? (
                <Badge tone="marigold">Only {product.stock_quantity} left</Badge>
              ) : (
                <Badge tone="jade">In stock</Badge>
              )
            ) : (
              <Badge tone="neutral">Out of stock</Badge>
            )}
          </div>

          {product.short_description && <p className="mt-4 text-ink-soft">{product.short_description}</p>}

          {attributeEntries.length > 0 && (
            <dl className="mt-5 grid grid-cols-2 gap-x-4 gap-y-2 rounded-xl bg-ink/5 p-4 text-sm">
              {attributeEntries.map(([key, value]) => (
                <div key={key}>
                  <dt className="capitalize text-ink-soft">{key.replace(/_/g, " ")}</dt>
                  <dd className="font-medium text-ink">{String(value)}</dd>
                </div>
              ))}
            </dl>
          )}

          <div className="mt-6 flex items-center gap-4">
            <div className="flex items-center rounded-xl border border-ink/10">
              <button
                onClick={() => setQuantity((q) => Math.max(1, q - 1))}
                className="p-3 text-harbor hover:bg-harbor/5"
                aria-label="Decrease quantity"
              >
                <Minus size={16} />
              </button>
              <span className="w-8 text-center font-mono">{quantity}</span>
              <button
                onClick={() => setQuantity((q) => Math.min(product.stock_quantity, q + 1))}
                className="p-3 text-harbor hover:bg-harbor/5"
                aria-label="Increase quantity"
              >
                <Plus size={16} />
              </button>
            </div>

            <Button
              size="lg"
              className="flex-1"
              disabled={!product.is_in_stock}
              isLoading={addItem.isPending}
              onClick={() => addItem.mutate({ productId: product.id, quantity })}
            >
              <ShoppingCart size={18} />
              {product.is_in_stock ? "Add to cart" : "Out of stock"}
            </Button>
          </div>

          <button
            onClick={() => shareQuery.refetch()}
            className="mt-4 inline-flex items-center gap-2 text-sm font-medium text-jade-dark hover:underline"
          >
            <Share2 size={16} />
            Ask about this on WhatsApp
          </button>
          {shareQuery.data && (
            <a
              href={shareQuery.data.link}
              target="_blank"
              rel="noopener noreferrer"
              className="mt-2 block text-sm text-harbor hover:underline"
            >
              Open WhatsApp chat →
            </a>
          )}

          {product.description && (
            <div className="mt-8 border-t border-ink/10 pt-6">
              <h2 className="mb-2 font-display text-lg font-semibold text-ink">Description</h2>
              <p className="whitespace-pre-line text-ink-soft">{product.description}</p>
            </div>
          )}
        </div>
      </div>

      {related && related.length > 0 && (
        <section className="mt-16">
          <h2 className="mb-5 font-display text-2xl font-semibold text-ink">You might also like</h2>
          <ProductGrid products={related} />
        </section>
      )}
    </div>
  )
}
