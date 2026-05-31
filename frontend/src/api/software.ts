import type { SoftwareCreatePayload, SoftwareInventoryItem } from "../types/software";

const API_BASE = "";

async function handleResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    const detail = body.detail;
    const message =
      typeof detail === "string"
        ? detail
        : Array.isArray(detail)
          ? detail.map((e: { msg?: string }) => e.msg).join(", ")
          : `Request failed (${response.status})`;
    throw new Error(message);
  }
  if (response.status === 204) {
    return undefined as T;
  }
  return response.json() as Promise<T>;
}

export async function fetchSoftwareInventory(): Promise<SoftwareInventoryItem[]> {
  const response = await fetch(`${API_BASE}/software`);
  return handleResponse<SoftwareInventoryItem[]>(response);
}

export async function createSoftware(
  payload: SoftwareCreatePayload
): Promise<SoftwareInventoryItem> {
  const response = await fetch(`${API_BASE}/software`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return handleResponse<SoftwareInventoryItem>(response);
}

export async function deleteSoftware(softwareId: number): Promise<void> {
  const response = await fetch(`${API_BASE}/software/${softwareId}`, {
    method: "DELETE",
  });
  return handleResponse<void>(response);
}

export async function linkSoftwareToAsset(
  assetId: number,
  softwareId: number
): Promise<void> {
  const response = await fetch(`${API_BASE}/assets/${assetId}/software/${softwareId}`, {
    method: "POST",
  });
  await handleResponse(response);
}
