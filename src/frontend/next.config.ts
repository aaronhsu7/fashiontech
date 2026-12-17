import type { NextConfig } from "next";

const config: NextConfig = {
  devIndicators: false,
  poweredByHeader: false,
  async rewrites() {
    return ["health", "avatar/parameters", "avatar/generate"].map((path) => ({
      source: "/api/" + path,
      destination: "http://127.0.0.1:8000/api/" + path,
    }));
  },
};
export default config;
