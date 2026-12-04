import { useEffect, useState } from "react";
import { api } from "../../lib/api";
import type { DataRow } from "../../types";
import { DataTable, PageHeader, StateBlock } from "../../components/ui";

export function AuditPage() {
  const [rows, setRows] = useState<DataRow[]>([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.audit()
      .then((data) => setRows(data.rows))
      .catch((err: Error) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  return (
    <>
      <PageHeader
        eyebrow="Governance"
        title="Audit Log"
        description="Proposal, execution, DAX and refresh events recorded by the backend."
      />
      <section className="panel">
        {loading ? <StateBlock title="Loading" message="Loading audit events…" />
          : error ? <StateBlock title="API unavailable" message={error} tone="error" />
          : <DataTable rows={rows} emptyMessage="No audit events yet." />}
      </section>
    </>
  );
}
