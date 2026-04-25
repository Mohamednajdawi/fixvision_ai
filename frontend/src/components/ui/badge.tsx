import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";

const badgeVariants = cva(
  "inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-medium border",
  {
    variants: {
      variant: {
        default: "bg-lab-card border-lab-border text-lab-text",
        cyan: "bg-cyan-500/10 border-cyan-500/30 text-cyan-400",
        green: "bg-bio-green/10 border-bio-green/30 text-bio-green",
        amber: "bg-amber-500/10 border-amber-500/30 text-amber-400",
        red: "bg-red-500/10 border-red-500/30 text-red-400",
        outline: "border-lab-border-bright text-lab-text-dim",
      },
    },
    defaultVariants: { variant: "default" },
  }
);

export interface BadgeProps
  extends React.HTMLAttributes<HTMLSpanElement>,
    VariantProps<typeof badgeVariants> {}

export function Badge({ className, variant, ...props }: BadgeProps) {
  return <span className={cn(badgeVariants({ variant }), className)} {...props} />;
}
