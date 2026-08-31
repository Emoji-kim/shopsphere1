import { Badge } from "@/components/ui/Badge"
import type { OrderStatus } from "@/types/models"

const STATUS_CONFIG: Record<OrderStatus, { label: string; tone: "harbor" | "marigold" | "jade" | "coral" | "neutral" }> = {
  pending: { label: "Pending", tone: "marigold" },
  confirmed: { label: "Confirmed", tone: "harbor" },
  packed: { label: "Packed", tone: "harbor" },
  out_for_delivery: { label: "Out for delivery", tone: "marigold" },
  delivered: { label: "Delivered", tone: "jade" },
  cancelled: { label: "Cancelled", tone: "coral" },
  returned: { label: "Returned", tone: "neutral" },
  refunded: { label: "Refunded", tone: "neutral" },
}

export function OrderStatusBadge({ status }: { status: OrderStatus }) {
  const config = STATUS_CONFIG[status]
  return <Badge tone={config.tone}>{config.label}</Badge>
}
