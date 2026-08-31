import { useEffect, useState, useMemo } from "react"
import { Helmet } from "react-helmet-async"
import { useForm } from "react-hook-form"
import { useParams, useNavigate, Link } from "react-router-dom"
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"
import { ArrowLeft } from "lucide-react"
import { productsApi, type ProductWriteInput } from "@/api/products"
import { categoriesApi } from "@/api/categories"
import { Input, TextArea } from "@/components/ui/Input"
import { Button } from "@/components/ui/Button"
import { PageSpinner } from "@/components/ui/Spinner"
import { ProductImageManager } from "@/components/admin/ProductImageManager"
import { ApiError } from "@/types/api"
import type { ProductStatus } from "@/types/models"

interface ProductFormFields {
  name: string
  sku: string
  price: number
  discount_price: number | ""
  brand: string
  stock_quantity: number
  low_stock_threshold: number | ""
  category_id: string
  status: ProductStatus
  is_featured: boolean
  short_description: string
  description: string
  seo_title: string
  seo_description: string
}

export function AdminProductFormPage() {
  const { id } = useParams<{ id: string }>()
  const isNew = !id || id === "new"
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const [attributes, setAttributes] = useState<Record<string, string | number | boolean>>({})
  const [serverError, setServerError] = useState<string | null>(null)
  const [saved, setSaved] = useState(false)

  const { data: categories } = useQuery({ queryKey: ["admin", "categories"], queryFn: categoriesApi.adminList })

  const { data: product, isLoading: productLoading } = useQuery({
    queryKey: ["admin", "product", id],
    queryFn: () => productsApi.adminGet(id as string),
    enabled: !isNew,
  })

  const {
    register,
    handleSubmit,
    watch,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<ProductFormFields>({
    defaultValues: { status: "draft", is_featured: false, stock_quantity: 0 },
  })

  useEffect(() => {
    if (product) {
      reset({
        name: product.name,
        sku: product.sku,
        price: product.price,
        discount_price: product.discount_price ?? "",
        brand: product.brand ?? "",
        stock_quantity: product.stock_quantity,
        low_stock_threshold: product.low_stock_threshold ?? "",
        category_id: product.category_id,
        status: product.status,
        is_featured: product.is_featured,
        short_description: product.short_description ?? "",
        description: product.description ?? "",
        seo_title: product.seo_title ?? "",
        seo_description: product.seo_description ?? "",
      })
      setAttributes(product.attributes ?? {})
    }
  }, [product, reset])

  const selectedCategoryId = watch("category_id")
  const selectedCategory = useMemo(
    () => categories?.find((c) => c.id === selectedCategoryId),
    [categories, selectedCategoryId],
  )

  const saveMutation = useMutation({
    mutationFn: (input: ProductWriteInput) => (isNew ? productsApi.create(input) : productsApi.update(id as string, input)),
    onSuccess: (savedProduct) => {
      queryClient.invalidateQueries({ queryKey: ["admin", "products"] })
      queryClient.invalidateQueries({ queryKey: ["admin", "product", savedProduct.id] })
      if (isNew) {
        navigate(`/admin/products/${savedProduct.id}`, { replace: true })
      } else {
        setSaved(true)
        setTimeout(() => setSaved(false), 2000)
      }
    },
    onError: (err) => setServerError(err instanceof ApiError ? err.message : "Could not save product."),
  })

  const onSubmit = (data: ProductFormFields) => {
    setServerError(null)
    const payload: ProductWriteInput = {
      ...data,
      discount_price: data.discount_price === "" ? null : Number(data.discount_price),
      low_stock_threshold: data.low_stock_threshold === "" ? null : Number(data.low_stock_threshold),
      price: Number(data.price),
      stock_quantity: Number(data.stock_quantity),
      attributes,
    }
    saveMutation.mutate(payload)
  }

  if (!isNew && productLoading) return <PageSpinner />

  return (
    <div className="mx-auto max-w-3xl">
      <Helmet>
        <title>{isNew ? "New product" : "Edit product"} — ShopSphere Admin</title>
      </Helmet>

      <Link to="/admin/products" className="mb-4 inline-flex items-center gap-1 text-sm text-ink-soft hover:text-harbor">
        <ArrowLeft size={15} /> Back to products
      </Link>

      <h1 className="mb-6 font-display text-2xl font-semibold text-ink">
        {isNew ? "New product" : `Edit: ${product?.name}`}
      </h1>

      {!isNew && id && (
        <div className="mb-6 rounded-2xl border border-ink/10 bg-paper-raised p-5">
          <h2 className="mb-3 font-display text-sm font-semibold text-ink">Gallery images</h2>
          <ProductImageManager productId={id} />
        </div>
      )}

      <form onSubmit={handleSubmit(onSubmit)} className="space-y-5 rounded-2xl border border-ink/10 bg-paper-raised p-5">
        <div className="grid gap-4 sm:grid-cols-2">
          <Input label="Name" error={errors.name?.message} {...register("name", { required: "Name is required" })} />
          <Input label="SKU" error={errors.sku?.message} {...register("sku", { required: "SKU is required" })} />
        </div>

        <div className="grid gap-4 sm:grid-cols-3">
          <Input
            label="Price (KES)"
            type="number"
            step="0.01"
            error={errors.price?.message}
            {...register("price", { required: "Price is required", min: 0 })}
          />
          <Input label="Discount price (optional)" type="number" step="0.01" {...register("discount_price")} />
          <Input label="Brand" {...register("brand")} />
        </div>

        <div className="grid gap-4 sm:grid-cols-3">
          <Input
            label="Stock quantity"
            type="number"
            error={errors.stock_quantity?.message}
            {...register("stock_quantity", { required: true, min: 0 })}
          />
          <Input label="Low stock threshold" type="number" {...register("low_stock_threshold")} />
          <div>
            <label className="mb-1.5 block text-sm font-medium text-ink">Category</label>
            <select
              {...register("category_id", { required: "Category is required" })}
              className="w-full rounded-xl border border-ink/10 bg-paper-raised px-3.5 py-2.5 text-sm focus:border-harbor focus:outline-none"
            >
              <option value="">Select...</option>
              {categories?.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.name}
                </option>
              ))}
            </select>
            {errors.category_id && <p className="mt-1 text-xs text-coral-dark">{errors.category_id.message}</p>}
          </div>
        </div>

        {selectedCategory && selectedCategory.attribute_schema.length > 0 && (
          <div className="rounded-xl bg-ink/5 p-4">
            <p className="mb-3 text-sm font-medium text-ink">{selectedCategory.name} attributes</p>
            <div className="grid gap-3 sm:grid-cols-2">
              {selectedCategory.attribute_schema.map((field) => (
                <div key={field.key}>
                  <label className="mb-1 block text-xs text-ink-soft">
                    {field.label} {field.required && <span className="text-coral-dark">*</span>}
                  </label>
                  {field.type === "boolean" ? (
                    <input
                      type="checkbox"
                      checked={Boolean(attributes[field.key])}
                      onChange={(e) => setAttributes((prev) => ({ ...prev, [field.key]: e.target.checked }))}
                    />
                  ) : (
                    <input
                      type={field.type === "number" ? "number" : "text"}
                      value={String(attributes[field.key] ?? "")}
                      onChange={(e) =>
                        setAttributes((prev) => ({
                          ...prev,
                          [field.key]: field.type === "number" ? Number(e.target.value) : e.target.value,
                        }))
                      }
                      className="w-full rounded-lg border border-ink/10 px-3 py-2 text-sm"
                    />
                  )}
                </div>
              ))}
            </div>
          </div>
        )}

        <TextArea label="Short description" rows={2} {...register("short_description")} />
        <TextArea label="Full description" rows={4} {...register("description")} />

        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label className="mb-1.5 block text-sm font-medium text-ink">Status</label>
            <select
              {...register("status")}
              className="w-full rounded-xl border border-ink/10 bg-paper-raised px-3.5 py-2.5 text-sm focus:border-harbor focus:outline-none"
            >
              <option value="draft">Draft</option>
              <option value="published">Published</option>
              <option value="archived">Archived</option>
            </select>
          </div>
          <label className="flex items-center gap-2 self-end pb-2.5 text-sm text-ink">
            <input type="checkbox" {...register("is_featured")} />
            Feature on homepage
          </label>
        </div>

        <details className="rounded-xl border border-ink/10 p-4">
          <summary className="cursor-pointer text-sm font-medium text-ink">SEO (optional)</summary>
          <div className="mt-3 space-y-3">
            <Input label="SEO title" {...register("seo_title")} />
            <TextArea label="SEO description" rows={2} {...register("seo_description")} />
          </div>
        </details>

        {serverError && <p className="text-sm text-coral-dark">{serverError}</p>}
        {saved && <p className="text-sm text-jade-dark">Saved.</p>}

        <Button type="submit" size="lg" isLoading={isSubmitting || saveMutation.isPending}>
          {isNew ? "Create product" : "Save changes"}
        </Button>
      </form>
    </div>
  )
}
