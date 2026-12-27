"use client";
import Link from "next/link";
import { useEffect, useRef } from "react";
import { Icon } from "./ui/icon";

const stages = [
  ["book", "Source evidence", "Pinned revisions", "/methodology/"],
  ["grid", "Checkpoints", "Publisher claims", "/models/"],
  ["layers", "Quantized weights", "Formats and file sizes", "/quantizations/"],
  ["chip", "Hardware fit", "Memory estimates", "/hardware/"],
  ["compare", "Shortlist", "Compare models", "/compare/"],
];
export function Pipeline() {
  const root = useRef<HTMLElement>(null);
  useEffect(() => {
    const panel = root.current;
    if (!panel || !window.IntersectionObserver) return;
    let visible = false;
    function sync() {
      panel?.toggleAttribute("data-running", visible && !document.hidden);
    }
    const observer = new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting;
      sync();
    });
    observer.observe(panel);
    document.addEventListener("visibilitychange", sync);
    return () => {
      observer.disconnect();
      document.removeEventListener("visibilitychange", sync);
    };
  }, []);
  return (
    <section
      ref={root}
      aria-label="Forge pipeline"
      className="pipeline"
      data-not-typeset
    >
      <div>Forge pipeline</div>
      {stages.map(([icon, label, detail, url], i) => (
        <Link
          key={url}
          href={url}
          prefetch={false}
          style={{ animationDelay: i * 0.8 + "s" }}
        >
          <span>
            <Icon name={icon} />
          </span>
          <strong>{label}</strong>
          <small>{detail}</small>
          <Icon name="arrow" />
        </Link>
      ))}
    </section>
  );
}
