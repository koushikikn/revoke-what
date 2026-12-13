
const scenarioSelect = document.getElementById("scenario");

const descriptions = {
    normal: "All services receive revocation notifications.",
    delayed: "Legacy API enforces revocation after six steps.",
    lost: "Legacy API never receives its revocation notification."
};

function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
}

async function api(path, body = {}) {
    const response = await fetch(path, {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(body)
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.error || "Request failed");
    }

    return data;
}

function showError(error) {
    alert(error.message || "Something went wrong.");
}

function renderServices(state, audit = null) {
    const container = document.getElementById("services");
    container.innerHTML = "";

    state.services.forEach(service => {
        const result = audit?.results.find(
            item => item.service === service.name
        );

        const card = el("article", "service-card");
        card.append(
            el("h3", "", service.name),
            el("p", "resource", service.resource)
        );

        const accepted = result?.accepted;

        card.append(
            el(
                "div",
                accepted === true
                    ? "service-status accepted"
                    : accepted === false
                        ? "service-status rejected"
                        : "service-status",
                accepted === true
                    ? "ACCEPTED"
                    : accepted === false
                        ? "REJECTED"
                        : "NOT TESTED"
            ),
            el(
                "p",
                "service-meta",
                service.notification_received
                    ? "Notification received"
                    : state.revocation_requested_at === null
                        ? "Awaiting revocation"
                        : "Notification not received"
            ),
            el(
                "p",
                "service-meta",
                `${service.successful_attempts} successful attempts`
            )
        );

        container.appendChild(card);
    });
}

function renderAudit(audit) {
    const container = document.getElementById("audit-results");
    container.innerHTML = "";

    const message = audit.unknown_services.length
        ? "Some checks failed. Results are inconclusive."
        : audit.complete
            ? "All services rejected the original credential."
            : `${audit.still_accepted.length} service(s) still grant access.`;

    container.appendChild(
        el(
            "div",
            audit.unknown_services.length
                ? "audit-summary incomplete"
                : audit.complete
                    ? "audit-summary complete"
                    : "audit-summary incomplete",
            message
        )
    );

    audit.results.forEach(result => {
        const row = el("div", "result-row");

        const label = result.accepted === true
            ? `HTTP ${result.http_status} / GRANTED`
            : result.accepted === false
                ? `HTTP ${result.http_status} / DENIED`
                : "CHECK FAILED";

        row.append(
            el("span", "result-name", result.service),
            el(
                "span",
                result.accepted === true
                    ? "result-value danger"
                    : result.accepted === false
                        ? "result-value success"
                        : "result-value",
                label
            )
        );

        container.appendChild(row);
    });
}

function renderContainment(results) {
    const container = document.getElementById("containment-results");
    container.innerHTML = "";

    results.forEach(result => {
        const row = el("div", "result-row");

        row.append(
            el("span", "result-name", result.service),
            el(
                "span",
                result.contained || !result.was_accepted
                    ? "result-value success"
                    : "result-value danger",
                result.contained
                    ? "CONTAINED / REPLAY DENIED"
                    : result.was_accepted
                        ? "CONTAINMENT FAILED"
                        : "ALREADY DENIED"
            )
        );

        container.appendChild(row);
    });
}

function renderMetrics(audit, state) {
    document.getElementById("metric-residual").textContent =
        audit.unknown_services.length
            ? "Unknown"
            : audit.still_accepted.length;

    document.getElementById("metric-attempts").textContent =
        audit.successful_unauthorized_attempts;

    document.getElementById("metric-time").textContent =
        audit.steps_since_revocation === null
            ? "—"
            : `${audit.steps_since_revocation} steps`;

    const containment = !state.containment_performed
        ? "NOT RUN"
        : state.containment_results.every(
            result => !result.was_accepted || result.contained
        )
            ? "VERIFIED"
            : "FAILED";

    document.getElementById("metric-containment").textContent =
        containment;

    const verdict = document.getElementById("verdict");

    if (audit.unknown_services.length) {
        verdict.textContent = "INCONCLUSIVE";
        verdict.className = "verdict neutral";
    } else {
        verdict.textContent = audit.complete
            ? "REVOCATION COMPLETE"
            : "REVOCATION INCOMPLETE";

        verdict.className = audit.complete
            ? "verdict success"
            : "verdict danger";
    }
}

async function refresh() {
    const response = await fetch("/api/state");

    if (!response.ok) {
        throw new Error("Could not load experiment state.");
    }

    const data = await response.json();
    const state = data.state;

    scenarioSelect.value = state.scenario;

    document.getElementById("scenario-description").textContent =
        descriptions[state.scenario];

    document.getElementById("account-status").textContent =
        state.account_disabled ? "DISABLED" : "ACTIVE";

    document.getElementById("account-status").className =
        state.account_disabled ? "status-pill disabled" : "status-pill";

    document.getElementById("step").textContent = state.step;

    renderServices(state);

    document.getElementById("revoke").disabled =
        state.revocation_requested_at !== null;

    document.getElementById("advance").disabled =
        state.revocation_requested_at === null;

    document.getElementById("audit").disabled =
        state.revocation_requested_at === null;

    document.getElementById("contain").disabled =
        state.revocation_requested_at === null ||
        state.containment_performed;
}

function clearResults() {
    document.getElementById("audit-results").innerHTML =
        '<p class="empty-state">No audit performed yet.</p>';

    document.getElementById("containment-results").innerHTML =
        '<p class="empty-state">Awaiting containment.</p>';

    document.getElementById("verdict").textContent = "NOT AUDITED";
    document.getElementById("verdict").className = "verdict neutral";

    [
        "metric-residual",
        "metric-attempts",
        "metric-time",
        "metric-containment"
    ].forEach(id => {
        document.getElementById(id).textContent = "—";
    });
}

document.getElementById("reset").addEventListener("click", async () => {
    try {
        await api("/api/reset", {scenario: scenarioSelect.value});
        clearResults();
        await refresh();
    } catch (e) {
        showError(e);
    }
});

document.getElementById("revoke").addEventListener("click", async () => {
    try {
        await api("/api/revoke");
        await refresh();
    } catch (e) {
        showError(e);
    }
});

document.getElementById("advance").addEventListener("click", async () => {
    try {
        await api("/api/advance", {steps: 1});
        await refresh();
    } catch (e) {
        showError(e);
    }
});

document.getElementById("audit").addEventListener("click", async () => {
    try {
        const data = await api("/api/audit");

        renderAudit(data.audit);
        renderMetrics(data.audit, data.state);
        renderServices(data.state, data.audit);
    } catch (e) {
        showError(e);
    }
});

document.getElementById("contain").addEventListener("click", async () => {
    try {
        const data = await api("/api/contain");

        renderContainment(data.containment_results);
        renderAudit(data.audit);
        renderMetrics(data.audit, data.state);
        renderServices(data.state, data.audit);

        document.getElementById("contain").disabled = true;
    } catch (e) {
        showError(e);
    }
});

scenarioSelect.addEventListener("change", async () => {
    try {
        await api("/api/reset", {scenario: scenarioSelect.value});
        clearResults();
        await refresh();
    } catch (e) {
        showError(e);
    }
});

refresh().catch(showError);



