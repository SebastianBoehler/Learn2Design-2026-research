"use strict";

async function initialize() {
  const response = await fetch("../../../research/figures/night-profile/dashboard-data.json");
  if (!response.ok) throw new Error(`Measured data request failed (${response.status}).`);
  const data = await response.json();
  const tbody = document.querySelector("#measurements");
  const methods = ["S", "P", "Q"];
  const format = value => value === null ? "No feasible observation" : value.toFixed(6);

  function render(index) {
    tbody.replaceChildren();
    const hours = data.measured_cutoff_hours[index];
    document.querySelector("#cutoff-title").textContent = `Best feasible loss at ${hours} scored hours`;
    for (const item of data.cases) {
      const row = document.createElement("tr");
      const label = document.createElement("th");
      label.scope = "row";
      label.textContent = item.case;
      const cohort = document.createElement("small");
      cohort.textContent = item.cohort;
      label.append(document.createElement("br"), cohort);
      row.append(label);
      const values = methods.map(method => item.methods[method].values[index]);
      const finite = values.filter(value => value !== null && Number.isFinite(value));
      const best = finite.length ? Math.min(...finite) : null;
      values.forEach(value => {
        const cell = document.createElement("td");
        cell.textContent = format(value);
        cell.className = `number${value !== null && value === best ? " best" : ""}`;
        row.append(cell);
      });
      tbody.append(row);
    }
    const n2 = data.cases.find(item => item.case === "N2").methods;
    const delta = n2.P.values[index] - n2.S.values[index];
    document.querySelector("#reading").textContent = `N2 at ${hours} hours: P − S = ${delta >= 0 ? "+" : ""}${delta.toFixed(6)}. ${delta < 0 ? "P leads at this cutoff." : "S leads at this cutoff."} At two hours P led; at four hours S won. Green cells mark the lowest observed loss, not statistical confidence.`;
  }

  document.querySelector("#cutoffs").addEventListener("change", event => {
    if (event.target.name === "cutoff") render(Number(event.target.value));
  });
  render(4);
}

initialize().catch(error => {
  document.querySelector("#reading").textContent = `Cannot display measured data: ${error.message} Serve this page over local HTTP; do not infer results from a failed load.`;
});
