"use client";

import { FormEvent, useState } from "react";

type SearchBoxProps = {
  onSubmit: (prompt: string) => Promise<void>;
  isLoading: boolean;
};

const EXAMPLE_QUERIES = [
  "Find roofing companies in Dallas with 4+ rating",
  "Find dentists in Chicago with 20+ reviews",
  "Find coffee shops in Austin with websites",
  "Find med spas in Los Angeles",
];

export function SearchBox({ onSubmit, isLoading }: SearchBoxProps) {
  const [prompt, setPrompt] = useState(EXAMPLE_QUERIES[1]);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!prompt.trim()) {
      return;
    }
    await onSubmit(prompt.trim());
  };

  return (
    <section className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">
      <form onSubmit={handleSubmit} className="space-y-4">
        <label className="block text-sm font-medium text-gray-700">
          Describe the leads you want
        </label>
        <textarea
          className="min-h-28 w-full rounded-lg border border-gray-300 px-4 py-3 text-sm focus:border-blue-500 focus:outline-none"
          value={prompt}
          onChange={(event) => setPrompt(event.target.value)}
          placeholder="Find dentists in Chicago with 4.5+ rating and at least 20 reviews"
        />
        <button
          type="submit"
          disabled={isLoading}
          className="inline-flex items-center rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:bg-blue-300"
        >
          {isLoading ? "Searching..." : "Run Search"}
        </button>
      </form>

      <div className="mt-5">
        <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-gray-500">
          Example Queries
        </p>
        <div className="flex flex-wrap gap-2">
          {EXAMPLE_QUERIES.map((query) => (
            <button
              key={query}
              type="button"
              className="rounded-full border border-gray-300 px-3 py-1 text-xs text-gray-700 hover:bg-gray-50"
              onClick={() => setPrompt(query)}
            >
              {query}
            </button>
          ))}
        </div>
      </div>
    </section>
  );
}
