import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  async headers() {
    return [
      {
        source: "/(.*)",
        headers: [
          {
            key: "Content-Security-Policy",
            value:
              "frame-ancestors http://localhost:3000 http://localhost:3001",
          },
        ],
      },
    ];
  },
};

export default nextConfig;
