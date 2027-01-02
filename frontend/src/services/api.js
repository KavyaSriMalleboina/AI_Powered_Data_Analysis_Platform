const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;

export async function apiFetch(endpoint, options = {}) {
    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
        credentials: "include",
        ...options
    });

    return response;
}

export async function getWorkspaces() {
    const res = await apiFetch("/workspaces");
    if (!res.ok) throw new Error("Failed to load workspaces");
    return res.json();
}

export async function getWorkspace(id) {
    const res = await apiFetch(`/workspaces/${id}`);
    if (!res.ok) throw new Error("Failed to open workspace");
    return res.json();
}

export async function createWorkspace(title) {
    const res = await apiFetch("/workspaces", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title }),
    });
    if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || "Failed to create workspace");
    }
    return res.json();
}

export async function renameWorkspace(id, title) {
    const res = await apiFetch(`/workspaces/${id}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title }),
    });
    if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || "Failed to rename workspace");
    }
    return res.json();
}

export async function deleteWorkspace(id) {
    const res = await apiFetch(`/workspaces/${id}`, {
        method: "DELETE",
    });
    if (!res.ok) throw new Error("Failed to delete workspace");
}

export async function getWorkspaceDataset(workspaceId) {
    const res = await apiFetch(`/workspaces/${workspaceId}/datasets`);
    if (!res.ok) throw new Error("Failed to fetch dataset metadata");
    return res.json();
}

export async function uploadDataset(workspaceId, file) {
    const formData = new FormData();
    formData.append("file", file);

    // Do NOT set Content-Type manually for FormData — the browser sets the boundary automatically.
    const res = await apiFetch(`/workspaces/${workspaceId}/datasets`, {
        method: "POST",
        body: formData,
    });
    if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || "Failed to upload dataset");
    }
    return res.json();
}

export async function getDatasetPreview(datasetId, limit = 10) {
    const res = await apiFetch(`/datasets/${datasetId}/preview?limit=${limit}`);
    if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || "Failed to load dataset preview");
    }
    return res.json();
}

export async function getDatasetProfile(datasetId) {
    const res = await apiFetch(`/datasets/${datasetId}/profile`);
    if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || "Failed to load dataset profile");
    }
    return res.json();
}

export async function deleteDataset(datasetId) {
    const res = await apiFetch(`/datasets/${datasetId}`, {
        method: "DELETE",
    });
    if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || "Failed to delete dataset");
    }
}

export async function getCells(workspaceId) {
    const res = await apiFetch(`/workspaces/${workspaceId}/cells`);
    if (!res.ok) throw new Error("Failed to load notebook cells");
    return res.json();
}

export async function createCell(workspaceId, cellType, content = "") {
    const res = await apiFetch(`/workspaces/${workspaceId}/cells`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ cell_type: cellType, content }),
    });
    if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || "Failed to create cell");
    }
    return res.json();
}

export async function updateCell(cellId, content) {
    const res = await apiFetch(`/cells/${cellId}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ content }),
    });
    if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || "Failed to save cell");
    }
    return res.json();
}

export async function deleteCell(cellId) {
    const res = await apiFetch(`/cells/${cellId}`, {
        method: "DELETE",
    });
    if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || "Failed to delete cell");
    }
}

export async function reorderCells(workspaceId, cellIds) {
    const res = await apiFetch(`/workspaces/${workspaceId}/cells/order`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ cell_ids: cellIds }),
    });
    if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || "Failed to reorder cells");
    }
    return res.json();
}

export async function runCell(cellId, code) {
    const res = await apiFetch(`/cells/${cellId}/run`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ code }),
    });
    if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || "Failed to execute code cell");
    }
    return res.json();
}