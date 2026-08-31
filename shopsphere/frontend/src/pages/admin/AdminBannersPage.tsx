import { useState } from "react"
import { Helmet } from "react-helmet-async"
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"
import { Plus, Pencil, Trash2 } from "lucide-react"
import { bannersApi } from "@/api/misc"
import { Table, Thead, Th, Tbody, Td } from "@/components/admin/Table"
import { Button } from "@/components/ui/Button"
import { Input } from "@/components/ui/Input"
import { Modal } from "@/components/ui/Modal"
import { Badge } from "@/components/ui/Badge"
import { PageSpinner } from "@/components/ui/Spinner"
import { ApiError } from "@/types/api"
import type { Banner } from "@/types/models"

function BannerFormPanel({ banner, onClose }: { banner: Banner | null; onClose: () => void }) {
  const queryClient = useQueryClient()
  const [title, setTitle] = useState(banner?.title ?? "")
  const [subtitle, setSubtitle] = useState(banner?.subtitle ?? "")
  const [imageUrl, setImageUrl] = useState(banner?.image_url ?? "")
  const [linkUrl, setLinkUrl] = useState(banner?.link_url ?? "")
  const [isActive, setIsActive] = useState(banner?.is_active ?? true)
  const [error, setError] = useState<string | null>(null)

  const saveMutation = useMutation({
    mutationFn: (input: Partial<Banner>) => (banner ? bannersApi.update(banner.id, input) : bannersApi.create(input)),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["admin", "banners"] })
      queryClient.invalidateQueries({ queryKey: ["banners"] })
      onClose()
    },
    onError: (err) => setError(err instanceof ApiError ? err.message : "Could not save banner."),
  })

  return (
    <Modal title={banner ? "Edit banner" : "New banner"} onClose={onClose}>
      <div className="space-y-4">
        <Input label="Title" value={title} onChange={(e) => setTitle(e.target.value)} />
        <Input label="Subtitle (optional)" value={subtitle} onChange={(e) => setSubtitle(e.target.value)} />
        <Input label="Image URL" value={imageUrl} onChange={(e) => setImageUrl(e.target.value)} />
        <Input label="Link URL (optional)" value={linkUrl} onChange={(e) => setLinkUrl(e.target.value)} />
        <label className="flex items-center gap-2 text-sm text-ink">
          <input type="checkbox" checked={isActive} onChange={(e) => setIsActive(e.target.checked)} />
          Active
        </label>

        {error && <p className="text-sm text-coral-dark">{error}</p>}

        <Button
          className="w-full"
          isLoading={saveMutation.isPending}
          onClick={() =>
            saveMutation.mutate({
              title,
              subtitle: subtitle || null,
              image_url: imageUrl,
              link_url: linkUrl || null,
              is_active: isActive,
            })
          }
        >
          {banner ? "Save changes" : "Create banner"}
        </Button>
      </div>
    </Modal>
  )
}

export function AdminBannersPage() {
  const [panelOpen, setPanelOpen] = useState(false)
  const [editingBanner, setEditingBanner] = useState<Banner | null>(null)
  const queryClient = useQueryClient()

  const { data: banners, isLoading } = useQuery({
    queryKey: ["admin", "banners"],
    queryFn: bannersApi.adminList,
    staleTime: 30_000,
  })

  const deleteMutation = useMutation({
    mutationFn: bannersApi.remove,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["admin", "banners"] }),
  })

  if (isLoading) return <PageSpinner />

  return (
    <div>
      <Helmet>
        <title>Banners — ShopSphere Admin</title>
      </Helmet>

      <div className="mb-6 flex items-center justify-between">
        <h1 className="font-display text-2xl font-semibold text-ink">Homepage Banners</h1>
        <Button
          onClick={() => {
            setEditingBanner(null)
            setPanelOpen(true)
          }}
        >
          <Plus size={16} /> New banner
        </Button>
      </div>

      <Table>
        <Thead>
          <Th>Preview</Th>
          <Th>Title</Th>
          <Th>Status</Th>
          <Th className="text-right">Actions</Th>
        </Thead>
        <Tbody>
          {banners?.map((banner) => (
            <tr key={banner.id}>
              <Td>
                <img src={banner.image_url} alt="" className="h-10 w-16 rounded object-cover" />
              </Td>
              <Td className="font-medium text-ink">{banner.title}</Td>
              <Td>
                <Badge tone={banner.is_active ? "jade" : "neutral"}>{banner.is_active ? "Active" : "Inactive"}</Badge>
              </Td>
              <Td className="text-right">
                <button
                  onClick={() => {
                    setEditingBanner(banner)
                    setPanelOpen(true)
                  }}
                  className="rounded-md p-1.5 text-harbor hover:bg-harbor/5"
                >
                  <Pencil size={15} />
                </button>
                <button
                  onClick={() => {
                    if (confirm(`Delete banner "${banner.title}"?`)) deleteMutation.mutate(banner.id)
                  }}
                  className="ml-1 rounded-md p-1.5 text-coral-dark hover:bg-coral/5"
                >
                  <Trash2 size={15} />
                </button>
              </Td>
            </tr>
          ))}
        </Tbody>
      </Table>

      {panelOpen && <BannerFormPanel banner={editingBanner} onClose={() => setPanelOpen(false)} />}
    </div>
  )
}
