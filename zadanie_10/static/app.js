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
let devices = [];
let checkoutDevice = null;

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
        input.min = String(meta[field.min] ?? field.min);
    }

    if (field.max !== undefined) {
        input.max = String(meta[field.max] ?? field.max);
    }

    if (field.pattern !== undefined) {
        input.pattern = field.pattern;
    }

    if (field.placeholder !== undefined) {
        input.placeholder = field.placeholder;
    }

    if (field.integer && field.type === "number") {
        input.step = "1";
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

function openEditor(device = null) {
    checkoutDevice = device;

    const fields = device
        ? [makeField({
            name: "due_date",
            label: "Termin zwrotu",
            type: "date",
            min: "today",
        }, "edit")]
        : meta.fields.map((field) => makeField(field, "edit"));

    byId("editor-title").textContent = device
        ? `Pobierz: ${device.name}`
        : "Dodaj urządzenie";
    byId("editor-fields").replaceChildren(...fields);
    clearErrors(byId("editor-form"));
    byId("editor").showModal();
}

byId("add").addEventListener("click", () => openEditor());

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

        if (checkoutDevice) {
            await api(`apparatus/${checkoutDevice.id}/checkout`, "POST", data);
            byId("notice").textContent = "Urządzenie zostało pobrane.";
        } else {
            data.calib_year = Number(data.calib_year);
            await api("apparatus", "POST", data);
            byId("notice").textContent = "Urządzenie zostało dodane.";
        }

        byId("editor").close();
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

    const visible = byId("local-toggle").checked
        ? devices.filter((device) => device.days_overdue > 0)
        : devices;

    byId("row-count").textContent = String(visible.length);
    byId("empty").hidden = visible.length > 0;

    for (const device of visible) {
        const row = element("tr");

        if (device.days_overdue > 0) {
            row.classList.add("row-danger");
        }

        for (const [key] of meta.columns) {
            const cell = element("td");
            cell.textContent = String(device[key] ?? "-");
            if (key === "days_overdue" && device.days_overdue > 0) {
                cell.textContent += " (po terminie)";
            }

            row.append(cell);
        }

        const actions = element("td");
        const checkedOut = device.due_date !== null;
        const button = element(
            "button",
            checkedOut ? "Oddaj" : "Pobierz",
            "quiet"
        );
        button.type = "button";

        button.addEventListener("click", async () => {
            if (!checkedOut) {
                openEditor(device);
                return;
            }

            button.disabled = true;
            byId("list-error").textContent = "";

            try {
                await api(`apparatus/${device.id}/checkout`, "DELETE");
                byId("notice").textContent = "Urządzenie zostało oddane.";
                await refresh();
            } catch (error) {
                const messages = Array.isArray(error.details)
                    ? error.details.map((item) => item.msg).join(" ")
                    : "";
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


function renderSummary(summary) {
    const cards = [];
    const values = [
        ["Po terminie", summary.count],
        ["Dni opóźnienia łącznie", summary.total_days_overdue],
    ];

    for (const [title, value] of values) {
        const card = element("div", undefined, "metric");
        card.append(
            element("p", title),
            element("strong", String(value))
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
    const listPath = query ? `apparatus?${query}` : "apparatus";

    try {
        const [list, summary] = await Promise.all([
            api(listPath),
            api("overdue"),
        ]);

        devices = list;
        renderRows();
        renderSummary(summary);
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

        if (meta.toggle) {
            byId("toggle-wrap").hidden = false;
            byId("toggle-label").textContent = meta.toggle;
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