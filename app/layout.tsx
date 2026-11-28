import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AQUAGUARD X | AI Water Leakage Intelligence Platform",
  description:
    "Autonomous Industrial IoT & Machine Learning Water Leakage Detection and Management System for Smart Campuses and Cities.",
  icons: {
    icon: "/favicon.ico",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <body className="bg-[#070D1E] text-[#E0F7FA] font-sans min-h-screen antialiased">
        {children}
      </body>
    </html>
  );
}
