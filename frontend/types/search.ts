export type ParsedQuery = {
  entity_type: string;
  industry: string | null;
  location: {
    city: string | null;
    state: string | null;
    country: string | null;
  };
  filters: {
    min_rating: number | null;
    min_reviews: number | null;
  };
  limit: number;
};

export type SearchResult = {
  id: number;
  source: string;
  source_id: string;
  name: string;
  category: string;
  website: string;
  phone: string;
  address: string;
  city: string;
  state: string;
  country: string;
  postal_code: string;
  rating: number | null;
  review_count: number | null;
  source_url: string;
  metadata_json: Record<string, unknown>;
  created_at: string;
};

export type SearchRun = {
  id: number;
  raw_prompt: string;
  parsed_query_json: ParsedQuery;
  status: "pending" | "completed" | "failed";
  created_at: string;
  results: SearchResult[];
};
