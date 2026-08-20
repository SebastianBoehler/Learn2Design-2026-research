export function element(tag, options = {}, children = []) {
  const node = document.createElement(tag);
  if (options.className) node.className = options.className;
  if (options.text !== undefined) node.textContent = options.text;
  for (const [name, value] of Object.entries(options.attributes ?? {})) {
    node.setAttribute(name, String(value));
  }
  const normalized = Array.isArray(children) ? children : [children];
  normalized.filter(Boolean).forEach((child) => node.append(child));
  return node;
}

export function evidenceBadge(kind, source, qualification = null) {
  const badge = element("span", {
    className: `evidence-badge evidence-${kind}`,
    text: kind,
    attributes: { title: qualification ? `${source} — ${qualification}` : source },
  });
  badge.setAttribute("aria-label", `${kind} evidence from ${source}`);
  return badge;
}

export function unavailableEvidence(message) {
  return element("section", { className: "notice notice-error", attributes: { role: "status" } }, [
    element("strong", { text: "Measured evidence unavailable" }),
    element("p", { text: message }),
  ]);
}

export function metric(label, value, detail = "") {
  return element("div", { className: "metric" }, [
    element("span", { className: "metric-label", text: label }),
    element("strong", { className: "metric-value", text: value }),
    detail ? element("span", { className: "metric-detail", text: detail }) : null,
  ]);
}

export function callout(question, answer) {
  const details = element("details", { className: "prediction" }, [
    element("summary", { text: question }),
    element("div", { className: "prediction-answer", text: answer }),
  ]);
  return details;
}
