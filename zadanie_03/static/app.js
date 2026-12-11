const byId = (id) => document.getElementById(id);

function element(tag, text, className) {
    const node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    if (className) node.className = className;
    return node;
}

let meta = null;
let csrfToken = "";
let registerMode = false;
let events = [];

async function api(path, method = "GET", data) {
    const headers = {};

    if (data !== undefined) {
        headers["Content-Type"] = "application/json";
    }

    if (method !== "GET" && csrfToken) {
        headers["X-CSRF-Token"] = csrfToken;
    }

    const response = await fetch(`/api/${path}`, {
        method,
        headers,
        credentials: "same-origin",
        body: data === undefined ? undefined : JSON.stringify(data),
    });

    const body = response.status === 204 ? null : await response.json();

    if (!response.ok) {
        const error = new Error("Nie udało się wykonać operacji.");
        error.details = body?.detail;
        error.status = response.status;
        throw error;
    }

    return body;
}

function clearErrors(form) {
    form.querySelectorAll("[data-error]").forEach((item) => {
        item.textContent = "";
    });
}

function showErrors(form, error) {
    const details = Array.isArray(error.details)
    ? error.details
    : [{loc: ["form"], msg: error.message}];

    for (const item of details) {
        const field = item.loc?.at(-1);
        const target = [...form.querySelectorAll("[data-error]")]
            .find((node) => node.dataset.error === field)
            ?? form.querySelector('[data-error="form"]');

            if (target) target.textContent = item.msg;
    }
}

function valid(form) {
    clearErrors(form);

    for (const input of form.elements) {
        if (input.willValidate && !input.checkValidity()) {
            const target = [...form.querySelectorAll("[data-error]")]
                .find((node) => node.dataset.error === input.name)
                ?? form.querySelector('[data-error="form"]');

            if (target) target.textContent = input.validationMessage;
            input.focus();
            return false;
        }
    }

    return true;
}

function showAuth() {
    csrfToken = "";
    byId("workspace").hidden = true;
    byId("auth").hidden = false;
    byId("logout").hidden = true;
    byId("account").textContent = "";

    if (byId("editor").open) byId("editor").close();
}

async function enter(session) {
    csrfToken = session.csrf_token;
    byId("account").textContent = session.email;
    byId("auth").hidden = true;
    byId("workspace").hidden = false;
    byId("logout").hidden = false;
    await refresh();
}

byId("auth-switch").addEventListener("click", () => {
    registerMode = !registerMode;
    byId("auth-heading").textContent = registerMode ? "Utwórz konto" : "Zaloguj się";
    byId("auth-submit").textContent = registerMode ? "Zarejestruj" : "Zaloguj";
    byId("auth-switch").textContent = registerMode
        ? "Masz już konto? Zaloguj się"
        : "Nie masz konta? Zarejestruj się";
    byId("password").autocomplete = registerMode
        ? "new-password"
        : "current-password";
    clearErrors(byId("auth-form"));
})

byId("auth-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const form = event.currentTarget;
    if (!valid(form)) return;

    const button = byId("auth-submit");
    button.disabled = true;

    try {
        const data = Object.fromEntries(new FormData(form));

        if (registerMode) {
            await api("register", "POST", data);
            byId("auth-switch").click();
            byId("notice").textContent = "Konto utworzone. Teraz zaloguj się.";
        } else {
            await enter(await api("login", "POST", data));
        }
    } catch (error) {
        showErrors(form, error);
    } finally {
        button.disabled = false;
    }
});

byId("logout").addEventListener("click", async () => {
    try {
        await api("logout", "POST");
        showAuth();
        byId("notice").textContent = "Wylogowano.";
    } catch (error) {
        byId("notice").textContent = error.message;
    }
});

function makeField(field, prefix) {
    const wrapper = element("div", undefined, "field");
    const fieldId = `${prefix}-${field.name}`;
    const fieldLabel = element("label", field.label);
    fieldLabel.htmlFor = fieldId;

    let input;
    if (field.type === "textarea") {
        input = element("textarea");        
    } else if (field.type === "select") {
        input = element("select");
    } else {
        input = element("input");
        input.type = field.type || "text";
    }

    input.id = fieldId;
    input.name = field.name;
    input.required = field.required !== false;

    if (field.minlength !== undefined) {
        input.setAttribute("minlength", field.minlength);
    }

    if (field.maxlength !== undefined) {
        input.setAttribute("maxlength", field.maxlength);
    }

    if (field.min !== undefined) {
        input.min = String(meta[field.min] ?? field.min);
    }

    if (field.max !== undefined) {
        input.max = String(meta[field.max] ?? field.max);
    }

    if (field.integer && field.type === "number") {
        input.step = "1";
    }

    if (field.type === "date") {
        input.value = meta.today;
    }

    if (field.type === "select") {
        if (field.required === false) {
            const allOption = element("option", "Wszystkie");
            allOption.value = "";
            input.append(allOption);
        }

        for (const value of field.options) {
            const option = element("option", String(value));
            option.value = value;
            input.append(option);
        }
    }

    const error = element("p", "", "error");
    error.id = `${fieldId}-error`;
    error.dataset.error = field.name;
    input.setAttribute("aria-describedby", error.id);

    wrapper.append(fieldLabel, input, error);
    return wrapper;
}

function openEditor() {
    const fields = meta.fields.map((field) => makeField(field, "edit"));
    byId("editor-title").textContent = "Ogłoś zawody";
    byId("editor-fields").replaceChildren(...fields);
    clearErrors(byId("editor-form"));
    byId("editor").showModal();
}

byId("add").addEventListener("click", openEditor);

for (const id of ["close-editor", "cancel-editor"]) {
    byId(id).addEventListener("click", () => byId("editor").close());
}

byId("editor-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const form = event.currentTarget;
    if (!valid(form)) return;

    const button = form.querySelector('button[type="submit"]');
    button.disabled = true;
    
    try {
        const data = Object.fromEntries(new FormData(form));
        data.capacity = Number(data.capacity);
        await api("events", "POST", data);
        byId("editor").close();
        byId("notice").textContent = "Zawody zostały ogłoszone.";
        await refresh();
    } catch (error) {
        showErrors(form, error);
    } finally {
        button.disabled = false;
    }
});

function renderRows() {
    const tableBody = byId("rows");
    tableBody.replaceChildren();

    const visibleEvents = byId("local-toggle").checked
        ? events.filter((item) => item.free > 0)
        : events;

    byId("row-count").textContent = String(visibleEvents.length);
    byId("empty").hidden = visibleEvents.length > 0;
    byId("empty").textContent = byId("local-toggle").checked
        ? "Brak zawodów z wolnymi miejscami."
        : "Brak zawodów. Ogłoś pierwsze zawody, aby rozpocząć.";

    for (const competition of visibleEvents) {
        const row = element("tr");
        if (competition.free === 0) {
            row.classList.add("row-full");
        }

        for (const [key] of meta.columns) {
            const cell = element("td");
            const value = competition[key] ?? "-";

            cell.textContent =
                value === null || value === undefined ? "-" : String(value);

            if (key === "free" && competition.free === 0) {
                cell.append(" ", element("span", "Komplet", "badge"));
            }  

            row.append(cell);
        }

        const actions = element("td");
        const actionError = element("p", "", "error");
        actionError.setAttribute("role", "alert");

        if (competition.mine || competition.free > 0) {
            const withdrawing = competition.mine;
            const button = element(
                "button",
                withdrawing ? "Wycofaj" : "Zgłoś się",
                "quiet"
            );
            button.type = "button";

            button.addEventListener("click", async () => {
                button.disabled = true;
                actionError.textContent = "";

                try {
                    const path = `events/${competition.id}/signup`;
                    await api(path, withdrawing ? "DELETE" : "POST");
                    byId("notice").textContent = withdrawing
                        ? "Wycofano zapis."
                        : "Zapisano na zawody.";
                    await refresh();
                } catch (error) {
                    const messages = error.details
                        ?.map((item) => item.msg)
                        .join(" ");
                    actionError.textContent = messages || error.message;
                } finally {
                    button.disabled = false;
                }
            });

            actions.append(button);
        } else {
            actions.append(element("span", "Brak miejsc", "badge"));
        }

        actions.append(actionError);
        row.append(actions);

        tableBody.append(row);
    }
}

function renderSummary(summary) {
    const cards = [];

    const fullCard = element("div", undefined, "metric");
    fullCard.append (
        element("p", "Z kompletem"),
        element("strong", String(summary.full_count))
    );
    cards.push(fullCard);

    for (const item of summary.items) {
        const card = element("div", undefined, "metric");
        card.append(
            element("p", item.name),
            element("strong", `${item.percent}%`)
        );
        cards.push(card);
    }

    byId("summary").replaceChildren(...cards);
}

async function refresh() {
    byId("list-error").textContent = "";

    const params = new URLSearchParams();
    for (const [name, value] of new FormData(byId("filters"))) {
        if (value) params.set(name, value);
    }

    const query = params.toString();
    const listPath = query ? `events?${query}` : "events";

    try {
        const [list, occupancy] = await Promise.all([
            api(listPath),
            api("occupancy"),
        ]);

        events = list;
        renderRows();
        renderSummary(occupancy);
    } catch (error) {
        const messages = error.details
            ?.map((item) => item.msg)
            .join(" ");
        byId("list-error").textContent = messages || error.message;

        if (error.status === 401) showAuth();
    }
}

byId("filters").addEventListener("submit", (event) => {
    event.preventDefault();
    refresh();
});

byId("local-toggle").addEventListener("change", renderRows);

async function start() {
    try {
        meta = await api("meta");
        document.title = meta.title;

        for (const id of ["title", "page-title", "brand-name"]) {
            byId(id).textContent = meta.title;
        }

        byId("mark").textContent = `D.${String(meta.number).padStart(2, "0")}`;
        byId("task-number").textContent = `ZADANIE ${meta.number} · WERSJA D`;
        byId("toggle-wrap").hidden = false;
        byId("toggle-label").textContent = meta.toggle;

        for (const [, heading] of meta.columns) {
            const cell = element("th", heading);
            cell.scope = "col";
            byId("head").append(cell);
        }

        const actionHeading = element("th", "Twój zapis");
        actionHeading.scope = "col";
        byId("head").append(actionHeading);

        for (const field of meta.filters ?? []) {
            byId("filters").append(makeField(field, "filter"));
        }

        if (meta.filters?.length) {
            const button = element("button", "Filtruj", "quiet");
            button.type = "submit";
            byId("filters").append(button);
        }

        try {
            const session = await api("me");
            await enter(session);
        } catch (error) {
            showAuth();
            if (error.status !== 401) {
                byId("notice").textContent = error.message;
            }
        }
    } catch (error) {
        byId("title").textContent = "Nie udało się uruchomić strony";
        byId("notice").textContent = error.message;
    }
}

start();