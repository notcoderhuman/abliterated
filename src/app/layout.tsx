import { Workspace } from "../components/forge";
import "./workspace.css";
import type { Metadata } from "next";
import "./globals.css";
export const metadata: Metadata = {
  title: {
    default: "Abliterated Forge — Discover. Compare. Run.",
    template: "%s · Abliterated Forge",
  },
  description:
    "An evidence-led open-weight model catalogue. Explore documented abliteration, compare real quantizations, and estimate fit for your hardware.",
  icons: { icon: "/assets/abliterated-forge.svg" },
};
export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <script
          dangerouslySetInnerHTML={{
            __html:
              "try{var t=localStorage.getItem('forge-theme')||(window.matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');document.documentElement.dataset.theme=t}catch(e){}",
          }}
        />
      </head>
      <body>
        <Workspace>{children}</Workspace>
      </body>
    </html>
  );
}
