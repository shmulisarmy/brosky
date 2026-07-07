const CATEGORY_COLORS = {
  foundations: "#315f85",
  representations: "#75568f",
  generics: "#e45b36",
  runtime: "#246b54",
  limitations: "#a16a16",
};

const state = {
  nodes: [],
  byId: new Map(),
  edges: [],
  selectedId: null,
  categories: new Set(),
  focus: false,
  showSummaries: true,
  transform: { x: 40, y: 70, scale: 1 },
  dragging: null,
  panning: null,
};

const svg = document.querySelector("#graph");
const viewport = document.querySelector("#viewport");
const nodesLayer = document.querySelector("#nodes");
const edgesLayer = document.querySelector("#edges");
const details = document.querySelector("#details");

async function loadGraph() {
  try {
    const indexText = await fetch("../index.md").then(requireOk);
    const entries = [...indexText.matchAll(/\[(A\d{3})\s+—\s+([^\]]+)\]\(([^)]+)\)/g)]
      .map(([, id, title, path]) => ({ id, title, path }));
    const nodes = await Promise.all(entries.map(loadAssumption));
    state.nodes = nodes;
    state.byId = new Map(nodes.map((node) => [node.id, node]));
    state.edges = nodes.flatMap((node) =>
      node.dependsOn
        .filter((id) => state.byId.has(id))
        .map((source) => ({ source, target: node.id }))
    );
    state.categories = new Set(nodes.map((node) => node.category));
    computeDepths();
    layoutNodes();
    renderFilters();
    renderGraph();
    updateStats();
    fitGraph();
    document.querySelector("#graph-message").textContent = "Click a node to inspect its neighborhood";
  } catch (error) {
    document.querySelector("#graph-message").textContent = `Could not load assumptions: ${error.message}`;
    console.error(error);
  }
}

async function requireOk(response) {
  if (!response.ok) throw new Error(`${response.status} ${response.statusText}`);
  return response.text();
}

async function loadAssumption(entry) {
  const markdown = await fetch(`../${entry.path}`).then(requireOk);
  const section = (name) => {
    const marker = `## ${name}\n`;
    const start = markdown.indexOf(marker);
    if (start === -1) return "";
    const content = markdown.slice(start + marker.length);
    const nextHeading = content.search(/\n## /);
    return (nextHeading === -1 ? content : content.slice(0, nextHeading)).trim();
  };
  const relationshipIds = (value) => [...value.matchAll(/\[(A\d{3})\b/g)].map((match) => match[1]);
  const status = markdown.match(/\*\*Status:\*\*\s*(.+)/)?.[1].trim() || "Unknown";
  const confidence = markdown.match(/\*\*Confidence:\*\*\s*(.+)/)?.[1].trim() || "Unknown";
  return {
    ...entry,
    title: cleanMarkdown(entry.title),
    category: entry.path.split("/")[0],
    markdown,
    status,
    confidence,
    assumptionMarkdown: section("Assumption"),
    assumption: cleanMarkdown(section("Assumption")),
    evidence: parseBullets(section("Evidence")),
    invalidation: parseBullets(section("Invalidation signals")),
    dependsOn: relationshipIds(section("Depends on")),
    usedBy: relationshipIds(section("Used by")),
    depth: 0,
    x: 0,
    y: 0,
  };
}

function cleanMarkdown(value) {
  return value
    .replace(/\[\[([^\]]+)\]\]\([^)]+\)/g, "[[$1]]")
    .replace(/\[([^\]]+)\]\([^)]+\)/g, "$1")
    .replace(/`([^`]+)`/g, "$1")
    .replace(/\*\*([^*]+)\*\*/g, "$1")
    .replace(/\s+/g, " ")
    .trim();
}

function parseBullets(value) {
  return value.split("\n")
    .map((line) => line.replace(/^\s*-\s*/, "").trim())
    .filter((line) => line && line !== "None.")
    .map(cleanMarkdown);
}

function computeDepths() {
  const visiting = new Set();
  const resolved = new Set();
  function depth(node) {
    if (resolved.has(node.id)) return node.depth;
    if (visiting.has(node.id)) return 0;
    visiting.add(node.id);
    const parents = node.dependsOn.map((id) => state.byId.get(id)).filter(Boolean);
    node.depth = parents.length ? Math.max(...parents.map(depth)) + 1 : 0;
    visiting.delete(node.id);
    resolved.add(node.id);
    return node.depth;
  }
  state.nodes.forEach(depth);
}

function layoutNodes() {
  const byDepth = new Map();
  state.nodes.forEach((node) => {
    if (!byDepth.has(node.depth)) byDepth.set(node.depth, []);
    byDepth.get(node.depth).push(node);
  });
  const maxRows = Math.max(...[...byDepth.values()].map((items) => items.length));
  const graphHeight = Math.max(920, maxRows * 142 + 160);
  for (const [depth, nodes] of byDepth) {
    nodes.sort((a, b) => a.category.localeCompare(b.category) || a.id.localeCompare(b.id));
    const spacing = graphHeight / (nodes.length + 1);
    nodes.forEach((node, index) => {
      node.x = 90 + depth * 330;
      node.y = spacing * (index + 1);
    });
  }
}

function renderFilters() {
  const host = document.querySelector("#category-filters");
  const counts = state.nodes.reduce((groups, node) => {
    (groups[node.category] ||= []).push(node);
    return groups;
  }, {});
  host.innerHTML = "";
  Object.keys(counts).sort().forEach((category) => {
    const button = document.createElement("button");
    button.className = "filter-button active";
    button.dataset.category = category;
    button.innerHTML = `<span><i style="background:${CATEGORY_COLORS[category]}"></i>${titleCase(category)}</span><small>${counts[category].length}</small>`;
    button.addEventListener("click", () => {
      if (state.categories.has(category)) state.categories.delete(category);
      else state.categories.add(category);
      button.classList.toggle("active", state.categories.has(category));
      applyVisibility();
    });
    host.append(button);
  });
}

function renderGraph() {
  edgesLayer.innerHTML = "";
  nodesLayer.innerHTML = "";
  state.edges.forEach((edge) => {
    const path = svgElement("path", { class: "edge", "data-source": edge.source, "data-target": edge.target });
    edgesLayer.append(path);
  });
  state.nodes.forEach((node) => {
    const group = svgElement("g", {
      class: "node",
      tabindex: "0",
      "data-id": node.id,
      transform: `translate(${node.x} ${node.y})`,
    });
    group.innerHTML = nodeMarkup(node);
    group.addEventListener("click", (event) => {
      event.stopPropagation();
      selectNode(node.id);
    });
    group.addEventListener("keydown", (event) => {
      if (event.key === "Enter" || event.key === " ") selectNode(node.id);
    });
    group.addEventListener("pointerdown", startNodeDrag);
    nodesLayer.append(group);
  });
  updateEdges();
  applyVisibility();
}

function nodeMarkup(node) {
  const color = CATEGORY_COLORS[node.category] || "#555";
  const statusColor = node.status.toLowerCase().startsWith("active") ? "#2d8b68" : "#d05a3d";
  const summary = state.showSummaries ? wrapText(node.assumption, 42, 3) : [];
  return `
    <rect class="card" x="-110" y="-54" width="220" height="108"></rect>
    <rect class="band" x="-110" y="-54" width="220" height="25" fill="${color}"></rect>
    <text class="id" x="-98" y="-37">${node.id}</text>
    <circle class="status-dot" cx="96" cy="-42" r="5" fill="${statusColor}"></circle>
    ${wrapText(node.title, 29, 2).map((line, i) => `<text class="title" x="-98" y="${-10 + i * 16}">${escapeHtml(line)}</text>`).join("")}
    ${summary.map((line, i) => `<text class="summary-text" x="-98" y="${24 + i * 14}">${escapeHtml(line)}</text>`).join("")}
    <text class="meta" x="98" y="45" text-anchor="end">LAYER ${node.depth} · ${node.category}</text>
  `;
}

function wrapText(text, max, lines) {
  const words = text.split(/\s+/);
  const result = [];
  let line = "";
  for (const word of words) {
    if (`${line} ${word}`.trim().length > max) {
      result.push(line);
      line = word;
      if (result.length === lines) break;
    } else line = `${line} ${word}`.trim();
  }
  if (result.length < lines && line) result.push(line);
  if (result.join(" ").length < text.length && result.length) {
    result[result.length - 1] = `${result[result.length - 1].replace(/[.,;:]?$/, "")}…`;
  }
  return result.slice(0, lines);
}

function updateEdges() {
  edgesLayer.querySelectorAll(".edge").forEach((path) => {
    const source = state.byId.get(path.dataset.source);
    const target = state.byId.get(path.dataset.target);
    const sx = source.x + 110;
    const sy = source.y;
    const tx = target.x - 114;
    const ty = target.y;
    const bend = Math.max(50, (tx - sx) * .48);
    path.setAttribute("d", `M ${sx} ${sy} C ${sx + bend} ${sy}, ${tx - bend} ${ty}, ${tx} ${ty}`);
  });
}

function selectNode(id) {
  state.selectedId = id;
  renderDetails(state.byId.get(id));
  applyVisibility();
}

function renderDetails(node) {
  details.classList.remove("empty");
  const relatedButtons = (ids) => ids.map((id) => {
    const item = state.byId.get(id);
    return item ? `<button class="relationship-button" data-select="${id}"><strong>${id}</strong> · ${escapeHtml(item.title)}</button>` : "";
  }).join("");
  document.querySelector("#detail-content").innerHTML = `
    <div class="detail-id">${node.id}</div>
    <h2>${escapeHtml(node.title)}</h2>
    <div class="detail-status">
      <span class="pill ${node.status.toLowerCase().includes("violated") ? "warning" : ""}">${escapeHtml(node.status)}</span>
      <span class="pill">${escapeHtml(node.confidence)} confidence</span>
      <span class="pill">Layer ${node.depth}</span>
    </div>
    <section class="detail-section"><h3>Assumption</h3><p>${renderInlineMarkdown(node.assumptionMarkdown, node.path)}</p></section>
    <section class="detail-section"><h3>Evidence</h3>${bulletList(node.evidence)}</section>
    <section class="detail-section"><h3>Depends on</h3><div class="relationship-list">${relatedButtons(node.dependsOn) || "<p>Core assumption — no premises.</p>"}</div></section>
    <section class="detail-section"><h3>Used by</h3><div class="relationship-list">${relatedButtons(node.usedBy) || "<p>No assumptions currently depend on this node.</p>"}</div></section>
    <section class="detail-section"><h3>Invalidation signals</h3>${bulletList(node.invalidation)}</section>
    <a class="source-link" href="../${node.path}" target="_blank">Open Markdown source ↗</a>
  `;
  details.querySelectorAll("[data-select]").forEach((button) =>
    button.addEventListener("click", () => selectNode(button.dataset.select))
  );
}

function renderInlineMarkdown(value, sourcePath) {
  const sourceUrl = new URL(`../${sourcePath}`, window.location.href);
  const pattern = /\[\[([^\]]+)\]\]\(([^)]+)\)/g;
  let result = "";
  let previousEnd = 0;
  for (const match of value.matchAll(pattern)) {
    result += escapeHtml(cleanMarkdown(value.slice(previousEnd, match.index)));
    const href = new URL(match[2], sourceUrl).href;
    result += `<a class="concept-link" href="${escapeHtml(href)}" target="_blank" rel="noreferrer">[[${escapeHtml(match[1])}]]</a>`;
    previousEnd = match.index + match[0].length;
  }
  result += escapeHtml(cleanMarkdown(value.slice(previousEnd)));
  return result;
}

function bulletList(items) {
  return items.length ? `<ul>${items.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul>` : "<p>None recorded.</p>";
}

function applyVisibility() {
  const query = document.querySelector("#search-input").value.trim().toLowerCase();
  const selected = state.selectedId;
  const neighborhood = selected ? new Set([
    selected,
    ...state.byId.get(selected).dependsOn,
    ...state.byId.get(selected).usedBy,
  ]) : null;
  const visible = new Set();
  state.nodes.forEach((node) => {
    const categoryVisible = state.categories.has(node.category);
    const searchVisible = !query || `${node.id} ${node.title} ${node.assumption}`.toLowerCase().includes(query);
    const focusVisible = !state.focus || !neighborhood || neighborhood.has(node.id);
    if (categoryVisible && searchVisible && focusVisible) visible.add(node.id);
    const element = nodesLayer.querySelector(`[data-id="${node.id}"]`);
    element.classList.toggle("hidden", !categoryVisible || !focusVisible);
    element.classList.toggle("dimmed", categoryVisible && focusVisible && !searchVisible);
    element.classList.toggle("selected", node.id === selected);
    element.classList.toggle("related", Boolean(selected && node.id !== selected && neighborhood?.has(node.id)));
  });
  edgesLayer.querySelectorAll(".edge").forEach((edge) => {
    const connected = edge.dataset.source === selected || edge.dataset.target === selected;
    edge.classList.toggle("highlighted", Boolean(selected && connected));
    edge.classList.toggle("dimmed", !visible.has(edge.dataset.source) || !visible.has(edge.dataset.target) || Boolean(selected && !connected));
  });
}

function updateStats() {
  document.querySelector("#node-count").textContent = state.nodes.length;
  document.querySelector("#edge-count").textContent = state.edges.length;
  document.querySelector("#depth-count").textContent = Math.max(...state.nodes.map((node) => node.depth)) + 1;
}

function startNodeDrag(event) {
  event.stopPropagation();
  const id = event.currentTarget.dataset.id;
  const node = state.byId.get(id);
  state.dragging = { node, startX: event.clientX, startY: event.clientY, x: node.x, y: node.y };
  event.currentTarget.setPointerCapture(event.pointerId);
}

function startPan(event) {
  if (event.target.closest(".node")) return;
  state.panning = { startX: event.clientX, startY: event.clientY, x: state.transform.x, y: state.transform.y };
  svg.setPointerCapture(event.pointerId);
}

function pointerMove(event) {
  if (state.dragging) {
    const scale = state.transform.scale;
    state.dragging.node.x = state.dragging.x + (event.clientX - state.dragging.startX) / scale;
    state.dragging.node.y = state.dragging.y + (event.clientY - state.dragging.startY) / scale;
    nodesLayer.querySelector(`[data-id="${state.dragging.node.id}"]`).setAttribute("transform", `translate(${state.dragging.node.x} ${state.dragging.node.y})`);
    updateEdges();
  } else if (state.panning) {
    state.transform.x = state.panning.x + event.clientX - state.panning.startX;
    state.transform.y = state.panning.y + event.clientY - state.panning.startY;
    applyTransform();
  }
}

function endPointer() {
  state.dragging = null;
  state.panning = null;
}

function zoomAt(factor, clientX, clientY) {
  const rect = svg.getBoundingClientRect();
  const px = clientX - rect.left;
  const py = clientY - rect.top;
  const old = state.transform.scale;
  const next = Math.min(2.2, Math.max(.18, old * factor));
  state.transform.x = px - ((px - state.transform.x) / old) * next;
  state.transform.y = py - ((py - state.transform.y) / old) * next;
  state.transform.scale = next;
  applyTransform();
}

function fitGraph() {
  if (!state.nodes.length) return;
  const rect = svg.getBoundingClientRect();
  const minX = Math.min(...state.nodes.map((n) => n.x - 125));
  const maxX = Math.max(...state.nodes.map((n) => n.x + 125));
  const minY = Math.min(...state.nodes.map((n) => n.y - 70));
  const maxY = Math.max(...state.nodes.map((n) => n.y + 70));
  const scale = Math.min((rect.width - 70) / (maxX - minX), (rect.height - 90) / (maxY - minY), 1);
  state.transform = {
    scale,
    x: (rect.width - (maxX - minX) * scale) / 2 - minX * scale,
    y: (rect.height - (maxY - minY) * scale) / 2 - minY * scale,
  };
  applyTransform();
}

function applyTransform() {
  viewport.setAttribute("transform", `translate(${state.transform.x} ${state.transform.y}) scale(${state.transform.scale})`);
}

function resetView() {
  state.selectedId = null;
  state.focus = false;
  document.querySelector("#focus-toggle").checked = false;
  document.querySelector("#search-input").value = "";
  state.categories = new Set(state.nodes.map((node) => node.category));
  document.querySelectorAll(".filter-button").forEach((button) => button.classList.add("active"));
  details.classList.add("empty");
  layoutNodes();
  nodesLayer.querySelectorAll(".node").forEach((element) => {
    const node = state.byId.get(element.dataset.id);
    element.setAttribute("transform", `translate(${node.x} ${node.y})`);
  });
  updateEdges();
  applyVisibility();
  fitGraph();
}

function svgElement(name, attributes) {
  const element = document.createElementNS("http://www.w3.org/2000/svg", name);
  Object.entries(attributes).forEach(([key, value]) => element.setAttribute(key, value));
  return element;
}

function escapeHtml(value) {
  return value.replace(/[&<>"']/g, (char) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[char]);
}

function titleCase(value) {
  return value.replace(/(^|-)(\w)/g, (_, separator, letter) => `${separator ? " " : ""}${letter.toUpperCase()}`);
}

document.querySelector("#search-input").addEventListener("input", applyVisibility);
document.querySelector("#all-categories").addEventListener("click", () => {
  state.categories = new Set(state.nodes.map((node) => node.category));
  document.querySelectorAll(".filter-button").forEach((button) => button.classList.add("active"));
  applyVisibility();
});
document.querySelector("#focus-toggle").addEventListener("change", (event) => {
  state.focus = event.target.checked;
  applyVisibility();
});
document.querySelector("#labels-toggle").addEventListener("change", (event) => {
  state.showSummaries = event.target.checked;
  renderGraph();
});
document.querySelector("#fit-button").addEventListener("click", fitGraph);
document.querySelector("#reset-button").addEventListener("click", resetView);
document.querySelector("#zoom-in").addEventListener("click", () => zoomAt(1.25, svg.clientWidth / 2, svg.clientHeight / 2));
document.querySelector("#zoom-out").addEventListener("click", () => zoomAt(.8, svg.clientWidth / 2, svg.clientHeight / 2));
document.querySelector("#close-details").addEventListener("click", () => {
  state.selectedId = null;
  details.classList.add("empty");
  applyVisibility();
});
svg.addEventListener("pointerdown", startPan);
svg.addEventListener("pointermove", pointerMove);
svg.addEventListener("pointerup", endPointer);
svg.addEventListener("pointercancel", endPointer);
svg.addEventListener("wheel", (event) => {
  event.preventDefault();
  zoomAt(event.deltaY < 0 ? 1.12 : .89, event.clientX, event.clientY);
}, { passive: false });
svg.addEventListener("click", () => {
  if (!state.dragging) {
    state.selectedId = null;
    details.classList.add("empty");
    applyVisibility();
  }
});
window.addEventListener("resize", fitGraph);

loadGraph();
