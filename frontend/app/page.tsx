"use client";

import { useState } from "react";
import { SearchBar } from "@/components/SearchBar";
import { ProgressIndicator } from "@/components/ProgressIndicator";
import { SummarySection } from "@/components/SummarySection";
import { ResultCard } from "@/components/ResultCard";
import { motion, AnimatePresence } from "framer-motion";
import { ArrowRight, AlertTriangle } from "lucide-react";

export default function Home() {
  const [hasSearched, setHasSearched] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<str | null>(null);
  
  const [steps, setSteps] = useState<{ message: str; status: "pending" | "loading" | "done" }[]>([]);
  const [finalResult, setFinalResult] = useState<any>(null);

  const handleSearch = async (query: str) => {
    setHasSearched(true);
    setIsLoading(true);
    setError(null);
    setFinalResult(null);
    setSteps([
      { message: "Detecting intent...", status: "loading" },
    ]);

    try {
      const response = await fetch("http://127.0.0.1:8000/api/query/stream", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query }),
      });

      if (!response.ok || !response.body) {
        throw new Error("Failed to connect to the server.");
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        
        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split("\n\n");
        buffer = lines.pop() || "";

        for (const line of lines) {
          if (line.startsWith("data: ")) {
            const dataStr = line.replace("data: ", "").trim();
            if (dataStr === "[DONE]") {
              setIsLoading(false);
              break;
            }

            try {
              const data = JSON.parse(dataStr);
              
              if (data.type === "error") {
                setError(data.message);
                setIsLoading(false);
                return;
              }

              if (data.type === "progress") {
                setSteps((prev) => {
                  const newSteps = [...prev];
                  // Mark all previous as done
                  newSteps.forEach(s => s.status = "done");
                  // Add new step as loading
                  newSteps.push({ message: data.message, status: "loading" });
                  return newSteps;
                });
              }

              if (data.type === "result") {
                setSteps((prev) => {
                  const newSteps = [...prev];
                  newSteps.forEach(s => s.status = "done");
                  return newSteps;
                });
                setFinalResult(data.data);
                setIsLoading(false);
              }
            } catch (e) {
              console.error("Error parsing stream data:", e);
            }
          }
        }
      }
    } catch (err: any) {
      setError(err.message || "An unexpected error occurred.");
      setIsLoading(false);
    }
  };

  const getResultsArray = () => {
    if (!finalResult) return [];
    if (Array.isArray(finalResult.results)) {
      return finalResult.results;
    }
    if (finalResult.results?.sources) {
      return finalResult.results.sources;
    }
    return [];
  };

  const results = getResultsArray();

  return (
    <main className="min-h-screen relative selection:bg-purple-500/30">
      {/* Dynamic Background */}
      <div className="fixed inset-0 z-0">
        <div className="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] rounded-full bg-purple-600/10 blur-[120px]" />
        <div className="absolute bottom-[-10%] right-[-10%] w-[40%] h-[40%] rounded-full bg-blue-600/10 blur-[120px]" />
      </div>

      <div className="relative z-10 container mx-auto px-6 py-8 flex flex-col min-h-screen">
        <SearchBar 
          onSearch={handleSearch} 
          isLoading={isLoading} 
          centered={!hasSearched} 
        />

        <AnimatePresence mode="wait">
          {isLoading && !finalResult && (
            <motion.div key="progress" className="w-full">
              <ProgressIndicator steps={steps} />
            </motion.div>
          )}

          {error && (
            <motion.div 
              key="error"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className="w-full max-w-2xl mx-auto p-4 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 flex items-center gap-3"
            >
              <AlertTriangle className="w-5 h-5" />
              <p>{error}</p>
            </motion.div>
          )}

          {finalResult && !isLoading && (
            <motion.div
              key="results"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5 }}
              className="w-full pb-20"
            >
              <SummarySection
                planMessage={finalResult.plan_message}
                targetWebsites={finalResult.target_websites}
                summary={finalResult.summary}
                totalSourcesSearched={finalResult.total_sources_searched}
              />

              <div className="max-w-7xl mx-auto">
                <h3 className="text-xl font-semibold text-white mb-6 px-2">
                  Top Results
                </h3>
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                  {results.map((item: any, idx: number) => (
                    <ResultCard 
                      key={idx} 
                      item={item} 
                      intent={finalResult.intent} 
                      index={idx} 
                    />
                  ))}
                </div>
              </div>

              {/* Action Prompt / Call to Action */}
              {finalResult.action_prompt && (
                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.5 }}
                  className="max-w-4xl mx-auto mt-16 p-1 bg-gradient-to-r from-purple-500/30 to-blue-500/30 rounded-2xl"
                >
                  <div className="glass-panel p-8 rounded-xl flex flex-col md:flex-row items-center justify-between gap-6 text-center md:text-left">
                    <p className="text-xl font-medium text-white flex-1 leading-relaxed">
                      {finalResult.action_prompt}
                    </p>
                    {finalResult.action_url && (
                      <a
                        href={finalResult.action_url}
                        target="_blank"
                        rel="noreferrer"
                        className="flex items-center gap-2 px-8 py-4 bg-white text-black hover:bg-zinc-200 rounded-xl font-semibold transition-colors flex-shrink-0"
                      >
                        Take Action
                        <ArrowRight className="w-5 h-5" />
                      </a>
                    )}
                  </div>
                </motion.div>
              )}
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </main>
  );
}
