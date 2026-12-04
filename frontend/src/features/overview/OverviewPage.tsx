import { useEffect, useState } from "react";
import { ArrowRight, BarChart3, Database, Server, ShieldCheck } from "lucide-react";
import { api } from "../../lib/api";
import type { PageKey, Proposal, SystemStatus } from "../../types";
import { PageHeader, StateBlock, StatusBadge } from "../../components/ui";

const modules = [
  {
    key: "sqlserver" as const,
    title: "SQL Server Agent",
    description: "Schema discovery, clean SQL, controlled writes and view creation.",
    icon: Server,
  },
  {
    key: "mysql" as const,
    title: "MySQL Agent",
    description: "Separate MySQL schema, queries, writes and view proposals.",
    icon: Database,
  },
  {
    key: "powerbi" as const,
    title: "Power BI Agent",
    description: "Governed DAX KPIs, datasets, reports and refresh status.",
    icon: BarChart3,
  },
];

export function OverviewPage({
  status,
  onNavigate,
}: {
  status: SystemStatus | null;
  onNavigate: (page: PageKey) => void;
}) {
  const [proposals, setProposals] = useState<Proposal[]>([]);
  const [error, setError] = useState("");

  useEffect(() => {
    api.approvals()
      .then((data) => setProposals(data.rows.slice(0, 5)))
      .catch((err: Error) => setError(err.message));
  }, []);

  return (
    <>
      <PageHeader
        eyebrow="Workspace"
        title="Overview"
        description="Three separate agents, one governed workspace. SQL Server, MySQL and Power BI keep separate tools, credentials and routes."
      />

      <section className="module-grid" aria-label="Agents">
        {modules.map((module) => {
          const Icon = module.icon;
          const moduleStatus = status?.modules[module.key];
          const ready = Boolean(moduleStatus?.enabled && moduleStatus?.configured);
          return (
            <article className="module-card" key={module.key}>
              <div className="module-card-top">
                <span className="module-icon"><Icon size={20} /></span>
                <StatusBadge
                  label={!moduleStatus ? "Checking" : ready ? "Ready" : moduleStatus.enabled ? "Needs config" : "Disabled"}
                  tone={ready ? "success" : "warning"}
                />
              </div>
              <h2>{module.title}</h2>
              <p>{module.description}</p>
              <button className="text-button" type="button" onClick={() => onNavigate(module.key)}>
                Open agent <ArrowRight size={16} />
              </button>
            </article>
          );
        })}
      </section>

      <section className="content-grid">
        <article className="panel">
          <div className="panel-header">
            <div>
              <h2>Governance</h2>
              <p>Writes and view creation are approval protected.</p>
            </div>
            <ShieldCheck size={20} />
          </div>
          <dl className="definition-list">
            <div><dt>SQL writes</dt><dd>{status?.safety.allow_writes ? "Enabled" : "Disabled"}</dd></div>
            <div><dt>View creation</dt><dd>{status?.safety.allow_ddl ? "Enabled" : "Disabled"}</dd></div>
            <div><dt>Power BI refresh</dt><dd>{status?.safety.powerbi_allow_refresh ? "Enabled" : "Disabled"}</dd></div>
            <div><dt>Read row limit</dt><dd>{status?.safety.max_rows ?? "—"}</dd></div>
          </dl>
        </article>

        <article className="panel">
          <div className="panel-header">
            <div>
              <h2>Recent proposals</h2>
              <p>Latest write and view requests awaiting review or execution.</p>
            </div>
            <button className="secondary-button" type="button" onClick={() => onNavigate("approvals")}>
              View approvals
            </button>
          </div>
          {error ? (
            <StateBlock title="API unavailable" message={error} tone="error" />
          ) : proposals.length ? (
            <ul className="proposal-list">
              {proposals.map((proposal) => (
                <li key={proposal.id}>
                  <div>
                    <strong>{proposal.kind === "create_view" ? "Create view" : "Write proposal"}</strong>
                    <span>{proposal.target} · {proposal.id}</span>
                  </div>
                  <StatusBadge label={proposal.status} tone={proposal.status === "pending" ? "warning" : "neutral"} />
                </li>
              ))}
            </ul>
          ) : (
            <StateBlock title="No proposals yet" message="Ask a SQL agent to propose a write or view." />
          )}
        </article>
      </section>
    </>
  );
}
