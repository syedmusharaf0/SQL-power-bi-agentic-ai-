import { useCallback, useEffect, useState } from "react";
import { api } from "../../lib/api";
import type { Proposal } from "../../types";
import { PageHeader, StateBlock, StatusBadge } from "../../components/ui";

export function ApprovalsPage() {
  const [rows, setRows] = useState<Proposal[]>([]);
  const [selected, setSelected] = useState<Proposal | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const data = await api.approvals();
      setRows(data.rows);
      setSelected((current) => data.rows.find((row) => row.id === current?.id) ?? data.rows[0] ?? null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not load approvals");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { void load(); }, [load]);

  async function act(action: () => Promise<unknown>, message: string) {
    setError("");
    setSuccess("");
    try {
      await action();
      setSuccess(message);
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Action failed");
    }
  }

  return (
    <>
      <PageHeader
        eyebrow="Governance"
        title="Approvals"
        description="Review SQL writes and view creation before execution. The agent cannot approve its own proposals."
        action={<button className="secondary-button" type="button" onClick={() => void load()}>Refresh</button>}
      />
      {error && <StateBlock title="Request failed" message={error} tone="error" />}
      {success && <StateBlock title="Done" message={success} tone="success" />}
      {loading ? (
        <StateBlock title="Loading" message="Loading proposals…" />
      ) : !rows.length ? (
        <StateBlock title="No proposals" message="Write and view proposals from SQL agents will appear here." />
      ) : (
        <section className="approval-layout">
          <div className="panel">
            <ul className="proposal-list">
              {rows.map((proposal) => (
                <li key={proposal.id}>
                  <button
                    type="button"
                    className={selected?.id === proposal.id ? "proposal-button proposal-selected" : "proposal-button"}
                    onClick={() => setSelected(proposal)}
                  >
                    <span>
                      <strong>{proposal.kind === "create_view" ? "Create view" : "Write proposal"}</strong>
                      <small>{proposal.target} · {proposal.id}</small>
                    </span>
                    <StatusBadge label={proposal.status} tone={proposal.status === "pending" ? "warning" : "neutral"} />
                  </button>
                </li>
              ))}
            </ul>
          </div>
          {selected && (
            <article className="panel">
              <div className="panel-header">
                <div>
                  <h2>{selected.kind === "create_view" ? "Create view" : "Write proposal"}</h2>
                  <p>{selected.target} · requested by {selected.requested_by}</p>
                </div>
                <StatusBadge label={selected.status} tone={selected.status === "pending" ? "warning" : "neutral"} />
              </div>
              <h3>Preview</h3>
              <pre className="json-panel">{JSON.stringify(selected.preview, null, 2)}</pre>
              <h3>Payload</h3>
              <pre className="json-panel">{JSON.stringify(selected.payload, null, 2)}</pre>
              <div className="button-row">
                <button className="primary-button" type="button" disabled={selected.status !== "pending"}
                  onClick={() => void act(() => api.approve(selected.id), "Proposal approved.")}>
                  Approve
                </button>
                <button className="secondary-button" type="button" disabled={selected.status !== "pending"}
                  onClick={() => void act(() => api.reject(selected.id), "Proposal rejected.")}>
                  Reject
                </button>
                <button className="danger-button" type="button" disabled={selected.status !== "approved"}
                  onClick={() => void act(() => api.execute(selected.id), "Proposal executed.")}>
                  Execute approved
                </button>
              </div>
            </article>
          )}
        </section>
      )}
    </>
  );
}
