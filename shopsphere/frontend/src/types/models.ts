export type UserRole = "admin" | "customer"

export interface User {
  id: string
  name: string
  email: string
  phone: string | null
  role: UserRole
  is_active: boolean
  email_verified: boolean
  created_at: string
}

export interface AttributeSchemaField {
  key: string
  label: string
  type: "string" | "number" | "boolean"
  required: boolean
}

export interface Category {
  id: string
  name: string
  slug: string
  parent_id: string | null
  image_url: string | null
  display_order: number
  attribute_schema: AttributeSchemaField[]
  seo_title: string | null
  seo_description: string | null
  is_active: boolean
  children?: Category[]
}

export type ProductStatus = "draft" | "published" | "archived"

export interface ProductImage {
  id: string
  url: string
  alt_text: string | null
  display_order: number
}

export interface Product {
  id: string
  name: string
  slug: string
  short_description: string | null
  price: number
  discount_price: number | null
  effective_price: number
  sku: string
  brand: string | null
  stock_quantity: number
  is_in_stock: boolean
  is_low_stock: boolean
  category_id: string
  category_slug: string | null
  attributes: Record<string, string | number | boolean>
  main_image_url: string | null
  gallery_images: ProductImage[]
  status: ProductStatus
  is_featured: boolean
  // Present only on detailed responses (product detail, admin views)
  description?: string | null
  seo_title?: string | null
  seo_description?: string | null
  meta_keywords?: string | null
  alt_text?: string | null
  low_stock_threshold?: number | null
  created_at?: string
  updated_at?: string
}

export interface CartItem {
  id: string
  product_id: string
  product_name: string | null
  unit_price: number
  quantity: number
  line_total: number
  in_stock: boolean
}

export interface Cart {
  id: string
  items: CartItem[]
  subtotal: number
  estimated_delivery_fee: number
  estimated_total: number
  guest_token?: string
}

export type PaymentMethod = "mpesa" | "cod"
export type PaymentStatus = "pending" | "paid" | "failed" | "refunded"
export type OrderStatus =
  | "pending"
  | "confirmed"
  | "packed"
  | "out_for_delivery"
  | "delivered"
  | "cancelled"
  | "returned"
  | "refunded"

export interface OrderItem {
  id: string
  product_id: string
  product_name: string
  unit_price: number
  quantity: number
  line_total: number
}

export interface Order {
  id: string
  order_number: string
  customer_name: string
  customer_phone: string
  customer_email: string | null
  county: string
  town: string
  address: string
  delivery_notes: string | null
  subtotal: number
  delivery_fee: number
  total_amount: number
  payment_method: PaymentMethod
  payment_status: PaymentStatus
  order_status: OrderStatus
  created_at: string
  items?: OrderItem[]
  // Augmented fields, present depending on which endpoint returned this order
  whatsapp_link?: string | null
  support_whatsapp_link?: string | null
  assistance_whatsapp_link?: string | null
}

export interface Payment {
  id: string
  order_id: string
  method: string
  amount: number
  status: "pending" | "success" | "failed" | "refunded"
  phone_number: string | null
  mpesa_receipt_number: string | null
  result_desc: string | null
  created_at: string
}

export type NotificationType =
  | "new_order"
  | "low_stock"
  | "payment_received"
  | "payment_failed"
  | "contact_message"

export interface AppNotification {
  id: string
  type: NotificationType
  title: string
  body: string | null
  data: Record<string, unknown>
  is_read: boolean
  created_at: string
}

export interface Banner {
  id: string
  title: string
  subtitle: string | null
  image_url: string
  link_url: string | null
  display_order: number
  is_active: boolean
}

export interface PublicSettings {
  business_name: string
  logo_url: string | null
  phone: string | null
  whatsapp_number: string | null
  business_hours: string | null
  currency: string
  social_links: Record<string, string>
}

export interface AdminSettings extends PublicSettings {
  email: string | null
  address: string | null
  tax_rate_percent: number
  default_delivery_fee: number
}

export interface ContactMessage {
  id: string
  name: string
  email: string
  phone: string | null
  subject: string | null
  message: string
  is_read: boolean
  created_at: string
}

export interface InventoryLog {
  id: string
  product_id: string
  order_id: string | null
  quantity_change: number
  reason: "sale" | "restock" | "return" | "manual_adjustment" | "cancellation"
  stock_after: number
  note: string | null
  created_at: string
}

export interface ActivityLogEntry {
  id: string
  actor_user_id: string | null
  action: string
  target_type: string | null
  target_id: string | null
  details: Record<string, unknown>
  created_at: string
}

export interface HomepageLayout {
  business: PublicSettings
  banners: Banner[]
  categories: Category[]
  featured_products: Product[]
  new_arrivals: Product[]
}

export interface CustomerDetail extends User {
  order_count: number
  total_spent: number
  recent_orders: Order[]
}

export interface DashboardOverview {
  todays_sales: number
  monthly_revenue: number
  orders_today: number
  pending_orders: number
  total_customers: number
  products_in_stock: number
  low_stock_products: number
  out_of_stock_products: number
  recent_orders: Order[]
  recent_customers: User[]
  best_selling_products: {
    product_id: string
    product_name: string
    total_quantity: number
    total_revenue: number
  }[]
  recent_activity: ActivityLogEntry[]
}

export interface SalesReportBucket {
  period: string
  order_count: number
  revenue: number
}

export interface PaymentMethodBreakdown {
  method: string
  order_count: number
  revenue: number
}
