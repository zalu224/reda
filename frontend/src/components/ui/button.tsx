import * as React from "react"

import { cn } from "@/lib/utils"

type ButtonProps = React.ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: "default" | "secondary" | "ghost"
}

export function Button({ className, variant = "default", ...props }: ButtonProps) {
  return (
    <button
      className={cn(
        "inline-flex items-center justify-center rounded-full px-4 py-2 text-sm font-medium transition-colors",
        variant === "default" && "bg-[var(--accent)] text-[var(--accent-foreground)] hover:opacity-90",
        variant === "secondary" && "bg-[var(--panel-strong)] text-[var(--foreground)] hover:bg-[var(--panel)]",
        variant === "ghost" && "bg-transparent text-[var(--foreground-muted)] hover:text-[var(--foreground)]",
        className,
      )}
      {...props}
    />
  )
}
