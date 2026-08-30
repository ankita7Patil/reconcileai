import { useEffect, useState } from "react";
import { Download, XCircle } from "lucide-react";
import { API } from "../lib/utils";

type Tone = "emerald" | "amber" | "rose" | "blue" | "slate" | "purple" | "green";
const badgeStyles: Record<Tone, string> = {
  emerald: "bg-emerald-50 text-emerald-700 ring-1 ring-emerald-200",
  green:   "bg-emerald-50 text-emerald-700 ring-1 ring-emerald-200",
  amber:   "bg-amber-50 text-amber-700 ring-1 ring-amber-200",
  rose:    "bg-rose-50 text-rose-700 ring-1 ring-rose-200",
  blue:    "bg-blue-50 text-blue-700 ring-1 ring-blue-200",
  slate:   "bg-slate-100 text-slate-700 ring-1 ring-slate-200",
  purple:  "bg-purple-50 text-purple-700 ring-1 ring-purple-200",
};

export function Badge({ children, tone = "slate" }: { children: string; tone?: Tone }) {
  return (
    <span className={`inline-flex items-center rounded-md px-2 py-0.5 text-xs font-semibold ${badgeStyles[tone]}`}>
      {children}
    </span>
  );
}

function useCounter(target: number) {
  const [val, setVal] = useState(0);
  useEffect(() => {
    if (!target) { setVal(0); return; }
    let cur = 0;
    const step = target / 50;
    const t = setInterval(() => {
      cur = Math.min(cur + step, target);
      setVal(Math.round(cur));
      if (cur >= target) clearInterval(t);
    }, 16);
    return () => clearInterval(t);
  }, [target]);
  return val;
}

export function Metric({
  title, value, rawValue, icon: Icon, accent, tone = "text-ink", sub,
}: {
  title: string; value?: string; rawValue?: number;
  icon: React.ComponentType<{ className?: string; style?: React.CSSProperties }>; accent?: string; tone?: string; sub?: string;
}) {
  const animated = useCounter(rawValue ?? 0);
  return (
    <div className="rounded-xl border border-line bg-panel p-5 shadow-sm">
      <div className="flex items-start justify-between">
        <p className="text-sm font-medium text-muted">{title}</p>
        <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-slate-50 border border-line">
          <Icon className={`h-4 w-4 ${tone}`} style={accent ? { color: accent } : undefined} />
        </div>
      </div>
      <p className="mt-3 text-2xl font-bold text-ink">{value ?? animated.toLocaleString()}</p>
      {sub && <p className="mt-1 text-xs text-muted">{sub}</p>}
    </div>
  );
}

export function Panel({
  title, children, action, noPad = false,
}: {
  title: string; children: React.ReactNode; action?: React.ReactNode; noPad?: boolean;
}) {
  return (
    <section className="rounded-xl border border-line bg-panel shadow-sm">
      <div className="flex items-center justify-between border-b border-line px-5 py-3.5">
        <h2 className="text-sm font-semibold text-ink">{title}</h2>
        {action}
      </div>
      <div className={noPad ? "" : "p-5"}>{children}</div>
    </section>
  );
}

export function Drawer({ title, onClose, children }: { title: string; onClose: () => void; children: React.ReactNode }) {
  useEffect(() => {
    const fn = (e: KeyboardEvent) => e.key === "Escape" && onClose();
    window.addEventListener("keydown", fn);
    return () => window.removeEventListener("keydown", fn);
  }, [onClose]);
  return (
    <div className="fixed inset-0 z-50 flex animate-fade-in">
      <div className="absolute inset-0 bg-slate-950/35 backdrop-blur-sm" onClick={onClose} />
      <div className="relative ml-auto flex h-full w-full max-w-3xl flex-col border-l border-line bg-panel shadow-soft">
        <div className="flex items-center justify-between border-b border-line px-6 py-4">
          <h2 className="text-base font-semibold text-ink">{title}</h2>
          <button onClick={onClose} className="rounded-lg border border-line p-1.5 text-muted hover:bg-slate-50 hover:text-ink transition">
            <XCircle className="h-4 w-4" />
          </button>
        </div>
        <div className="flex-1 overflow-auto p-6 space-y-5">{children}</div>
      </div>
    </div>
  );
}

export function KVRow({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex items-start justify-between gap-4 border-b border-line py-2.5 last:border-0">
      <dt className="min-w-[130px] text-sm text-muted capitalize">{label.replaceAll("_"," ")}</dt>
      <dd className="text-right text-sm font-medium text-ink break-all">{value}</dd>
    </div>
  );
}

export function RecordCard({ title, data }: { title: string; data: Record<string, unknown> | null }) {
  return (
    <div className="rounded-lg border border-line bg-slate-50/50 p-4">
      <p className="mb-3 text-xs font-semibold uppercase tracking-wider text-muted">{title}</p>
      {data ? (
        <dl>{Object.entries(data).filter(([k]) => !["id","created_at"].includes(k)).map(([k,v]) =>
          <KVRow key={k} label={k} value={String(v)} />
        )}</dl>
      ) : (
        <p className="text-sm text-muted">No related record found.</p>
      )}
    </div>
  );
}

export function ExportLink({ path, label }: { path: string; label: string }) {
  return (
    <a href={`${API}${path}`} className="inline-flex items-center gap-2 rounded-lg border border-line bg-white px-3 py-2 text-sm font-medium text-ink transition hover:bg-slate-50">
      <Download className="h-4 w-4 text-mint" />{label}
    </a>
  );
}
