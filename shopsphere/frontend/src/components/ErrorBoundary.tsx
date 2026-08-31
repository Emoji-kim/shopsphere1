import { Component, type ErrorInfo, type ReactNode } from "react"

interface ErrorBoundaryProps {
  children: ReactNode
}

interface ErrorBoundaryState {
  hasError: boolean
}

export class ErrorBoundary extends Component<ErrorBoundaryProps, ErrorBoundaryState> {
  state: ErrorBoundaryState = { hasError: false }

  static getDerivedStateFromError(): ErrorBoundaryState {
    return { hasError: true }
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    // No error-reporting service wired up yet — this at least keeps the
    // failure visible in the browser console during development/support
    // rather than silently swallowed.
    console.error("Unhandled render error:", error, info.componentStack)
  }

  handleReload = () => {
    this.setState({ hasError: false })
    window.location.href = "/"
  }

  render() {
    if (!this.state.hasError) return this.props.children

    return (
      <div className="flex min-h-screen flex-col items-center justify-center bg-paper px-4 text-center">
        <div className="sphere-blob mb-6 size-20 bg-gradient-to-br from-coral/30 to-marigold-light/50" />
        <h1 className="font-display text-2xl font-semibold text-ink">Something went wrong</h1>
        <p className="mt-2 max-w-sm text-ink-soft">
          This page hit an unexpected error. Try reloading — if it keeps happening, let us know.
        </p>
        <button
          onClick={this.handleReload}
          className="mt-6 rounded-xl bg-harbor px-6 py-3 font-medium text-paper transition-colors hover:bg-harbor-dark"
        >
          Reload
        </button>
      </div>
    )
  }
}
