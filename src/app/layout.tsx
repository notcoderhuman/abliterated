import type { Metadata } from 'next';
import './globals.css';
export const metadata: Metadata = {
 title: { default: 'Abliterated Forge — Discover. Compare. Run.', template: '%s · Abliterated Forge' },
 description: 'An evidence-led open-weight model catalogue. Explore documented abliteration, compare real quantizations, and estimate fit for your hardware.',
 icons: { icon: '/assets/abliterated-forge.svg' }
};
export default function RootLayout({children}:{children:React.ReactNode}) {
 return <html lang="en" suppressHydrationWarning><body>{children}</body></html>;
}
