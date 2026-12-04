import type {
  AgentModule,
  AgentResponse,
  DataRow,
  Proposal,
  RowsResponse,
  SqlModule,
  SystemStatus,
} from "../types";

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
    ...init,
  });
  const text = await response.text();
  const data = text ? JSON.parse(text) : {};
  if (!response.ok) {
    throw new Error(data.detail ?? `Request failed (${response.status})`);
  }
  return data as T;
}

const post = <T>(path: string, body: unknown) =>
  request<T>(path, { method: "POST", body: JSON.stringify(body) });

function createSessionId(): string {
  if (typeof crypto !== "undefined" && "randomUUID" in crypto) {
    return crypto.randomUUID();
  }
  return `session-${Date.now()}-${Math.random().toString(16).slice(2)}`;
}

export function getAgentSessionId(module: AgentModule): string {
  const key = `enterprise-data-agent-session-${module}`;
  try {
    const existing = window.localStorage.getItem(key);
    if (existing) return existing;
    const created = createSessionId();
    window.localStorage.setItem(key, created);
    return created;
  } catch {
    return createSessionId();
  }
}

export function newAgentSessionId(module: AgentModule): string {
  const created = createSessionId();
  try {
    window.localStorage.setItem(`enterprise-data-agent-session-${module}`, created);
  } catch {
    // The in-memory session ID still works for this page session.
  }
  return created;
}

export const api = {
  health: () => request<{ status: string }>("/api/system/health"),
  systemStatus: () => request<SystemStatus>("/api/system/status"),

  askAgent: (module: AgentModule, question: string, sessionId: string) =>
    post<AgentResponse>(`/api/agent/${module}/ask`, {
      question,
      session_id: sessionId,
    }),

  sqlTables: (module: SqlModule) => request<RowsResponse>(`/api/${module}/tables`),
  sqlViews: (module: SqlModule) => request<RowsResponse>(`/api/${module}/views`),
  sqlSchema: (module: SqlModule, keyword: string) =>
    request<RowsResponse>(`/api/${module}/schema?keyword=${encodeURIComponent(keyword)}`),
  sqlDescribe: (module: SqlModule, table: string) =>
    request<RowsResponse>(`/api/${module}/describe?table=${encodeURIComponent(table)}`),
  sqlQuery: (module: SqlModule, sql: string) =>
    post<RowsResponse>(`/api/${module}/query`, { sql }),
  proposeWrite: (module: SqlModule, sql: string, previewSelect: string) =>
    post<Proposal>(`/api/${module}/proposals/write`, {
      sql,
      preview_select: previewSelect || null,
    }),
  proposeView: (module: SqlModule, viewName: string, selectSql: string, description: string) =>
    post<Proposal>(`/api/${module}/proposals/view`, {
      view_name: viewName,
      select_sql: selectSql,
      description,
    }),

  powerBiDatasets: () => request<RowsResponse>("/api/powerbi/datasets"),
  powerBiReports: () => request<RowsResponse>("/api/powerbi/reports"),
  powerBiDax: (dax: string) => post<RowsResponse>("/api/powerbi/dax", { dax }),
  powerBiRefresh: () => post<DataRow>("/api/powerbi/refresh", {}),
  powerBiRefreshStatus: () => request<DataRow>("/api/powerbi/refresh-status"),

  approvals: () => request<{ rows: Proposal[] }>("/api/approvals"),
  approve: (id: string) => post<Proposal>(`/api/approvals/${id}/approve`, { approver: "operator" }),
  reject: (id: string) => post<Proposal>(`/api/approvals/${id}/reject`, { approver: "operator" }),
  execute: (id: string) => post<DataRow>(`/api/approvals/${id}/execute`, { approver: "operator" }),

  audit: () => request<RowsResponse>("/api/audit?limit=100"),
};
