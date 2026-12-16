
import { getApiHealth } from "@/lib/api";

export default async function Home() {
  let isOnline = false;

  try {
    const health = await getApiHealth();
    isOnline = health.status === "healthy";
  } catch {
    isOnline = false;
  }

  return (
    <main className="flex min-h-screen items-center justify-center bg-[#171B1F] p-6">
      <section
        className="w-full max-w-2xl rounded-xl border border-[#626B73] p-8 shadow-2xl"
        style={{
          background:
            "linear-gradient(145deg, #454D54, #24292E)",
        }}
      >
        <header className="mb-8 flex items-center justify-between gap-4">
          <div>
            <h1 className="text-3xl font-bold tracking-widest text-[#D8DDE1]">
              LABEDISCO
            </h1>
            <p className="mt-1 text-xs uppercase tracking-widest text-[#B8BEC4]">
              Music Discovery System
            </p>
          </div>

          <div
            className={`h-3 w-3 rounded-full ${isOnline
                ? "bg-emerald-400 shadow-[0_0_12px_#34d399]"
                : "bg-red-500 shadow-[0_0_12px_#ef4444]"
              }`}
          />
        </header>

        <div className="rounded-md border-2 border-[#101815] bg-[#091D18] p-6 font-mono shadow-inner">
          <p className="text-xs tracking-widest text-[#6AAB99]">
            SYSTEM DIAGNOSTICS
          </p>

          <p className="mt-4 text-lg text-[#8CD3BF]">
            FRONTEND ........ READY
          </p>

          <p className="text-lg text-[#8CD3BF]">
            BACKEND ......... {isOnline ? "ONLINE" : "OFFLINE"}
          </p>

          <p className="mt-4 text-xs text-[#6AAB99]">
            LABEDISCO OS v0.1.0
          </p>
        </div>

        <footer className="mt-8 flex justify-between text-xs text-[#B8BEC4]">
          <span>HIGH FIDELITY MUSIC EXPLORATION</span>
          <span>EST. 2026</span>
        </footer>
      </section>
    </main>
  );
}
