/* ATLANTIS PRIME · Editorial fiction and deterministic rules. No graph or vault dependency. */
(function (root, build) {
  if (typeof module === "object" && module.exports) module.exports = build();
  else root.LUX_ATLANTIS = build();
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";
  const provenance = "Editorial fiction · v0.7";
  const mirrors = [
    { name: "Atlantis", domain: "Memory", virtue: "Knowledge can outlast its keepers.", shadow: "The archive can claim ownership of memory and make correction impossible." },
    { name: "Lemuria", domain: "Life", virtue: "Reciprocal care can sustain a community.", shadow: "Harmony can become compulsory, and care can become dependency." },
    { name: "Tartaria", domain: "Form", virtue: "Shared rules make obligations intelligible.", shadow: "A rigid order can prevent the revisions that would keep it alive." },
    { name: "The Unfilled Fourth", domain: "Unresolved", open: true },
  ];
  const scenarios = [
    {
      id: "mnemosyne", name: "MNEMOSYNE", theme: "Memory", title: "The flood ledger",
      premise: "In Atlantis, the public ledger credits the old council with opening the floodgates. A salvaged witness roll credits the harbor crews. The date of the annual commemoration is approaching.",
      query: "What does the text say about the Akashic Indexer?",
      initial: { "Archive access": "One public ledger", "Public record": "Council account in force" },
      steps: [
        {
          prompt: "Where should the conflicting roll be held?",
          assumption: "Publication widens scrutiny and exposes witnesses. Restricted access protects witnesses and limits independent review. Neither settles which testimony is accurate.",
          choices: [
            { id: "publish", label: "Publish both accounts", effect: { "Archive access": "Both accounts public" }, consequence: "Harbor crews can challenge the official account in public. Witnesses whose names appear on the roll lose anonymity." },
            { id: "protect", label: "Seal the names, share the dispute", effect: { "Archive access": "Accounts public with names withheld" }, consequence: "The public can assess the competing claims. Reviewers cannot independently interview the unnamed witnesses." },
          ],
        },
        {
          prompt: "What should the commemoration say?",
          assumption: "A provisional wording can guide a ceremony without adjudicating the archive. Deferring the wording leaves each ward to commemorate on its own.",
          choices: [
            { id: "revise", label: "Adopt a provisional wording", effect: { "Public record": "Joint credit, explicitly provisional" }, consequence: "The ceremony recognizes both groups. Descendants who want an official finding must still petition for one.", ending: "A revisable record" },
            { id: "defer", label: "Leave the account unresolved", effect: { "Public record": "Common wording deferred" }, consequence: "The wards mark the flood separately. A future assembly can revisit the wording with new testimony.", ending: "An open archive" },
          ],
        },
      ],
    },
    {
      id: "thanatos", name: "THANATOS", theme: "Mortality", title: "The sheltered crossing",
      premise: "A fictional Lemurian crossing guild can move everyone away from a failing platform. Its safest plan would place the whole harbor under a strict common timetable, including where families can live and when they can travel.",
      query: "What does protection require of a community?",
      initial: { "Crossing access": "Emergency plan pending", "Emergency authority": "Expires at the next assembly" },
      steps: [
        {
          prompt: "How should the guild allocate protected crossings?",
          assumption: "The central plan has capacity for everyone if schedules are binding. A voluntary plan preserves choice and leaves independent travelers exposed to uncertainty.",
          choices: [
            { id: "schedule", label: "Use one binding timetable", effect: { "Crossing access": "Universal boarding under a binding timetable" }, consequence: "Every household receives a place. People who travel outside their assigned slot lose access to the protected crossing." },
            { id: "opt-in", label: "Offer protected slots by consent", effect: { "Crossing access": "Protected slots alongside independent travel" }, consequence: "Households choose their route. The guild cannot promise protection for people traveling independently." },
          ],
        },
        {
          prompt: "What happens to emergency authority after the crossing?",
          assumption: "Renewal buys time for the guild to maintain capacity. A sunset preserves the assembly's freedom to choose later and can leave future coverage uncertain.",
          choices: [
            { id: "renew", label: "Renew under a public review date", effect: { "Emergency authority": "Renewed with a scheduled public review" }, consequence: "The guild can keep its rescue crews on duty. Residents must wait for the review to challenge the mandate.", ending: "Protection under review" },
            { id: "sunset", label: "Let the mandate expire", effect: { "Emergency authority": "Expired; future coverage unresolved" }, consequence: "Ordinary travel rules return. Another failure would require the assembly to agree on a new response.", ending: "An unsettled risk" },
          ],
        },
      ],
    },
    {
      id: "eleutheria", name: "ELEUTHERIA", theme: "Freedom", title: "The unfinished compact",
      premise: "Three Tartarian wards draw water through a common gate. Two want a reconciliation compact after years of unequal repairs. The third rejects the terms while admitting that it relies on the gate.",
      query: "Can reconciliation preserve freedom without abandoning justice?",
      initial: { "Participation": "All three wards invited", "Gate maintenance": "Emergency rota" },
      steps: [
        {
          prompt: "How should the compact handle dissent?",
          assumption: "Wards can decline political membership and still use the gate. The model treats a political compact and practical repair agreements as two distinct commitments.",
          choices: [
            { id: "compact", label: "Offer a voluntary compact", effect: { "Participation": "Two signatories; dissenting ward outside the compact" }, consequence: "Two wards accept shared oversight. The third retains its objections, and disputes with it require a separate process." },
            { id: "talks", label: "Keep talks open without signatures", effect: { "Participation": "All wards remain in talks; no compact signed" }, consequence: "The dissenting ward stays at the table. The two wards ready to begin shared oversight must wait." },
          ],
        },
        {
          prompt: "How should repairs proceed?",
          assumption: "A limited repair agreement can operate during political disagreement. Using a rotating watch keeps control local but leaves long-term funding undecided.",
          choices: [
            { id: "repair", label: "Offer a limited repair agreement", effect: { "Gate maintenance": "Six-month repair agreement with an exit clause" }, consequence: "Independent inspectors survey the gate. Who will pay for repairs after six months is still open.", ending: "Cooperation with an exit" },
            { id: "watch", label: "Keep the rotating watch", effect: { "Gate maintenance": "Rotating watch; long-term funding unresolved" }, consequence: "The wards keep their current duties without new obligations. Deferred repairs remain a common problem.", ending: "A compact left open" },
          ],
        },
      ],
    },
  ];

  // Each question owns its model fields. Applying a later choice preserves earlier fields.
  function replay(scenarioId, choices = []) {
    const scenario = scenarios.find((s) => s.id === scenarioId);
    if (!scenario) throw new Error("Unknown scenario");
    if (!Array.isArray(choices) || choices.length > scenario.steps.length) throw new Error("Invalid choice history");
    const state = { ...scenario.initial }, decisions = [];
    for (let i = 0; i < choices.length; i++) {
      const choice = scenario.steps[i].choices.find((c) => c.id === choices[i]);
      if (!choice) throw new Error("Choice is unavailable at this step");
      Object.assign(state, choice.effect);
      decisions.push(choice);
    }
    const step = scenario.steps[decisions.length] || null;
    return { state, decisions, step, ending: step ? null : decisions.at(-1).ending };
  }

  function freeze(value) {
    Object.values(value).forEach((child) => {
      if (child && typeof child === "object") freeze(child);
    });
    return Object.freeze(value);
  }
  return freeze({ provenance, mirrors, scenarios, replay });
});
