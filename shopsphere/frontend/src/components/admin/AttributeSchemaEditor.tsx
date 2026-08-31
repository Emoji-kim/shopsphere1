import { Plus, Trash2 } from "lucide-react"
import { Button } from "@/components/ui/Button"
import type { AttributeSchemaField } from "@/types/models"

export function AttributeSchemaEditor({
  value,
  onChange,
}: {
  value: AttributeSchemaField[]
  onChange: (next: AttributeSchemaField[]) => void
}) {
  const updateField = (index: number, patch: Partial<AttributeSchemaField>) => {
    onChange(value.map((f, i) => (i === index ? { ...f, ...patch } : f)))
  }

  const removeField = (index: number) => onChange(value.filter((_, i) => i !== index))

  const addField = () => onChange([...value, { key: "", label: "", type: "string", required: false }])

  return (
    <div>
      <div className="mb-2 flex items-center justify-between">
        <label className="text-sm font-medium text-ink">Product attributes for this category</label>
        <Button type="button" variant="ghost" size="sm" onClick={addField}>
          <Plus size={14} /> Add attribute
        </Button>
      </div>
      <p className="mb-2 text-xs text-ink-soft">
        e.g. "RAM (GB)" for Phones, "Size" for Fashion — products in this category will show these as editable fields.
      </p>

      {value.length === 0 && <p className="text-sm text-ink-soft italic">No custom attributes yet.</p>}

      <div className="space-y-2">
        {value.map((field, index) => (
          <div key={index} className="flex items-center gap-2 rounded-lg border border-ink/10 p-2">
            <input
              value={field.key}
              onChange={(e) => updateField(index, { key: e.target.value })}
              placeholder="key (e.g. ram_gb)"
              className="w-28 rounded-md border border-ink/10 px-2 py-1.5 text-xs font-mono"
            />
            <input
              value={field.label}
              onChange={(e) => updateField(index, { label: e.target.value })}
              placeholder="Label (e.g. RAM (GB))"
              className="flex-1 rounded-md border border-ink/10 px-2 py-1.5 text-xs"
            />
            <select
              value={field.type}
              onChange={(e) => updateField(index, { type: e.target.value as AttributeSchemaField["type"] })}
              className="rounded-md border border-ink/10 px-2 py-1.5 text-xs"
            >
              <option value="string">Text</option>
              <option value="number">Number</option>
              <option value="boolean">Yes/No</option>
            </select>
            <label className="flex items-center gap-1 text-xs text-ink-soft">
              <input
                type="checkbox"
                checked={field.required}
                onChange={(e) => updateField(index, { required: e.target.checked })}
              />
              Required
            </label>
            <button type="button" onClick={() => removeField(index)} className="p-1 text-ink-soft hover:text-coral-dark">
              <Trash2 size={14} />
            </button>
          </div>
        ))}
      </div>
    </div>
  )
}
