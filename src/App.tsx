import {
  AlertTriangle,
  Banknote,
  Bot,
  CheckCircle2,
  Clock,
  Database,
  Download,
  FileText,
  Filter,
  Gauge,
  LayoutDashboard,
  ListChecks,
  Loader2,
  RefreshCw,
  Search,
  Settings,
  ShieldCheck,
  Upload,
  XCircle
} from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis
} from "recharts";
import { Badge, Metric, Panel, Drawer, ExportLink } from "./components/ui";
import { Filters, TransactionsTable } from "./components/TransactionComponents";
import { DataPage } from "./components/DataPage";

const API = import.meta.env.VITE_API_BASE || "http://127.0.0.1:8000";

type Dashboard = {
  summary: Record<string, number>;
  status_distribution: { name: string; value: number }[];
  exception_categories: { name: string; value: number }[];
  confidence_distribution: { name: string; value: number }[];
  daily_trend: { date: string; transactions: number; matched: number; amount: number; match_rate: number }[];
};

type Transaction = {
  id: number;
  transaction_id: string;
  invoice_id?: string;
  customer_name?: string;
  payment_method?: string;
  status: string;
  status_label: string;
  match_type: string;
  confidence: number;
  expected_amount: number;
  actual_amount: number;
  difference: number;
  evidence: string;
  explanation: string;
  auto_reconciled: boolean;
};

type ExceptionRow = {
  id: number;
  transaction_id: string;
  exception_type: string;
  severity: string;
  confidence: number;
  expected_amount: number;
  actual_amount: number;
  difference: number;
  evidence: string;
  recommended_action: string;
  human_review_required: boolean;
  review_status: string;
};

type Audit = {
  id: number;
  timestamp: string;
  actor: string;
  action: string;
  entity_type: string;
  entity_id: string;
  details: string;
};

const nav = [
  ["Dashboard", LayoutDashboard],
  ["Reconciliation", ListChecks],
  ["Exceptions", AlertTriangle],
  ["Transactions", Banknote],
  ["AI Controller", Bot],
  ["Audit Trail", FileText],
  ["Data", Database],
  ["Settings", Settings]
] as const;

const colors = ["#0f766e", "#2563eb", "#b45309", "#be123c", "#7c3aed", "#475467", "#16a34a"];

function inr(value = 0) {
  return new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 }).format(value);
}

async function api<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API}${path}`, options);
  if (!response.ok) {
    const body = await response.json().catch(() => ({ detail: response.statusText }));
    throw new Error(body.detail || "Request failed");
  }
  return response.json();
}

function statusTone(status: string): "green" | "rose" | "amber" | "slate" {
  if (status.includes("matched")) return "green";
  if (status.includes("missing") || status.includes("mismatch") || status.includes("duplicate")) return "rose";
  if (status.includes("delayed") || status.includes("multiple") || status.includes("partial")) return "amber";
  return "slate";
}

export default function App() {
  const [page, setPage] = useState<(typeof nav)[number][0]>("Dashboard");
  const [dashboard, setDashboard] = useState<Dashboard | null>(null);
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [exceptions, setExceptions] = useState<ExceptionRow[]>([]);
  const [audit, setAudit] = useState<Audit[]>([]);
  const [dbStatus, setDbStatus] = useState<Record<string, number>>({});
  const [selectedTx, setSelectedTx] = useState<any>(null);
  const [selectedException, setSelectedException] = useState<ExceptionRow | null>(null);
  const [loading, setLoading] = useState(false);
  const [toast, setToast] = useState("");
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [chatHistory, setChatHistory] = useState<{ role: "user" | "assistant"; content: string }[]>([
    {
      role: "assistant",
      content: "Hello! I am your ReconcileAI Assistant. I have full read access to the reconciliation database. Ask me anything about match rate, unresolved exceptions, payment methods, or specific transaction IDs."
    }
  ]);
  const [chatInput, setChatInput] = useState("");
  const [showWipeConfirm, setShowWipeConfirm] = useState(false);

  async function askAssistant(q: string) {
    if (!q.trim()) return;
    const userMsg = { role: "user" as const, content: q };
    setChatHistory((h) => [...h, userMsg]);
    setChatInput("");
    setLoading(true);
    try {
      const res = await api<{ answer: string }>("/api/assistant", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: q, history: chatHistory.concat(userMsg) })
      });
      setChatHistory((h) => [...h, { role: "assistant", content: res.answer }]);
    } catch (error: any) {
      setChatHistory((h) => [...h, { role: "assistant", content: `Error: ${error.message}` }]);
    } finally {
      setLoading(false);
    }
  }

  async function clearDatabase() {
    await runAction("All database records cleared", () => api("/api/clear", { method: "POST" }));
    setChatHistory([
      {
        role: "assistant",
        content: "Database has been wiped. Let me know when you import new data!"
      }
    ]);
  }

  async function refresh() {
    const [dash, txs, exs, logs, status] = await Promise.all([
      api<Dashboard>("/api/dashboard"),
      api<Transaction[]>("/api/transactions"),
      api<ExceptionRow[]>("/api/exceptions"),
      api<Audit[]>("/api/audit-log"),
      api<Record<string, number>>("/api/status"),
    ]);
    setDashboard(dash);
    setTransactions(txs);
    setExceptions(exs);
    setAudit(logs);
    setDbStatus(status);
  }

  async function runAction(label: string, fn: () => Promise<unknown>) {
    setLoading(true);
    setToast("");
    try {
      await fn();
      await refresh();
      setToast(label);
    } catch (error) {
      setToast(error instanceof Error ? error.message : "Operation failed");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    refresh().catch(() => setToast("Backend not reachable. Start FastAPI on port 8000."));
  }, []);

  const filteredTransactions = useMemo(() => {
    return transactions.filter((item) => {
      const haystack = `${item.transaction_id} ${item.invoice_id || ""} ${item.customer_name || ""}`.toLowerCase();
      const searchOk = !search || haystack.includes(search.toLowerCase());
      const statusOk = !statusFilter || item.status === statusFilter;
      return searchOk && statusOk;
    });
  }, [transactions, search, statusFilter]);

  const summary = dashboard?.summary || {};

  return (
    <div className="min-h-screen bg-[#f6f7f9]">
      <aside className="fixed inset-y-0 left-0 hidden w-64 border-r border-line bg-white px-4 py-5 lg:block">
        <div className="flex items-center gap-3 px-2">
          <div className="grid h-10 w-10 place-items-center rounded-lg bg-mint text-white">
            <ShieldCheck className="h-5 w-5" />
          </div>
          <div>
            <h1 className="text-lg font-semibold text-ink">ReconcileAI</h1>
            <p className="text-xs text-muted">Finance Controller</p>
          </div>
        </div>
        <nav className="mt-8 space-y-1">
          {nav.map(([item, Icon]) => (
            <button
              key={item}
              onClick={() => setPage(item)}
              className={`flex w-full items-center gap-3 rounded-md px-3 py-2.5 text-left text-sm font-medium transition ${
                page === item ? "bg-slate-900 text-white" : "text-slate-700 hover:bg-slate-100"
              }`}
            >
              <Icon className="h-4 w-4" />
              {item}
            </button>
          ))}
        </nav>
      </aside>

      <main className="lg:pl-64">
        <header className="sticky top-0 z-10 border-b border-line bg-white/95 px-5 py-4 backdrop-blur">
          <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
            <div>
              <p className="text-sm text-muted">Autonomous Payment & Finance Reconciliation Controller</p>
              <h2 className="text-2xl font-semibold text-ink">{page}</h2>
            </div>
            <div className="flex flex-wrap gap-2">
              <button
                onClick={() => runAction("Data refreshed", refresh)}
                className="inline-flex items-center gap-2 rounded-md border border-line bg-white px-3 py-2 text-sm font-semibold text-ink hover:bg-slate-50"
              >
                {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <RefreshCw className="h-4 w-4" />}
                Refresh
              </button>
            </div>
          </div>
          {toast && <div className="mt-3 rounded-md border border-line bg-slate-50 px-3 py-2 text-sm text-slate-700">{toast}</div>}
        </header>

        <div className="p-5">
          <div className="mb-4 flex gap-2 overflow-x-auto lg:hidden">
            {nav.map(([item]) => (
              <button key={item} onClick={() => setPage(item)} className={`rounded-md px-3 py-2 text-sm ${page === item ? "bg-slate-900 text-white" : "bg-white text-slate-700"}`}>
                {item}
              </button>
            ))}
          </div>

          {page === "Dashboard" && (
            <div className="space-y-5">
              {/* Banner: data uploaded but reconciliation not run yet */}
              {(summary.total_transactions || 0) === 0 && (dbStatus.payments || 0) > 0 && (
                <div className="flex items-center justify-between rounded-lg border border-amber-200 bg-amber-50 px-4 py-3">
                  <div>
                    <p className="text-sm font-semibold text-amber-800">⚠️ Data loaded but reconciliation not run yet</p>
                    <p className="text-xs text-amber-700 mt-0.5">
                      {dbStatus.payments || 0} payments, {dbStatus.settlements || 0} settlements, {dbStatus.invoices || 0} invoices, {dbStatus.bank_transactions || 0} bank records are ready. Run reconciliation to populate the dashboard.
                    </p>
                  </div>
                  <button
                    onClick={() => { runAction("Reconciliation complete", () => api("/api/reconcile", { method: "POST" })); setPage("Reconciliation"); }}
                    className="ml-4 shrink-0 inline-flex items-center gap-2 rounded-md bg-amber-600 px-3 py-2 text-sm font-semibold text-white hover:bg-amber-700"
                  >
                    <RefreshCw className="h-4 w-4" />
                    Run Reconciliation Now
                  </button>
                </div>
              )}
              {/* Banner: no data at all */}
              {(summary.total_transactions || 0) === 0 && (dbStatus.payments || 0) === 0 && (
                <div className="rounded-lg border border-blue-200 bg-blue-50 px-4 py-3 text-sm text-blue-800">
                  📂 No data yet. Go to the <button onClick={() => setPage("Data")} className="font-semibold underline">Data page</button> to upload your CSV files, then run Reconciliation.
                </div>
              )}
              <div className={`grid gap-4 sm:grid-cols-2 ${summary.ground_truth_match_rate !== undefined && summary.ground_truth_match_rate !== null ? "xl:grid-cols-5" : "xl:grid-cols-4"}`}>
                <Metric title="Total Reconciled" value={inr(summary.total_reconciled_amount)} icon={CheckCircle2} tone="text-mint" />
                <Metric title="Needs Attention" value={`${summary.manual_review_required || 0}`} icon={AlertTriangle} tone="text-rose" />
                <Metric title="Auto-Reconciliation Rate" value={`${summary.auto_reconciliation_rate || 0}%`} icon={Gauge} tone="text-blue-700" />
                {summary.ground_truth_match_rate !== undefined && summary.ground_truth_match_rate !== null && (
                  <Metric title="Ground-Truth Accuracy" value={`${summary.ground_truth_match_rate}%`} icon={CheckCircle2} tone="text-blue-700" />
                )}
                <Metric title="Unresolved Amount" value={inr(summary.total_unresolved_amount)} icon={Banknote} tone="text-amber" />
              </div>
              <div className="grid gap-4 xl:grid-cols-3">
                <Panel title="Reconciliation Status Distribution">
                  <div className="h-72">
                    <ResponsiveContainer>
                      <PieChart>
                        <Pie data={dashboard?.status_distribution || []} dataKey="value" nameKey="name" innerRadius={58} outerRadius={95}>
                          {(dashboard?.status_distribution || []).map((_, i) => <Cell key={i} fill={colors[i % colors.length]} />)}
                        </Pie>
                        <Tooltip />
                      </PieChart>
                    </ResponsiveContainer>
                  </div>
                </Panel>
                <Panel title="Exceptions by Category">
                  <div className="h-72">
                    <ResponsiveContainer>
                      <BarChart data={dashboard?.exception_categories || []}>
                        <CartesianGrid strokeDasharray="3 3" vertical={false} />
                        <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                        <YAxis />
                        <Tooltip />
                        <Bar dataKey="value" fill="#be123c" radius={[4, 4, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </Panel>
                <Panel title="AI Confidence Distribution">
                  <div className="h-72">
                    <ResponsiveContainer>
                      <BarChart data={dashboard?.confidence_distribution || []}>
                        <CartesianGrid strokeDasharray="3 3" vertical={false} />
                        <XAxis dataKey="name" />
                        <YAxis />
                        <Tooltip />
                        <Bar dataKey="value" fill="#0f766e" radius={[4, 4, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </Panel>
              </div>
              <div className="grid gap-4 xl:grid-cols-2">
                <Panel title="Transaction Amount Trend">
                  <div className="h-72">
                    <ResponsiveContainer>
                      <AreaChart data={dashboard?.daily_trend || []}>
                        <CartesianGrid strokeDasharray="3 3" vertical={false} />
                        <XAxis dataKey="date" tick={{ fontSize: 11 }} />
                        <YAxis tickFormatter={(v) => `${Math.round(v / 1000)}k`} />
                        <Tooltip formatter={(value) => inr(Number(value))} />
                        <Area dataKey="amount" stroke="#2563eb" fill="#dbeafe" />
                      </AreaChart>
                    </ResponsiveContainer>
                  </div>
                </Panel>
                <Panel title="Daily Reconciliation Trend">
                  <div className="h-72">
                    <ResponsiveContainer>
                      <AreaChart data={dashboard?.daily_trend || []}>
                        <CartesianGrid strokeDasharray="3 3" vertical={false} />
                        <XAxis dataKey="date" tick={{ fontSize: 11 }} />
                        <YAxis />
                        <Tooltip />
                        <Area dataKey="match_rate" stroke="#0f766e" fill="#ccfbf1" />
                      </AreaChart>
                    </ResponsiveContainer>
                  </div>
                </Panel>
              </div>
            </div>
          )}

          {page === "Reconciliation" && (
            <div className="space-y-5">
              <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
                <Metric title="Total Transactions" value={`${summary.total_transactions || 0}`} icon={Banknote} />
                <Metric title="Auto-Reconciled" value={`${transactions.filter((t) => t.auto_reconciled).length}`} icon={CheckCircle2} tone="text-mint" />
                <Metric title="Exception Rate" value={`${summary.exception_rate || 0}%`} icon={XCircle} tone="text-rose" />
                <Metric title="Avg Time" value={`${summary.average_reconciliation_time_ms || 0} ms`} icon={Clock} tone="text-blue-700" />
              </div>
              <Panel
                title="Reconciliation Workbench"
                action={
                  <button onClick={() => runAction("Reconciliation complete", () => api("/api/reconcile", { method: "POST" }))} className="inline-flex items-center gap-2 rounded-md bg-slate-900 px-3 py-2 text-sm font-semibold text-white">
                    <RefreshCw className="h-4 w-4" />
                    Run Reconciliation
                  </button>
                }
              >
                <TransactionsTable rows={filteredTransactions.slice(0, 80)} onSelect={async (tx) => setSelectedTx(await api(`/api/transactions/${tx.transaction_id}`))} />
              </Panel>
            </div>
          )}

          {page === "Transactions" && (
            <Panel title="Transactions" action={<Filters search={search} setSearch={setSearch} statusFilter={statusFilter} setStatusFilter={setStatusFilter} transactions={transactions} />}>
              <TransactionsTable rows={filteredTransactions} onSelect={async (tx) => setSelectedTx(await api(`/api/transactions/${tx.transaction_id}`))} />
            </Panel>
          )}

          {page === "Exceptions" && (
            <Panel title="Manual Review Queue" action={<Badge tone="amber">{`${exceptions.filter((e) => e.review_status === "PENDING").length} Pending`}</Badge>}>
              <div className="overflow-auto table-scroll">
                <table className="min-w-full divide-y divide-line text-sm">
                  <thead className="bg-slate-50 text-left text-xs uppercase text-muted">
                    <tr>
                      <th className="px-3 py-3">Transaction</th>
                      <th className="px-3 py-3">Type</th>
                      <th className="px-3 py-3">Severity</th>
                      <th className="px-3 py-3">Difference</th>
                      <th className="px-3 py-3">Confidence</th>
                      <th className="px-3 py-3">Review</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-line">
                    {exceptions.map((row) => (
                      <tr key={row.id} className="cursor-pointer hover:bg-slate-50" onClick={() => setSelectedException(row)}>
                        <td className="px-3 py-3 font-semibold text-ink">{row.transaction_id}</td>
                        <td className="px-3 py-3">{row.exception_type.replaceAll("_", " ")}</td>
                        <td className="px-3 py-3"><Badge tone={row.severity === "HIGH" ? "rose" : row.severity === "MEDIUM" ? "amber" : "green"}>{row.severity}</Badge></td>
                        <td className="px-3 py-3">{inr(row.difference)}</td>
                        <td className="px-3 py-3">{row.confidence}%</td>
                        <td className="px-3 py-3"><Badge tone={row.review_status === "PENDING" ? "amber" : "blue"}>{row.review_status}</Badge></td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Panel>
          )}

          {page === "AI Controller" && (
            <div className="grid gap-5 xl:grid-cols-[1fr_360px] h-[580px]">
              <div className="flex flex-col rounded-lg border border-line bg-panel shadow-sm h-full overflow-hidden">
                {/* Chat Header */}
                <div className="flex items-center justify-between border-b border-line px-5 py-4 bg-slate-50">
                  <div className="flex items-center gap-2">
                    <Bot className="h-5 w-5 text-mint" />
                    <div>
                      <h3 className="font-semibold text-ink text-sm">Finance Assistant</h3>
                      <p className="text-xs text-muted">Grounded in database context</p>
                    </div>
                  </div>
                  <button
                    onClick={() => setChatHistory([{ role: "assistant", content: "Hello! I am your ReconcileAI Assistant. Ask me anything about match rate, unresolved exceptions, payment methods, or specific transaction IDs." }])}
                    className="text-xs font-semibold text-rose-600 hover:underline"
                  >
                    Clear History
                  </button>
                </div>

                {/* Message List */}
                <div className="flex-1 overflow-y-auto p-5 space-y-4 bg-slate-50/50">
                  {chatHistory.map((msg, i) => (
                    <div key={i} className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}>
                      <div className={`max-w-[75%] rounded-lg px-4 py-3 text-sm shadow-sm whitespace-pre-wrap ${msg.role === "user" ? "bg-mint text-white rounded-br-none" : "bg-white text-slate-800 border border-line rounded-bl-none"}`}>
                        {msg.content}
                      </div>
                    </div>
                  ))}
                  {loading && (
                    <div className="flex justify-start">
                      <div className="max-w-[75%] rounded-lg px-4 py-3 bg-white border border-line rounded-bl-none text-sm text-slate-500 flex items-center gap-2">
                        <Loader2 className="h-4 w-4 animate-spin text-mint" />
                        <span>Thinking...</span>
                      </div>
                    </div>
                  )}
                </div>

                {/* Suggestion Chips */}
                <div className="border-t border-line px-5 py-3 bg-white flex flex-wrap gap-2">
                  <button onClick={() => askAssistant("What is our overall match rate?")} className="text-xs border border-line rounded-full px-3 py-1.5 hover:bg-slate-50 text-slate-700 transition-colors">📊 Match Rate</button>
                  <button onClick={() => askAssistant("What are the top reasons for reconciliation failure?")} className="text-xs border border-line rounded-full px-3 py-1.5 hover:bg-slate-50 text-slate-700 transition-colors">⚠️ Failure Reasons</button>
                  <button onClick={() => askAssistant("What are the payment methods used?")} className="text-xs border border-line rounded-full px-3 py-1.5 hover:bg-slate-50 text-slate-700 transition-colors">💳 Payment Methods</button>
                  <button onClick={() => askAssistant("Show me the highest value transaction")} className="text-xs border border-line rounded-full px-3 py-1.5 hover:bg-slate-50 text-slate-700 transition-colors">💰 Top Transaction</button>
                </div>

                {/* Chat Input */}
                <form
                  onSubmit={(e) => { e.preventDefault(); askAssistant(chatInput); }}
                  className="flex gap-2 border-t border-line p-4 bg-white"
                >
                  <input
                    value={chatInput}
                    onChange={(e) => setChatInput(e.target.value)}
                    placeholder="Ask about match rate, unresolved transactions, or look up TXN1032..."
                    className="min-w-0 flex-1 rounded-md border border-line px-4 py-2 text-sm focus:outline-none focus:ring-1 focus:ring-mint"
                  />
                  <button
                    type="submit"
                    disabled={loading || !chatInput.trim()}
                    className="inline-flex items-center justify-center gap-2 rounded-md bg-mint px-5 py-2 text-sm font-semibold text-white hover:bg-teal-800 disabled:opacity-50 transition-all"
                  >
                    Send
                  </button>
                </form>
              </div>

              {/* Safety Thresholds */}
              <div className="space-y-4">
                <Panel title="Safety Thresholds">
                  <div className="space-y-3 text-sm text-slate-700">
                    <p><strong>90-100%</strong> automatic reconciliation allowed.</p>
                    <p><strong>70-89%</strong> recommendation shown, review recommended.</p>
                    <p><strong>Below 70%</strong> automatic reconciliation blocked.</p>
                  </div>
                </Panel>
                <Panel title="LLM Configuration">
                  <div className="text-sm text-slate-700 space-y-2">
                    <p>Configure <code>LLM_PROVIDER</code>, <code>GEMINI_API_KEY</code> or <code>OPENAI_API_KEY</code> in your environment file to use live LLMs.</p>
                    <p className="rounded-md bg-amber-50 p-3 text-amber-800 text-xs">
                      If keys are not provided, ReconcileAI falls back to a highly advanced natural language engine that simulates conversational interaction directly using database stats.
                    </p>
                  </div>
                </Panel>
              </div>
            </div>
          )}

          {page === "Audit Trail" && (
            <Panel title="Audit Log" action={<a href={`${API}/api/export/audit-log`} className="inline-flex items-center gap-2 rounded-md border border-line px-3 py-2 text-sm font-semibold"><Download className="h-4 w-4" />Export</a>}>
              <div className="space-y-2">
                {audit.map((item) => (
                  <div key={item.id} className="grid gap-2 rounded-md border border-line bg-white p-3 text-sm md:grid-cols-[180px_180px_1fr]">
                    <span className="text-muted">{new Date(item.timestamp).toLocaleString()}</span>
                    <span className="font-semibold text-ink">{item.action.replaceAll("_", " ")}</span>
                    <span className="text-slate-700">{item.details}</span>
                  </div>
                ))}
              </div>
            </Panel>
          )}

          {page === "Data" && <DataPage onDone={refresh} runAction={runAction} onNavigate={(p) => setPage(p as typeof page)} />}

          {page === "Settings" && (
            <div className="grid gap-5 xl:grid-cols-2">
              <Panel title="Exports">
                <div className="flex flex-wrap gap-3">
                  <ExportLink path="/api/export/reconciliation" label="Reconciliation CSV" />
                  <ExportLink path="/api/export/exceptions" label="Exceptions CSV" />
                  <ExportLink path="/api/export/audit-log" label="Audit CSV" />
                  <ExportLink path="/api/export/summary" label="Summary JSON" />
                </div>
              </Panel>
              <Panel title="Database Administration">
                <div className="space-y-4">
                  <p className="text-sm text-slate-600 leading-relaxed">
                    Wiping the database will permanently delete all imported payments, settlements, invoices, bank transactions, exceptions, and review histories.
                  </p>
                  <button
                    onClick={() => setShowWipeConfirm(true)}
                    className="inline-flex items-center gap-2 rounded-md border border-rose-200 bg-rose-50 px-3 py-2 text-sm font-semibold text-rose-700 hover:bg-rose-100 transition-colors"
                  >
                    <XCircle className="h-4 w-4" />
                    Wipe & Clear Database
                  </button>
                </div>
              </Panel>
              <Panel title="Environment">
                <dl className="grid gap-3 text-sm md:grid-cols-2">
                  <Row label="API Base" value={API} />
                  <Row label="LLM Mode" value="Configurable; fallback works without keys" />
                  <Row label="Currency" value="INR" />
                  <Row label="Demo Data" value="Synthetic, not Razorpay live data" />
                </dl>
              </Panel>
            </div>
          )}

        </div>
      </main>

      {selectedTx && <TransactionDrawer detail={selectedTx} onClose={() => setSelectedTx(null)} />}
      {selectedException && <ExceptionDrawer row={selectedException} onClose={() => setSelectedException(null)} onReviewed={refresh} runAction={runAction} />}

      {showWipeConfirm && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/40 p-4 backdrop-blur-sm">
          <div className="w-full max-w-md rounded-xl border border-line bg-white p-6 shadow-soft animate-fade-in">
            <h3 className="text-lg font-semibold text-ink">Wipe entire database?</h3>
            <p className="mt-2 text-sm text-muted">This cannot be undone. All imported payments, settlements, invoices, and bank records will be permanently deleted.</p>
            <div className="mt-6 flex justify-end gap-3">
              <button
                onClick={() => setShowWipeConfirm(false)}
                className="rounded-md border border-line bg-white px-4 py-2 text-sm font-semibold text-ink hover:bg-slate-50 transition"
              >
                Cancel
              </button>
              <button
                onClick={() => {
                  setShowWipeConfirm(false);
                  clearDatabase();
                }}
                className="rounded-md bg-rose px-4 py-2 text-sm font-semibold text-white hover:opacity-90 transition"
              >
                Wipe Database
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

function TransactionDrawer({ detail, onClose }: { detail: any; onClose: () => void }) {
  return (
    <Drawer title={`Transaction ${detail.transaction_id}`} onClose={onClose}>
      <div className="space-y-5">
        <div className="grid gap-3 sm:grid-cols-3">
          <Metric title="Status" value={detail.status_label} icon={ShieldCheck} />
          <Metric title="Confidence" value={`${detail.confidence}%`} icon={Gauge} />
          <Metric title="Difference" value={inr(detail.difference)} icon={Banknote} />
        </div>
        <Panel title="Decision Evidence">
          <p className="text-sm text-slate-700">{detail.evidence}</p>
          <p className="mt-2 text-sm text-muted">{detail.explanation}</p>
        </Panel>
        <div className="grid gap-4 xl:grid-cols-2">
          <Record title="Payment Record" data={detail.payment} />
          <Record title="Settlement Record" data={detail.settlement} />
          <Record title="Invoice Record" data={detail.invoice} />
          <Record title="Bank Record" data={detail.bank_transaction} />
        </div>
        {detail.investigation && Object.keys(detail.investigation).length > 0 && (
          <Panel title="AI Investigation">
            <p className="text-sm text-slate-700">{detail.investigation.analysis}</p>
            <p className="mt-3 text-sm font-semibold text-ink">Reasoning</p>
            <p className="text-sm text-muted">{detail.investigation.reasoning}</p>
          </Panel>
        )}
        <Panel title="Audit Timeline">
          <div className="space-y-2">
            {(detail.audit_timeline || []).map((item: Audit) => <p key={item.id} className="text-sm text-slate-700">{new Date(item.timestamp).toLocaleString()} - {item.action.replaceAll("_", " ")} - {item.details}</p>)}
          </div>
        </Panel>
      </div>
    </Drawer>
  );
}

function ExceptionDrawer({ row, onClose, onReviewed, runAction }: { row: ExceptionRow; onClose: () => void; onReviewed: () => void; runAction: any }) {
  async function decide(decision: string) {
    await runAction(`Exception ${decision.toLowerCase()}`, () => api(`/api/review/${row.id}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ decision, note: `${decision} from demo review queue` }) }));
    await onReviewed();
    onClose();
  }
  return (
    <Drawer title={`Exception ${row.transaction_id}`} onClose={onClose}>
      <div className="space-y-5">
        <div className="grid gap-3 sm:grid-cols-3">
          <Metric title="Severity" value={row.severity} icon={AlertTriangle} tone="text-rose" />
          <Metric title="Expected" value={inr(row.expected_amount)} icon={Banknote} />
          <Metric title="Actual" value={inr(row.actual_amount)} icon={Banknote} />
        </div>
        <Panel title="Investigation">
          <p className="text-sm text-slate-700">{row.evidence}</p>
          <p className="mt-3 text-sm font-semibold text-ink">Recommended action</p>
          <p className="text-sm text-muted">{row.recommended_action}</p>
        </Panel>
        <div className="flex flex-wrap gap-2">
          <button onClick={() => decide("APPROVE")} className="rounded-md bg-mint px-4 py-2 text-sm font-semibold text-white">Approve</button>
          <button onClick={() => decide("REJECT")} className="rounded-md bg-rose px-4 py-2 text-sm font-semibold text-white">Reject</button>
          <button onClick={() => decide("UNRESOLVED")} className="rounded-md border border-line bg-white px-4 py-2 text-sm font-semibold text-ink">Mark unresolved</button>
        </div>
      </div>
    </Drawer>
  );
}

function Record({ title, data }: { title: string; data: Record<string, unknown> | null }) {
  return (
    <Panel title={title}>
      {data ? (
        <dl className="grid gap-2 text-sm">
          {Object.entries(data).filter(([key]) => !["id", "created_at"].includes(key)).map(([key, value]) => <Row key={key} label={key.replaceAll("_", " ")} value={String(value)} />)}
        </dl>
      ) : (
        <p className="text-sm text-muted">No related record.</p>
      )}
    </Panel>
  );
}

function Row({ label, value }: { label: string; value: string }) {
  return (
    <div className="grid grid-cols-[150px_1fr] gap-3 border-b border-line pb-2 last:border-0">
      <dt className="text-muted">{label}</dt>
      <dd className="break-words font-medium text-ink">{value}</dd>
    </div>
  );
}
