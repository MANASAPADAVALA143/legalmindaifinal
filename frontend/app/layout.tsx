import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: 'LegalMind AI - AI Legal Research Assistant for Indian Advocates',
  description: 'Search 10,000+ Supreme Court judgments in seconds. Voice-enabled. Bilingual.',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
