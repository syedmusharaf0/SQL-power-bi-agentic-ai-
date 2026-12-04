import { useState } from "react";
import { Play, Search, Send } from "lucide-react";
import { api, getAgentSessionId, newAgentSessionId } from "../../lib/api";
import type { DataRow, SqlModule } from "../../types";
import { DataTable, PageHeader, StateBlock, Tabs } from "../../components/ui";

type Tab = "ask" | "schema" | "query" | "propose";

export function SqlAgentPage({
  module,
  title,
  description,
  examples,
  defaultQuery,
}: {
  module: SqlModule;
  title: string;
  description: string;
  examples: string[];
  defaultQuery: string;
}) {
  const [tab, setTab] = useState<Tab>("ask");
  const [question, setQuestion] = useState(examples[0] ?? "");
  const [answer, setAnswer] = useState("");
  const [sessionId, setSessionId] = useState(() => getAgentSessionId(module));
  const [keyword, setKeyword] = useState("job");
  const [table, setTable] = useState("");
  const [sql, setSql] = useState(defaultQuery);
  const [rows, setRows] = useState<DataRow[]>([]);
  const [viewName, setViewName] = useState("vw_project_cost");
  const [viewSql, setViewSql] = useState(defaultQuery);
  const [writeSql, setWriteSql] = useState("");
  const [previewSql, setPreviewSql] = useState("");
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
      <PageHeader eyebrow="Agent" title={title} description={description} />
      <Tabs
        value={tab}
        onChange={setTab}
        items={[
          { value: "ask", label: "Ask Agent" },
          { value: "schema", label: "Schema" },
          { value: "query", label: "SQL Query" },
          { value: "propose", label: "Views & Writes" },
        ]}
      />

      {error && <StateBlock title="Request failed" message={error} tone="error" />}
      {success && <StateBlock title="Proposal created" message={success} tone="success" />}

      {tab === "ask" && (
        <section className="panel">
          <label className="field-label" htmlFor={`${module}-question`}>Question for {title}</label>
          <textarea
            id={`${module}-question`}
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
                const result = await api.askAgent(module, question, sessionId);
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
                setSessionId(newAgentSessionId(module));
                setAnswer("");
              }}
            >
              New conversation
            </button>
          </div>
          {answer && (
            <div className="answer-panel">
              <h2>Answer</h2>
              <p>{answer}</p>
            </div>
          )}
        </section>
      )}

      {tab === "schema" && (
        <section className="panel">
          <div className="form-row">
            <label>
              <span className="field-label">Search tables, views and columns</span>
              <input className="text-input" value={keyword} onChange={(event) => setKeyword(event.target.value)} />
            </label>
            <button
              className="primary-button align-end"
              type="button"
              disabled={loading}
              onClick={() => run(async () => setRows((await api.sqlSchema(module, keyword)).rows))}
            >
              <Search size={16} /> Search schema
            </button>
            <button
              className="secondary-button align-end"
              type="button"
              disabled={loading}
              onClick={() => run(async () => setRows((await api.sqlTables(module)).rows))}
            >
              List tables
            </button>
            <button
              className="secondary-button align-end"
              type="button"
              disabled={loading}
              onClick={() => run(async () => setRows((await api.sqlViews(module)).rows))}
            >
              List views
            </button>
          </div>
          <div className="form-row">
            <label>
              <span className="field-label">Describe table</span>
              <input
                className="text-input"
                placeholder={module === "sqlserver" ? "dbo.job_data" : "job_data"}
                value={table}
                onChange={(event) => setTable(event.target.value)}
              />
            </label>
            <button
              className="secondary-button align-end"
              type="button"
              disabled={loading || !table.trim()}
              onClick={() => run(async () => setRows((await api.sqlDescribe(module, table)).rows))}
            >
              Describe
            </button>
          </div>
          <DataTable rows={rows} emptyMessage="Search the schema or list tables/views." />
        </section>
      )}

      {tab === "query" && (
        <section className="panel">
          <label className="field-label" htmlFor={`${module}-sql`}>Read-only SQL</label>
          <textarea
            id={`${module}-sql`}
            className="code-area"
            rows={8}
            spellCheck={false}
            value={sql}
            onChange={(event) => setSql(event.target.value)}
          />
          <p className="helper-text">One SELECT or WITH statement only. Row limits are enforced by the API.</p>
          <button
            className="primary-button"
            type="button"
            disabled={loading || !sql.trim()}
            onClick={() => run(async () => setRows((await api.sqlQuery(module, sql)).rows))}
          >
            <Play size={16} /> Run query
          </button>
          <DataTable rows={rows} emptyMessage="Run a query to see results." />
        </section>
      )}

      {tab === "propose" && (
        <section className="content-grid">
          <article className="panel">
            <h2>Propose a view</h2>
            <p className="panel-description">The agent previews the SELECT and stores rollback information. A human approves creation.</p>
            <label className="field-label" htmlFor={`${module}-view-name`}>View name</label>
            <input
              id={`${module}-view-name`}
              className="text-input"
              value={viewName}
              onChange={(event) => setViewName(event.target.value)}
            />
            <label className="field-label" htmlFor={`${module}-view-sql`}>SELECT statement</label>
            <textarea
              id={`${module}-view-sql`}
              className="code-area"
              rows={8}
              spellCheck={false}
              value={viewSql}
              onChange={(event) => setViewSql(event.target.value)}
            />
            <button
              className="primary-button"
              type="button"
              disabled={loading || !viewName.trim() || !viewSql.trim()}
              onClick={() => run(async () => {
                const proposal = await api.proposeView(module, viewName, viewSql, "");
                setSuccess(`View proposal ${proposal.id} is pending approval.`);
              })}
            >
              Propose view
            </button>
          </article>

          <article className="panel">
            <h2>Propose a write</h2>
            <p className="panel-description">INSERT or UPDATE only. DELETE is disabled. UPDATE requires a WHERE clause.</p>
            <label className="field-label" htmlFor={`${module}-write-sql`}>Write SQL</label>
            <textarea
              id={`${module}-write-sql`}
              className="code-area"
              rows={6}
              spellCheck={false}
              placeholder="UPDATE job_data SET acc_amt = 5000 WHERE job_no = '1001'"
              value={writeSql}
              onChange={(event) => setWriteSql(event.target.value)}
            />
            <label className="field-label" htmlFor={`${module}-preview-sql`}>Preview SELECT (optional)</label>
            <textarea
              id={`${module}-preview-sql`}
              className="code-area"
              rows={4}
              spellCheck={false}
              placeholder="SELECT * FROM job_data WHERE job_no = '1001'"
              value={previewSql}
              onChange={(event) => setPreviewSql(event.target.value)}
            />
            <button
              className="primary-button"
              type="button"
              disabled={loading || !writeSql.trim()}
              onClick={() => run(async () => {
                const proposal = await api.proposeWrite(module, writeSql, previewSql);
                setSuccess(`Write proposal ${proposal.id} is pending approval.`);
              })}
            >
              Propose write
            </button>
          </article>
        </section>
      )}
    </>
  );
}
