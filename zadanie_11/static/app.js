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
let bookings = [];

function label(value) {
    return String(value);
}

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
        input.min = field.min;
    }

    if (field.max !== undefined) {
        input.max = field.max;
    }

    if (field.type === "select") {
        if (field.required === false) {
            const allOption = element("option", "Wszystkie");
            allOption.value = "";
            input.append(allOption);
        }

        for (const value of field.options) {
            const option = element("option", label(value));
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
    byId("editor-title").textContent = "Nowa rezerwacja";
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
        data.duration_min = Number(data.duration_min);

        await api("pitch_slots", "POST", data);
        byId("editor").close();
        byId("notice").textContent = "Rezerwacja została dodana.";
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

    byId("row-count").textContent = String(bookings.length);
    byId("empty").hidden = bookings.length > 0;

    for (const booking of bookings) {
        const row = element("tr");

        for (const [key] of meta.columns) {
            const cell = element("td");
            cell.textContent = String(booking[key] ?? "-");
            row.append(cell);
        }

        const actions = element("td");
        const button = element("button", "Usuń", "quiet");
        button.type = "button";

        button.addEventListener("click", async () => {
            if (!window.confirm("Usunąć tę rezerwację?")) return;

            button.disabled = true;
            byId("list-error").textContent = "";

            try {
                await api(`pitch_slots/${booking.id}`, "DELETE");
                byId("notice").textContent = "Rezerwacja została usunięta.";
                await refresh();
            } catch (error) {
                const messages = error.details
                    ?.map((item) => item.msg)
                    .join(" ");
                byId("list-error").textContent = messages || error.message;
            } finally {
                button.disabled = false;
            }
        });

        actions.append(button);
        row.append(actions);
        tableBody.append(row);
    }
}

function renderSummary(usage) {
    const cards = [];

    for (const [pitch, minutes] of Object.entries(usage)) {
        const card = element("div", undefined, "metric");
        card.append(
            element("p", label(pitch)),
            element("strong", `${minutes} min`)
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
    const listPath = query ? `pitch_slots?${query}` : "pitch_slots";

    try {
        const [list, usage] = await Promise.all([
            api(listPath),
            api("usage"),
        ]);

        bookings = list;
        renderRows();
        renderSummary(usage);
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

async function start() {
    try {
        meta = await api("meta");
        document.title = meta.title;

        for (const id of ["title", "page-title", "brand-name"]) {
            byId(id).textContent = meta.title;
        }

        byId("mark").textContent = `D.${String(meta.number).padStart(2, "0")}`;
        byId("task-number").textContent = `ZADANIE ${meta.number} · WERSJA D`;

        for (const [, heading] of meta.columns) {
            const cell = element("th", heading);
            cell.scope = "col";
            byId("head").append(cell);
        }

        const actionHeading = element("th", "Akcja");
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