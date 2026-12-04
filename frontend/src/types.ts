export type PageKey =
  | "overview"
  | "sqlserver"
  | "mysql"
  | "powerbi"
  | "approvals"
  | "audit"
  | "settings";

export type SqlModule = "sqlserver" | "mysql";
export type AgentModule = SqlModule | "powerbi";
export type DataRow = Record<string, unknown>;

export interface ModuleStatus {
  enabled: boolean;
  configured: boolean;
}

export interface SystemStatus {
  environment: string;
  modules: Record<AgentModule, ModuleStatus>;
  safety: {
    allow_writes: boolean;
    allow_ddl: boolean;
    powerbi_allow_refresh: boolean;
    delete_sql_enabled: boolean;
    memory_enabled: boolean;
    memory_history_limit: number;
    max_rows: number;
    max_affected_rows: number;
  };
}

export interface AgentResponse {
  module: string;
  session_id: string;
  answer: string;
}

export interface Proposal {
  id: string;
  kind: string;
  target: string;
  payload: DataRow;
  preview: DataRow;
  requested_by: string;
  status: string;
  approver: string | null;
  created_at: string;
  updated_at: string;
}

export interface RowsResponse {
  rows: DataRow[];
  row_count?: number;
}
