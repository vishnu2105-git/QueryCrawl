"use client";

import { motion } from "framer-motion";
import { Search, Sparkles } from "lucide-react";
import { useState, useRef, useEffect } from "react";

interface SearchBarProps {
  onSearch: (query: str) => void;
  isLoading: boolean;
  centered?: boolean;
}

export function SearchBar({ onSearch, isLoading, centered = true }: SearchBarProps) {
  const [query, setQuery] = useState("");
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (centered && inputRef.current) {
      inputRef.current.focus();
    }
  }, [centered]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim() && !isLoading) {
      onSearch(query.trim());
    }
  };

  return (
    <motion.div
      layout
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, ease: "easeOut" }}
      className={`w-full max-w-3xl mx-auto transition-all duration-700 ${
        centered ? "mt-[30vh]" : "mt-8 mb-12"
      }`}
    >
      {centered && (
        <motion.div
          layoutId="logo"
          className="flex flex-col items-center justify-center mb-10"
        >
          <div className="flex items-center gap-3 text-4xl font-semibold tracking-tight">
            <Sparkles className="w-8 h-8 text-purple-400" />
            <span className="bg-gradient-to-r from-purple-400 to-blue-400 bg-clip-text text-transparent">
              QueryCrawl
            </span>
          </div>
          <p className="mt-4 text-zinc-400 text-lg">What do you want to find today?</p>
        </motion.div>
      )}

      <form onSubmit={handleSubmit} className="relative group">
        <div className="absolute -inset-1 bg-gradient-to-r from-purple-600 to-blue-600 rounded-2xl blur opacity-25 group-hover:opacity-50 transition duration-500"></div>
        <div className="relative flex items-center w-full h-16 rounded-2xl glass-panel bg-black/60 focus-within:ring-2 focus-within:ring-purple-500/50 transition-all overflow-hidden">
          <div className="pl-6 text-zinc-400">
            <Search className="w-6 h-6" />
          </div>
          <input
            ref={inputRef}
            type="text"
            className="w-full h-full bg-transparent border-none outline-none text-white px-4 text-lg placeholder-zinc-500"
            placeholder="Find remote python jobs, latest AI news, best budget keyboards..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            disabled={isLoading}
          />
          <button
            type="submit"
            disabled={!query.trim() || isLoading}
            className="h-10 px-6 mr-3 rounded-xl bg-white/10 hover:bg-white/20 text-white font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center"
          >
            {isLoading ? (
              <motion.div
                animate={{ rotate: 360 }}
                transition={{ repeat: Infinity, duration: 1, ease: "linear" }}
                className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full"
              />
            ) : (
              "Search"
            )}
          </button>
        </div>
      </form>
    </motion.div>
  );
}
