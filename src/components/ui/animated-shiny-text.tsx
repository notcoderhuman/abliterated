// Adapted from https://magicui.design/docs/components/animated-shiny-text
import type { ComponentPropsWithoutRef, CSSProperties } from "react";
import { cn } from "cn";
export interface AnimatedShinyTextProps extends ComponentPropsWithoutRef<"span"> {
  shimmerWidth?: number;
}
export function AnimatedShinyText({
  children,
  className,
  shimmerWidth = 100,
  style,
  ...props
}: AnimatedShinyTextProps) {
  return (
    <span
      {...props}
      className={cn("animated-shiny-text", className)}
      style={
        { ...style, "--shiny-width": `${shimmerWidth}px` } as CSSProperties
      }
    >
      {children}
    </span>
  );
}
