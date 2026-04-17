import type { Metadata } from 'next'
import { Inter } from 'next/font/google'
import './globals.css'
import { AppShell } from '@/components/layout/AppShell'

const inter = Inter({ subsets: ['latin'] })

export const metadata: Metadata = {
  title: 'SeniorAnalyst-AI | Autonomous IR Agent',
  description: 'Guardrailed autonomous incident response agent for SANS SIFT',
  keywords: ['DFIR', 'incident response', 'AI', 'autonomous', 'forensics', 'SIFT'],
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en" className="dark">
      <body className={inter.className}>
        <AppShell>{children}</AppShell>
      </body>
    </html>
  )
}