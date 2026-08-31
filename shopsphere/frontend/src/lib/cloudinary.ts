/**
 * Injects Cloudinary on-the-fly transformation params into a delivery URL.
 * Falls back to the original URL untouched for anything that doesn't look
 * like a real Cloudinary URL — e.g. the backend's unconfigured-mode stub
 * URLs (https://stub.cloudinary.local/...), or a manually-pasted external
 * image URL — so this is always safe to apply defensively.
 */
export function cloudinaryTransform(url: string | null | undefined, transformation: string): string | null {
  if (!url) return null
  const marker = "/image/upload/"
  const index = url.indexOf(marker)
  if (index === -1) return url
  const insertAt = index + marker.length
  return url.slice(0, insertAt) + transformation + "/" + url.slice(insertAt)
}

// Presets used across the storefront/admin — a small, cheap fix that
// matters a lot on mobile: without these, a product card thumbnail was
// downloading whatever resolution was originally uploaded.
export const productCardImage = (url: string | null | undefined) =>
  cloudinaryTransform(url, "w_500,h_500,c_fill,q_auto,f_auto")

export const productDetailImage = (url: string | null | undefined) =>
  cloudinaryTransform(url, "w_900,q_auto,f_auto")

export const productThumbnailImage = (url: string | null | undefined) =>
  cloudinaryTransform(url, "w_120,h_120,c_fill,q_auto,f_auto")
