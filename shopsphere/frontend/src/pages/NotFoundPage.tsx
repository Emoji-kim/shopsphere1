import { Link } from "react-router-dom"
import { Button } from "@/components/ui/Button"

export function NotFoundPage() {
  return (
    <div className="mx-auto flex max-w-lg flex-col items-center px-4 py-24 text-center">
      <div className="sphere-blob mb-6 size-20 bg-gradient-to-br from-marigold-light to-harbor-light/50" />
      <h1 className="font-display text-2xl font-semibold text-ink">Page not found</h1>
      <p className="mt-2 text-ink-soft">The page you're looking for doesn't exist or has moved.</p>
      <Link to="/">
        <Button className="mt-6">Back to home</Button>
      </Link>
    </div>
  )
}
