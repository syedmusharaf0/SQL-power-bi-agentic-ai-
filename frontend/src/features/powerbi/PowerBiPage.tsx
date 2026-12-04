import { useState } from "react";
import { Play, RefreshCw, Send } from "lucide-react";
import { api, getAgentSessionId, newAgentSessionId } from "../../lib/api";
import type { DataRow } from "../../types";
import { DataTable, PageHeader, StateBlock, Tabs } from "../../components/ui";

type Tab = "ask" | "dax" | "catalog" | "refresh";
const examples = [
  "Top 5 projects by Total Job Cost from Power BI.",
  "Which datasets and reports are available?",
  "Check the latest Power BI refresh status.",
];

export function PowerBiPage() {
  const [tab, setTab] = useState<Tab>("ask");
  const [question, setQuestion] = useState(examples[0]);
  const [answer, setAnswer] = useState("");
  const [sessionId, setSessionId] = useState(() => getAgentSessionId("powerbi"));
  const [dax, setDax] = useState("EVALUATE\nTOPN(5, VALUES(Dim_Job[Project Name]))");
  const [rows, setRows] = useState<DataRow[]>([]);
  const [refreshStatus, setRefreshStatus] = useState<DataRow | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  async function run(action: () => Promise<void>) {
    setLoading(true);
    setError("");
    setSuccess("");
    try {
      await action();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Request failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <>
      <PageHeader
        eyebrow="Agent"
        title="Power BI Agent"
        description="Separate Power BI workspace for governed DAX KPIs, semantic-model catalog and refresh operations."
      />
      <Tabs
        value={tab}
        onChange={setTab}
        items={[
          { value: "ask", label: "Ask Agent" },
          { value: "dax", label: "DAX Query" },
          { value: "catalog", label: "Datasets & Reports" },
          { value: "refresh", label: "Refresh" },
        ]}
      />
      {error && <StateBlock title="Request failed" message={error} tone="error" />}
      {success && <StateBlock title="Done" message={success} tone="success" />}

      {tab === "ask" && (
        <section className="panel">
          <label className="field-label" htmlFor="powerbi-question">Question for Power BI Agent</label>
          <textarea
            id="powerbi-question"
            className="text-area"
            rows={4}
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
          />
          <div className="chip-row">
            {examples.map((example) => (
              <button key={example} type="button" className="chip" onClick={() => setQuestion(example)}>
                {example}
              </button>
            ))}
          </div>
          <p className="helper-text">
            Memory is on for this agent session. It remembers at least the previous 10 turns.
          </p>
          <div className="button-row">
            <button
              className="primary-button"
              type="button"
              disabled={loading || !question.trim()}
              onClick={() => run(async () => {
                const result = await api.askAgent("powerbi", question, sessionId);
                setSessionId(result.session_id);
                setAnswer(result.answer);
              })}
            >
              <Send size={16} /> {loading ? "Working…" : "Ask agent"}
            </button>
            <button
              className="secondary-button"
              type="button"
              disabled={loading}
              onClick={() => {
                setSessionId(newAgentSessionId("powerbi"));
                setAnswer("");
              }}
            >
              New conversation
            </button>
          </div>
          {answer && <div className="answer-panel"><h2>Answer</h2><p>{answer}</p></div>}
        </section>
      )}

      {tab === "dax" && (
        <section className="panel">
          <label className="field-label" htmlFor="powerbi-dax">Read-only DAX</label>
          <textarea
            id="powerbi-dax"
            className="code-area"
            rows={8}
            spellCheck={false}
            value={dax}
            onChange={(event) => setDax(event.target.value)}
          />
          <p className="helper-text">Use EVALUATE or DEFINE. KPI definitions should come from published measures.</p>
          <button
            className="primary-button"
            type="button"
            disabled={loading || !dax.trim()}
            onClick={() => run(async () => setRows((await api.powerBiDax(dax)).rows))}
          >
            <Play size={16} /> Run DAX
          </button>
          <DataTable rows={rows} emptyMessage="Run a DAX query to see governed KPI results." />
        </section>
      )}

      {tab === "catalog" && (
        <section className="panel">
          <div className="button-row">
            <button className="primary-button" type="button" disabled={loading}
              onClick={() => run(async () => setRows((await api.powerBiDatasets()).rows))}>
              List datasets
            </button>
            <button className="secondary-button" type="button" disabled={loading}
              onClick={() => run(async () => setRows((await api.powerBiReports()).rows))}>
              List reports
            </button>
          </div>
          <DataTable rows={rows} emptyMessage="Load datasets or reports from the configured workspace." />
        </section>
      )}

      {tab === "refresh" && (
        <section className="panel">
          <h2>Dataset refresh</h2>
          <p className="panel-description">Refresh is disabled until POWERBI_ALLOW_REFRESH=true in the backend environment.</p>
          <div className="button-row">
            <button className="secondary-button" type="button" disabled={loading}
              onClick={() => run(async () => setRefreshStatus(await api.powerBiRefreshStatus()))}>
              Check status
            </button>
            <button className="primary-button" type="button" disabled={loading}
              onClick={() => run(async () => {
                await api.powerBiRefresh();
                setSuccess("Refresh requested. Check status for completion.");
              })}>
              <RefreshCw size={16} /> Request refresh
            </button>
          </div>
          {refreshStatus && <pre className="json-panel">{JSON.stringify(refreshStatus, null, 2)}</pre>}
        </section>
      )}
    </>
  );
}
