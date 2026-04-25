import * as React from "react";
import { Slot } from "@radix-ui/react-slot";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";

const buttonVariants = cva(
  "inline-flex items-center justify-center whitespace-nowrap rounded-md text-sm font-medium transition-all focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-glow focus-visible:ring-offset-2 focus-visible:ring-offset-lab-deep disabled:pointer-events-none disabled:opacity-40",
  {
    variants: {
      variant: {
        default:
          "bg-cyan-500 text-lab-void hover:bg-cyan-400 shadow-glow font-semibold",
        secondary:
          "bg-lab-card border border-lab-border text-lab-text hover:bg-lab-card-hover hover:border-lab-border-bright",
        ghost:
          "text-lab-text-dim hover:text-lab-text hover:bg-lab-card",
        destructive:
          "bg-red-600/20 border border-red-600/40 text-red-400 hover:bg-red-600/30",
        outline:
          "border border-lab-border bg-transparent text-lab-text hover:bg-lab-card",
        success:
          "bg-bio-green/10 border border-bio-green/30 text-bio-green hover:bg-bio-green/20",
        link: "text-cyan-400 underline-offset-4 hover:underline",
      },
      size: {
        default: "h-10 px-6 py-2",
        sm: "h-8 px-4 text-xs",
        lg: "h-11 px-8 text-base",
        icon: "h-10 w-10",
      },
    },
    defaultVariants: { variant: "default", size: "default" },
  }
);

export interface ButtonProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement>,
    VariantProps<typeof buttonVariants> {
  asChild?: boolean;
}

export const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant, size, asChild = false, ...props }, ref) => {
    const Comp = asChild ? Slot : "button";
    return (
      <Comp
        className={cn(buttonVariants({ variant, size, className }))}
        ref={ref}
        {...props}
      />
    );
  }
);
Button.displayName = "Button";

export { buttonVariants };
