"use client";

import { motion } from "framer-motion";
import { Loader2, CheckCircle2 } from "lucide-react";

interface ProgressIndicatorProps {
  steps: { message: str; status: "pending" | "loading" | "done" }[];
}

export function ProgressIndicator({ steps }: ProgressIndicatorProps) {
  if (!steps || steps.length === 0) return null;

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      className="w-full max-w-2xl mx-auto glass-panel rounded-2xl p-6 my-8"
    >
      <div className="space-y-4">
        {steps.map((step, index) => (
          <motion.div
            key={index}
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: step.status === "pending" ? 0.4 : 1, x: 0 }}
            className="flex items-center gap-4"
          >
            <div className="flex-shrink-0 w-8 h-8 flex items-center justify-center rounded-full bg-white/5">
              {step.status === "loading" && (
                <Loader2 className="w-4 h-4 text-purple-400 animate-spin" />
              )}
              {step.status === "done" && (
                <CheckCircle2 className="w-5 h-5 text-green-400" />
              )}
              {step.status === "pending" && (
                <div className="w-2 h-2 rounded-full bg-zinc-600" />
              )}
            </div>
            <span
              className={`text-lg font-medium ${
                step.status === "done" ? "text-zinc-300" : "text-white"
              }`}
            >
              {step.message}
            </span>
          </motion.div>
        ))}
      </div>
    </motion.div>
  );
}
