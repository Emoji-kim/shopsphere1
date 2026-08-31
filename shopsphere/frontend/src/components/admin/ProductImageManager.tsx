import { useRef } from "react"
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"
import { Upload, Trash2, Star } from "lucide-react"
import { productImagesApi } from "@/api/misc"
import { productThumbnailImage } from "@/lib/cloudinary"
import { useToast } from "@/context/ToastContext"
import { ApiError } from "@/types/api"

export function ProductImageManager({ productId }: { productId: string }) {
  const queryClient = useQueryClient()
  const fileInputRef = useRef<HTMLInputElement>(null)
  const { showToast } = useToast()

  const { data: images, isLoading } = useQuery({
    queryKey: ["admin", "product-images", productId],
    queryFn: () => productImagesApi.list(productId),
  })

  const invalidate = () => {
    queryClient.invalidateQueries({ queryKey: ["admin", "product-images", productId] })
    queryClient.invalidateQueries({ queryKey: ["admin", "products"] })
  }

  const uploadMutation = useMutation({
    mutationFn: ({ file, isMain }: { file: File; isMain: boolean }) =>
      productImagesApi.upload(productId, file, { isMain }),
    onSuccess: invalidate,
    onError: (err) => showToast("error", err instanceof ApiError ? err.message : "Upload failed."),
  })

  const removeMutation = useMutation({
    mutationFn: productImagesApi.remove,
    onSuccess: invalidate,
  })

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) uploadMutation.mutate({ file, isMain: (images?.length ?? 0) === 0 })
    e.target.value = ""
  }

  return (
    <div>
      <div className="mb-3 flex flex-wrap gap-3">
        {isLoading && <p className="text-sm text-ink-soft">Loading images...</p>}
        {images?.map((img) => (
          <div key={img.id} className="group relative size-20 overflow-hidden rounded-lg border border-ink/10">
            <img src={productThumbnailImage(img.url) ?? undefined} alt={img.alt_text ?? ""} className="size-full object-cover" />
            <button
              onClick={() => removeMutation.mutate(img.id)}
              className="absolute right-1 top-1 rounded-full bg-white/90 p-1 text-coral-dark opacity-0 group-hover:opacity-100"
              aria-label="Remove image"
            >
              <Trash2 size={12} />
            </button>
          </div>
        ))}

        <button
          onClick={() => fileInputRef.current?.click()}
          disabled={uploadMutation.isPending}
          className="flex size-20 flex-col items-center justify-center gap-1 rounded-lg border-2 border-dashed border-ink/15 text-ink-soft hover:border-harbor/40 hover:text-harbor disabled:opacity-50"
        >
          <Upload size={18} />
          <span className="text-[10px]">Upload</span>
        </button>
        <input ref={fileInputRef} type="file" accept="image/jpeg,image/png,image/webp" hidden onChange={handleFileSelect} />
      </div>
      <p className="flex items-center gap-1 text-xs text-ink-soft">
        <Star size={12} /> The first uploaded image becomes the main product image automatically.
      </p>
    </div>
  )
}
