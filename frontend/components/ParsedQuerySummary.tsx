import type { ParsedQuery } from "../types/search";

type ParsedQuerySummaryProps = {
  parsedQuery: ParsedQuery | null;
};

export function ParsedQuerySummary({ parsedQuery }: ParsedQuerySummaryProps) {
  if (!parsedQuery) {
    return (
      <section className="rounded-xl border border-dashed border-gray-300 bg-white p-6">
        <p className="text-sm text-gray-500">
          Parsed query summary will appear after a search.
        </p>
      </section>
    );
  }

  return (
    <section className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">
      <h2 className="mb-4 text-base font-semibold text-gray-900">Parsed Query</h2>
      <dl className="grid grid-cols-1 gap-3 text-sm text-gray-700 sm:grid-cols-2">
        <div>
          <dt className="font-medium text-gray-500">Industry</dt>
          <dd>{parsedQuery.industry ?? "Not specified"}</dd>
        </div>
        <div>
          <dt className="font-medium text-gray-500">City</dt>
          <dd>{parsedQuery.location.city ?? "Not specified"}</dd>
        </div>
        <div>
          <dt className="font-medium text-gray-500">State</dt>
          <dd>{parsedQuery.location.state ?? "Not specified"}</dd>
        </div>
        <div>
          <dt className="font-medium text-gray-500">Min Rating</dt>
          <dd>{parsedQuery.filters.min_rating ?? "Not specified"}</dd>
        </div>
        <div>
          <dt className="font-medium text-gray-500">Min Reviews</dt>
          <dd>{parsedQuery.filters.min_reviews ?? "Not specified"}</dd>
        </div>
        <div>
          <dt className="font-medium text-gray-500">Limit</dt>
          <dd>{parsedQuery.limit}</dd>
        </div>
      </dl>
    </section>
  );
}
