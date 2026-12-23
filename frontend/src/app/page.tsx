import { getApiHealth } from "@/lib/api";
import ArtistSearch from "@/components/search/ArtistSearch";
import "@/styles/receiver.css";

export default async function Home() {
  const online = await getApiHealth().then(h => h.status === "healthy").catch(() => false);
  return <ArtistSearch initialOnline={online} />;
}
