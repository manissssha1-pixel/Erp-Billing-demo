import { cn } from "../../utils/cn";

interface SpinnerProps {
  className?: string;
  label?: string;
}

export function Spinner({ className, label = "Loading..." }: SpinnerProps) {
  return (
    <div className="flex items-center justify-center gap-2 py-8 text-gray-500" role="status">
      <span
        className={cn("h-6 w-6 animate-spin rounded-full border-2 border-gray-300 border-t-brand-600", className)}
        aria-hidden="true"
      />
      <span className="text-sm">{label}</span>
    </div>
  );
}
