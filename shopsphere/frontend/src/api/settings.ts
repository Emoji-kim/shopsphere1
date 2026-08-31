import { apiClient, unwrap } from "./client"
import type { PublicSettings, AdminSettings } from "@/types/models"

export const settingsApi = {
  public: () => unwrap<PublicSettings>(apiClient.get("/settings")),

  admin: () => unwrap<AdminSettings>(apiClient.get("/admin/settings")),

  update: (input: Partial<AdminSettings>) => unwrap<AdminSettings>(apiClient.put("/admin/settings", input)),
}
