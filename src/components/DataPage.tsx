import { useEffect, useState } from "react";
import { Loader2, Upload } from "lucide-react";
import { apiFetch } from "../lib/utils";
import { Panel } from "./ui";

const KINDS = ["payments", "settlements", "invoices", "bank"] as const;

export function DataPage({
  onDone,
  runAction,
  onNavigate,
}: {
  onDone: () => void;
  runAction: (label: string, fn: () => Promise<unknown>) => Promise<void>;
  onNavigate: (page: string) => void;
}) {
  const [counts, setCounts] = useState<Record<string, number>>({});
  const [uploading, setUploading] = useState<Record<string, boolean>>({});

  const COLUMNS: Record<string, string[]> = {
    payments: ["transaction_id", "invoice_id", "customer_name", "amount", "payment_date", "payment_method", "status"],
    settlements: ["settlement_id", "transaction_id", "invoice_id", "customer_name", "amount", "fee_amount", "settlement_date", "bank_reference"],
    invoices: ["invoice_id", "transaction_id", "customer_name", "amount", "invoice_date", "due_date"],
    bank: ["bank_id", "transaction_id", "settlement_id", "bank_reference", "amount", "bank_date", "narration"],
  };

  const refreshCounts = () =>
    apiFetch<Record<string, number>>("/api/status")
      .then(setCounts)
      .catch(() => {});

  useEffect(() => {
    refreshCounts();
  }, []);

  async function upload(kind: string, file?: File) {
    if (!file) return;
    setUploading((u) => ({ ...u, [kind]: true }));
    const form = new FormData();
    form.append("file", file);
    try {
      await runAction(`${kind} uploaded & reconciled`, () =>
        apiFetch(`/api/upload/${kind}`, { method: "POST", body: form })
      );
      await refreshCounts();
      await onDone();
      onNavigate("Dashboard");
    } finally {
      setUploading((u) => ({ ...u, [kind]: false }));
    }
  }

  return (
    <div className="space-y-5">
      <p className="text-xs text-muted">Supported date formats: YYYY-MM-DD · DD-MM-YYYY · DD/MM/YYYY</p>
      <div className="grid gap-5 xl:grid-cols-2">
        {KINDS.map((kind) => (
          <Panel
            key={kind}
            title={`${kind[0].toUpperCase()}${kind.slice(1)} Data`}
            action={
              counts[kind] ? (
                <span className="inline-flex items-center gap-1 rounded-full bg-emerald-100 px-2 py-0.5 text-xs font-semibold text-emerald-700">
                  ✓ {counts[kind]} records
                </span>
              ) : (
                <span className="text-xs text-muted">Not uploaded</span>
              )
            }
          >
            <label
              className={`flex min-h-36 cursor-pointer flex-col items-center justify-center gap-3 rounded-lg border border-dashed p-6 text-center transition-colors shadow-sm ${
                uploading[kind]
                  ? "border-mint bg-emerald-50"
                  : "border-slate-300 bg-white hover:bg-slate-50"
              }`}
            >
              {uploading[kind] ? (
                <>
                  <Loader2 className="h-7 w-7 animate-spin text-mint" />
                  <span className="text-sm font-semibold text-mint">Uploading & reconciling…</span>
                  <span className="text-xs text-muted">Dashboard will update automatically</span>
                </>
              ) : (
                <>
                  <Upload className="h-6 w-6 text-muted" />
                  <span className="text-sm font-semibold text-ink">Upload {kind}.csv</span>
                  <span className="text-xs text-muted">Required columns:</span>
                  <span className="text-xs text-slate-500 font-mono leading-relaxed">
                    {COLUMNS[kind].join(", ")}
                  </span>
                </>
              )}
              <input
                type="file"
                accept=".csv"
                className="hidden"
                disabled={uploading[kind]}
                onChange={(e) => upload(kind, e.target.files?.[0])}
              />
            </label>
          </Panel>
        ))}
      </div>
    </div>
  );
}
