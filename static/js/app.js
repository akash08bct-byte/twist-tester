"use strict";

const $ = (id) => document.getElementById(id);
function showScreen(name) {
  // Share one table between Home and both test modes.
  if (name !== "login") {
    const container = name === "home" ? $("home-readings") : $("test-results");
    container.appendChild($("readings-panel"));
  }
  $("login").hidden = name !== "login";
  $("application").hidden = name === "login";
  $("home").hidden = name !== "home";
  $("back-home").disabled = true;
  $("test-screen").hidden = name !== "test";
  window.scrollTo(0, 0);
}

let bridge = null;
const desktopApp = typeof qt !== "undefined" && Boolean(qt.webChannelTransport);
const submit = $("login-form").querySelector('button[type="submit"]');

function openHome() {
  showScreen("home");
  updateTable();
  fields.operator.focus();
}

function showLogin() {
  showScreen("login");
  submit.disabled = false;
  $("username").focus();
}

document.addEventListener("DOMContentLoaded", function () {
  if (!desktopApp) return showLogin();
  submit.disabled = true;

  function connectionFailed() {
    showScreen("login");
    $("login-error").textContent = "Python bridge unavailable. Restart the application.";
    $("login-error").hidden = false;
  }

  if (typeof QWebChannel !== "function") return connectionFailed();
  const timeout = setTimeout(connectionFailed, 5000);
  new QWebChannel(qt.webChannelTransport, function (channel) {
    clearTimeout(timeout);
    bridge = channel.objects.bridge;

    if (!bridge || typeof bridge.validateLogin !== "function" ||
     typeof bridge.isLoggedIn !== "function" || !bridge.readingReceived || !bridge.plcStatus){ return connectionFailed();}

    bridge.settingsChanged.connect(receiveSettings);
    bridge.load_settings(receiveSettings);

    // Receive PLC readings
    bridge.readingReceived.connect(function(value) {
        console.log("PLC Reading:", value);
        addAutomaticReading(value);
    });

    bridge.settingsChanged.connect(receiveSettings);
    bridge.load_settings(receiveSettings);

    // Receive PLC status
    bridge.plcStatus.connect(function(status) {
        $("test-status").textContent = status;
    });

    $("login-error").hidden = true;
    bridge.isLoggedIn(function(loggedIn) {
        if (loggedIn) {
            openHome();
        } else {
            showLogin();
        }
    });
    console.log("Bridge connected");
  });
});

$("login-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  if (submit.disabled || (desktopApp && !bridge)) return;
  submit.disabled = true;
  $("login-error").hidden = true;
  const username = $("username").value.trim();
  const password = $("password").value;
  try {
    // Demo authentication only, including the browser-only preview fallback.
    const valid = bridge
      ? await new Promise(resolve => bridge.validateLogin(username, password, resolve))
      : username === "admin" && password === "admin123";

    if (!valid) throw new Error("Incorrect username or password.");
    $("login-form").reset();
    $("password").type = "password";
    $("show-password").textContent = "Show";
    $("show-password").setAttribute("aria-label", "Show password");
    openHome();
  } catch (error) {
    $("login-error").textContent = error.message;
    $("login-error").hidden = false;
  } finally {
    submit.disabled = false;
  }
});

$("show-password").addEventListener("click", () => {
  const showing = $("password").type === "text";
  $("password").type = showing ? "password" : "text";
  $("show-password").textContent = showing ? "Show" : "Hide";
  $("show-password").setAttribute("aria-label", showing ? "Show password" : "Hide password");
});

const parameters = $("parameter-form");
const fields = parameters.elements;
const reading = $("reading");
const body = $("readings-body");
const sampleRows = Array.from(body.rows);
let selectedRow = null;
const overview = document.querySelector(".summary");
const sampleOverview = overview.cloneNode(true);
const entries = [];
const modes = { manual: $("manual-mode"), automatic: $("automatic-mode") };
let confirmed = null;
let mode = "";
let running = false;
let completedCount = 0;

const controls = Array.from(parameters.querySelectorAll("[name]"));
const numericControls = new Set(controls.filter(field => field.type === "number"));
let baseline = null;
let saving = false;
const settingsError = $("settings-error");

// Load test parameters
function showSettingsError(message) {
    settingsError.textContent = message;
    settingsError.hidden = !message;
}

function populate(values, previous) {
    for (const field of controls) {
        const value = values[field.name];
        if (previous && previous[field.name] === value) continue;

        const text = value === undefined ? "" : value;

        if (field.tagName === "SELECT") {
            const extra = field.querySelector("[data-custom]");
            if (extra) extra.remove();
            if (text && !Array.from(field.options).some(option => option.value === text)) {
                const option = new Option(text, text);
                option.dataset.custom = "true";
                field.add(option);
            }
        }

        if (numericControls.has(field)) field.type = "number";
        field.value = text;
        if (numericControls.has(field) && field.value !== text) {
            field.type = "text";
            field.value = text;
        }
    }
}

function receiveSettings(payload) {
    const { values, error } = JSON.parse(payload);
    showSettingsError(error);
    populate(values, baseline);
    baseline = values;
    if (confirmed && !running) reconcileConfirmation();
}

function reconcileConfirmation() {
    if (confirmed && controls.some(field => confirmed[field.name] !== baseline[field.name])) {
        confirmed = null;
        mode = "";
        updateSetup();
    }
}

populate({});

function addAutomaticReading(value) {

    const { machine, lot } = confirmed;

    const result = TwistMath.convertTwist(Number(value))

    const row = body.insertRow();

    const cells = [
        body.rows.length,
        machine,
        TwistMath.format(result.tpi),
        TwistMath.format(result.tpm),
    ];

    cells.forEach(text => {
        row.insertCell().textContent = text;
    });

    enableSelection(row);

    entries.push({
        row,
        machine,
        lot,
        unit: "TPI",
        value: String(value)
    });

    updateTable(false);
    revealLatestReading();
}


function selectRow(row) {
  if (selectedRow) selectedRow.setAttribute("aria-selected", "false");
  selectedRow = row;
  if (row) row.setAttribute("aria-selected", "true");
  $("reset-reading").disabled = !row || !row.cells[2].textContent && !row.cells[3].textContent;
  $("reset-reading").textContent = row ? "Reset #" + row.cells[0].textContent : "Reset row";
}

function enableSelection(row) {
  row.tabIndex = 0;
  row.addEventListener("click", () => selectRow(row));
  row.addEventListener("keydown", event => {
    if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      selectRow(row);
    }
  });
}
sampleRows.forEach(enableSelection);

function updateStatistics() {
  const table = $("stats-body");
  table.textContent = "";
  const rows = Array.from(body.rows).filter(row => !row.hidden);
  ["TPI", "TPM"].forEach((unit, index) => {
    const values = rows.map(row => row.cells[index + 2].textContent).filter(Boolean).map(Number);
    const { average, sd, cv, min, max } = TwistMath.summary(values);
    const row = table.insertRow();
    row.insertCell().textContent = unit;
    for (const value of [average, sd, cv, min, max]) {
      row.insertCell().textContent = TwistMath.format(value);
    }
    if (index < 2) sampleOverview.querySelectorAll("strong")[index + 2].textContent = TwistMath.format(average);
  });
}

$("reset-reading").addEventListener("click", () => {
  if (!selectedRow || selectedRow.hidden) return;
  const entry = entries.find(item => item.row === selectedRow);
  for (const column of [2, 3]) selectedRow.cells[column].textContent = "";
  if (entry) entry.value = "";
  updateTable();
});

function updateTable(automatic = false) {
  updateStatistics();
  const samples = sampleRows.filter(row => !row.hidden && row.cells[2].textContent).length;
  const recorded = entries.filter( entry => !entry.row.hidden && entry.value);
  const count = recorded.length;
  $("reading-count").textContent = (samples + count) + " tests";
  $("data-source").textContent = mode === "automatic" ? "Automatic readings"
    : samples + " samples + " + count + " manual";
  $("undo").disabled = !running || automatic || entries.length <= completedCount;
  $("reading-unit").textContent = confirmed ? confirmed.twistUnit : fields.twistUnit.value;
  if (!count) {
    overview.innerHTML = sampleOverview.innerHTML;
  } else {
    const last = recorded[count - 1];
    const values = [last.machine, last.lot, last.unit, last.value];
    overview.querySelectorAll("strong").forEach((node, i) => {
      node.textContent = values[i];
    });
    overview.children[2].firstElementChild.textContent = "Unit";
    overview.children[3].firstElementChild.textContent = "Last reading";
  }
  $("last-reading").hidden = !count;
}

$("last-reading").addEventListener("click", () => {
  const latest = entries.filter(entry => entry.value).pop();
  if (latest) latest.row.scrollIntoView({ block: "center" });
});
window.addEventListener("scroll", () => {
  $("page-top").hidden = window.scrollY < 40;
});
$("page-top").addEventListener("click", () => window.scrollTo(0, 0));

function revealLatestReading() {
  reading.focus({ preventScroll: true });
  const scroll = body.closest(".table-scroll");
  scroll.scrollTop = scroll.scrollHeight;
}

function updateSetup() {
  $("parameter-status").textContent = confirmed ? "Test Parameters Confirmed" : "";
  $("parameter-fields").disabled = Boolean(confirmed);
  $("new-test").disabled = Boolean(confirmed);
  $("edit-parameters").hidden = !confirmed;
  $("confirm-parameters").hidden = Boolean(confirmed);
  for (const [name, radio] of Object.entries(modes)) {
    radio.disabled = !confirmed || running;
    radio.checked = mode === name;
  }
  $("home-start").disabled = !confirmed || !mode || running;
  $("home-status").parentElement.classList.remove("stopped");
  $("home-status").textContent = !confirmed ? "Confirm parameters to select a mode" : mode ? "Ready" : "Select a mode";
}

function editParameters() {
  confirmed = null;
  mode = "";
  selectRow(null);
  updateSetup();
  fields.operator.focus();
}

$("edit-parameters").addEventListener("click", () => {
  if (!running) editParameters();
});
$("new-test").addEventListener("click", () => {
  if (running || confirmed) return;
  populate(baseline || {});
  parameters.querySelectorAll("input").forEach(input => { input.value = ""; });
  editParameters();
});

parameters.addEventListener("submit", event => {
    event.preventDefault();

    if (running || confirmed || !parameters.reportValidity()) return;

    if (!bridge || typeof bridge.save_parameters !== "function") {
        alert("Python bridge unavailable.");
        return;
    }

    const values = Object.fromEntries(new FormData(parameters));

    if (saving || !baseline) return;
    saving = true;
    bridge.save_parameters(JSON.stringify({ values, baseline }), function(payload) {
        saving = false;
        const result = JSON.parse(payload);
        if (result.error) {
            showSettingsError(result.error);
            return;
        }
        showSettingsError("");
        populate(result.values);
        baseline = result.values;
        const parameterId = result.id;

        confirmed = Object.assign({}, result.values);
        confirmed.parameter_id = parameterId;

        console.log("Parameters saved successfully. ID:", parameterId);

        updateSetup();
    });
});

for (const [name, radio] of Object.entries(modes)) {
  radio.addEventListener("change", () => {
    if (!confirmed || running) return;
    mode = name;
    updateSetup();
  });
}

$("reading-form").addEventListener("submit", event => {
    event.preventDefault();

    if (!running || mode !== "manual" || !reading.reportValidity()) return;

    const { machine, lot } = confirmed;
    const value = Number(reading.value);
    const result = TwistMath.convertTwist(value);

    let row = selectedRow;

    if (!row) {
        row = body.insertRow();
        enableSelection(row);

        const cells = [
            body.rows.length,
            machine,
            TwistMath.format(result.tpi),
            TwistMath.format(result.tpm)
        ];

        cells.forEach(text => {
            row.insertCell().textContent = text;
        });
    } else {
        row.cells[1].textContent = machine;
        row.cells[2].textContent = TwistMath.format(result.tpi);
        row.cells[3].textContent = TwistMath.format(result.tpm);
    }

    let entry = entries.find(item => item.row === row);

    if (entry) {
        entry.machine = machine;
        entry.lot = lot;
        entry.unit = "TPI";
        entry.value = String(value);
    } else {
        entries.push({
            row,
            machine,
            lot,
            unit: "TPI",
            value: String(value)
        });
    }

    reading.value = "";
    selectRow(null);

    updateTable();
    revealLatestReading();
});

$("undo").addEventListener("click", () => {
  if (!running || mode !== "manual" || entries.length <= completedCount) return;
  selectRow(null);
  entries.pop().row.remove();
  updateTable();
  revealLatestReading();
});

$("home-start").addEventListener("click", () => {
  if (running || !confirmed || !mode) return;
  selectRow(null);
  running = true;
  updateSetup();
  const manual = mode === "manual";
  sampleRows.forEach(row => {row.hidden = !manual;});
  $("test-screen").dataset.mode = mode;
  $("test-stop").disabled = false;
  $("test-status").textContent = "Running";
  $("mode-title").textContent = manual ? "Manual Mode" : "Automatic Mode";
  $("mode-description").textContent = manual ? "Press Enter to add a reading." : "PLC readings and statistics.";
  $("reading-form").hidden = !manual;
  entries.forEach(entry => { entry.row.hidden = !manual; });
  showScreen("test");

  if (mode === "automatic") {
      if (!bridge) {
          $("test-status").textContent = "Python bridge unavailable";
          return;
      }
      bridge.start_automatic();
  }

  updateTable(false);
  if (manual) reading.focus({ preventScroll: true });
  else $("test-stop").focus();
});

$("test-stop").addEventListener("click", () => {
  if (!running) return;
  running = false;
  completedCount = entries.length;
  $("undo").disabled = true;
  reading.value = "";
  $("reading-form").hidden = true;
  $("test-stop").disabled = true;
  $("test-status").textContent = "Stopped";
  $("mode-description").textContent = "Select Start to continue or Home to change settings.";
  $("back-home").disabled = false;
  if (mode === "automatic" && bridge) {
    bridge.stop_automatic();
  }
  reconcileConfirmation();
  updateSetup();
  $("home-start").focus();
});

$("back-home").addEventListener("click", () => {
  if (running) return;
  selectRow(null);
  mode = "";
  updateSetup();
  $("home-status").parentElement.classList.add("stopped");
  $("home-status").textContent = "Stopped";
  showScreen("home");
  entries.forEach(entry => { entry.row.hidden = false; });
  updateTable();
});
