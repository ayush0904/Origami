"use client";

import { useMutation } from "@tanstack/react-query";
import { useState } from "react";

import { ParsedQuerySummary } from "../../components/ParsedQuerySummary";
import { ResultsTable } from "../../components/ResultsTable";
import { SearchBox } from "../../components/SearchBox";
import { createSearch, getSearchExportUrl } from "../../services/api";
import type { SearchRun } from "../../types/search";

export default function SearchPage() {
  const [searchRun, setSearchRun] = useState<SearchRun | null>(null);
  const [error, setError] = useState<string | null>(null);

  const searchMutation = useMutation({
    mutationFn: (prompt: string) => createSearch(prompt),
    onSuccess: (run) => {
      setSearchRun(run);
      setError(null);
    },
    onError: () => {
      setError("Something went wrong while running the search.");
    },
  });

  return (
    <main className="mx-auto max-w-6xl space-y-6 px-4 py-10">
      <header className="space-y-1">
        <h1 className="text-2xl font-bold text-gray-900">AI Local Business Finder</h1>
        <p className="text-sm text-gray-600">
          Describe leads in plain English and get spreadsheet-ready results.
        </p>
      </header>

      <SearchBox
        onSubmit={async (prompt) => {
          await searchMutation.mutateAsync(prompt);
        }}
        isLoading={searchMutation.isPending}
      />

      {error && (
        <section className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
          {error}
        </section>
      )}

      <div className="flex items-center justify-between">
        <ParsedQuerySummary parsedQuery={searchRun?.parsed_query_json ?? null} />
        {searchRun && (
          <a
            href={getSearchExportUrl(searchRun.id)}
            className="ml-4 inline-flex h-fit rounded-lg bg-gray-900 px-4 py-2 text-sm font-semibold text-white hover:bg-black"
          >
            Export CSV
          </a>
        )}
      </div>

      <ResultsTable
        results={searchRun?.results ?? []}
        isLoading={searchMutation.isPending}
      />
    </main>
  );
}
