import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "CCTV Forensic Platform",
  description: "AI-powered CCTV Forensic Investigation SaaS for Law Enforcement",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
