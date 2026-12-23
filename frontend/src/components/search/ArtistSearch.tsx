"use client";

import RotaryKnob from "@/components/ui/RotaryKnob";
import { useRef, useState } from "react";
import { searchArtists, SearchError, type SearchReport } from "@/lib/artists";
import ArtistCard from "@/components/artists/ArtistCard";

export default function ArtistSearch({
  initialOnline,
}: {
  initialOnline: boolean;
}) {
  const [q, setQ] = useState("");
  const [limit, setLimit] = useState(5);
  const [busy, setBusy] = useState(false);
  const [data, setData] = useState<SearchReport | null>(null);
  const [error, setError] = useState("");
  const [signal, setSignal] = useState(
    initialOnline ? "API en línea" : "API sin conexión",
  );

  const panel = useRef<HTMLElement>(null);
  async function run(name: string) {
    if (busy || !name.trim()) return;
    setQ(name.trim());
    setBusy(true);
    if (window.matchMedia("(max-width: 600px)").matches) {
      if (document.activeElement instanceof HTMLInputElement)
        document.activeElement.blur();
      requestAnimationFrame(() =>
        panel.current?.scrollIntoView({
          block: "start",
          behavior: window.matchMedia("(prefers-reduced-motion: reduce)")
            .matches
            ? "instant"
            : "smooth",
        }),
      );
    }
    setData(null);
    setError("");
    try {
      setData(await searchArtists(name, limit));
      setSignal("API en línea");
    } catch (err) {
      setSignal(
        err instanceof TypeError
          ? "API sin conexión"
          : err instanceof SearchError && err.status === 503
            ? "Servicio ocupado"
            : err instanceof SearchError && err.status === 422
              ? "API en línea"
              : "Consulta fallida",
      );
      setError(
        err instanceof TypeError
          ? "No se pudo conectar con FastAPI. Comprueba el puerto 8000 y CORS."
          : err instanceof DOMException
            ? "La consulta tardó demasiado. Intenta otra vez."
            : err instanceof Error
              ? err.message
              : "Error de búsqueda.",
      );
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="ld-room" lang="es">
      <div className="ld-unit">
        <i className="ld-screws" aria-hidden="true" />
        <header>
          <h1>labedisco</h1>
          <small>Explorador de artistas</small>
          <small
            className="ld-status"
            role="status"
            data-mode={
              busy
                ? "busy"
                : signal === "API sin conexión"
                  ? "down"
                  : signal === "API en línea"
                    ? "ok"
                    : "warn"
            }
          >
            {busy ? "Consultando" : signal}
          </small>
        </header>
        <div className="ld-grid">
          <div className="ld-left">
            <form
              onSubmit={(e) => {
                e.preventDefault();
                void run(q);
              }}
            >
              <div className="ld-glass">
                <label htmlFor="artist">Nombre del artista</label>
                <input
                  id="artist"
                  placeholder="Ej. Los Prisioneros"
                  autoComplete="off"
                  maxLength={100}
                  required
                  value={q}
                  readOnly={busy}
                  onChange={(e) => setQ(e.target.value)}
                />
                <div className="ld-scale" aria-hidden="true" />
              </div>
              <div className="ld-controls">
                <RotaryKnob value={limit} change={setLimit} disabled={busy} />
                <div>
                  <small>Resultados</small>
                  <output>{String(limit).padStart(2, "0")}</output>
                  <small>Máx. 25</small>
                </div>
                <button className="ld-go" disabled={!q.trim() || busy}>
                  {busy ? "Buscando…" : "Buscar"}
                </button>
              </div>
            </form>
            <small>Búsquedas rápidas</small>
            <div className="ld-presets">
              {["Queen", "Los Prisioneros", "José José", "AC/DC"].map(
                (name, i) => (
                  <button
                    key={name}
                    disabled={busy}
                    data-on={data?.query === name}
                    onClick={() => run(name)}
                  >
                    <span>0{i + 1}</span>
                    {name}
                  </button>
                ),
              )}
            </div>
          </div>
          <section ref={panel} aria-label="Resultados" aria-busy={busy}>
            <div className="ld-readout">
              <span>
                {data?.cache === "HIT"
                  ? "Caché · HIT"
                  : data?.cache === "MISS"
                    ? "MusicBrainz · MISS"
                    : "Caché · —"}
              </span>
              <span title="Tiempo de respuesta medido en el navegador">
                {data ? data.ms || "<1" : "—"} ms
              </span>
            </div>
            <div className="ld-head">
              <h2>Resultados</h2>
              <small role="status">
                {busy
                  ? "Buscando…"
                  : data
                    ? data.results.length + " de " + data.total
                    : error
                      ? "Error"
                      : "En espera"}
              </small>
            </div>
            {!data?.results.length ? (
              <div className="ld-empty">
                <div aria-hidden="true" className="ld-record" />
                <strong>
                  {busy
                    ? "Consultando MusicBrainz…"
                    : error
                      ? "Búsqueda interrumpida"
                      : data
                        ? "Sin coincidencias"
                        : "¿A quién quieres explorar?"}
                </strong>
                <p role="alert">
                  {error ||
                    (data
                      ? "Prueba otra variante de «" + data.query + "»."
                      : busy
                        ? "Esperando respuesta…"
                        : "Escribe un nombre o elige una búsqueda rápida.")}
                </p>
              </div>
            ) : (
              <ul tabIndex={0} aria-label={"Resultados para " + data.query}>
                {data.results.map((a, i) => (
                  <ArtistCard key={a.id} artist={a} index={i} />
                ))}
              </ul>
            )}
          </section>
        </div>
        <footer>
          <span>LD–01 · Stereo</span>
          <i aria-hidden="true" />
          <span>Datos de MusicBrainz</span>
        </footer>
      </div>
    </main>
  );
}
