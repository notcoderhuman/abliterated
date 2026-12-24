// Rare UI: https://rareui.com — Copyright (c) 2026 Swami Malode.
// Adapted under the terms preserved in licenses/rare-ui.txt.
"use client";
// Adapted from https://www.rareui.com/components/proximitysidebar
import { useEffect, useRef, useState } from "react";
export type ProximitySection = { id: string; label: string };

export default function ProximitySidebar({
  sections,
}: {
  sections: ProximitySection[];
}) {
  const [active, setActive] = useState(sections[0]?.id);
  const [widths, setWidths] = useState<number[]>([]);
  const links = useRef<(HTMLAnchorElement | null)[]>([]);
  const navigation = useRef<string | null>(null);
  useEffect(() => {
    navigation.current = window.location.hash.slice(1);
    const update = () => {
      const targets = sections.filter((s) => document.getElementById(s.id));
      if (!targets.length) return;
      let current = targets[0].id;
      for (const s of targets) {
        const el = document.getElementById(s.id);
        if (el && el.getBoundingClientRect().top <= 180) current = s.id;
      }
      if (
        window.scrollY + window.innerHeight >=
        document.documentElement.scrollHeight - 2
      ) {
        current =
          targets.find((s) => s.id === navigation.current)?.id ??
          targets[targets.length - 1].id;
      }
      setActive(
        targets.find((s) => s.id === navigation.current)?.id ?? current,
      );
    };
    const unpin = () => {
      navigation.current = null;
      update();
    };
    const onHash = () => {
      navigation.current = window.location.hash.slice(1);
      update();
    };
    update();
    window.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update);
    window.addEventListener("hashchange", onHash);
    const events = ["wheel", "touchstart", "pointerdown", "keydown"];
    events.forEach((event) => window.addEventListener(event, unpin));
    return () => {
      window.removeEventListener("scroll", update);
      window.removeEventListener("resize", update);
      window.removeEventListener("hashchange", onHash);
      events.forEach((event) => window.removeEventListener(event, unpin));
    };
  }, [sections]);
  return (
    <nav
      className="proximity-sidebar"
      aria-label="On this page"
      onPointerMove={(event) => {
        const y = event.clientY;
        setWidths(
          links.current.map((link) => {
            if (!link) return 12;
            const rect = link.getBoundingClientRect();
            return (
              12 +
              20 *
                Math.max(0, 1 - Math.abs(y - (rect.top + rect.height / 2)) / 90)
            );
          }),
        );
      }}
      onPointerLeave={() => setWidths([])}
    >
      <span className="proximity-heading">On this page</span>
      {sections.map((section, index) => (
        <a
          key={section.id}
          ref={(node) => {
            links.current[index] = node;
          }}
          href={`#${section.id}`}
          onClick={() => {
            navigation.current = section.id;
            setActive(section.id);
          }}
          aria-current={active === section.id ? "location" : undefined}
          className="proximity-link"
        >
          <span className="proximity-label">{section.label}</span>
          <span
            aria-hidden="true"
            className="proximity-dash"
            style={{
              width: widths[index] ?? (active === section.id ? 28 : 12),
            }}
          />
        </a>
      ))}
    </nav>
  );
}
