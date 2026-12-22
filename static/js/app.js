/* Twist Tester UI prototype. No hardware commands, network calls or database. */
"use strict";

const $ = (id) => document.getElementById(id);
function showScreen(name) {
  // Share one table between Home and both test modes.
  if (name !== "login") {
    const container = name === "home" ? $("home-readings") : $("test-results");
    if (name === "home") container.appendChild($("readings-panel"));
    else $("reading-form").after($("readings-panel"));
  }
  $("login").hidden = name !== "login";
  $("application").hidden = name === "login";
  $("home").hidden = name !== "home";
  $("test-screen").hidden = name !== "test";
  window.scrollTo(0, 0);
}

// Load Qt's built-in WebChannel script only inside the desktop application.
// Opening index.html directly in a browser remains useful for UI previews.
const desktopApp = typeof qt !== "undefined" && Boolean(qt.webChannelTransport);
const bridgeReady = new Promise((resolve) => {
  if (!desktopApp) return resolve(null);
  const script = document.createElement("script");
  script.src = "qrc:///qtwebchannel/qwebchannel.js";
  const timeout = setTimeout(() => resolve(null), 5000);
  script.onload = () => {
    new QWebChannel(qt.webChannelTransport, (channel) => {
      clearTimeout(timeout);
      resolve(channel.objects.bridge || null);
    });
  };
  script.onerror = () => {
    clearTimeout(timeout);
    resolve(null);
  };
  document.head.appendChild(script);
});

$("login-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const submit = $("login-form").querySelector('button[type="submit"]');
  submit.disabled = true;
  $("login-error").hidden = true;
  const username = $("username").value.trim();
  const password = $("password").value;
  try {
    const bridge = await bridgeReady;
    if (desktopApp && !bridge) {
      throw new Error("Python bridge unavailable. Restart the application.");
    }

    // Demo authentication only, including the browser-only preview fallback.
    const valid = bridge
      ? await new Promise(resolve => bridge.validateLogin(username, password, resolve))
      : username === "admin" && password === "admin123";

    if (!valid) throw new Error("Incorrect username or password.");
    $("login-form").reset();
    $("password").type = "password";
    $("show-password").textContent = "Show";
    $("show-password").setAttribute("aria-label", "Show password");
    showScreen("home");
    $("home-start").focus();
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

function openModeDialog() {
  $("mode-dialog").hidden = false;
  $("application").inert = true;
  $("manual-mode").focus();
}

function closeModeDialog(focusHome = true) {
  $("mode-dialog").hidden = true;
  $("application").inert = false;
  if (focusHome) $("home-start").focus();
}

$("home-start").addEventListener("click", openModeDialog);
$("cancel-mode").addEventListener("click", () => closeModeDialog());
$("mode-dialog").addEventListener("click", (event) => {
  if (event.target === $("mode-dialog")) closeModeDialog();
});
document.addEventListener("keydown", (event) => {
  if ($("mode-dialog").hidden) return;
  if (event.key === "Escape") closeModeDialog();
  if (event.key === "Tab") {
    const buttons = [...$("mode-dialog").querySelectorAll("button")];
    if (event.shiftKey && document.activeElement === buttons[0]) {
      event.preventDefault();
      buttons[buttons.length - 1].focus();
    } else if (!event.shiftKey && document.activeElement === buttons[buttons.length - 1]) {
      event.preventDefault();
      buttons[0].focus();
    }
  }
});

const parameters = $("parameter-form");
const fields = parameters.elements;
const reading = $("reading");
const body = $("readings-body");
const sampleCount = body.rows.length;
const overview = document.querySelector(".summary");
const sampleOverview = overview.cloneNode(true);
const entries = [];
let manualSettings = {};
let draft = "";

function updateTable(automatic = false) {
  const count = automatic ? 0 : entries.length;
  $("reading-count").textContent = (sampleCount + count) + " tests";
  $("data-source").textContent = automatic ? "Sample data - Read only"
    : sampleCount + " samples + " + count + " manual";
  $("undo").disabled = !count;
  $("reading-unit").textContent = fields.twistUnit.value;
  $("entry-message").textContent = "Press Enter or Add reading to append a row in the selected unit.";
  if (!count) {
    overview.innerHTML = sampleOverview.innerHTML;
  } else {
    const last = entries[count - 1];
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
  body.lastElementChild.scrollIntoView({block: "center"});
});
window.addEventListener("scroll", () => {
  $("page-top").hidden = window.scrollY < 40;
});
$("page-top").addEventListener("click", () => window.scrollTo(0, 0));

function revealLatestReading() {
  const form = $("reading-form");
  $("test-results").style.setProperty("--entry-height", form.offsetHeight + "px");
  reading.focus({preventScroll: true});
  body.lastElementChild.scrollIntoView({block: "nearest"});
}

parameters.addEventListener("submit", event => event.preventDefault());
fields.twistUnit.addEventListener("change", () => {
  $("reading-unit").textContent = fields.twistUnit.value;
});
$("reading-form").addEventListener("submit", event => {
  event.preventDefault();
  if (!parameters.reportValidity() || !reading.value) return;
  const unit = fields.twistUnit.value;
  const value = reading.value;
  const row = body.insertRow();
  const machine = fields.machine.value;
  entries.push({row, machine, lot: fields.lot.value, unit, value});
  const cells = [body.rows.length, machine, unit === "TPI" ? value : "",
    unit === "TPM" ? value : "", ""];
  cells.forEach(text => { row.insertCell().textContent = text; });
  reading.value = "";
  updateTable();
  revealLatestReading();
});
$("undo").addEventListener("click", () => {
  if (entries.length) entries.pop().row.remove();
  updateTable();
  revealLatestReading();
});

function selectMode(title) {
  const manual = title === "Manual Mode";
  $("parameter-fields").disabled = !manual;
  $("reading-form").hidden = !manual;
  $("test-status").textContent = manual ? "Manual entry" : "Read only";
  $("mode-description").textContent = manual ? "Set the parameters, then enter each reading." : "Fixed sample readings and statistics.";
  parameters.reset();
  if (manual) {
    for (const [name, value] of Object.entries(manualSettings)) fields.namedItem(name).value = value;
    reading.value = draft;
  }
  $("statistics").hidden = manual;
  entries.forEach(entry => { entry.row.hidden = !manual; });
  $("mode-title").textContent = title;
  closeModeDialog(false);
  showScreen("test");
  updateTable(!manual);
  if (manual) revealLatestReading();
}

$("manual-mode").addEventListener("click", () => selectMode("Manual Mode"));
$("automatic-mode").addEventListener("click", () => selectMode("Automatic Mode"));
$("home-stop").addEventListener("click", () => {
  $("home-status").parentElement.classList.add("stopped");
  $("home-status").textContent = "Stopped";
});
$("back-home").addEventListener("click", () => {
  $("home-status").parentElement.classList.remove("stopped");
  $("home-status").textContent = "Ready";
  if (!$("parameter-fields").disabled) {
    manualSettings = Object.fromEntries(new FormData(parameters));
    draft = reading.value;
  }
  showScreen("home");
  entries.forEach(entry => { entry.row.hidden = false; });
  updateTable();
});
$("logout").addEventListener("click", () => {
  $("home-status").parentElement.classList.remove("stopped");
  $("home-status").textContent = "Ready";
  entries.forEach(entry => entry.row.remove());
  entries.length = 0;
  manualSettings = {};
  draft = reading.value = "";
  parameters.reset();
  updateTable(true);
  showScreen("login");
  $("username").focus();
});

$("username").focus();
