"use strict";

async function initializeRound3() {
  const response = await fetch("round3-data.json");
  if (!response.ok) throw new Error(`Measured data request failed (${response.status}).`);
  const data = await response.json();
  const host = document.querySelector("#round3-tables");
  function render() {
    const index = Number(document.querySelector("#round3-cutoff").value);
    host.replaceChildren();
    for (const [title, cases, methods] of [
      ["Original frozen panel", ["F1", "F2"], ["S", "N", "R"]],
      ["Common N/R panel with adaptive F3 supplement", ["F1", "F2", "F3"], ["N", "R"]]
    ]) {
      const table = document.createElement("table");
      const caption = table.createCaption();
      caption.textContent = `${title} · ${data.cutoffs_hours[index]} scored hours`;
      const header = table.createTHead().insertRow();
      for (const label of ["Case", ...methods]) {
        const cell = document.createElement("th");
        cell.scope = "col";
        cell.textContent = label;
        header.append(cell);
      }
      const body = table.createTBody();
      const columns = methods.map(() => []);
      for (const name of cases) {
        const row = body.insertRow();
        const label = document.createElement("th");
        label.scope = "row";
        label.textContent = name;
        row.append(label);
        methods.forEach((method, column) => {
          const arm = data.arms.find(item => item.arm === `${name}-${method}`);
          if (!arm) throw new Error(`Missing measured arm ${name}-${method}`);
          const value = arm.cutoffs[index];
          columns[column].push(value);
          row.insertCell().textContent = value === null ? "No feasible sample" : value.toFixed(6);
        });
      }
      const means = columns.map(values => values.includes(null) ? null : values.reduce((a, b) => a + b, 0) / values.length);
      const row = body.insertRow();
      row.insertCell().textContent = "Equal-case mean";
      means.forEach(value => {
        const cell = row.insertCell();
        cell.textContent = value === null ? "Incomplete" : value.toFixed(6);
        if (value !== null && value === Math.min(...means.filter(x => x !== null))) cell.className = "best";
      });
      host.append(table);
    }
    document.querySelector("#round3-reading").textContent = index === 4
      ? "N wins both original cases and all three common N/R cases. N’s mean remains lower when any common case is omitted. This supports keeping submission 366; it does not identify the cause or predict hidden rank."
      : "This is a measured prefix of the unchanged four-hour policy. An early ordering cannot replace the full-budget decision. Missing feasible samples remain explicit.";
  }
  document.querySelector("#round3-cutoff").addEventListener("change", render);
  render();
}
initializeRound3().catch(error => {
  document.querySelector("#round3-tables").textContent = `Cannot display measured data: ${error.message}`;
});
