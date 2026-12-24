export function Icon({ name = "grid" }: { name?: string }) {
  const paths: Record<string, string> = {
    grid: "M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z",
    chip: "M7 7h10v10H7z M9 1v4m6-4v4M9 19v4m6-4v4M1 9h4m-4 6h4m14-6h4m-4 6h4",
    search: "M21 21l-6-6 M10 3a7 7 0 1 0 0 14a7 7 0 1 0 0-14",
    compare: "M8 3v18m8-18v18M3 7h10M11 17h10",
    arrow: "M4 12h16m-6-6 6 6-6 6",
    book: "M3 4h7l2 2 2-2h7v16h-7l-2 2-2-2H3z M12 6v16",
    sun: "M12 8a4 4 0 1 0 0 8a4 4 0 1 0 0-8M12 1v3m0 16v3M1 12h3m16 0h3M4 4l2 2m12 12 2 2M4 20l2-2M18 6l2-2",
    close: "M6 6l12 12M6 18 18 6",
    check: "M4 12l5 5L20 6",
    download: "M12 3v12m-5-5 5 5 5-5M4 16v5h16v-5",
    clock: "M12 3a9 9 0 1 0 0 18a9 9 0 0 0 0-18 M12 7v5l3 2",
    layers: "M12 3 2 8l10 5 10-5-10-5 M2 12l10 5 10-5 M2 16l10 5 10-5",
    trend: "M3 17l6-6 4 4 8-8 M15 7h6v6",
    server: "M4 4h16v6H4z M4 14h16v6H4z M8 7h.01 M8 17h.01",
  };
  return (
    <svg
      viewBox="0 0 24 24"
      width="18"
      height="18"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.6"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <path d={paths[name] ?? paths.grid} />
    </svg>
  );
}
