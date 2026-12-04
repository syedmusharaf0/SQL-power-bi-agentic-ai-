import {
  BarChart3,
  CheckCircle2,
  Database,
  FileClock,
  LayoutDashboard,
  Server,
  Settings,
  X,
} from "lucide-react";
import type { PageKey, SystemStatus } from "../types";

interface NavItem {
  key: PageKey;
  label: string;
  description: string;
  icon: typeof Database;
  module?: "sqlserver" | "mysql" | "powerbi";
}

const groups: { label: string; items: NavItem[] }[] = [
  {
    label: "Workspace",
    items: [
      { key: "overview", label: "Overview", description: "System status", icon: LayoutDashboard },
    ],
  },
  {
    label: "Agents",
    items: [
      { key: "sqlserver", label: "SQL Server Agent", description: "Tables, views, SQL", icon: Server, module: "sqlserver" },
      { key: "mysql", label: "MySQL Agent", description: "Tables, views, SQL", icon: Database, module: "mysql" },
      { key: "powerbi", label: "Power BI Agent", description: "DAX, KPIs, refresh", icon: BarChart3, module: "powerbi" },
    ],
  },
  {
    label: "Governance",
    items: [
      { key: "approvals", label: "Approvals", description: "Writes and views", icon: CheckCircle2 },
      { key: "audit", label: "Audit Log", description: "Execution history", icon: FileClock },
    ],
  },
  {
    label: "System",
    items: [
      { key: "settings", label: "Settings", description: "Modules and safety", icon: Settings },
    ],
  },
];

export function Sidebar({
  page,
  onNavigate,
  status,
  open,
  onClose,
}: {
  page: PageKey;
  onNavigate: (page: PageKey) => void;
  status: SystemStatus | null;
  open: boolean;
  onClose: () => void;
}) {
  return (
    <>
      {open && <button className="sidebar-scrim" aria-label="Close navigation" onClick={onClose} />}
      <aside className={open ? "sidebar sidebar-open" : "sidebar"}>
        <div className="brand">
          <div className="brand-mark">EDA</div>
          <div>
            <strong>Enterprise Data Agent</strong>
            <span>SQL · MySQL · Power BI</span>
          </div>
          <button className="icon-button sidebar-close" aria-label="Close navigation" onClick={onClose}>
            <X size={18} />
          </button>
        </div>

        <nav className="sidebar-nav" aria-label="Primary">
          {groups.map((group) => (
            <div className="nav-group" key={group.label}>
              <p>{group.label}</p>
              {group.items.map((item) => {
                const Icon = item.icon;
                const moduleStatus = item.module ? status?.modules[item.module] : undefined;
                const dotClass = !moduleStatus
                  ? "dot dot-neutral"
                  : moduleStatus.enabled && moduleStatus.configured
                    ? "dot dot-ready"
                    : moduleStatus.enabled
                      ? "dot dot-warning"
                      : "dot dot-neutral";
                return (
                  <button
                    key={item.key}
                    type="button"
                    className={page === item.key ? "nav-item nav-item-active" : "nav-item"}
                    onClick={() => onNavigate(item.key)}
                  >
                    <Icon size={18} />
                    <span className="nav-copy">
                      <strong>{item.label}</strong>
                      <small>{item.description}</small>
                    </span>
                    <span className={dotClass} aria-hidden="true" />
                  </button>
                );
              })}
            </div>
          ))}
        </nav>

        <div className="sidebar-footer">
          <span className="dot dot-ready" />
          <div>
            <strong>Approval protected</strong>
            <small>Writes and views need review</small>
          </div>
        </div>
      </aside>
    </>
  );
}
