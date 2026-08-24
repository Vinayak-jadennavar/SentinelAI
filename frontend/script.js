
const API_BASE = "http://127.0.0.1:8000";

let allIncidents = [];

const $ = (id) => document.getElementById(id);

async function api(path, options = {}) {
    const response = await fetch(`${API_BASE}${path}`, options);

    if (!response.ok) {
        let message = `Request failed: ${response.status}`;
        try {
            const data = await response.json();
            message = data.detail || message;
        } catch (_) {}
        throw new Error(message);
    }

    return response.json();
}

function setStatus(dotId, textId, status, onlineText) {
    const dot = $(dotId);
    const text = $(textId);

    text.textContent = onlineText || status;

    if (status === "ONLINE" || status === "CONNECTED") {
        dot.classList.add("online");
    } else {
        dot.classList.remove("online");
    }
}

async function loadStatus() {
    try {
        const data = await api("/status");

        setStatus("backendDot", "backendStatus", data.backend, data.backend);
        setStatus("databaseDot", "databaseStatus", data.database, data.database);

        $("lastUpdated").textContent = new Date(data.updated_at).toLocaleTimeString();
    } catch (error) {
        $("backendStatus").textContent = "OFFLINE";
        $("databaseStatus").textContent = "DISCONNECTED";
        $("backendDot").classList.remove("online");
        $("databaseDot").classList.remove("online");
        $("lastUpdated").textContent = new Date().toLocaleTimeString();
    }
}

async function loadIncidents() {
    try {
        const data = await api("/incidents");
        allIncidents = data;
        updateDashboard(data);
        renderIncidents(data);
    } catch (error) {
        $("incidentList").innerHTML = `
            <div class="empty">
                Cannot connect to backend.<br><br>
                Start the FastAPI server with:<br>
                <strong>python backend/main.py</strong>
            </div>
        `;
    }
}

function updateDashboard(incidents) {
    const counts = {
        HIGH: incidents.filter(x => x.severity === "HIGH").length,
        MEDIUM: incidents.filter(x => x.severity === "MEDIUM").length,
        LOW: incidents.filter(x => x.severity === "LOW").length
    };

    const max = Math.max(counts.HIGH, counts.MEDIUM, counts.LOW, 1);

    $("highCount").textContent = counts.HIGH;
    $("mediumCount").textContent = counts.MEDIUM;
    $("lowCount").textContent = counts.LOW;

    $("highBar").style.width = `${(counts.HIGH / max) * 100}%`;
    $("mediumBar").style.width = `${(counts.MEDIUM / max) * 100}%`;
    $("lowBar").style.width = `${(counts.LOW / max) * 100}%`;

    renderActivity(incidents);
}

function renderActivity(incidents) {
    const chart = $("activityChart");

    if (!incidents.length) {
        chart.innerHTML = `<div class="empty">No incident activity available.</div>`;
        return;
    }

    const groups = {};

    incidents.forEach(item => {
        const time = new Date(item.timestamp).toLocaleTimeString([], {
            hour: "2-digit",
            minute: "2-digit",
            hour12: false
        });

        groups[time] = (groups[time] || 0) + 1;
    });

    const values = Object.values(groups);
    const max = Math.max(...values, 1);

    chart.innerHTML = Object.entries(groups).map(([time, count]) => {
        const height = Math.max(8, (count / max) * 75);

        return `
            <div class="chart-column">
                <div class="chart-value">${count}</div>
                <div class="chart-bar" style="height:${height}%"></div>
                <div class="chart-label">${time}</div>
            </div>
        `;
    }).join("");
}

function renderIncidents(incidents) {
    const list = $("incidentList");

    if (!incidents.length) {
        list.innerHTML = `<div class="empty">No incidents found.</div>`;
        return;
    }

    list.innerHTML = incidents.map(item => `
        <div class="incident" data-id="${item.id}">
            <div class="incident-top">
                <div>
                    <div class="incident-message">${escapeHtml(item.log_message)}</div>
                    <div class="incident-type">Type: ${escapeHtml(item.type)}</div>
                </div>
                <div class="badge ${item.severity.toLowerCase()}">
                    ${item.severity}
                </div>
            </div>
        </div>
    `).join("");

    document.querySelectorAll(".incident").forEach(card => {
        card.addEventListener("click", () => {
            openIncident(Number(card.dataset.id));
        });
    });
}

function escapeHtml(value) {
    return String(value)
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#039;");
}

async function openIncident(id) {
    try {
        const [incident, analysis] = await Promise.all([
            api(`/incidents/${id}`),
            api(`/incidents/${id}/analysis`)
        ]);

        $("detailId").textContent = `#${incident.id}`;
        $("detailType").textContent = incident.type;
        $("detailSeverity").textContent = incident.severity;
        $("detailLog").textContent = incident.log_message;
        $("detailAction").textContent = analysis.recommended_action;
        $("detailAnalysis").textContent = analysis.analysis;
        $("detailCause").textContent = analysis.possible_cause;

        const risk = $("detailRisk");
        risk.textContent = analysis.risk_level;
        risk.className = "risk-box";

        if (analysis.risk_level === "MEDIUM RISK") {
            risk.classList.add("medium");
        } else if (analysis.risk_level === "LOW RISK") {
            risk.classList.add("low");
        }

        $("modal").classList.remove("hidden");
    } catch (error) {
        showToast(error.message);
    }
}

async function analyzeLogs() {
    try {
        const result = await api("/analyze", { method: "POST" });

        showToast(
            `Log analysis completed — Total incidents: ${result.total_incidents}`
        );

        await loadStatus();
        await loadIncidents();
    } catch (error) {
        showToast(error.message);
    }
}

function filterIncidents() {
    const search = $("searchInput").value.trim().toLowerCase();
    const severity = $("severityFilter").value;

    const filtered = allIncidents.filter(item => {
        const matchesSearch =
            !search ||
            item.log_message.toLowerCase().includes(search) ||
            item.type.toLowerCase().includes(search) ||
            item.severity.toLowerCase().includes(search);

        const matchesSeverity =
            severity === "ALL" || item.severity === severity;

        return matchesSearch && matchesSeverity;
    });

    renderIncidents(filtered);
}

function showToast(message) {
    const toast = $("toast");
    toast.textContent = message;
    toast.classList.remove("hidden");

    clearTimeout(window.toastTimer);
    window.toastTimer = setTimeout(() => {
        toast.classList.add("hidden");
    }, 3000);
}

$("refreshBtn").addEventListener("click", async () => {
    await loadStatus();
    await loadIncidents();
});

$("analyzeBtn").addEventListener("click", analyzeLogs);
$("searchInput").addEventListener("input", filterIncidents);
$("severityFilter").addEventListener("change", filterIncidents);

$("closeModal").addEventListener("click", () => {
    $("modal").classList.add("hidden");
});

$("modal").addEventListener("click", (event) => {
    if (event.target === $("modal")) {
        $("modal").classList.add("hidden");
    }
});

document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") {
        $("modal").classList.add("hidden");
    }
});

async function startDashboard() {
    await loadStatus();
    await loadIncidents();

    setInterval(loadStatus, 10000);
}

startDashboard();
