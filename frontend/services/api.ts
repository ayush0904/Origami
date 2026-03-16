import axios from "axios";

import type { SearchRun } from "../types/search";

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api";

const client = axios.create({
  baseURL: API_BASE_URL,
});

export async function createSearch(prompt: string): Promise<SearchRun> {
  const response = await client.post<SearchRun>("/search", { prompt });
  return response.data;
}

export async function getSearch(searchId: number): Promise<SearchRun> {
  const response = await client.get<SearchRun>(`/search/${searchId}`);
  return response.data;
}

export function getSearchExportUrl(searchId: number): string {
  return `${API_BASE_URL}/search/${searchId}/export`;
}
