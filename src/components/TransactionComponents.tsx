import { Filter, Search } from "lucide-react";
import { Badge } from "./ui";
import { inr, statusTone } from "../lib/utils";
import type { Transaction } from "../lib/types";

export function Filters({
  search,
  setSearch,
  statusFilter,
  setStatusFilter,
  transactions,
}: {
  search: string;
  setSearch: (v: string) => void;
  statusFilter: string;
  setStatusFilter: (v: string) => void;
  transactions: Transaction[];
}) {
  const statuses = Array.from(new Set(transactions.map((t) => t.status)));
  return (
    <div className="flex flex-wrap gap-2">
      <label className="relative">
        <Search className="pointer-events-none absolute left-2.5 top-2.5 h-4 w-4 text-muted" />
        <input
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Search…"
          className="w-52 rounded-md border border-line bg-white py-2 pl-8 pr-3 text-sm text-ink placeholder-slate-400 focus:border-mint focus:outline-none focus:ring-1 focus:ring-mint"
        />
      </label>
      <label className="relative">
        <Filter className="pointer-events-none absolute left-2.5 top-2.5 h-4 w-4 text-muted" />
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="w-52 rounded-md border border-line bg-white py-2 pl-8 pr-3 text-sm text-ink focus:border-mint focus:outline-none focus:ring-1 focus:ring-mint"
        >
          <option value="">All statuses</option>
          {statuses.map((s) => (
            <option key={s as string} value={s as string}>
              {String(s).replaceAll("_", " ")}
            </option>
          ))}
        </select>
      </label>
    </div>
  );
}

export function TransactionsTable({
  rows,
  onSelect,
}: {
  rows: Transaction[];
  onSelect: (tx: Transaction) => void;
}) {
  if (!rows.length)
    return (
      <div className="flex flex-col items-center justify-center py-16 text-center">
        <p className="text-2xl">🔍</p>
        <p className="mt-2 text-sm font-medium text-ink">No transactions found</p>
        <p className="text-xs text-muted">Load demo data or upload CSV files to begin</p>
      </div>
    );
  return (
    <div className="table-scroll overflow-x-auto">
      <table className="min-w-full divide-y divide-line text-sm">
        <thead className="bg-slate-50 text-left text-xs uppercase text-muted">
          <tr>
            {["Transaction", "Customer", "Status", "Amount", "Difference", "Confidence", "Match Type", "Auto"].map(
              (h) => (
                <th
                  key={h}
                  className="px-3 py-3 text-left text-xs font-semibold uppercase tracking-wider text-muted"
                >
                  {h}
                </th>
              )
            )}
          </tr>
        </thead>
        <tbody className="divide-y divide-line bg-white">
          {rows.map((row) => (
            <tr
              key={`${row.id}-${row.transaction_id}`}
              onClick={() => onSelect(row)}
              className="group cursor-pointer transition hover:bg-slate-50"
            >
              <td className="px-3 py-3 font-mono text-xs font-semibold text-mint">{row.transaction_id}</td>
              <td className="px-3 py-3 text-ink">{row.customer_name || "—"}</td>
              <td className="px-3 py-3">
                <Badge tone={statusTone(row.status) as any}>{row.status_label}</Badge>
              </td>
              <td className="px-3 py-3 text-ink">{inr(row.expected_amount || row.actual_amount)}</td>
              <td
                className={`px-3 py-3 font-medium ${
                  row.difference !== 0 ? "text-rose-700" : "text-emerald-700"
                }`}
              >
                {inr(row.difference)}
              </td>
              <td className="px-3 py-3">
                <div className="flex items-center gap-2">
                  <div className="h-1.5 w-16 rounded-full bg-slate-100">
                    <div
                      className="h-1.5 rounded-full transition-all"
                      style={{
                        width: `${row.confidence}%`,
                        background:
                          row.confidence >= 90
                            ? "#0f766e"
                            : row.confidence >= 70
                            ? "#b45309"
                            : "#be123c",
                      }}
                    />
                  </div>
                  <span className="text-xs text-muted">{row.confidence}%</span>
                </div>
              </td>
              <td className="px-3 py-3 text-xs text-muted">{row.match_type}</td>
              <td className="px-3 py-3">
                <span
                  className={`text-xs font-semibold ${
                    row.auto_reconciled ? "text-emerald-700" : "text-muted"
                  }`}
                >
                  {row.auto_reconciled ? "✓ Auto" : "Manual"}
                </span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
