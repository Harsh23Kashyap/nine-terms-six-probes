import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { copy, ordinals, sources } from "./copy";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface Claim { id: string; text: string; label: string; evidence: string[]; display_values: string[] }
interface Probe {
  name: string; rank_c: number; rank_error: number; c_at_least_floor: boolean; mechanism_probe: boolean;
  average_under_paper_bound: boolean; maximum_under_paper_bound: boolean; claim_ids: string[];
}
interface Study extends StudyData { claims: Claim[]; probes: Probe[]; cohort_claim_ids: string[]; verdict: string }

const PREFS_KEY = "nine-terms-bench";
const SVG = "http://www.w3.org/2000/svg";
const wide = window.matchMedia("(min-width: 40.0625em)");

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

type Child = Node | string | null | undefined | false;
function el<K extends keyof HTMLElementTagNameMap>(tag: K, attrs: Record<string, string> = {}, ...children: Child[]): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  for (const c of children) if (c) node.append(c);
  return node;
}
function svg(tag: string, attrs: Record<string, string | number> = {}, text?: string): SVGElement {
  const node = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  if (text) node.textContent = text;
  return node;
}

function checkShape(data: StudyData): Study {
  const d = data as Study;
  const ids = new Set(d.claims.map((c) => c.id));
  if (!Array.isArray(d.probes) || d.probes.length !== 6) throw new Error("unexpected probe count");
  for (const id of ["C1", "C2", "C3", "C5", "C16"]) if (!ids.has(id)) throw new Error(`claim ${id} missing`);
  return d;
}

function claimById(data: Study, id: string): Claim {
  const c = data.claims.find((x) => x.id === id);
  if (!c) throw new Error(`claim ${id} missing`);
  return c;
}

function claimBlock(c: Claim, withEvidence = false): HTMLElement {
  const block = el("div", { class: "claim" }, el("p", {}, c.text), el("p", { class: "meta" }, `${c.id}, ${c.label}`));
  if (withEvidence) {
    block.append(el("ul", { class: "evidence", "aria-label": `${copy.evidencePrefix} for ${c.id}` }, ...c.evidence.map((e) => el("li", {}, e))));
  }
  return block;
}

function bandTriangle(cls: string, cell: number, gap: number, labels: boolean): SVGElement {
  const rows = [["L00"], ["L1-1", "L10", "L11"], ["L2-2", "L2-1", "L20", "L21", "L22"]];
  const width = 5 * cell + 4 * gap;
  const root = svg("svg", { viewBox: `0 0 ${width} ${3 * cell + 2 * gap}`, class: cls, "aria-hidden": "true", focusable: "false" });
  rows.forEach((row, band) => {
    const rowWidth = row.length * cell + (row.length - 1) * gap;
    row.forEach((name, i) => {
      const x = (width - rowWidth) / 2 + i * (cell + gap);
      const y = band * (cell + gap);
      root.append(svg("rect", { x, y, width: cell, height: cell, rx: Math.min(8, cell / 4), class: "tri-cell" }));
      if (labels) root.append(svg("text", { x: x + cell / 2, y: y + cell / 2 + 4, "text-anchor": "middle", class: "tri-label" }, name));
    });
  });
  return root;
}

function hero(data: Study): HTMLElement {
  const c5 = claimById(data, "C5");
  const [cValue, , before, after, drop] = c5.display_values;
  for (const v of [cValue, before, after, drop]) if (!c5.text.includes(v)) throw new Error("C5 display values out of step with its text");
  const fact = (label: string, value: string) => el("div", { class: "fact" }, el("dt", {}, label), el("dd", {}, value));
  return el("section", { class: "hero", "aria-labelledby": "question" },
    el("h1", { id: "question" }, "Compact lighting under unfamiliar probes"),
    el("div", { class: "hero-text" },
      el("details", { class: "study-question" }, el("summary", {}, "Read the full question"), el("p", {}, copy.question)),
      el("div", { class: "result-block" }, el("h2", { class: "block-h" }, copy.paperHeading), el("p", {}, copy.paperText)),
      el("div", { class: "result-block ours" },
        el("h2", { class: "block-h" }, copy.oursHeading),
        el("p", { class: "verdict" }, el("span", {}, `${copy.verdictLabel}: `), el("strong", {}, data.verdict)),
        claimBlock(claimById(data, "C1")), claimBlock(claimById(data, "C2")), claimBlock(claimById(data, "C3"))),
      el("p", { class: "hero-action" }, el("a", { class: "button primary", href: "#bench" }, copy.action))),
    el("section", { class: "reading", "aria-labelledby": "example-h" },
      el("h2", { id: "example-h" }, copy.exampleHeading),
      el("p", { class: "setting" }, copy.exampleSetting),
      el("dl", { class: "readout" }, fact(copy.exampleC, cValue), fact(copy.exampleBefore, before), fact(copy.exampleAfter, after), fact(copy.exampleDrop, drop)),
      el("p", { class: "meta" }, `${c5.id}, ${c5.label}`)));
}

function halves(data: Study): HTMLElement {
  const claims = (...ids: string[]) => ids.map((id) => claimBlock(claimById(data, id)));
  const figure = el("figure", { class: "triangle" }, bandTriangle("tri-figure", 44, 4, true), el("figcaption", {}, copy.triangleCaption));
  const half = (id: string, title: string, toggle: string, ...body: Child[]) => {
    const details = el("details", { class: "half-body" }, el("summary", {}, toggle), ...body);
    details.open = wide.matches;
    wide.addEventListener("change", () => { if (wide.matches) details.open = true; });
    return el("article", { class: "half", "aria-labelledby": id }, el("h2", { id }, title), details);
  };
  return el("div", { class: "halves" },
    half("paper-h", copy.paperHalf, copy.readPaper,
      el("h3", {}, copy.aimHeading), el("p", {}, copy.aimText),
      el("h3", {}, copy.methodHeading), el("p", {}, copy.methodText), figure,
      el("h3", {}, copy.reproHeading), ...claims("C10", "C9"), el("p", {}, copy.reproNote)),
    half("ours-h", copy.oursHalf, copy.readOurs,
      el("h3", {}, copy.testHeading), el("p", {}, copy.testText),
      el("h3", {}, copy.removalHeading), ...claims("C4", "C5", "C6"),
      el("h3", {}, copy.uffiziHeading), ...claims("C7", "C16"),
      el("h3", {}, copy.boundsHeading), ...claims("C8"),
      el("h3", {}, copy.setupHeading), ...claims("C11")));
}

function disclosures(data: Study): HTMLElement {
  const box = (id: string, title: string, ...body: Child[]) => el("details", { id }, el("summary", {}, title), el("div", { class: "details-body" }, ...body));
  const paras = (list: readonly string[]) => list.map((t) => el("p", {}, t));
  return el("section", { class: "disclosures", "aria-label": "Details" },
    box("how", copy.benchHow, ...paras(copy.benchHowText)),
    box("protocol", copy.protocolHeading, ...paras(copy.protocolText)),
    box("reproduction", copy.reproDetailsHeading, ...paras(copy.reproDetailsText)),
    box("limits", copy.limitsHeading, ...paras(copy.limitsText), claimBlock(claimById(data, "C14")), claimBlock(claimById(data, "C15"))),
    box("evidence", copy.evidenceHeading, claimBlock(claimById(data, "C12"), true), claimBlock(claimById(data, "C13"), true), ...paras(copy.evidenceText)),
    box("sources", copy.sourcesHeading, el("ul", { class: "sources" }, ...sources.map((s) => el("li", {}, el("a", { href: s.href }, s.text), el("span", {}, ` ${s.note}`))))));
}

class Bench {
  private selected: string;
  private compared: string;
  private playback: Playback;
  private fromStart = true;
  private readonly names: string[];
  private readonly root: HTMLElement;
  private readonly sheet = el("div", { class: "sheet", id: "sheet", "aria-live": "polite" });
  private readonly compareSelect = el("select", { id: "compare" });
  private readonly pair = el("p", { id: "pair", class: "pair" });
  private readonly chart = el("div", { class: "chart-box" });
  private readonly playState = el("span", { id: "playstate" }, copy.stateReady);
  private readonly exportStatus = el("p", { id: "export-status", class: "meta", role: "status" });
  private readonly buttons = {
    play: el("button", { id: "play", type: "button", class: "button" }, copy.play),
    pause: el("button", { id: "pause", type: "button", class: "button" }, copy.pause),
    reset: el("button", { id: "reset", type: "button", class: "button" }, copy.reset),
  };

  constructor(private data: Study) {
    this.names = data.probes.map((p) => p.name);
    const saved = readPrefs(PREFS_KEY, { probe: "galileo", compare: "uffizi" });
    this.selected = this.names.includes(saved.probe) ? saved.probe : this.names[0];
    this.compared = this.names.includes(saved.compare) && saved.compare !== this.selected ? saved.compare : this.names.find((n) => n !== this.selected)!;
    this.playback = new Playback(this.names.length, 1600, (i) => this.select(this.names[i]), (s) => this.onPlayState(s));
    this.root = this.build();
    this.update();
  }

  element(): HTMLElement { return this.root; }

  private probe(name: string): Probe { return this.data.probes.find((p) => p.name === name)!; }

  private build(): HTMLElement {
    const rows = this.data.probes.map((p) => {
      const input = el("input", { type: "radio", name: "probe", id: `probe-${p.name}`, value: p.name });
      input.addEventListener("change", () => { if (input.checked) this.select(p.name); });
      return el("label", { class: "probe-row", for: `probe-${p.name}` }, input,
        el("span", { class: "probe-text" }, el("span", { class: "probe-name" }, p.name), el("span", { class: "probe-floor" }, p.c_at_least_floor ? copy.aboveFloor : copy.belowFloor)));
    });
    this.compareSelect.addEventListener("change", () => { this.compared = this.compareSelect.value; this.save(); this.update(); });
    this.buttons.play.addEventListener("click", () => {
      if (this.fromStart) { this.playback.reset(); this.fromStart = false; }
      this.playback.play();
    });
    this.buttons.pause.addEventListener("click", () => this.playback.pause());
    this.buttons.reset.addEventListener("click", () => { this.playback.reset(); this.fromStart = true; });
    const exportButton = el("button", { id: "export", type: "button", class: "button primary" }, copy.exportButton);
    exportButton.addEventListener("click", () => this.exportPair());
    const reducedNote = el("p", { id: "reduced-note", class: "meta" }, copy.reducedNote);
    const controls = el("div", { class: "controls", id: "controls" }, this.buttons.play, this.buttons.pause, this.buttons.reset, el("p", { class: "meta play-line" }, "Step-through: ", this.playState));
    this.buttons.play.classList.add("play");
    const applyMotion = () => { controls.hidden = reducedMotion.matches; reducedNote.hidden = !reducedMotion.matches; if (reducedMotion.matches) this.playback.pause(); };
    reducedMotion.addEventListener("change", applyMotion);
    applyMotion();
    this.onPlayState("paused", true);
    const left = el("div", { class: "bench-col" },
      el("fieldset", { class: "probe-list" }, el("legend", {}, copy.probeLegend), ...rows),
      el("div", { class: "compare" }, el("label", { for: "compare" }, copy.compareLabel), this.compareSelect, this.pair),
      controls, reducedNote,
      el("div", { class: "export" }, exportButton, this.exportStatus));
    const chartFigure = el("figure", { class: "chart", "aria-labelledby": "chart-h" },
      el("h3", { id: "chart-h" }, copy.chartHeading),
      el("ul", { class: "legend" },
        el("li", { class: "key sel" }, copy.legendSelected), el("li", { class: "key cmp" }, copy.legendCompared), el("li", { class: "key oth" }, copy.legendOther)),
      this.chart,
      el("figcaption", {}, this.orderText()));
    return el("section", { class: "bench", id: "bench", "aria-labelledby": "bench-h", tabindex: "-1" },
      el("h2", { id: "bench-h" }, copy.benchHeading),
      el("p", { class: "bench-intro" }, copy.benchIntro),
      el("div", { class: "bench-grid" }, left, this.sheet, chartFigure));
  }

  private orderText(): HTMLElement {
    const byC = [...this.data.probes].sort((a, b) => a.rank_c - b.rank_c).map((p) => p.name).join(", ");
    const byE = [...this.data.probes].sort((a, b) => a.rank_error - b.rank_error).map((p) => p.name).join(", ");
    return el("div", { class: "orders" }, el("p", {}, `${copy.orderCText}: ${byC}.`), el("p", {}, `${copy.orderErrorText}: ${byE}.`));
  }

  private select(name: string): void {
    if (name === this.compared) this.compared = this.selected !== name ? this.selected : this.names.find((n) => n !== name)!;
    this.selected = name;
    this.save();
    this.update();
  }

  private save(): void { writePrefs(PREFS_KEY, { probe: this.selected, compare: this.compared }); }

  private onPlayState(s: "playing" | "paused" | "done", initial = false): void {
    if (s === "done") this.fromStart = true;
    const text = { playing: copy.statePlaying, paused: initial ? copy.stateReady : copy.statePaused, done: copy.stateDone }[s];
    this.playState.textContent = text;
    this.buttons.play.disabled = s === "playing";
    this.buttons.pause.disabled = s !== "playing";
  }

  private update(): void {
    for (const input of this.root.querySelectorAll<HTMLInputElement>("input[name=probe]")) input.checked = input.value === this.selected;
    this.compareSelect.replaceChildren(...this.names.filter((n) => n !== this.selected).map((n) => {
      const o = el("option", { value: n }, n);
      if (n === this.compared) o.selected = true;
      return o;
    }));
    this.renderSheet();
    this.renderPair();
    this.renderChart();
  }

  private renderSheet(): void {
    const p = this.probe(this.selected);
    const fact = (label: string, value: string) => el("div", { class: "fact" }, el("dt", {}, label), el("dd", {}, value));
    const own = p.claim_ids.map((id) => claimBlock(claimById(this.data, id), true));
    this.sheet.replaceChildren(
      el("h3", { id: "sheet-title", class: "probe-title" }, p.name),
      el("p", { class: "setting" }, copy.sheetSetting),
      el("dl", { class: "facts" },
        fact(copy.orderC, `${ordinals[p.rank_c - 1]} of the six`),
        fact(copy.orderError, `${ordinals[p.rank_error - 1]} of the six`),
        fact(copy.removal, p.mechanism_probe ? copy.inCheck : copy.notInCheck),
        fact(copy.bounds, p.average_under_paper_bound ? (p.maximum_under_paper_bound ? copy.boundsBoth : copy.boundsAvgOnly) : (p.maximum_under_paper_bound ? copy.boundsMaxOnly : copy.boundsNone))),
      el("h4", {}, own.length ? copy.ownClaims : copy.cohortClaims),
      ...(own.length ? own : [el("p", { class: "note" }, copy.noOwnClaims)]),
      ...(own.length ? [] : this.data.cohort_claim_ids.map((id) => claimBlock(claimById(this.data, id), true))));
  }

  private agrees(a: Probe, b: Probe): boolean { return (a.rank_c - b.rank_c) * (a.rank_error - b.rank_error) > 0; }

  private renderPair(): void {
    const a = this.probe(this.selected);
    const b = this.probe(this.compared);
    const word = (x: number, y: number) => (x < y ? "above" : "below");
    const name = (n: string) => el("span", { class: "mono" }, n);
    this.pair.replaceChildren(name(a.name), ` is ${word(a.rank_c, b.rank_c)} `, name(b.name), ` on C and ${word(a.rank_error, b.rank_error)} it on maximum error, so ${this.agrees(a, b) ? copy.agree : copy.disagree}.`);
  }

  private renderChart(): void {
    const W = 360, top = 24, step = 48, xl = 118, xr = 242;
    const H = top * 2 + step * 5;
    const root = svg("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-labelledby": "chart-h chart-desc", class: "rank-chart" });
    root.append(svg("desc", { id: "chart-desc" }, `Selected ${this.selected}, compared ${this.compared}. Each line joins a probe's place by C on the left to its place by maximum error on the right.`));
    root.append(svg("line", { x1: xl, y1: top - 12, x2: xl, y2: H - top + 12, class: "axis" }), svg("line", { x1: xr, y1: top - 12, x2: xr, y2: H - top + 12, class: "axis" }));
    const role = (n: string) => (n === this.selected ? "sel" : n === this.compared ? "cmp" : "oth");
    const order = [...this.data.probes].sort((a, b) => ["oth", "cmp", "sel"].indexOf(role(a.name)) - ["oth", "cmp", "sel"].indexOf(role(b.name)));
    for (const p of order) {
      const y1 = top + (p.rank_c - 1) * step;
      const y2 = top + (p.rank_error - 1) * step;
      const g = svg("g", { class: `probe-line ${role(p.name)}` });
      g.append(svg("line", { x1: xl, y1, x2: xr, y2 }), svg("circle", { cx: xl, cy: y1, r: 5 }), svg("circle", { cx: xr, cy: y2, r: 5 }),
        svg("text", { x: xl - 12, y: y1 + 5, "text-anchor": "end" }, p.name), svg("text", { x: xr + 12, y: y2 + 5 }, p.name));
      root.append(g);
    }
    this.chart.replaceChildren(
      el("div", { class: "chart-heads", "aria-hidden": "true" }, el("span", {}, copy.chartLeft), el("span", {}, copy.chartRight)),
      root);
  }

  private exportPair(): void {
    const a = this.probe(this.selected);
    const b = this.probe(this.compared);
    const ids = [...new Set(["C1", "C16", ...a.claim_ids, ...b.claim_ids])];
    const pick = (p: Probe) => ({ name: p.name, rank_c: p.rank_c, rank_error: p.rank_error, c_at_least_floor: p.c_at_least_floor, claim_ids: p.claim_ids });
    const filename = `probe-comparison-${a.name}-${b.name}.json`;
    downloadJson(filename, {
      kind: "held-out probe comparison",
      probes: [pick(a), pick(b)],
      orders_agree: this.agrees(a, b),
      claims: ids.map((id) => { const c = claimById(this.data, id); return { id: c.id, text: c.text, label: c.label }; }),
    }, this.data, ids);
    this.exportStatus.textContent = `${copy.exportDone} ${filename}`;
  }
}

function render(data: Study): void {
  const bench = new Bench(data);
  app.replaceChildren(hero(data), halves(data), bench.element(), disclosures(data));
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  try {
    const data = checkShape(await loadData());
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#mark")?.replaceChildren(bandTriangle("tri-mark", 6, 2, false));
document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
