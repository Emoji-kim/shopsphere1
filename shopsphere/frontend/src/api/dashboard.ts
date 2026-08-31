import { apiClient, unwrap } from "./client"
import type { DashboardOverview, SalesReportBucket, PaymentMethodBreakdown } from "@/types/models"

export const dashboardApi = {
  overview: () => unwrap<DashboardOverview>(apiClient.get("/admin/dashboard")),
}

export const reportsApi = {
  sales: (period: "daily" | "weekly" | "monthly" | "yearly", start?: string, end?: string) =>
    unwrap<SalesReportBucket[]>(apiClient.get("/admin/reports/sales", { params: { period, start, end } })),

  paymentMethods: (start?: string, end?: string) =>
    unwrap<PaymentMethodBreakdown[]>(apiClient.get("/admin/reports/payment-methods", { params: { start, end } })),
}
