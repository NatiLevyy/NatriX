"use client";

import { motion } from "framer-motion";
import { Terminal } from "lucide-react";

export function EmptyState() {
  return (
    <div className="flex flex-1 items-center justify-center min-h-[400px]">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="flex flex-col items-center gap-6 text-center"
      >
        {/* Animated terminal icon */}
        <motion.div
          animate={{
            boxShadow: [
              "0 0 20px rgba(6, 182, 212, 0.1)",
              "0 0 40px rgba(6, 182, 212, 0.2)",
              "0 0 20px rgba(6, 182, 212, 0.1)",
            ],
          }}
          transition={{ duration: 3, repeat: Infinity, ease: "easeInOut" }}
          className="relative p-6 rounded-2xl bg-[#0c0c1d]/80 border border-white/5"
        >
          <Terminal className="h-12 w-12 text-cyan-500/60" />

          {/* Blinking cursor */}
          <motion.div
            animate={{ opacity: [1, 0, 1] }}
            transition={{ duration: 1, repeat: Infinity, ease: "linear", times: [0, 0.5, 1] }}
            className="absolute bottom-4 right-6 w-2 h-4 bg-cyan-400/70 rounded-sm"
          />
        </motion.div>

        <div className="space-y-2">
          <h3 className="text-lg font-medium text-white/70 font-[family-name:var(--font-jetbrains-mono)]">
            Waiting for agent activity...
          </h3>
          <p className="text-sm text-white/30 max-w-[320px]">
            Agent terminals will appear here when Claude Code starts working.
            Make sure the backend is connected.
          </p>
        </div>

        {/* Subtle pulse ring */}
        <motion.div
          animate={{
            scale: [1, 1.5, 1],
            opacity: [0.3, 0, 0.3],
          }}
          transition={{ duration: 4, repeat: Infinity, ease: "easeInOut" }}
          className="absolute w-48 h-48 rounded-full border border-cyan-500/10"
        />
      </motion.div>
    </div>
  );
}
