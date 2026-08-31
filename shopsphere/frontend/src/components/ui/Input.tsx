import { forwardRef, type InputHTMLAttributes, type TextareaHTMLAttributes } from "react"
import { cn } from "@/lib/cn"

interface FieldWrapperProps {
  label: string
  error?: string
  hint?: string
}

interface InputProps extends InputHTMLAttributes<HTMLInputElement>, FieldWrapperProps {}

export const Input = forwardRef<HTMLInputElement, InputProps>(({ label, error, hint, id, className, ...props }, ref) => {
  const inputId = id ?? props.name
  return (
    <div>
      <label htmlFor={inputId} className="mb-1.5 block text-sm font-medium text-ink">
        {label}
      </label>
      <input
        ref={ref}
        id={inputId}
        className={cn(
          "w-full rounded-xl border border-ink/10 bg-paper-raised px-3.5 py-2.5 text-sm text-ink placeholder:text-ink-soft/60",
          "focus:border-harbor focus:outline-none focus:ring-2 focus:ring-harbor/15",
          error && "border-coral focus:border-coral focus:ring-coral/15",
          className,
        )}
        {...props}
      />
      {hint && !error && <p className="mt-1 text-xs text-ink-soft">{hint}</p>}
      {error && <p className="mt-1 text-xs text-coral-dark">{error}</p>}
    </div>
  )
})
Input.displayName = "Input"

interface TextAreaProps extends TextareaHTMLAttributes<HTMLTextAreaElement>, FieldWrapperProps {}

export const TextArea = forwardRef<HTMLTextAreaElement, TextAreaProps>(
  ({ label, error, hint, id, className, ...props }, ref) => {
    const inputId = id ?? props.name
    return (
      <div>
        <label htmlFor={inputId} className="mb-1.5 block text-sm font-medium text-ink">
          {label}
        </label>
        <textarea
          ref={ref}
          id={inputId}
          className={cn(
            "w-full rounded-xl border border-ink/10 bg-paper-raised px-3.5 py-2.5 text-sm text-ink placeholder:text-ink-soft/60",
            "focus:border-harbor focus:outline-none focus:ring-2 focus:ring-harbor/15",
            error && "border-coral focus:border-coral focus:ring-coral/15",
            className,
          )}
          {...props}
        />
        {hint && !error && <p className="mt-1 text-xs text-ink-soft">{hint}</p>}
        {error && <p className="mt-1 text-xs text-coral-dark">{error}</p>}
      </div>
    )
  },
)
TextArea.displayName = "TextArea"
