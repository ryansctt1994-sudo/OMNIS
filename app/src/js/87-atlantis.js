/* Atlantis Prime view. Only public theme queries leave this module. */
(function () {
  "use strict";
  const { $, $$, esc } = LUX;
  const { provenance, mirrors, scenarios, replay } = window.LUX_ATLANTIS;
  const runs = new Map(scenarios.map((s) => [s.id, { choices: [], cursor: 0 }]));
  const host = $("#atlantis-body");

  host.innerHTML = `
    <header class="atlantis-hero">
      <p class="eyebrow">Sphere III · Civilization Loom</p>
      <h2>Atlantis Prime</h2>
      <p class="lede">Explore what a civilization preserves, what it asks of its people, and what it leaves unresolved.</p>
      <p class="atlantis-provenance">${esc(provenance)}. These worlds are fictional. The original manuscripts remain unrecovered.</p>
    </header>
    <section aria-labelledby="mirrors-title">
      <h3 class="atlantis-heading" id="mirrors-title">The Four Civilizational Mirrors</h3>
      <div class="atlantis-mirrors">${mirrors.map((m) => `<article class="mirror${m.open ? " mirror-open" : ""}">
        <p class="eyebrow">${esc(m.domain)}</p><h4>${esc(m.name)}</h4>
        ${m.open ? "<p>Its identity and organizing principle remain open.</p>" :
          `<p>${esc(m.virtue)}</p><p class="mirror-shadow"><b>Shadow</b> ${esc(m.shadow)}</p>`}
        </article>`).join("")}</div>
    </section>
    <section class="atlantis-studio" aria-labelledby="investigations-title">
      <h3 class="atlantis-heading" id="investigations-title">The Atlantean Protocol</h3>
      <p class="note">Three editorial investigations inspired by reported trilogy themes.</p>
      <nav class="atlantis-scenarios" aria-label="Atlantean investigations">
        ${scenarios.map((s) => `<a class="btn quiet" data-scenario="${esc(s.id)}" href="#atlantis/${esc(s.id)}">${esc(s.name)} <small>${esc(s.theme)}</small></a>`).join("")}
      </nav>
      <div id="atlantis-run"></div>
    </section>`;

  let selected = scenarios[0];
  function render({ focus = false, keepDetails = false } = {}) {
    const s = selected, run = runs.get(s.id);
    const reading = replay(s.id, run.choices.slice(0, run.cursor));
    const { state, decisions, step, ending } = reading;
    const panel = $("#atlantis-run");
    const showRules = keepDetails && $("#atlantis-rules")?.open;
    $$("[data-scenario]", host).forEach((a) => {
      if (a.dataset.scenario === s.id) a.setAttribute("aria-current", "page");
      else a.removeAttribute("aria-current");
    });
    panel.innerHTML = `
      <div class="atlantis-board">
        <div class="atlantis-story">
          <p class="eyebrow">${esc(provenance)}</p>
          <h4>${esc(s.title)}</h4>
          <p>${esc(s.premise)}</p>
          <h5 id="atlantis-prompt" tabindex="-1">${esc(step ? step.prompt : ending)}</h5>
          ${step ? `<div class="atlantis-choices">${step.choices.map((c) => `<button class="btn" type="button" data-choice="${esc(c.id)}">${esc(c.label)}</button>`).join("")}</div>` :
            '<p class="note">You can revisit either decision. Each outcome leaves questions open.</p>'}
          <div class="row atlantis-actions">
            <button class="btn quiet" type="button" id="atlantis-undo" ${run.cursor ? "" : "disabled"}>Undo</button>
            <button class="btn quiet" type="button" id="atlantis-redo" ${run.cursor < run.choices.length ? "" : "disabled"}>Replay next choice</button>
            <button class="btn quiet" type="button" id="atlantis-reset" ${run.choices.length ? "" : "disabled"}>Reset investigation</button>
          </div>
        </div>
        <section class="atlantis-state" aria-label="Fictional state" aria-live="polite">
          <h4>Fictional state</h4>
          <dl>${Object.entries(state).map(([key, value]) => `<div><dt>${esc(key)}</dt><dd>${esc(value)}</dd></div>`).join("")}</dl>
          <h5>Decisions and modeled consequences</h5>
          ${decisions.length ? `<ol>${decisions.map((choice) => `<li><b>${esc(choice.label)}</b><p>${esc(choice.consequence)}</p></li>`).join("")}</ol>` : '<p class="note">Your decisions and their consequences appear here.</p>'}
        </section>
      </div>
      <details class="atlantis-details" id="atlantis-rules" ${showRules ? "open" : ""}>
        <summary>Model assumptions and alternatives</summary>
        <p>Each decision changes the fictional state in the way listed below. Earlier decisions remain in effect. Replaying the same choices produces the same result.</p>
        ${s.steps.map((phase) => `<section><h5>${esc(phase.prompt)}</h5><p>${esc(phase.assumption)}</p>
          <ul>${phase.choices.map((choice) => `<li><b>${esc(choice.label)}</b> ${esc(choice.consequence)}</li>`).join("")}</ul></section>`).join("")}
      </details>
      <section class="atlantis-details" aria-labelledby="atlantis-reading">
        <h4 id="atlantis-reading">Read alongside the Sacred Library</h4>
        <p>Explore a public theme through existing source citations and interpretations. The reading receives only this question.</p>
        <p class="atlantis-query">${esc(s.query)}</p>
        <div class="row">
          <button type="button" class="btn quiet" id="atlantis-orac">Ask ORACULUM</button>
          <button type="button" class="btn quiet" id="atlantis-choir">Convene the CHOIR</button>
        </div>
      </section>`;
    $$("[data-choice]", panel).forEach((button) => (button.onclick = () => {
      const choices = [...run.choices.slice(0, run.cursor), button.dataset.choice];
      replay(s.id, choices);
      run.choices = choices;
      run.cursor = choices.length;
      render({ focus: true, keepDetails: true });
    }));
    $("#atlantis-undo").onclick = () => { run.cursor--; render({ focus: true, keepDetails: true }); };
    $("#atlantis-redo").onclick = () => { run.cursor++; render({ focus: true, keepDetails: true }); };
    $("#atlantis-reset").onclick = () => { run.choices = []; run.cursor = 0; render({ focus: true, keepDetails: true }); };
    $("#atlantis-orac").onclick = () => LUX.askOraculum(s.query);
    $("#atlantis-choir").onclick = () => LUX.convene(s.query);
    if (focus) $("#atlantis-prompt").focus({ preventScroll: true });
  }

  LUX.views.atlantis = {
    show(_, sub) {
      const next = scenarios.find((s) => s.id === sub) || scenarios[0];
      const changed = next !== selected;
      selected = next;
      document.title = `${selected.name} · ATLANTIS PRIME · LUX ORDO`;
      render({ keepDetails: !changed });
    },
  };
})();
