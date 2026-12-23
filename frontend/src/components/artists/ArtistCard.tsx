import type { Artist } from "@/lib/artists";
const regions = new Intl.DisplayNames(["es"], { type: "region" });
const kinds: Record<string, string> = {
  Group: "Grupo",
  Person: "Persona",
  Orchestra: "Orquesta",
  Choir: "Coro",
  Character: "Personaje",
  Other: "Otro",
};
function date(s: string) {
  if (!/^\d{4}-\d\d(-\d\d)?$/.test(s)) return s;
  return new Intl.DateTimeFormat("es-CL", {
    year: "numeric",
    month: "long",
    day: s.length === 10 ? "numeric" : undefined,
    timeZone: "UTC",
  }).format(new Date(s));
}
export default function ArtistCard({
  artist: a,
  index,
}: {
  artist: Artist;
  index: number;
}) {
  const person = a.type === "Person";
  const region =
    a.country && /^[A-Z]{2}$/.test(a.country)
      ? regions.of(a.country)
      : a.country;
  return (
    <li>
      <a
        href={"https://musicbrainz.org/artist/" + encodeURIComponent(a.id)}
        target="_blank"
        rel="noopener noreferrer"
        title="Abrir ficha en MusicBrainz"
      >
        <span className="ld-disc" aria-hidden="true">
          {String(index + 1).padStart(2, "0")}
        </span>
        <div>
          <strong>{a.name}</strong>
          <p>
            {[a.type && (kinds[a.type] ?? a.type), region]
              .filter(Boolean)
              .join(" · ")}
          </p>
          {a.begin_date && (
            <p>
              {person
                ? "Nacimiento"
                : a.type === "Group"
                  ? "Formación"
                  : "Inicio"}
              : {date(a.begin_date)}
            </p>
          )}
          {a.end_date && (
            <p>
              {person ? "Fallecimiento" : "Fin"}: {date(a.end_date)}
            </p>
          )}
          {a.disambiguation && <p className="ld-note">{a.disambiguation}</p>}
        </div>
        {a.score != null && (
          <small>
            Coincidencia · {a.score}
            <b aria-hidden="true">
              <i style={{ width: a.score + "%" }} />
            </b>
          </small>
        )}
        <span aria-hidden="true">↗</span>
        <span className="sr-only">Abrir en MusicBrainz en otra pestaña</span>
      </a>
    </li>
  );
}
