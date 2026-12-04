import type { SystemStatus } from "../../types";
import { PageHeader, StateBlock, StatusBadge } from "../../components/ui";

export function SettingsPage({ status }: { status: SystemStatus | null }) {
  if (!status) {
    return (
      <>
        <PageHeader eyebrow="System" title="Settings" description="Module and safety configuration." />
        <StateBlock title="API unavailable" message="Start FastAPI on port 8000, then refresh this page." tone="error" />
      </>
    );
  }

  return (
    <>
      <PageHeader
        eyebrow="System"
        title="Settings"
        description="Read-only runtime status. Secrets stay in the backend .env or a production secret manager."
      />
      <section className="content-grid">
        <article className="panel">
          <h2>Modules</h2>
          <dl className="definition-list">
            {Object.entries(status.modules).map(([name, module]) => (
              <div key={name}>
                <dt>{name}</dt>
                <dd>
                  <StatusBadge
                    label={module.enabled && module.configured ? "Ready" : module.enabled ? "Needs config" : "Disabled"}
                    tone={module.enabled && module.configured ? "success" : "warning"}
                  />
                </dd>
              </div>
            ))}
          </dl>
        </article>
        <article className="panel">
          <h2>Safety switches</h2>
          <dl className="definition-list">
            <div><dt>Allow writes</dt><dd>{String(status.safety.allow_writes)}</dd></div>
            <div><dt>Allow DDL / views</dt><dd>{String(status.safety.allow_ddl)}</dd></div>
            <div><dt>Power BI refresh</dt><dd>{String(status.safety.powerbi_allow_refresh)}</dd></div>
            <div><dt>Delete SQL</dt><dd>{status.safety.delete_sql_enabled ? "enabled" : "disabled"}</dd></div>
            <div><dt>Conversation memory</dt><dd>{status.safety.memory_enabled ? `on (${status.safety.memory_history_limit} messages)` : "off"}</dd></div>
            <div><dt>Max read rows</dt><dd>{status.safety.max_rows}</dd></div>
            <div><dt>Max affected rows</dt><dd>{status.safety.max_affected_rows}</dd></div>
          </dl>
        </article>
      </section>
    </>
  );
}
