import { useCallback, useEffect, useState } from "react";
import {
  createSoftware,
  deleteSoftware,
  fetchSoftwareInventory,
} from "../api/software";
import type { SoftwareCreatePayload, SoftwareInventoryItem, SoftwareType } from "../types/software";
import { SOFTWARE_TYPES } from "../types/software";

const EMPTY_FORM: SoftwareCreatePayload = {
  name: "",
  vendor: "",
  version: "",
  software_type: "Application",
};

function getStatusBadge(item: SoftwareInventoryItem): { label: string; className: string } {
  switch (item.scan_status) {
    case "pending":
      return { label: "Scanning…", className: "badge badge-pending" };
    case "critical":
      return {
        label: `Critical Risk Detected (${item.vulnerability_count})`,
        className: "badge badge-critical",
      };
    case "error":
      return { label: "Scan Failed", className: "badge badge-error" };
    case "scanned":
    default:
      return {
        label: `Scanned - ${item.vulnerability_count} Vulnerabilit${item.vulnerability_count === 1 ? "y" : "ies"}`,
        className: "badge badge-safe",
      };
  }
}

export default function SoftwareInventory() {
  const [inventory, setInventory] = useState<SoftwareInventoryItem[]>([]);
  const [form, setForm] = useState<SoftwareCreatePayload>(EMPTY_FORM);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [deletingId, setDeletingId] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [formErrors, setFormErrors] = useState<Partial<Record<keyof SoftwareCreatePayload, string>>>({});

  const loadInventory = useCallback(async () => {
    try {
      const data = await fetchSoftwareInventory();
      setInventory(data);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load inventory");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadInventory();
  }, [loadInventory]);

  useEffect(() => {
    const hasPending = inventory.some((item) => item.scan_status === "pending");
    if (!hasPending) return;

    const interval = setInterval(loadInventory, 5000);
    return () => clearInterval(interval);
  }, [inventory, loadInventory]);

  function validateForm(): boolean {
    const errors: Partial<Record<keyof SoftwareCreatePayload, string>> = {};
    if (!form.name.trim()) errors.name = "Software name is required";
    if (!form.vendor.trim()) errors.vendor = "Vendor is required";
    if (!form.version.trim()) errors.version = "Version is required";
    setFormErrors(errors);
    return Object.keys(errors).length === 0;
  }

  async function handleSubmit(event: React.FormEvent) {
    event.preventDefault();
    if (!validateForm()) return;

    setSubmitting(true);
    setError(null);
    try {
      const created = await createSoftware({
        ...form,
        name: form.name.trim(),
        vendor: form.vendor.trim(),
        version: form.version.trim(),
        description: form.description?.trim() || undefined,
      });
      setInventory((prev) => [created, ...prev]);
      setForm(EMPTY_FORM);
      setFormErrors({});
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to add software");
    } finally {
      setSubmitting(false);
    }
  }

  async function handleDelete(id: number) {
    setDeletingId(id);
    setError(null);
    try {
      await deleteSoftware(id);
      setInventory((prev) => prev.filter((item) => item.id !== id));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to delete software");
    } finally {
      setDeletingId(null);
    }
  }

  function updateField<K extends keyof SoftwareCreatePayload>(
    field: K,
    value: SoftwareCreatePayload[K]
  ) {
    setForm((prev) => ({ ...prev, [field]: value }));
    if (formErrors[field]) {
      setFormErrors((prev) => ({ ...prev, [field]: undefined }));
    }
  }

  return (
    <div className="software-inventory">
      <header className="page-header">
        <h1>Software Inventory</h1>
        <p>Manage software packages and track vulnerability exposure across your assets.</p>
      </header>

      {error && <div className="alert alert-error">{error}</div>}

      <section className="card">
        <h2>Add Software Package</h2>
        <form className="software-form" onSubmit={handleSubmit} noValidate>
          <div className="form-grid">
            <div className="form-field">
              <label htmlFor="name">Software Name</label>
              <input
                id="name"
                type="text"
                placeholder='e.g. "Apache Tomcat"'
                value={form.name}
                onChange={(e) => updateField("name", e.target.value)}
                aria-invalid={!!formErrors.name}
              />
              {formErrors.name && <span className="field-error">{formErrors.name}</span>}
            </div>

            <div className="form-field">
              <label htmlFor="vendor">Vendor</label>
              <input
                id="vendor"
                type="text"
                placeholder='e.g. "Apache"'
                value={form.vendor}
                onChange={(e) => updateField("vendor", e.target.value)}
                aria-invalid={!!formErrors.vendor}
              />
              {formErrors.vendor && <span className="field-error">{formErrors.vendor}</span>}
            </div>

            <div className="form-field">
              <label htmlFor="version">Version</label>
              <input
                id="version"
                type="text"
                placeholder='e.g. "9.0.37"'
                value={form.version}
                onChange={(e) => updateField("version", e.target.value)}
                aria-invalid={!!formErrors.version}
              />
              {formErrors.version && <span className="field-error">{formErrors.version}</span>}
            </div>

            <div className="form-field">
              <label htmlFor="software_type">Software Type</label>
              <select
                id="software_type"
                value={form.software_type}
                onChange={(e) => updateField("software_type", e.target.value as SoftwareType)}
              >
                {SOFTWARE_TYPES.map((type) => (
                  <option key={type} value={type}>
                    {type}
                  </option>
                ))}
              </select>
            </div>

            <div className="form-field form-field-full">
              <label htmlFor="description">Description (optional)</label>
              <textarea
                id="description"
                rows={2}
                placeholder="Brief description of the software package"
                value={form.description ?? ""}
                onChange={(e) => updateField("description", e.target.value)}
              />
            </div>
          </div>

          <div className="form-actions">
            <button type="submit" className="btn btn-primary" disabled={submitting}>
              {submitting ? "Adding…" : "Add to Inventory"}
            </button>
          </div>
        </form>
      </section>

      <section className="card">
        <div className="card-header-row">
          <h2>Registered Software</h2>
          <span className="count-pill">{inventory.length} packages</span>
        </div>

        {loading ? (
          <p className="muted">Loading inventory…</p>
        ) : inventory.length === 0 ? (
          <p className="muted">No software registered yet. Add your first package above.</p>
        ) : (
          <div className="table-wrapper">
            <table className="inventory-table">
              <thead>
                <tr>
                  <th>Name</th>
                  <th>Vendor</th>
                  <th>Version</th>
                  <th>Type</th>
                  <th>Status</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {inventory.map((item) => {
                  const badge = getStatusBadge(item);
                  return (
                    <tr key={item.id}>
                      <td className="cell-name">{item.name}</td>
                      <td>{item.vendor}</td>
                      <td>
                        <code>{item.version}</code>
                      </td>
                      <td>{item.software_type}</td>
                      <td>
                        <span className={badge.className}>{badge.label}</span>
                      </td>
                      <td>
                        <button
                          type="button"
                          className="btn btn-danger btn-sm"
                          disabled={deletingId === item.id}
                          onClick={() => handleDelete(item.id)}
                        >
                          {deletingId === item.id ? "Removing…" : "Remove"}
                        </button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}
