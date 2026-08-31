import { apiClient, unwrap } from "./client"
import type { User } from "@/types/models"

export const usersApi = {
  me: () => unwrap<User>(apiClient.get("/users/me")),

  updateMe: (input: { name?: string; phone?: string }) => unwrap<User>(apiClient.put("/users/me", input)),

  changePassword: (input: { current_password: string; new_password: string }) =>
    unwrap<null>(apiClient.post("/users/me/change-password", input)),
}
