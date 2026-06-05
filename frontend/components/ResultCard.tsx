"use client";

import { motion } from "framer-motion";
import { ExternalLink, MapPin, DollarSign, Briefcase, Building, CheckCircle } from "lucide-react";

interface ResultCardProps {
  item: any;
  intent: str;
  index: number;
}

export function ResultCard({ item, intent, index }: ResultCardProps) {
  // Common fields
  const title = item.title || "Untitled Result";
  const source = item.source || item.portal || "Web Source";
  const url = item.url;
  const description = item.description || item.snippet || "";

  // Jobs specific fields
  const isJob = intent === "jobs";
  const company = item.company;
  const location = item.location;
  const salary = item.salary;
  const jobType = item.job_type;
  const requirements = item.requirements || [];

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.1 }}
      className="glass-panel rounded-2xl p-6 hover:bg-white/[0.04] transition-colors border border-white/5 hover:border-white/10 flex flex-col h-full group"
    >
      <div className="flex justify-between items-start mb-4 gap-4">
        <div>
          <h3 className="text-xl font-semibold text-white leading-tight mb-2 group-hover:text-purple-400 transition-colors">
            {url ? (
              <a href={url} target="_blank" rel="noreferrer">
                {title}
              </a>
            ) : (
              title
            )}
          </h3>
          <div className="flex items-center gap-2 text-sm text-zinc-400">
            {isJob && company ? (
              <>
                <Building className="w-4 h-4" />
                <span className="font-medium text-zinc-300">{company}</span>
                <span>•</span>
              </>
            ) : null}
            <span className="px-2 py-0.5 rounded bg-white/10 text-xs">{source}</span>
          </div>
        </div>
        {url && (
          <a
            href={url}
            target="_blank"
            rel="noreferrer"
            className="p-2 rounded-full hover:bg-white/10 text-zinc-400 hover:text-white transition-colors flex-shrink-0"
          >
            <ExternalLink className="w-5 h-5" />
          </a>
        )}
      </div>

      {isJob && (location || salary || jobType) && (
        <div className="flex flex-wrap gap-3 mb-4">
          {location && (
            <div className="flex items-center gap-1.5 text-sm text-zinc-300 bg-white/5 px-3 py-1.5 rounded-lg border border-white/5">
              <MapPin className="w-4 h-4 text-red-400" />
              {location}
            </div>
          )}
          {salary && (
            <div className="flex items-center gap-1.5 text-sm text-zinc-300 bg-white/5 px-3 py-1.5 rounded-lg border border-white/5">
              <DollarSign className="w-4 h-4 text-green-400" />
              {salary}
            </div>
          )}
          {jobType && (
            <div className="flex items-center gap-1.5 text-sm text-zinc-300 bg-white/5 px-3 py-1.5 rounded-lg border border-white/5">
              <Briefcase className="w-4 h-4 text-blue-400" />
              {jobType}
            </div>
          )}
        </div>
      )}

      <p className="text-zinc-400 leading-relaxed text-sm mb-6 flex-grow">{description}</p>

      {isJob && requirements.length > 0 && (
        <div className="mt-auto border-t border-white/10 pt-4">
          <h4 className="text-xs font-semibold text-zinc-500 uppercase tracking-wider mb-3">
            Requirements
          </h4>
          <ul className="space-y-2">
            {requirements.slice(0, 3).map((req: str, idx: number) => (
              <li key={idx} className="flex items-start gap-2 text-sm text-zinc-300">
                <CheckCircle className="w-4 h-4 text-purple-400 flex-shrink-0 mt-0.5" />
                <span className="line-clamp-2">{req}</span>
              </li>
            ))}
            {requirements.length > 3 && (
              <li className="text-xs text-zinc-500 pl-6">
                + {requirements.length - 3} more
              </li>
            )}
          </ul>
        </div>
      )}

      {!isJob && item.raw_data && Object.keys(item.raw_data).length > 0 && (
        <div className="mt-auto border-t border-white/10 pt-4 flex flex-col gap-2">
          {Object.entries(item.raw_data).map(([key, value]) => {
            if (!value) return null;
            
            // Format the key to be more readable (e.g., "key_features" -> "Key Features")
            const formattedKey = key.replace(/_/g, " ").replace(/\b\w/g, (l) => l.toUpperCase());

            return (
              <div key={key} className="text-sm">
                <span className="font-semibold text-zinc-500 uppercase tracking-wider text-xs block mb-1">
                  {formattedKey}
                </span>
                {Array.isArray(value) ? (
                  <ul className="space-y-1 mt-1">
                    {value.slice(0, 4).map((v: any, i: number) => (
                      <li key={i} className="flex items-start gap-2 text-zinc-300">
                        <CheckCircle className="w-3 h-3 text-purple-400 flex-shrink-0 mt-1" />
                        <span className="line-clamp-2">{String(v)}</span>
                      </li>
                    ))}
                    {value.length > 4 && (
                      <li className="text-xs text-zinc-500 pl-5">
                        + {value.length - 4} more
                      </li>
                    )}
                  </ul>
                ) : (
                  <span className="text-zinc-300">{String(value)}</span>
                )}
              </div>
            );
          })}
        </div>
      )}
    </motion.div>
  );
}
