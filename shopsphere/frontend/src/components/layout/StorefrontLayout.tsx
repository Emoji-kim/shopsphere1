import { Outlet } from "react-router-dom"
import { StorefrontHeader } from "./StorefrontHeader"
import { StorefrontFooter } from "./StorefrontFooter"
import { WhatsAppFloatingButton } from "./WhatsAppFloatingButton"

export function StorefrontLayout() {
  return (
    <div className="flex min-h-screen flex-col">
      <StorefrontHeader />
      <main className="flex-1">
        <Outlet />
      </main>
      <StorefrontFooter />
      <WhatsAppFloatingButton />
    </div>
  )
}
