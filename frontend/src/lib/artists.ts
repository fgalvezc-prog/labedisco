export interface Artist {
  id: string;
  name: string;
  type: string | null;
  country: string | null;
  begin_date: string | null;
  end_date: string | null;
  disambiguation: string | null;
  score: number | null;
}

export interface Matches {
  query: string;
  total: number;
  results: Artist[];
}

export class SearchError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
  }
}
export type SearchReport = Matches & { cache: string | null; ms: number };

export async function searchArtists(
  query: string,
  limit: number,
): Promise<SearchReport> {
  const start = performance.now();
  const base = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";
  const params = new URLSearchParams({ q: query.trim(), limit: String(limit) });
  const res = await fetch(base + "/api/v1/artists/search?" + params, {
    cache: "no-store",
    signal: AbortSignal.timeout(65000),
  });
  if (!res.ok) {
    throw new SearchError(
      res.status,
      res.status === 503
        ? "MusicBrainz está ocupado. Intenta de nuevo en unos segundos."
        : res.status === 422
          ? "Revisa el nombre y el límite de resultados."
          : "No se pudo completar la búsqueda (HTTP " + res.status + ").",
    );
  }
  const data = await res.json();
  if (!Array.isArray(data?.results))
    throw new Error("Respuesta inesperada de la API.");
  return {
    ...data,
    cache: res.headers.get("X-Cache"),
    ms: Math.round(performance.now() - start),
  };
}
