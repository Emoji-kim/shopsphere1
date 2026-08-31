import { lazy, Suspense } from "react"
import { Routes, Route } from "react-router-dom"
import { StorefrontLayout } from "@/components/layout/StorefrontLayout"
import { ProtectedRoute, AdminRoute } from "@/routes/guards"
import { PageSpinner } from "@/components/ui/Spinner"

// Route-level code splitting — customers browsing the storefront
// shouldn't have to download admin-dashboard code (and vice versa) on
// their first page load. Worth doing given the mobile-first, bandwidth-
// conscious Kenyan audience this is built for.
const HomePage = lazy(() => import("@/pages/storefront/HomePage").then((m) => ({ default: m.HomePage })))
const ShopPage = lazy(() => import("@/pages/storefront/ShopPage").then((m) => ({ default: m.ShopPage })))
const ProductDetailPage = lazy(() =>
  import("@/pages/storefront/ProductDetailPage").then((m) => ({ default: m.ProductDetailPage })),
)
const CartPage = lazy(() => import("@/pages/storefront/CartPage").then((m) => ({ default: m.CartPage })))
const CheckoutPage = lazy(() => import("@/pages/storefront/CheckoutPage").then((m) => ({ default: m.CheckoutPage })))
const OrderConfirmationPage = lazy(() =>
  import("@/pages/storefront/OrderConfirmationPage").then((m) => ({ default: m.OrderConfirmationPage })),
)
const OrderTrackingPage = lazy(() =>
  import("@/pages/storefront/OrderTrackingPage").then((m) => ({ default: m.OrderTrackingPage })),
)
const ContactPage = lazy(() => import("@/pages/storefront/ContactPage").then((m) => ({ default: m.ContactPage })))
const LoginPage = lazy(() => import("@/pages/storefront/LoginPage").then((m) => ({ default: m.LoginPage })))
const RegisterPage = lazy(() => import("@/pages/storefront/RegisterPage").then((m) => ({ default: m.RegisterPage })))
const ForgotPasswordPage = lazy(() =>
  import("@/pages/storefront/ForgotPasswordPage").then((m) => ({ default: m.ForgotPasswordPage })),
)
const ResetPasswordPage = lazy(() =>
  import("@/pages/storefront/ResetPasswordPage").then((m) => ({ default: m.ResetPasswordPage })),
)
const AccountPage = lazy(() => import("@/pages/storefront/AccountPage").then((m) => ({ default: m.AccountPage })))
const NotFoundPage = lazy(() => import("@/pages/NotFoundPage").then((m) => ({ default: m.NotFoundPage })))

const AdminLayout = lazy(() => import("@/components/layout/AdminLayout").then((m) => ({ default: m.AdminLayout })))
const AdminDashboardPage = lazy(() =>
  import("@/pages/admin/AdminDashboardPage").then((m) => ({ default: m.AdminDashboardPage })),
)
const AdminProductsPage = lazy(() =>
  import("@/pages/admin/AdminProductsPage").then((m) => ({ default: m.AdminProductsPage })),
)
const AdminProductFormPage = lazy(() =>
  import("@/pages/admin/AdminProductFormPage").then((m) => ({ default: m.AdminProductFormPage })),
)
const AdminCategoriesPage = lazy(() =>
  import("@/pages/admin/AdminCategoriesPage").then((m) => ({ default: m.AdminCategoriesPage })),
)
const AdminOrdersPage = lazy(() => import("@/pages/admin/AdminOrdersPage").then((m) => ({ default: m.AdminOrdersPage })))
const AdminOrderDetailPage = lazy(() =>
  import("@/pages/admin/AdminOrderDetailPage").then((m) => ({ default: m.AdminOrderDetailPage })),
)
const AdminPaymentsPage = lazy(() =>
  import("@/pages/admin/AdminPaymentsPage").then((m) => ({ default: m.AdminPaymentsPage })),
)
const AdminInventoryPage = lazy(() =>
  import("@/pages/admin/AdminInventoryPage").then((m) => ({ default: m.AdminInventoryPage })),
)
const AdminCustomersPage = lazy(() =>
  import("@/pages/admin/AdminCustomersPage").then((m) => ({ default: m.AdminCustomersPage })),
)
const AdminCustomerDetailPage = lazy(() =>
  import("@/pages/admin/AdminCustomerDetailPage").then((m) => ({ default: m.AdminCustomerDetailPage })),
)
const AdminReportsPage = lazy(() =>
  import("@/pages/admin/AdminReportsPage").then((m) => ({ default: m.AdminReportsPage })),
)
const AdminSettingsPage = lazy(() =>
  import("@/pages/admin/AdminSettingsPage").then((m) => ({ default: m.AdminSettingsPage })),
)
const AdminBannersPage = lazy(() =>
  import("@/pages/admin/AdminBannersPage").then((m) => ({ default: m.AdminBannersPage })),
)
const AdminNotificationsPage = lazy(() =>
  import("@/pages/admin/AdminNotificationsPage").then((m) => ({ default: m.AdminNotificationsPage })),
)
const AdminContactMessagesPage = lazy(() =>
  import("@/pages/admin/AdminContactMessagesPage").then((m) => ({ default: m.AdminContactMessagesPage })),
)

function App() {
  return (
    <Suspense fallback={<PageSpinner />}>
      <Routes>
        {/* Full-bleed auth pages — no storefront header/footer */}
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route path="/forgot-password" element={<ForgotPasswordPage />} />
        <Route path="/reset-password" element={<ResetPasswordPage />} />

        <Route element={<StorefrontLayout />}>
          <Route path="/" element={<HomePage />} />
          <Route path="/shop" element={<ShopPage />} />
          <Route path="/products/:slug" element={<ProductDetailPage />} />
          <Route path="/cart" element={<CartPage />} />
          <Route path="/checkout" element={<CheckoutPage />} />
          <Route path="/order-confirmation/:orderNumber" element={<OrderConfirmationPage />} />
          <Route path="/track-order" element={<OrderTrackingPage />} />
          <Route path="/contact" element={<ContactPage />} />

          <Route element={<ProtectedRoute />}>
            <Route path="/account" element={<AccountPage />} />
          </Route>
        </Route>

        <Route element={<AdminRoute />}>
          <Route element={<AdminLayout />}>
            <Route path="/admin" element={<AdminDashboardPage />} />
            <Route path="/admin/products" element={<AdminProductsPage />} />
            <Route path="/admin/products/new" element={<AdminProductFormPage />} />
            <Route path="/admin/products/:id" element={<AdminProductFormPage />} />
            <Route path="/admin/categories" element={<AdminCategoriesPage />} />
            <Route path="/admin/orders" element={<AdminOrdersPage />} />
            <Route path="/admin/orders/:id" element={<AdminOrderDetailPage />} />
            <Route path="/admin/payments" element={<AdminPaymentsPage />} />
            <Route path="/admin/inventory" element={<AdminInventoryPage />} />
            <Route path="/admin/customers" element={<AdminCustomersPage />} />
            <Route path="/admin/customers/:id" element={<AdminCustomerDetailPage />} />
            <Route path="/admin/reports" element={<AdminReportsPage />} />
            <Route path="/admin/settings" element={<AdminSettingsPage />} />
            <Route path="/admin/banners" element={<AdminBannersPage />} />
            <Route path="/admin/notifications" element={<AdminNotificationsPage />} />
            <Route path="/admin/contact-messages" element={<AdminContactMessagesPage />} />
          </Route>
        </Route>

        <Route path="*" element={<NotFoundPage />} />
      </Routes>
    </Suspense>
  )
}

export default App
