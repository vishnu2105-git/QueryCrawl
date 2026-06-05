"use client";

import { motion } from "framer-motion";
import { Info, Target, FileText } from "lucide-react";

interface SummarySectionProps {
  planMessage?: str;
  targetWebsites?: str[];
  summary?: str;
  totalSourcesSearched?: number;
}

export function SummarySection({
  planMessage,
  targetWebsites,
  summary,
  totalSourcesSearched,
}: SummarySectionProps) {
  if (!planMessage && !summary) return null;

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 0.1 }}
      className="w-full max-w-4xl mx-auto mb-10 space-y-4"
    >
      {/* Plan & Targets */}
      {(planMessage || (targetWebsites && targetWebsites.length > 0)) && (
        <div className="glass-panel p-6 rounded-2xl">
          <div className="flex items-start gap-4">
            <div className="p-2 rounded-lg bg-blue-500/10 text-blue-400 mt-1">
              <Info className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-lg font-medium text-white mb-2">Research Plan</h3>
              {planMessage && <p className="text-zinc-300 leading-relaxed mb-4">{planMessage}</p>}

              {targetWebsites && targetWebsites.length > 0 && (
                <div>
                  <div className="flex items-center gap-2 text-sm text-zinc-400 mb-2">
                    <Target className="w-4 h-4" />
                    <span>Target Sources</span>
                  </div>
                  <div className="flex flex-wrap gap-2">
                    {targetWebsites.map((site) => (
                      <span
                        key={site}
                        className="px-3 py-1 text-sm bg-white/5 border border-white/10 rounded-full text-zinc-300"
                      >
                        {site}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Summary */}
      {summary && (
        <div className="glass-panel p-6 rounded-2xl relative overflow-hidden group">
          <div className="absolute top-0 right-0 p-32 bg-purple-500/5 blur-[100px] rounded-full group-hover:bg-purple-500/10 transition-all duration-700"></div>
          <div className="relative flex items-start gap-4">
            <div className="p-2 rounded-lg bg-purple-500/10 text-purple-400 mt-1">
              <FileText className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-lg font-medium text-white mb-2 flex items-center gap-2">
                Executive Summary
                {totalSourcesSearched !== undefined && (
                  <span className="text-xs font-normal px-2 py-0.5 rounded-full bg-white/10 text-zinc-400">
                    Analyzed {totalSourcesSearched} sources
                  </span>
                )}
              </h3>
              <div className="text-zinc-300 leading-relaxed prose prose-invert max-w-none">
                {summary}
              </div>
            </div>
          </div>
        </div>
      )}
    </motion.div>
  );
}
