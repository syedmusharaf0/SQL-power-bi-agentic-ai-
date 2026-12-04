import { useCallback, useEffect, useState } from "react";
import { Menu } from "lucide-react";
import { Sidebar } from "./components/Sidebar";
import { StatusBadge } from "./components/ui";
import { OverviewPage } from "./features/overview/OverviewPage";
import { SqlServerPage } from "./features/sqlserver/SqlServerPage";
import { MySqlPage } from "./features/mysql/MySqlPage";
import { PowerBiPage } from "./features/powerbi/PowerBiPage";
import { ApprovalsPage } from "./features/approvals/ApprovalsPage";
import { AuditPage } from "./features/audit/AuditPage";
import { SettingsPage } from "./features/settings/SettingsPage";
import { api } from "./lib/api";
import type { PageKey, SystemStatus } from "./types";

const pageTitles: Record<PageKey, string> = {
  overview: "Overview",
  sqlserver: "SQL Server Agent",
  mysql: "MySQL Agent",
  powerbi: "Power BI Agent",
  approvals: "Approvals",
  audit: "Audit Log",
  settings: "Settings",
};

function pageFromHash(): PageKey {
  const value = window.location.hash.replace("#/", "") as PageKey;
  return value in pageTitles ? value : "overview";
}

export default function App() {
  const [page, setPage] = useState<PageKey>(() => pageFromHash());
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [status, setStatus] = useState<SystemStatus | null>(null);
  const [apiOnline, setApiOnline] = useState<boolean | null>(null);

  const refreshStatus = useCallback(async () => {
    try {
      await api.health();
      setStatus(await api.systemStatus());
      setApiOnline(true);
    } catch {
      setStatus(null);
      setApiOnline(false);
    }
  }, []);

  useEffect(() => { void refreshStatus(); }, [refreshStatus]);

  useEffect(() => {
    const onHashChange = () => setPage(pageFromHash());
    window.addEventListener("hashchange", onHashChange);
    return () => window.removeEventListener("hashchange", onHashChange);
  }, []);

  function navigate(next: PageKey) {
    window.location.hash = `/${next}`;
    setPage(next);
    setSidebarOpen(false);
  }

  return (
    <div className="app-shell">
      <Sidebar
        page={page}
        onNavigate={navigate}
        status={status}
        open={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
      />
      <div className="main-shell">
        <header className="topbar">
          <button className="icon-button menu-button" aria-label="Open navigation" onClick={() => setSidebarOpen(true)}>
            <Menu size={20} />
          </button>
          <div className="breadcrumb">
            <span>Enterprise Data Agent</span>
            <span aria-hidden="true">/</span>
            <strong>{pageTitles[page]}</strong>
          </div>
          <div className="topbar-actions">
            <StatusBadge label="Local" tone="neutral" />
            <StatusBadge
              label={apiOnline === null ? "Checking API" : apiOnline ? "API online" : "API offline"}
              tone={apiOnline ? "success" : "warning"}
            />
            <button className="secondary-button compact-button" type="button" onClick={() => void refreshStatus()}>
              Refresh
            </button>
          </div>
        </header>

        <main className="page-content">
          {apiOnline === false && (
            <div className="api-banner" role="alert">
              FastAPI is offline. Start it on port 8000, then refresh. The interface will not show fake data.
            </div>
          )}
          {page === "overview" && <OverviewPage status={status} onNavigate={navigate} />}
          {page === "sqlserver" && <SqlServerPage />}
          {page === "mysql" && <MySqlPage />}
          {page === "powerbi" && <PowerBiPage />}
          {page === "approvals" && <ApprovalsPage />}
          {page === "audit" && <AuditPage />}
          {page === "settings" && <SettingsPage status={status} />}
        </main>
      </div>
    </div>
  );
}
