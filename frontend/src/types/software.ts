export type SoftwareType =
  | "Library"
  | "Operating System"
  | "Application"
  | "Middleware";

export type ScanStatus = "pending" | "scanned" | "critical" | "error";

export interface SoftwareVulnerability {
  id: number;
  cve_id: string;
  summary: string | null;
  cvss_score: number | null;
  severity: string | null;
  cached_at: string;
}

export interface SoftwareInventoryItem {
  id: number;
  name: string;
  vendor: string;
  version: string;
  software_type: SoftwareType;
  description: string | null;
  scan_status: ScanStatus;
  vulnerability_count: number;
  created_at: string;
  last_scanned_at: string | null;
  vulnerabilities: SoftwareVulnerability[];
}

export interface SoftwareCreatePayload {
  name: string;
  vendor: string;
  version: string;
  software_type: SoftwareType;
  description?: string;
}

export const SOFTWARE_TYPES: SoftwareType[] = [
  "Application",
  "Library",
  "Middleware",
  "Operating System",
];
