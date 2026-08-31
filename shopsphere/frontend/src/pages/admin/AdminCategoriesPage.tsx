import { useState } from "react"
import { Helmet } from "react-helmet-async"
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"
import { Plus, Pencil, Trash2 } from "lucide-react"
import { categoriesApi, type CategoryWriteInput } from "@/api/categories"
import { Table, Thead, Th, Tbody, Td } from "@/components/admin/Table"
import { Button } from "@/components/ui/Button"
import { Input } from "@/components/ui/Input"
import { Modal } from "@/components/ui/Modal"
import { AttributeSchemaEditor } from "@/components/admin/AttributeSchemaEditor"
import { PageSpinner } from "@/components/ui/Spinner"
import { useToast } from "@/context/ToastContext"
import { ApiError } from "@/types/api"
import type { Category } from "@/types/models"

function CategoryFormPanel({ category, onClose }: { category: Category | null; onClose: () => void }) {
  const queryClient = useQueryClient()
  const [name, setName] = useState(category?.name ?? "")
  const [displayOrder, setDisplayOrder] = useState(category?.display_order ?? 0)
  const [attributeSchema, setAttributeSchema] = useState(category?.attribute_schema ?? [])
  const [error, setError] = useState<string | null>(null)

  const saveMutation = useMutation({
    mutationFn: (input: CategoryWriteInput) =>
      category ? categoriesApi.update(category.id, input) : categoriesApi.create(input),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["admin", "categories"] })
      queryClient.invalidateQueries({ queryKey: ["categories"] })
      onClose()
    },
    onError: (err) => setError(err instanceof ApiError ? err.message : "Something went wrong."),
  })

  return (
    <Modal title={category ? "Edit category" : "New category"} onClose={onClose}>
      <div className="space-y-4">
        <Input label="Name" value={name} onChange={(e) => setName(e.target.value)} />
        <Input
          label="Display order"
          type="number"
          value={displayOrder}
          onChange={(e) => setDisplayOrder(Number(e.target.value))}
        />
        <AttributeSchemaEditor value={attributeSchema} onChange={setAttributeSchema} />

        {error && <p className="text-sm text-coral-dark">{error}</p>}

        <Button
          className="w-full"
          isLoading={saveMutation.isPending}
          onClick={() =>
            saveMutation.mutate({ name, display_order: displayOrder, attribute_schema: attributeSchema })
          }
        >
          {category ? "Save changes" : "Create category"}
        </Button>
      </div>
    </Modal>
  )
}

export function AdminCategoriesPage() {
  const [panelOpen, setPanelOpen] = useState(false)
  const [editingCategory, setEditingCategory] = useState<Category | null>(null)
  const queryClient = useQueryClient()
  const { showToast } = useToast()

  const { data: categories, isLoading } = useQuery({
    queryKey: ["admin", "categories"],
    queryFn: categoriesApi.adminList,
    staleTime: 30_000,
  })

  const deleteMutation = useMutation({
    mutationFn: categoriesApi.remove,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["admin", "categories"] }),
    onError: (err) => showToast("error", err instanceof ApiError ? err.message : "Could not delete category."),
  })

  const openCreate = () => {
    setEditingCategory(null)
    setPanelOpen(true)
  }
  const openEdit = (category: Category) => {
    setEditingCategory(category)
    setPanelOpen(true)
  }

  if (isLoading) return <PageSpinner />

  return (
    <div>
      <Helmet>
        <title>Categories — ShopSphere Admin</title>
      </Helmet>

      <div className="mb-6 flex items-center justify-between">
        <h1 className="font-display text-2xl font-semibold text-ink">Categories</h1>
        <Button onClick={openCreate}>
          <Plus size={16} /> New category
        </Button>
      </div>

      <Table>
        <Thead>
          <Th>Name</Th>
          <Th>Slug</Th>
          <Th>Attributes</Th>
          <Th>Order</Th>
          <Th className="text-right">Actions</Th>
        </Thead>
        <Tbody>
          {categories?.map((category) => (
            <tr key={category.id}>
              <Td className="font-medium text-ink">{category.name}</Td>
              <Td className="font-mono text-xs text-ink-soft">{category.slug}</Td>
              <Td className="text-ink-soft">{category.attribute_schema.length} field(s)</Td>
              <Td className="text-ink-soft">{category.display_order}</Td>
              <Td className="text-right">
                <button onClick={() => openEdit(category)} className="p-1.5 text-harbor hover:bg-harbor/5 rounded-md">
                  <Pencil size={15} />
                </button>
                <button
                  onClick={() => {
                    if (confirm(`Delete category "${category.name}"?`)) deleteMutation.mutate(category.id)
                  }}
                  className="ml-1 p-1.5 text-coral-dark hover:bg-coral/5 rounded-md"
                >
                  <Trash2 size={15} />
                </button>
              </Td>
            </tr>
          ))}
        </Tbody>
      </Table>

      {panelOpen && <CategoryFormPanel category={editingCategory} onClose={() => setPanelOpen(false)} />}
    </div>
  )
}
