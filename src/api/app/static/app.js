// Fernhollow Assist chat page. Plain JavaScript, no build step.
const log = document.getElementById("log");
const form = document.getElementById("ask");
const input = document.getElementById("q");
const send = document.getElementById("send");

function addMessage(kind, text) {
  const div = document.createElement("div");
  div.className = `msg ${kind}`;
  const p = document.createElement("p");
  p.textContent = text; // textContent, never innerHTML: model output is untrusted
  div.appendChild(p);
  log.appendChild(div);
  log.scrollTop = log.scrollHeight;
  return div;
}

function addCitations(container, citations, meta) {
  if (citations.length) {
    const list = document.createElement("ol");
    list.className = "cites";
    for (const c of citations) {
      const li = document.createElement("li");
      li.value = c.number;
      li.textContent = `${c.title}${c.section ? " > " + c.section : ""} (${c.source})`;
      list.appendChild(li);
    }
    container.appendChild(list);
  }
  const small = document.createElement("small");
  small.textContent = meta;
  container.appendChild(small);
}

function addStructuredDetails(container, data) {
  if (Array.isArray(data.steps) && data.steps.length) {
    const steps = document.createElement("ol");
    steps.className = "steps";
    for (const step of data.steps) {
      if (typeof step !== "string") continue;
      const li = document.createElement("li");
      li.textContent = step;
      steps.appendChild(li);
    }
    if (steps.children.length) container.appendChild(steps);
  }

  if (Array.isArray(data.safety_warnings) && data.safety_warnings.length) {
    const warnings = document.createElement("div");
    warnings.className = "safety-warnings";
    warnings.setAttribute("role", "note");

    const heading = document.createElement("strong");
    heading.textContent = "Safety warnings";
    warnings.appendChild(heading);

    const list = document.createElement("ul");
    for (const warning of data.safety_warnings) {
      if (typeof warning !== "string") continue;
      const li = document.createElement("li");
      li.textContent = warning;
      list.appendChild(li);
    }
    if (list.children.length) {
      warnings.appendChild(list);
      container.appendChild(warnings);
    }
  }
}

async function ask(question) {
  addMessage("me", question);
  const waiting = addMessage("bot pending", "Searching the documents...");
  send.disabled = true;
  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
    });
    const data = await res.json();
    waiting.remove();
    if (!res.ok) {
      addMessage("bot error", data.detail || `Error ${res.status}`);
      return;
    }
    const div = addMessage("bot", data.answer);
    addStructuredDetails(div, data);
    addCitations(div, data.citations, `${data.model} - ${data.latency_ms} ms`);
  } catch (err) {
    waiting.remove();
    addMessage("bot error", "Could not reach the API. Is it running?");
  } finally {
    send.disabled = false;
    input.focus();
  }
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const question = input.value.trim();
  if (!question) return;
  input.value = "";
  ask(question);
});

for (const button of document.querySelectorAll(".try")) {
  button.addEventListener("click", () => ask(button.textContent));
}

fetch("/health")
  .then((r) => r.json())
  .then((h) => {
    document.getElementById("profile").textContent =
      h.profile === "stub" ? "stub: no real AI model" : `${h.profile} - ${h.llm_provider} / ${h.search_provider}`;
  })
  .catch(() => {});
