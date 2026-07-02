/**
 * CloudNote AI - Frontend Application
 *
 * Vanilla JS SPA with JWT auth, note CRUD, and AI features.
 * No framework dependencies - demonstrates core JS skills.
 */

const API_BASE = "/api";
let accessToken = localStorage.getItem("access_token") || null;
let currentUser = JSON.parse(localStorage.getItem("user") || "null");
let currentNote = null;
let currentPage = 1;
let totalPages = 1;
let currentTagFilter = null;
let searchTimeout = null;

// --- API Helper ---

async function api(endpoint, options = {}) {
    const url = `${API_BASE}${endpoint}`;
    const headers = { "Content-Type": "application/json", ...options.headers };

    if (accessToken) {
        headers["Authorization"] = `Bearer ${accessToken}`;
    }

    const response = await fetch(url, { ...options, headers });

    // Handle token expiry
    if (response.status === 401 && !endpoint.includes("/auth/")) {
        const refreshed = await tryRefreshToken();
        if (refreshed) {
            headers["Authorization"] = `Bearer ${accessToken}`;
            return fetch(url, { ...options, headers }).then(handleResponse);
        }
        logout();
        return null;
    }

    return handleResponse(response);
}

async function handleResponse(response) {
    const data = await response.json();
    if (!response.ok) {
        throw new Error(data.message || data.error || "Request failed");
    }
    return data;
}

async function tryRefreshToken() {
    const refreshToken = localStorage.getItem("refresh_token");
    if (!refreshToken) return false;

    try {
        const response = await fetch(`${API_BASE}/auth/refresh`, {
            method: "POST",
            headers: { "Authorization": `Bearer ${refreshToken}` },
        });
        if (!response.ok) return false;
        const data = await response.json();
        accessToken = data.access_token;
        localStorage.setItem("access_token", accessToken);
        return true;
    } catch {
        return false;
    }
}

// --- Auth ---

function showAuthError(msg) {
    document.getElementById("auth-error").textContent = msg;
}

async function handleLogin(e) {
    e.preventDefault();
    const email = document.getElementById("login-email").value;
    const password = document.getElementById("login-password").value;

    try {
        const data = await api("/auth/login", {
            method: "POST",
            body: JSON.stringify({ email, password }),
        });
        onAuthSuccess(data);
    } catch (err) {
        showAuthError(err.message);
    }
}

async function handleRegister(e) {
    e.preventDefault();
    const username = document.getElementById("reg-username").value;
    const email = document.getElementById("reg-email").value;
    const password = document.getElementById("reg-password").value;

    try {
        const data = await api("/auth/register", {
            method: "POST",
            body: JSON.stringify({ username, email, password }),
        });
        onAuthSuccess(data);
    } catch (err) {
        showAuthError(err.message);
    }
}

function onAuthSuccess(data) {
    accessToken = data.access_token;
    localStorage.setItem("access_token", data.access_token);
    localStorage.setItem("refresh_token", data.refresh_token);
    localStorage.setItem("user", JSON.stringify(data.user));
    currentUser = data.user;
    showMainApp();
}

function logout() {
    accessToken = null;
    currentUser = null;
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
    localStorage.removeItem("user");
    document.getElementById("auth-page").classList.add("active");
    document.getElementById("main-app").classList.remove("active");
}

function showMainApp() {
    document.getElementById("auth-page").classList.remove("active");
    document.getElementById("main-app").classList.add("active");
    document.getElementById("user-display").textContent = `👤 ${currentUser.username}`;
    loadNotes();
}

// --- Tab Switching ---

document.querySelectorAll(".tab").forEach((tab) => {
    tab.addEventListener("click", () => {
        document.querySelectorAll(".tab").forEach((t) => t.classList.remove("active"));
        document.querySelectorAll(".auth-form").forEach((f) => f.classList.remove("active"));
        tab.classList.add("active");
        document.getElementById(`${tab.dataset.tab}-form`).classList.add("active");
        showAuthError("");
    });
});

// --- Notes CRUD ---

async function loadNotes(page = 1) {
    let endpoint = `/notes?page=${page}&per_page=10`;

    const search = document.getElementById("search-input").value;
    if (search) endpoint += `&search=${encodeURIComponent(search)}`;

    if (document.getElementById("pinned-filter").checked) endpoint += "&pinned_only=true";
    if (currentTagFilter) endpoint += `&tag=${encodeURIComponent(currentTagFilter)}`;

    try {
        const data = await api(endpoint);
        currentPage = data.pagination.page;
        totalPages = data.pagination.pages;
        renderNoteList(data.notes);
        renderPagination(data.pagination);
    } catch (err) {
        console.error("Failed to load notes:", err);
    }
}

function renderNoteList(notes) {
    const container = document.getElementById("note-list");

    if (notes.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <p>📝</p>
                <p>暂无笔记</p>
            </div>`;
        return;
    }

    container.innerHTML = notes
        .map((note) => {
            const preview = note.content.substring(0, 100) || "无内容";
            const tags = (note.tags || [])
                .slice(0, 3)
                .map((t) => `<span class="mini-tag">${escapeHtml(t.name)}</span>`)
                .join("");
            const pinned = note.is_pinned ? "pinned" : "";
            const active = currentNote && currentNote.id === note.id ? "active" : "";

            return `
                <div class="note-card ${pinned} ${active}" data-id="${note.id}">
                    <h4>${escapeHtml(note.title)}</h4>
                    <p>${escapeHtml(preview)}</p>
                    <div class="note-meta">${tags}</div>
                </div>`;
        })
        .join("");

    container.querySelectorAll(".note-card").forEach((card) => {
        card.addEventListener("click", () => loadNoteDetail(parseInt(card.dataset.id)));
    });
}

function renderPagination(pagination) {
    const container = document.getElementById("pagination");
    if (pagination.pages <= 1) {
        container.innerHTML = "";
        return;
    }

    let html = "";
    html += `<button ${!pagination.has_prev ? "disabled" : ""} onclick="loadNotes(${currentPage - 1})">上一页</button>`;
    for (let i = 1; i <= pagination.pages; i++) {
        html += `<button class="${i === currentPage ? "active" : ""}" onclick="loadNotes(${i})">${i}</button>`;
    }
    html += `<button ${!pagination.has_next ? "disabled" : ""} onclick="loadNotes(${currentPage + 1})">下一页</button>`;
    container.innerHTML = html;
}

async function loadNoteDetail(noteId) {
    try {
        const data = await api(`/notes/${noteId}`);
        currentNote = data.note;
        showEditor(data.note);
        loadNotes(currentPage);
    } catch (err) {
        console.error("Failed to load note:", err);
    }
}

function showEditor(note) {
    document.getElementById("editor-empty").classList.add("hidden");
    document.getElementById("editor-content").classList.remove("hidden");

    document.getElementById("note-title").value = note.title;
    document.getElementById("note-content").value = note.content;
    document.getElementById("pin-btn").textContent = note.is_pinned ? "📌 已置顶" : "📌";

    renderNoteTags(note.tags || []);
    updateWordCount();
    document.getElementById("save-status").textContent = "";
}

function renderNoteTags(tags) {
    const container = document.getElementById("note-tags");
    container.innerHTML = tags
        .map(
            (t) =>
                `<span class="note-tag">${escapeHtml(t.name)} <span class="remove-tag" data-id="${t.id}">✕</span></span>`
        )
        .join("");

    container.querySelectorAll(".remove-tag").forEach((el) => {
        el.addEventListener("click", () => removeTag(parseInt(el.dataset.id)));
    });
}

function updateWordCount() {
    const content = document.getElementById("note-content").value;
    document.getElementById("word-count").textContent = `${content.length} 字`;
}

async function saveNote() {
    if (!currentNote) return;

    const title = document.getElementById("note-title").value.trim();
    const content = document.getElementById("note-content").value;

    if (!title) {
        document.getElementById("save-status").textContent = "标题不能为空";
        return;
    }

    const tags = Array.from(document.querySelectorAll(".note-tag")).map((el) =>
        el.textContent.replace("✕", "").trim()
    );

    try {
        document.getElementById("save-status").textContent = "保存中...";
        const data = await api(`/notes/${currentNote.id}`, {
            method: "PUT",
            body: JSON.stringify({ title, content, tags }),
        });
        currentNote = data.note;
        document.getElementById("save-status").textContent = "已保存 ✓";
        loadNotes(currentPage);
    } catch (err) {
        document.getElementById("save-status").textContent = `保存失败: ${err.message}`;
    }
}

async function deleteCurrentNote() {
    if (!currentNote) return;
    if (!confirm("确定删除这篇笔记吗？")) return;

    try {
        await api(`/notes/${currentNote.id}`, { method: "DELETE" });
        currentNote = null;
        document.getElementById("editor-content").classList.add("hidden");
        document.getElementById("editor-empty").classList.remove("hidden");
        loadNotes(1);
    } catch (err) {
        alert(`删除失败: ${err.message}`);
    }
}

async function togglePin() {
    if (!currentNote) return;
    try {
        const data = await api(`/notes/${currentNote.id}/pin`, { method: "PATCH" });
        currentNote = data.note;
        document.getElementById("pin-btn").textContent = data.note.is_pinned ? "📌 已置顶" : "📌";
        loadNotes(currentPage);
    } catch (err) {
        console.error("Failed to toggle pin:", err);
    }
}

function createNewNote() {
    currentNote = { id: null, title: "", content: "", tags: [], is_pinned: false };
    showEditor(currentNote);
    document.getElementById("save-status").textContent = "新笔记";
}

async function saveNewNote() {
    const title = document.getElementById("note-title").value.trim();
    const content = document.getElementById("note-content").value;

    if (!title) {
        document.getElementById("save-status").textContent = "标题不能为空";
        return;
    }

    try {
        const data = await api("/notes", {
            method: "POST",
            body: JSON.stringify({ title, content, tags: [] }),
        });
        currentNote = data.note;
        document.getElementById("save-status").textContent = "已创建 ✓";
        loadNotes(1);
    } catch (err) {
        document.getElementById("save-status").textContent = `创建失败: ${err.message}`;
    }
}

// --- AI Features ---

async function aiAction(action, noteId) {
    try {
        showModal("AI 分析中...", "<p>正在分析，请稍候...</p>");
        const data = await api(`/ai/${action}/${noteId}`, { method: "POST" });
        renderAIResult(action, data);
    } catch (err) {
        showModal("AI 分析失败", `<p>错误: ${escapeHtml(err.message)}</p>`);
    }
}

function renderAIResult(action, data) {
    const titles = {
        summarize: "🤖 AI 智能摘要",
        keywords: "🏷️ 关键词提取",
        "suggest-tags": "✨ 标签建议",
        improve: "✏️ 写作建议",
    };

    let body = `<div class="ai-result-box"><p style="font-size:12px;color:#94a3b8;">引擎: ${data.engine}</p>`;

    if (action === "summarize") {
        body += `<p>${escapeHtml(data.summary)}</p>`;
    } else if (action === "keywords") {
        body += `<div>${data.keywords.map((k) => `<span class="ai-keyword">${escapeHtml(k)}</span>`).join("")}</div>`;
    } else if (action === "suggest-tags") {
        body += `<div>${data.suggested_tags.map((t) => `<span class="ai-keyword">${escapeHtml(t)}</span>`).join("")}</div>`;
    } else if (action === "improve") {
        body += `<ul style="padding-left:20px;">${data.suggestions.map((s) => `<li style="margin:8px 0;">${escapeHtml(s)}</li>`).join("")}</ul>`;
    }

    body += "</div>";
    showModal(titles[action] || "AI 结果", body);
}

function showModal(title, bodyHTML) {
    document.getElementById("ai-modal-title").textContent = title;
    document.getElementById("ai-modal-body").innerHTML = bodyHTML;
    document.getElementById("ai-modal").classList.add("active");
}

// --- Stats ---

async function loadStats() {
    try {
        const [overview, tags, activity] = await Promise.all([
            api("/stats/overview"),
            api("/stats/tags"),
            api("/stats/activity?days=30"),
        ]);

        let html = `
            <div class="stat-grid">
                <div class="stat-card"><div class="num">${overview.total_notes}</div><div class="label">总笔记数</div></div>
                <div class="stat-card"><div class="num">${overview.total_tags}</div><div class="label">标签数</div></div>
                <div class="stat-card"><div class="num">${overview.pinned_notes}</div><div class="label">置顶笔记</div></div>
                <div class="stat-card"><div class="num">${overview.total_words}</div><div class="label">总字数</div></div>
                <div class="stat-card"><div class="num">${overview.avg_words_per_note}</div><div class="label">篇均字数</div></div>
                <div class="stat-card"><div class="num">${overview.this_month_notes}</div><div class="label">本月新增</div></div>
            </div>
        `;

        if (tags.tags.length > 0) {
            html += "<h3 style='margin:16px 0 8px;'>标签分布</h3><div>";
            html += tags.tags
                .map(
                    (t) =>
                        `<span class="ai-keyword">${escapeHtml(t.tag)} (${t.count})</span>`
                )
                .join("");
            html += "</div>";
        }

        const activeDays = activity.activity.filter((a) => a.count > 0).length;
        html += `<h3 style="margin:16px 0 8px;">近30天活跃度</h3><p>活跃天数: ${activeDays} 天</p>`;

        document.getElementById("stats-modal-body").innerHTML = html;
        document.getElementById("stats-modal").classList.add("active");
    } catch (err) {
        document.getElementById("stats-modal-body").innerHTML = `<p>加载失败: ${escapeHtml(err.message)}</p>`;
        document.getElementById("stats-modal").classList.add("active");
    }
}

// --- Tags ---

async function addTag(tagName) {
    if (!currentNote || !currentNote.id) return;

    const existingTags = Array.from(document.querySelectorAll(".note-tag")).map((el) =>
        el.textContent.replace("✕", "").trim()
    );

    if (existingTags.includes(tagName)) return;

    existingTags.push(tagName);

    try {
        const data = await api(`/notes/${currentNote.id}`, {
            method: "PUT",
            body: JSON.stringify({ tags: existingTags }),
        });
        currentNote = data.note;
        renderNoteTags(data.note.tags || []);
        loadNotes(currentPage);
    } catch (err) {
        console.error("Failed to add tag:", err);
    }
}

async function removeTag(tagId) {
    if (!currentNote || !currentNote.id) return;

    const remainingTags = currentNote.tags.filter((t) => t.id !== tagId).map((t) => t.name);

    try {
        const data = await api(`/notes/${currentNote.id}`, {
            method: "PUT",
            body: JSON.stringify({ tags: remainingTags }),
        });
        currentNote = data.note;
        renderNoteTags(data.note.tags || []);
        loadNotes(currentPage);
    } catch (err) {
        console.error("Failed to remove tag:", err);
    }
}

// --- Utility ---

function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text || "";
    return div.innerHTML;
}

// --- Event Bindings ---

document.getElementById("login-form").addEventListener("submit", handleLogin);
document.getElementById("register-form").addEventListener("submit", handleRegister);
document.getElementById("logout-btn").addEventListener("click", logout);

document.getElementById("new-note-btn").addEventListener("click", createNewNote);

document.getElementById("save-btn").addEventListener("click", () => {
    if (currentNote && currentNote.id) {
        saveNote();
    } else {
        saveNewNote();
    }
});

document.getElementById("delete-btn").addEventListener("click", deleteCurrentNote);
document.getElementById("pin-btn").addEventListener("click", togglePin);

document.getElementById("note-content").addEventListener("input", updateWordCount);

document.getElementById("search-input").addEventListener("input", () => {
    clearTimeout(searchTimeout);
    searchTimeout = setTimeout(() => loadNotes(1), 300);
});

document.getElementById("pinned-filter").addEventListener("change", () => loadNotes(1));

document.getElementById("tag-input").addEventListener("keydown", (e) => {
    if (e.key === "Enter" && e.target.value.trim()) {
        addTag(e.target.value.trim());
        e.target.value = "";
    }
});

document.getElementById("ai-summarize-btn").addEventListener("click", () => {
    if (currentNote && currentNote.id) aiAction("summarize", currentNote.id);
});
document.getElementById("ai-keywords-btn").addEventListener("click", () => {
    if (currentNote && currentNote.id) aiAction("keywords", currentNote.id);
});
document.getElementById("ai-tags-btn").addEventListener("click", () => {
    if (currentNote && currentNote.id) aiAction("suggest-tags", currentNote.id);
});
document.getElementById("ai-improve-btn").addEventListener("click", () => {
    if (currentNote && currentNote.id) aiAction("improve", currentNote.id);
});

document.getElementById("ai-modal-close").addEventListener("click", () => {
    document.getElementById("ai-modal").classList.remove("active");
});
document.getElementById("stats-modal-close").addEventListener("click", () => {
    document.getElementById("stats-modal").classList.remove("active");
});

document.getElementById("stats-btn").addEventListener("click", loadStats);

// Close modal on backdrop click
document.querySelectorAll(".modal").forEach((modal) => {
    modal.addEventListener("click", (e) => {
        if (e.target === modal) modal.classList.remove("active");
    });
});

// Auto-save on content change (debounced)
let autoSaveTimeout;
document.getElementById("note-content").addEventListener("input", () => {
    if (!currentNote || !currentNote.id) return;
    clearTimeout(autoSaveTimeout);
    autoSaveTimeout = setTimeout(() => saveNote(), 2000);
});
document.getElementById("note-title").addEventListener("input", () => {
    if (!currentNote || !currentNote.id) return;
    clearTimeout(autoSaveTimeout);
    autoSaveTimeout = setTimeout(() => saveNote(), 2000);
});

// Init
if (accessToken && currentUser) {
    showMainApp();
}
