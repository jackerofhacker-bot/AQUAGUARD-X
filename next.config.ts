import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  reactStrictMode: true,
  // Rewrite /api/* calls to local FastAPI in development
  rewrites: async () => {
    if (process.env.NODE_ENV === "development") {
      return [
        {
          source: "/api/:path*",
          destination: "http://127.0.0.1:8000/api/:path*",
        },
      ];
    }
    // In production, vercel.json edge rewrites route /api/* directly to the Python serverless function
    return [];
  },
};

export default nextConfig;
