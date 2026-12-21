import type { Artist } from "@/lib/artists";

export default function ArtistCard({ artist: a }: { artist: Artist }) {
  const kind = a.type === "Group" ? "Grupo" : a.type === "Person" ? "Solista" : a.type;
  const years = [a.begin_date, a.end_date].filter(Boolean).join(" — ");
  return (
    <li>
      <a href={"https://musicbrainz.org/artist/" + encodeURIComponent(a.id)}
         target="_blank" rel="noopener noreferrer">
        <span className="ld-disc" aria-hidden="true" />
        <div>
          <strong>{a.name}</strong>
          <p>{[kind, a.country, years && (!a.begin_date ? "Hasta " : "") + years].filter(Boolean).join(" · ")}</p>
          {a.disambiguation && <p>{a.disambiguation}</p>}
        </div>
        {a.score !== null && <small>Relevancia<br />{a.score}/100</small>}
        <span aria-hidden="true">↗</span>
        <span className="sr-only">Abrir en MusicBrainz en otra pestaña</span>
      </a>
    </li>
  );
}
