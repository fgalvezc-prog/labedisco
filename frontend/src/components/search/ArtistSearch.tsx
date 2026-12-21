"use client";

import { useState } from "react";
import { searchArtists, type Matches } from "@/lib/artists";
import ArtistCard from "@/components/artists/ArtistCard";

export default function ArtistSearch({initialOnline}: {initialOnline: boolean}) {
  const [q, setQ] = useState("");
  const [limit, setLimit] = useState(5);
  const [busy, setBusy] = useState(false);
  const [data, setData] = useState<Matches | null>(null);
  const [error, setError] = useState("");
  const [signal, setSignal] = useState(initialOnline ? "API en línea" : "API sin conexión");

  async function run(name: string) {
    if (busy || !name.trim()) return;
    setQ(name.trim());
    setBusy(true);
    setData(null);
    setError("");
    try {
      setData(await searchArtists(name, limit));
      setSignal("API en línea");
    } catch (err) {
      setSignal("Revisar conexión");
      setError(err instanceof TypeError ? "No se pudo conectar con FastAPI. Comprueba el puerto 8000 y CORS."
        : err instanceof DOMException ? "La consulta tardó demasiado. Intenta otra vez."
        : err instanceof Error ? err.message : "Error de búsqueda.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main lang="es" className="ld-room">
      <div className="ld-unit">
        <header>
          <div><h1>labedisco</h1><small>Explorador de artistas</small></div>
          <small className="ld-status" data-ok={signal === "API en línea"}>{busy ? "Consultando" : signal}</small>
        </header>
        <form onSubmit={e => { e.preventDefault(); void run(q); }}>
          <div className="ld-glass">
            <label htmlFor="artist">Nombre del artista</label>
            <input id="artist" value={q} onChange={e => setQ(e.target.value)}
              placeholder="Ej. Los Prisioneros" maxLength={100} required readOnly={busy} />
            <div className="ld-scale" aria-hidden="true" />
          </div>
          <div className="ld-controls">
            <label htmlFor="count">Máximo de resultados · {limit}</label>
            <div className="ld-dial">
              <i style={{transform:"rotate(" + ((limit-13)*10) + "deg)"}} />
              <input type="range" min="1" max="25" id="count" value={limit} disabled={busy}
                onChange={e => setLimit(Number(e.target.value))}/>
            </div>
            <button disabled={!q.trim() || busy}>{busy ? "Buscando…" : "Buscar"}</button>
          </div>
        </form>
        <div className="ld-presets">
          {["Queen","Los Prisioneros","José José","AC/DC"].map(name =>
            <button key={name} disabled={busy} onClick={() => run(name)}>{name}</button>)}
        </div>
        <section aria-label="Resultados">
          <p role="status">{busy ? "Consultando MusicBrainz…" : error || (data ?
            data.results.length ? data.query + " · Mostrando " + data.results.length + " de " + data.total
            : "Sin resultados para «" + data.query + "»."
            : "Escribe un nombre o elige una búsqueda rápida.")}</p>
          <ul>{data?.results.map(a => <ArtistCard key={a.id} artist={a}/>)}</ul>
        </section>
        <footer>LD–01 · STEREO <span>Datos de MusicBrainz</span></footer>
      </div>
    </main>
  );
}
