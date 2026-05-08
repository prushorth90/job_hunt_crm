const DEFAULT_BASE_URL = "http://localhost:8010";

export function getBaseUrl() {
  return import.meta.env.VITE_API_BASE_URL || DEFAULT_BASE_URL;
}

async function request(path, options = {}) {
  const url = `${getBaseUrl()}${path}`;
  const resp = await fetch(url, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });

  if (!resp.ok) {
    let detail = "Request failed";
    try {
      const data = await resp.json();
      detail = data.detail || JSON.stringify(data);
    } catch {
      detail = await resp.text();
    }
    throw new Error(`${resp.status} ${resp.statusText}: ${detail}`);
  }

  if (resp.status === 204) return null;
  return resp.json();
}

export const api = {
  listApplications() {
    return request(`/applications`);
  },
  createApplication(payload) {
    return request(`/applications`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },
  getApplication(id) {
    return request(`/applications/${id}`);
  },
  listContacts(appId) {
    return request(`/applications/${appId}/contacts`);
  },
  listNotes(appId) {
    return request(`/applications/${appId}/notes`);
  },
  listInterviews(appId) {
    return request(`/applications/${appId}/interviews`);
  },

  async uploadPdf({ company, file }) {
    const url = `${getBaseUrl()}/documents/upload?company=${encodeURIComponent(company)}`;
    const form = new FormData();
    form.append("file", file);

    const resp = await fetch(url, { method: "POST", body: form });
    if (!resp.ok) {
      const text = await resp.text();
      throw new Error(`${resp.status} ${resp.statusText}: ${text}`);
    }
    return resp.json();
  },

  listDocuments(company) {
    const qs = company ? `?company=${encodeURIComponent(company)}` : "";
    return request(`/documents${qs}`);
  },
  indexDocument(documentId) {
    return request(`/documents/${documentId}/index`, { method: "POST" });
  },

  ragSearch(payload) {
    return request(`/rag/search`, { method: "POST", body: JSON.stringify(payload) });
  },

  prep(payload) {
    return request(`/prep`, { method: "POST", body: JSON.stringify(payload) });
  },
};
