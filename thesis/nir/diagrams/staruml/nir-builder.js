/* global app, type */
const fs = require("fs");
function log(msg) { try { fs.appendFileSync("/tmp/nirb.log", msg + "\n"); } catch (e) {} }
function behavior(name, parent) { const b = new type.UMLOpaqueBehavior(); b.name = name; b._parent = parent; return b; }

function buildState(spec, root) {
  const diagram = app.factory.createDiagram({ id: "UMLStatechartDiagram", parent: root, diagramInitializer: (d) => { d.name = spec.name; } });
  const sm = diagram._parent;
  sm.name = spec.name;
  app.diagrams.setCurrentDiagram(diagram);
  const editor = app.diagrams.getEditor();
  const views = {};
  let x = 40;
  for (const n of spec.nodes) {
    const opts = { diagram, editor, parent: sm, x1: x, y1: 40, x2: x + 40, y2: 80 };
    let v;
    if (n.kind === "initial") v = app.factory.createModelAndView(Object.assign(opts, { id: "UMLPseudostate", pseudostateKind: type.UMLPseudostate.PSK_INITIAL }));
    else if (n.kind === "choice") v = app.factory.createModelAndView(Object.assign(opts, { id: "UMLPseudostate", pseudostateKind: type.UMLPseudostate.PSK_CHOICE }));
    else if (n.kind === "final") v = app.factory.createModelAndView(Object.assign(opts, { id: "UMLFinalState" }));
    else v = app.factory.createModelAndView(Object.assign(opts, { id: "UMLState", modelInitializer: (m) => {
      m.name = n.name;
      for (const [k, t] of (n.acts || [])) {
        const f = k === "entry" ? "entryActivities" : k === "do" ? "doActivities" : "exitActivities";
        m[f].push(behavior(t, m));
      }
    } }));
    if (!v) log("node fail " + n.id);
    views[n.id] = v; spec._views = views;
    x += 160;
  }
  for (const e of spec.edges) {
    const t = views[e.from], h = views[e.to];
    const ev = app.factory.createModelAndView({ id: "UMLTransition", diagram, editor, parent: sm, tailView: t, headView: h, tailModel: t.model, headModel: h.model, x1: 0, y1: 0, x2: 0, y2: 0,
      modelInitializer: (m) => { if (e.guard) m.guard = e.guard; if (e.effect) m.effects.push(behavior(e.effect, m)); } });
    if (!ev) log("edge fail " + e.from + "->" + e.to);
  }
  return diagram;
}

const { execSync } = require("child_process");
function buildActivity(spec, root) {
  const diagram = app.factory.createDiagram({ id: "UMLActivityDiagram", parent: root, diagramInitializer: (d) => { d.name = spec.name; } });
  const act = diagram._parent; act.name = spec.name;
  app.diagrams.setCurrentDiagram(diagram);
  const editor = app.diagrams.getEditor();
  const lanes = (spec.lanes || []).map((ln, i) => {
    const v = app.factory.createModelAndView({ id: "UMLActivityPartition", diagram, editor, parent: act, x1: 10 + i * 300, y1: 10, x2: 300 + i * 300, y2: 600,
      modelInitializer: (m) => { m.name = ln; } });
    return v;
  });
  const ids = { action: "UMLAction", initial: "UMLInitialNode", final: "UMLActivityFinalNode", decision: "UMLDecisionNode", merge: "UMLMergeNode", fork: "UMLForkNode", join: "UMLJoinNode" };
  const views = {};
  let x = 40;
  for (const n of spec.nodes) {
    const v = app.factory.createModelAndView({ id: ids[n.kind], diagram, editor, parent: act, x1: x, y1: 60, x2: x + 130, y2: 100,
      modelInitializer: (m) => { if (n.name) m.name = n.name; } });
    if (!v) { log("node fail " + n.id); continue; }
    v._lane = n.lane || 0; v._row = n.row || 0; v._col = n.col || 0; v._kind = n.kind;
    views[n.id] = v; x += 10;
    spec._views = views;
  }
  for (const e of spec.edges) {
    const t = views[e.from], h = views[e.to];
    const ev = app.factory.createModelAndView({ id: "UMLControlFlow", diagram, editor, parent: act, tailView: t, headView: h, tailModel: t.model, headModel: h.model, x1: 0, y1: 0, x2: 0, y2: 0,
      modelInitializer: (m) => { if (e.guard) m.guard = e.guard; } });
    if (!ev) log("edge fail " + e.from + "->" + e.to); else { ev._via = e.via || null; ev._route = e.route || null; ev._off = e.off || null; ev._labelSide = e.labelSide || null; }
  }
  diagram._lanes = lanes;
  return diagram;
}

function buildStructural(spec, root) {
  const dt = spec.type === "usecase" ? "UMLUseCaseDiagram" : spec.type === "component" ? "UMLComponentDiagram" : "UMLClassDiagram";
  const diagram = app.factory.createDiagram({ id: dt, parent: root, diagramInitializer: (d) => { d.name = spec.name; } });
  app.diagrams.setCurrentDiagram(diagram);
  const editor = app.diagrams.getEditor();
  const views = {};
  let x = 40;
  for (const n of spec.nodes) {
    const id = n.kind === "actor" ? "UMLActor" : n.kind === "usecase" ? "UMLUseCase" : n.kind === "component" ? "UMLComponent" : "UMLClass";
    const v = app.factory.createModelAndView({ id, diagram, editor, parent: root, x1: x, y1: 40, x2: x + 120, y2: 100,
      modelInitializer: (m) => {
        m.name = n.name;
        if (n.stereotype) m.stereotype = n.stereotype;
        for (const [an, at] of (n.attrs || [])) { const a = new type.UMLAttribute(); a.name = an; a.type = at; a._parent = m; m.attributes.push(a); }
        for (const on of (n.ops || [])) {
          const o = new type.UMLOperation(); o._parent = m;
          const mm = on.match(/^(.*?)\((.*)\)$/);
          o.name = mm ? mm[1] : on;
          if (mm && mm[2]) for (const pn of mm[2].split(/,\s*/)) { const pa = new type.UMLParameter(); pa.name = pn; pa._parent = o; o.parameters.push(pa); }
          m.operations.push(o);
        }
      } });
    if (!v) log("node fail " + n.id);
    views[n.id] = v; x += 160;
    spec._views = views;
  }
  const kinds = { include: "UMLInclude", extend: "UMLExtend", assoc: "UMLAssociation", dep: "UMLDependency", gen: "UMLGeneralization" };
  for (const e of spec.edges) {
    const t = views[e.from], h = views[e.to];
    const ev = app.factory.createModelAndView({ id: kinds[e.kind], diagram, editor, parent: t.model, tailView: t, headView: h, tailModel: t.model, headModel: h.model, x1: 0, y1: 0, x2: 0, y2: 0,
      modelInitializer: (m) => {
        if (e.kind === "assoc") { if (e.m1) m.end1.multiplicity = e.m1; if (e.m2) m.end2.multiplicity = e.m2; }
        if (e.label) m.name = e.label;
      } });
    if (!ev) log("edge fail " + e.from + "->" + e.to);
  }
  if (spec.suppressOps) for (const v of Object.values(views)) if (v.suppressOperations !== undefined && !(spec.nodes.find((n) => views[n.id] === v).ops || []).length) v.suppressOperations = true;
  return diagram;
}

function buildSequence(spec, root) {
  const diagram = app.factory.createDiagram({ id: "UMLSequenceDiagram", parent: root, diagramInitializer: (d) => { d.name = spec.name; } });
  const inter = diagram._parent; inter.name = spec.name;
  if (inter._parent) inter._parent.name = spec.name;
  app.diagrams.setCurrentDiagram(diagram);
  const editor = app.diagrams.getEditor();
  const L = spec.layout || {};
  const top = L.top || 40, headH = L.headH || 40, step = L.step || 34, selfStep = L.selfStep || 46;
  const lls = {}, xs = {};
  // vertical layout pass
  let cur = top + headH + (L.firstGap || 30);
  const msgs = [], frags = [];
  const lifelineIdx = {}; spec.lifelines.forEach((l, i) => { lifelineIdx[l.id] = i; xs[l.id] = l.x; });
  function walk(items, depth) {
    let lo = 1e9, hi = -1e9;
    for (const it of items) {
      if (it.msg) {
        const [a, b] = it.msg;
        const self = a === b;
        const extra = (it.lines || 1) - 1;
        cur += extra * 13;
        msgs.push({ it, y: cur, self });
        lo = Math.min(lo, xs[a], xs[b]); hi = Math.max(hi, xs[a], xs[b] + (self ? 40 : 0));
        cur += self ? selfStep : step;
      } else if (it.frag) {
        const f = { it, top: cur, bounds: [], depth };
        frags.push(f);
        cur += L.fragHead || 34;
        let flo = 1e9, fhi = -1e9;
        it.ops.forEach((op, k) => {
          if (k > 0) { f.bounds.push(cur); cur += L.opHead || 30; }
          const [a, b] = walk(op.items, depth + 1);
          flo = Math.min(flo, a); fhi = Math.max(fhi, b);
          cur += 4;
        });
        f.bottom = cur; cur += L.fragGap || 16;
        f.lo = flo; f.hi = fhi;
        lo = Math.min(lo, flo); hi = Math.max(hi, fhi);
      }
    }
    return [lo, hi];
  }
  walk(spec.items, 0);
  const bottom = cur + 20;
  // lifelines
  for (const l of spec.lifelines) {
    const w = l.w || 130;
    let actorModel = null;
    if (l.actor) actorModel = app.factory.createModel({ id: "UMLActor", parent: root, modelInitializer: (m) => { m.name = l.actor; } });
    const v = app.factory.createModelAndView({ id: "UMLLifeline", diagram, editor, parent: inter, x1: l.x - w / 2, y1: top, x2: l.x + w / 2, y2: bottom,
      modelInitializer: (m) => { m.name = l.name || ""; if (actorModel) m.represent.type = actorModel; } });
    if (!v) { log("lifeline fail " + l.id); continue; }
    if (actorModel) v.stereotypeDisplay = type.UMLGeneralNodeView.SD_ICON;
    lls[l.id] = v;
  }
  app.diagrams.repaint();
  // messages
  const sorts = { call: type.UMLMessage.MS_SYNCHCALL, reply: type.UMLMessage.MS_REPLY, async: type.UMLMessage.MS_ASYNCHCALL };
  const open = [];
  for (const m of msgs) {
    const [a, b] = m.it.msg;
    const t = lls[a], h = lls[b];
    const ev = app.factory.createModelAndView({ id: "UMLMessage", diagram, editor, parent: inter, tailView: t, headView: h, tailModel: t.model, headModel: h.model,
      x1: xs[a], y1: m.y, x2: xs[b], y2: m.y,
      modelInitializer: (mm) => { mm.name = m.it.name || ""; if (m.it.args) mm.arguments = m.it.args; mm.messageSort = sorts[m.it.sort || "call"]; } });
    if (!ev) { log("msg fail " + a + "->" + b); continue; }
    m.view = ev;
    if (m.it.until) { const t = msgs.find((q) => q.it.tag === m.it.until); if (t) m.until = t.y + (t.self ? 52 : 10); }
    if ((m.it.sort || "call") === "call" && !m.self && !m.it.until) open.push(m);
    if (m.it.sort === "reply") {
      for (let i = open.length - 1; i >= 0; i--) {
        const c = open[i];
        if (c.it.msg[0] === b && c.it.msg[1] === a) { c.until = m.y; open.splice(i, 1); break; }
      }
    }
  }
  // fragments
  const fx0 = L.fragLeft || 20, fx1 = L.fragRight || 900;
  for (const f of frags) {
    const inset = f.depth * (L.inset || 10);
    const x1 = Math.max(fx0 + inset, f.lo - (L.fragPad || 60) ), x2 = Math.min(fx1 - inset, f.hi + (L.fragPadR || 80));
    const fv = app.factory.createModelAndView({ id: "UMLCombinedFragment", diagram, editor, parent: inter, x1: f.it.full ? fx0 + inset : x1, y1: f.top, x2: f.it.full ? fx1 - inset : x2, y2: f.bottom,
      modelInitializer: (mm) => {
        mm.name = "";
        mm.interactionOperator = f.it.frag;
        f.it.ops.forEach((op, k) => {
          let o = mm.operands[k];
          if (!o) { o = new type.UMLInteractionOperand(); o._parent = mm; mm.operands.push(o); }
          o.name = ""; if (op.guard) o.guard = op.guard;
        });
      } });
    if (!fv) { log("frag fail"); continue; }
    f.view = fv;
  }
  for (const f of frags) log("frag " + f.it.frag + " top=" + f.top + " bottom=" + f.bottom + " guard=" + f.it.ops[0].guard);
  diagram._seq = { msgs, frags, bottom };
  return diagram;
}

function setFont(v, size) {
  if (v.font) v.font.size = size;
  for (const c of (v.subViews || [])) setFont(c, size);
}
function seqLayout(diagram, d, cv) {
  const { msgs, frags, bottom } = diagram._seq;
  if (d.fontSize) { for (const v of diagram.ownedViews) setFont(v, d.fontSize); diagram.arrangeDiagram(cv); app.diagrams.repaint(); }
  for (let pass = 0; pass < 3; pass++) {
    for (const m of msgs) {
      if (!m.view) continue;
      const p0 = m.view.points.getPoint(0);
      const dy = m.y - p0.y;
      if (dy) for (let i = 0; i < m.view.points.count(); i++) m.view.points.getPoint(i).y += dy;
      if (m.until && m.view.activation) { const t0 = m.y + (m.self ? 20 : 0); m.view.activation.top = t0; m.view.activation.height = Math.max(25, m.until - t0); }
    }
    for (const f of frags) {
      if (!f.view) continue;
      const v = f.view;
      v.top = f.top; v.height = f.bottom - f.top;
      const ops = v.operandCompartment.subViews;
      const t0 = v.operandCompartment.top || (v.top + 24);
      const bs = [t0, ...f.bounds, f.bottom];
      ops.forEach((o, k) => { if (bs[k + 1] !== undefined) o.height = Math.max(15, bs[k + 1] - bs[k]); });
    }
    diagram.arrangeDiagram(cv);
    app.diagrams.repaint();
  }
  for (const v of diagram.ownedViews) {
    if (v instanceof type.UMLFrameView) { v.left = 5; v.top = 5; v.width = (d.layout && d.layout.frameW) || 900; v.height = bottom + 10; }
  }
  diagram.arrangeDiagram(cv);
  for (const m of msgs) {
    if (!m.view || !m.self) continue;
    const e = m.view, lb = e.nameLabel;
    const p1 = e.points.getPoint(1);
    const ll = (d.lifelines || []).find((l) => l.id === m.it.msg[0]);
    if (ll && ll.selfLabelLeft) { const p0 = e.points.getPoint(0); placeAbs(e, p0.x - 10 - lb.width / 2, p1.y + 10 - 2); }
    else placeAbs(e, p1.x + 6 + lb.width / 2, p1.y + 10 - 2);
  }
  diagram.arrangeDiagram(cv);
}
function placeAbs(e, tx, ty) {
  const [p1, p2] = anchorOf(e);
  const a = p1.x - p2.x, b = p1.y - p2.y;
  let th = Math.atan(Math.abs(b) / (Math.abs(a) + 0.000001));
  if (a > 0) th = b > 0 ? Math.PI - th : th + Math.PI; else if (b < 0) th = 2 * Math.PI - th;
  const dx = tx - p1.x, dy = ty - p1.y;
  e.nameLabel.edgePosition = type.EdgeParasiticView.EP_MIDDLE;
  e.nameLabel.distance = Math.sqrt(dx * dx + dy * dy);
  e.nameLabel.alpha = Math.atan2(-dy, dx) - th;
}

function buildERD(spec, root) {
  const diagram = app.factory.createDiagram({ id: "ERDDiagram", parent: root, diagramInitializer: (d) => { d.name = spec.name; } });
  const dm = diagram._parent; dm.name = spec.name;
  app.diagrams.setCurrentDiagram(diagram);
  const editor = app.diagrams.getEditor();
  const views = {};
  for (const n of spec.nodes) {
    const v = app.factory.createModelAndView({ id: "ERDEntity", diagram, editor, parent: dm, x1: n.x, y1: n.y, x2: n.x + 160, y2: n.y + 60,
      modelInitializer: (m) => {
        m.name = n.name;
        for (const [key, cn, ct] of n.cols) {
          const c = new type.ERDColumn(); c.name = cn; c._parent = m; if (ct) c.type = ct;
          c.primaryKey = key.includes("PK"); c.foreignKey = key.includes("FK");
          m.columns.push(c);
        }
      } });
    if (!v) { log("entity fail " + n.id); continue; }
    v._spec = n; views[n.id] = v;
  }
  for (const e of spec.edges) {
    const t = views[e.from], h = views[e.to];
    const ev = app.factory.createModelAndView({ id: "ERDRelationship", diagram, editor, parent: dm, tailView: t, headView: h, tailModel: t.model, headModel: h.model, x1: 0, y1: 0, x2: 0, y2: 0,
      modelInitializer: (m) => { m.end1.cardinality = e.c1; m.end2.cardinality = e.c2; m.identifying = !!e.identifying; } });
    if (!ev) log("rel fail " + e.from + "->" + e.to); else ev._spec = e;
  }
  return diagram;
}
function erdLayout(diagram, d, cv) {
  if (d.fontSize) { for (const v of diagram.ownedViews) setFont(v, d.fontSize); }
  diagram.arrangeDiagram(cv);
  for (const v of diagram.ownedViews) {
    if (v._spec && v instanceof type.NodeView) { v.left = v._spec.x; v.top = v._spec.y; if (v._spec.w) { v.autoResize = false; v.width = v._spec.w; } }
  }
  diagram.arrangeDiagram(cv);
  for (const v of diagram.ownedViews) {
    if (!(v instanceof type.EdgeView) || !v._spec) continue;
    v.lineStyle = type.EdgeView.LS_RECTILINEAR;
    const pts = v._spec.pts;
    if (pts) { v.points.clear(); for (const [x, y] of pts) v.points.add(new type.Point(x, y)); }
  }
  diagram.arrangeDiagram(cv);
  app.diagrams.repaint();
}

function buildWireframe(spec, root) {
  const diagram = app.factory.createDiagram({ id: "WFWireframeDiagram", parent: root, diagramInitializer: (d) => { d.name = spec.name; } });
  const wm = diagram._parent; wm.name = spec.name;
  app.diagrams.setCurrentDiagram(diagram);
  const editor = app.diagrams.getEditor();
  const ids = { web: "WFWebFrame", frame: "WFFrame", mobile: "WFMobileFrame", button: "WFButton", text: "WFText", link: "WFLink", input: "WFInput", dropdown: "WFDropdown", panel: "WFPanel", image: "WFImage", sep: "WFSeparator", checkbox: "WFCheckbox", radio: "WFRadio", switch: "WFSwitch", tabs: "WFTabList", tab: "WFTab", avatar: "WFAvatar", slider: "WFSlider" };
  const placed = [];
  const fx = spec.x || 20, fy = spec.y || 20;
  const fr = app.factory.createModelAndView({ id: ids[spec.frame || "web"], diagram, editor, parent: wm, x1: fx, y1: fy, x2: fx + spec.w, y2: fy + spec.h, modelInitializer: (m) => { m.name = spec.title || ""; } });
  placed.push([fr, fx, fy, spec.w, spec.h]);
  for (const it of spec.items) {
    const [kind, text, x, y, w, h, opt] = it;
    const v = app.factory.createModelAndView({ id: ids[kind], diagram, editor, parent: wm, x1: fx + x, y1: fy + y, x2: fx + x + w, y2: fy + y + h,
      modelInitializer: (m) => { m.name = text || ""; if (opt && opt.checked !== undefined && "checked" in m) m.checked = opt.checked; if (opt && opt.vertical && "isVertical" in m) m.isVertical = true; } });
    if (!v) { log("wf fail " + kind + " " + text); continue; }
    if (opt && opt.bold && v.font) v.font.style = 1;
    if (opt && opt.size && v.font) v.font.size = opt.size;
    if (opt && opt.wrap) v.wordWrap = true;
    placed.push([v, fx + x, fy + y, w, h]);
  }
  diagram._wf = placed;
  return diagram;
}
function wfLayout(diagram, d, cv) {
  for (let pass = 0; pass < 2; pass++) {
    for (const [v, x, y, w, h] of diagram._wf) { v.autoResize = false; v.left = x; v.top = y; v.width = w; v.height = h; }
    diagram.arrangeDiagram(cv);
  }
  for (const [v, x, y, w, h] of diagram._wf) { v.left = x; v.top = y; v.width = w; v.height = h; }
  app.diagrams.repaint();
}

function buildDeployment(spec, root) {
  const diagram = app.factory.createDiagram({ id: "UMLDeploymentDiagram", parent: root, diagramInitializer: (d) => { d.name = spec.name; } });
  app.diagrams.setCurrentDiagram(diagram);
  const editor = app.diagrams.getEditor();
  const views = {}, placed = [];
  for (const n of spec.nodes) {
    const parent = n.parent ? views[n.parent] : null;
    const v = app.factory.createModelAndView({ id: n.kind === "node" ? "UMLNode" : "UMLComponent", diagram, editor,
      parent: parent ? parent.model : root, containerView: parent || null,
      x1: n.x, y1: n.y, x2: n.x + n.w, y2: n.y + n.h, modelInitializer: (m) => { m.name = n.name; } });
    if (!v) { log("dep node fail " + n.id); continue; }
    views[n.id] = v; placed.push([v, n]);
  }
  const kinds = { dep: "UMLDependency", path: "UMLCommunicationPath" };
  const edges = [];
  for (const e of spec.edges) {
    const t = views[e.from], h = views[e.to];
    const ev = app.factory.createModelAndView({ id: kinds[e.kind], diagram, editor, parent: t.model, tailView: t, headView: h, tailModel: t.model, headModel: h.model, x1: 0, y1: 0, x2: 0, y2: 0,
      modelInitializer: (m) => { if (e.label && m.end2) m.end2.name = e.label; else if (e.label) m.name = e.label; } });
    if (!ev) log("dep edge fail " + e.from + "->" + e.to); else edges.push([ev, e]);
  }
  diagram._dep = { placed, edges };
  return diagram;
}
function depLayout(diagram, d, cv) {
  const { placed, edges } = diagram._dep;
  for (let pass = 0; pass < 2; pass++) {
    for (const [v, n] of placed) { v.autoResize = false; v.left = n.x; v.top = n.y; v.width = n.w; v.height = n.h; }
    diagram.arrangeDiagram(cv);
  }
  for (const [ev, e] of edges) {
    if (e.pts) { ev.points.clear(); for (const [x, y] of e.pts) ev.points.add(new type.Point(x, y)); }
  }
  diagram.arrangeDiagram(cv);
  app.diagrams.repaint();
}

function anchorOf(e) {
  const n = e.points.count();
  let mid = Math.floor(n / 2); if (n % 2 === 0) mid--;
  const p1 = e.points.getPoint(mid).copy(), p2 = e.points.getPoint(mid + 1).copy();
  if (n % 2 === 0) { p1.x = Math.floor((p1.x + p2.x) / 2); p1.y = Math.floor((p1.y + p2.y) / 2); }
  return [p1, p2];
}
function placeLabel(e, lp, H, M) {
  const [lx, ly] = lp.split(",").map(parseFloat);
  const tx = lx + M, ty = H - ly + M;
  const [p1, p2] = anchorOf(e);
  const a = p1.x - p2.x, b = p1.y - p2.y;
  let th = Math.atan(Math.abs(b) / (Math.abs(a) + 0.000001));
  if (a > 0) th = b > 0 ? Math.PI - th : th + Math.PI; else if (b < 0) th = 2 * Math.PI - th;
  const dx = tx - p1.x, dy = ty - p1.y;
  const dist = Math.sqrt(dx * dx + dy * dy);
  const phi = Math.atan2(-dy, dx);
  e.nameLabel.edgePosition = type.EdgeParasiticView.EP_MIDDLE;
  e.nameLabel.distance = dist;
  e.nameLabel.alpha = phi - th;
}
function edgeLabel(e) {
  if (e.nameLabel && e.nameLabel.visible && e.nameLabel.text) return e.nameLabel;
  if (e.stereotypeLabel && e.stereotypeLabel.visible && e.stereotypeLabel.text) return e.stereotypeLabel;
  return null;
}
function dotLayout(diagram, d) {
  const cv = app.diagrams.getEditor().canvas;
  const nodes = diagram.ownedViews.filter((v) => v instanceof type.NodeView && !(v instanceof type.EdgeLabelView) && !v.containerView && !(type.UMLSwimlaneView && v instanceof type.UMLSwimlaneView));
  const edges = diagram.ownedViews.filter((v) => v instanceof type.EdgeView);
  const LP = d.labelPx || 170;
  diagram.arrangeDiagram(cv);
  for (const e of edges) {
    const L = edgeLabel(e);
    if (L) {
      L.wordWrap = false; diagram.arrangeDiagram(cv);
      if (L.width > LP) { L.wordWrap = true; L.width = LP; }
    }
  }
  diagram.arrangeDiagram(cv);
  const idx = new Map(); nodes.forEach((v, i) => idx.set(v, "n" + i));
  const inch = (px) => (px / 72).toFixed(3);
  let g = "digraph G { rankdir=" + (d.direction || "TB") + "; nodesep=" + (d.nodesep || 0.35) + "; ranksep=" + (d.ranksep || 0.3) + "; splines=polyline; node [shape=box fixedsize=true label=\"\"];\n";
  if (diagram._lanes && diagram._lanes.length) {
    diagram._lanes.forEach((ln, li) => {
      g += "subgraph cluster_" + li + " { label=\"\"; ";
      nodes.filter((v) => v._lane === li).forEach((v) => { g += idx.get(v) + " [width=" + inch(v.width) + " height=" + inch(v.height) + "]; "; });
      g += "}\n";
    });
  } else nodes.forEach((v) => { g += idx.get(v) + " [width=" + inch(v.width) + " height=" + inch(v.height) + "];\n"; });
  const lab = [];
  edges.forEach((e, k) => {
    if (!idx.has(e.tail) || !idx.has(e.head) || e.tail === e.head) return;
    const L = edgeLabel(e);
    const rev = type.UMLExtend && e.model instanceof type.UMLExtend;
    if (L) {
      const ln = "l" + k; lab[k] = ln;
      const t = rev ? e.head : e.tail, h = rev ? e.tail : e.head;
      g += ln + " [width=" + inch(L.width + 6) + " height=" + inch(L.height + 4) + "];\n";
      g += idx.get(t) + " -> " + ln + " [id=a" + k + " arrowhead=none];\n";
      g += ln + " -> " + idx.get(h) + " [id=b" + k + "];\n";
    } else if (type.UMLExtend && e.model instanceof type.UMLExtend) {
      g += idx.get(e.head) + " -> " + idx.get(e.tail) + " [id=a" + k + "];\n";
    } else {
      g += idx.get(e.tail) + " -> " + idx.get(e.head) + " [id=a" + k + "];\n";
    }
  });
  (d.chains || []).forEach((ch) => { for (let i = 0; i + 1 < ch.length; i++) g += idx.get(d._views[ch[i]]) + " -> " + idx.get(d._views[ch[i + 1]]) + " [style=invis weight=20];\n"; });
  g += "}";
  fs.writeFileSync("/tmp/nirb.dot", g);
  const out = JSON.parse(execSync("/opt/homebrew/bin/dot -Tjson0", { input: g }).toString());
  const H = parseFloat(out.bb.split(",")[3]);
  const M = 20;
  const pos = {};
  (out.objects || []).forEach((o) => { if (!o.pos) return; const [x, y] = o.pos.split(",").map(parseFloat); pos[o.name] = [x + M, H - y + M]; });
  nodes.forEach((v) => { const [x, y] = pos[idx.get(v)]; v.left = Math.round(x - v.width / 2); v.top = Math.round(y - v.height / 2); });
  if (diagram._lanes && diagram._lanes.length) {
    const top = 20, HEAD = 30;
    let minY = Infinity, maxY = -Infinity;
    nodes.forEach((v) => { minY = Math.min(minY, v.top); maxY = Math.max(maxY, v.top + v.height); });
    const shift = top + HEAD + 20 - minY; diagram._shift = shift;
    nodes.forEach((v) => { v.top += shift; });
    Object.keys(pos).forEach((k) => { pos[k][1] += shift; });
    const bounds = diagram._lanes.map((ln, li) => {
      const ns = nodes.filter((v) => v._lane === li);
      return [Math.min(...ns.map((v) => v.left)), Math.max(...ns.map((v) => v.left + v.width))];
    });
    const cuts = [];
    for (let li = 0; li < bounds.length - 1; li++) cuts.push(Math.round((bounds[li][1] + bounds[li + 1][0]) / 2));
    const L = bounds[0][0] - 30, R = bounds[bounds.length - 1][1] + 30;
    const xs = [L].concat(cuts).concat([R]);
    diagram._lanes.forEach((lv, li) => {
      lv.left = xs[li]; lv.top = top; lv.width = xs[li + 1] - xs[li]; lv.height = maxY + shift - top + 30; lv.zIndex = -1;
    });
  }
  const segs = {};
  (out.edges || []).forEach((oe) => {
    const pts = oe.pos.replace(/^[es],[^ ]+ /, "").replace(/^[es],[^ ]+ /, "").split(" ").map((p) => p.split(",").map(parseFloat));
    segs[oe.id] = pts.filter((_, i) => i % 3 === 0).map(([x, y]) => [x + M, H - y + M + (diagram._shift || 0)]);
  });
  edges.forEach((e, k) => {
    if (e.tail === e.head) return;
    const rev = type.UMLExtend && e.model instanceof type.UMLExtend;
    let sa = segs["a" + k] || [], sb = segs["b" + k] || [];
    let mid;
    if (lab[k]) {
      mid = sa.slice(1, -1).concat([pos[lab[k]]]).concat(sb.slice(1, -1));
      if (rev) mid.reverse();
    } else {
      if (rev) sa = sa.slice().reverse();
      mid = sa.slice(1, -1);
    }
    e.lineStyle = type.EdgeView.LS_OBLIQUE;
    e.points.clear();
    e.points.add(e.tail.getCenter());
    mid.forEach(([x, y]) => e.points.add(new type.Point(Math.round(x), Math.round(y))));
    e.points.add(e.head.getCenter());
    if (lab[k]) {
      const [x, y] = pos[lab[k]];
      const [p1, p2] = anchorOf(e);
      const a = p1.x - p2.x, b = p1.y - p2.y;
      let th = Math.atan(Math.abs(b) / (Math.abs(a) + 0.000001));
      if (a > 0) th = b > 0 ? Math.PI - th : th + Math.PI; else if (b < 0) th = 2 * Math.PI - th;
      const dx = x - p1.x, dy = y - p1.y;
      const L = edgeLabel(e);
      L.edgePosition = type.EdgeParasiticView.EP_MIDDLE;
      L.distance = Math.sqrt(dx * dx + dy * dy);
      L.alpha = Math.atan2(-dy, dx) - th;
    }
  });
}

function gridLayout(diagram, d, cv) {
  const nodes = diagram.ownedViews.filter((v) => v._row !== undefined && v._kind);
  const sizes = { initial: [22, 22], final: [26, 26], decision: [34, 34], merge: [34, 34] };
  for (let pass = 0; pass < 3; pass++) {
    for (const v of nodes) {
      if (sizes[v._kind]) { v.width = sizes[v._kind][0]; v.height = sizes[v._kind][1]; }
      else { v.width = Math.max(d.actionWidth || 160, v.minWidth || 0); v.height = Math.max(40, v.minHeight || 0); }
    }
    diagram.arrangeDiagram(cv);
  }
  const nl = diagram._lanes.length, BUS = d.bus || 34, top = 50, rowH = d.rowHeight || 62, pad = 20;
  // column widths per lane
  const colWs = [];
  for (let li = 0; li < nl; li++) {
    const cols = Math.max(...nodes.filter((v) => v._lane === li).map((v) => v._col)) + 1;
    const ws = [];
    for (let c = 0; c < cols; c++) ws.push(Math.max(40, ...nodes.filter((v) => v._lane === li && v._col === c).map((v) => v.width)) + 30);
    colWs.push(ws);
  }
  const laneX = [], laneW = []; let x0 = pad;
  for (let li = 0; li < nl; li++) { laneX.push(x0); const w = BUS + colWs[li].reduce((a, b) => a + b, 0) + BUS; laneW.push(w); x0 += w; }
  const colX = (li, c) => laneX[li] + BUS + colWs[li].slice(0, c).reduce((a, b) => a + b, 0) + colWs[li][c] / 2;
  const cy = (v) => top + v._row * rowH + rowH / 2;
  for (const v of nodes) { v.left = Math.round(colX(v._lane, v._col) - v.width / 2); v.top = Math.round(cy(v) - v.height / 2); }
  const maxRow = Math.max(...nodes.map((v) => v._row));
  diagram._lanes.forEach((lv, li) => { lv.left = laneX[li]; lv.top = 10; lv.width = laneW[li]; lv.height = top + (maxRow + 1) * rowH + 10; lv.zIndex = -1; });
  const P = (x, y) => new type.Point(Math.round(x), Math.round(y));
  for (const e of diagram.ownedViews.filter((v) => v instanceof type.EdgeView)) {
    const t = e.tail, h = e.head;
    const tx = t.left + t.width / 2, ty = t.top + t.height / 2, hx = h.left + h.width / 2, hy = h.top + h.height / 2;
    e.lineStyle = type.EdgeView.LS_OBLIQUE;
    e.points.clear();
    e.points.add(P(tx, ty));
    if (e._route === "hfirst") {
      e.points.add(P(hx, ty));
    } else if (e._route === "topin") {
      const yy = h.top - 12; e.points.add(P(tx, yy)); e.points.add(P(hx, yy));
    } else if (e._route === "leftbus") {
      const bx = laneX[h._lane] + BUS - 14;
      const yb = t.top + t.height + 12;
      e.points.add(P(tx, yb)); e.points.add(P(bx, yb)); e.points.add(P(bx, hy));
    } else if (e._route === "rightbus") {
      const bx = laneX[t._lane] + laneW[t._lane] - BUS / 2;
      e.points.add(P(bx, ty)); e.points.add(P(bx, hy));
    } else if (e._via) {
      const off = e._off || 6;
      const xm = (e._via === "left" || e._via === "leftdown") ? laneX[0] + off : laneX[nl - 1] + laneW[nl - 1] - off;
      const y0 = e._via === "leftdown" ? ty + 12 : ty;
      e.points.add(P(xm, y0)); e.points.add(P(xm, hy));
    } else if (Math.abs(ty - hy) < 2 || Math.abs(tx - hx) < 2) {
    } else if (h._row > t._row) {
      if (t._kind === "decision" || t._kind === "merge") e.points.add(P(hx, ty));
      else e.points.add(P(tx, hy));
    } else {
      e.points.add(P(hx, ty));
    }
    e.points.add(P(hx, hy));
    if (t._kind === "decision" && e.nameLabel && e.nameLabel.text) {
      const L = e.nameLabel;
      diagram.arrangeDiagram(cv);
      const p0 = e.points.getPoint(0), p1 = e.points.getPoint(1);
      const horiz = Math.abs(p1.x - p0.x) > Math.abs(p1.y - p0.y);
      const sx = p1.x >= p0.x ? 1 : -1;
      const half = (L.width || 100) / 2 + 22;
      let ox, oy;
      if (horiz) { ox = sx * half; oy = e._via === "leftdown" ? 16 : -14; }
      else { ox = (e._labelSide === "left" ? -1 : 1) * half; oy = 26; }
      const tx2 = tx + ox, ty2 = ty + oy;
      const a2 = p0.x - p1.x, b2 = p0.y - p1.y;
      let th = Math.atan(Math.abs(b2) / (Math.abs(a2) + 0.000001));
      if (a2 > 0) th = b2 > 0 ? Math.PI - th : th + Math.PI; else if (b2 < 0) th = 2 * Math.PI - th;
      const dx = tx2 - p0.x, dy = ty2 - p0.y;
      L.edgePosition = type.EdgeParasiticView.EP_TAIL;
      L.distance = Math.sqrt(dx * dx + dy * dy);
      L.alpha = Math.atan2(-dy, dx) - th;
    }
  }
}

function run(arg) {
  try {
    fs.writeFileSync("/tmp/nirb.log", "");
    const spec = JSON.parse(fs.readFileSync(arg, "utf8"));
    const root = app.project.getProject().ownedElements[0];
    for (const d of spec.diagrams) {
      const diagram = d.type === "deployment" ? buildDeployment(d, root) : d.type === "component" ? buildStructural(d, root) : d.type === "wireframe" ? buildWireframe(d, root) : d.type === "erd" ? buildERD(d, root) : d.type === "sequence" ? buildSequence(d, root) : d.type === "activity" ? buildActivity(d, root) : d.type && d.type !== "state" ? buildStructural(d, root) : buildState(d, root);
      app.diagrams.repaint();
      const ls = d.lineStyle === "rect" ? type.EdgeView.LS_RECTILINEAR : type.EdgeView.LS_OBLIQUE;
      const cv = app.diagrams.getEditor().canvas;
      diagram.arrangeDiagram(cv);
      if (d.type === "deployment") { depLayout(diagram, d, cv); log("built " + d.name + " views=" + diagram.ownedViews.length); continue; }
      if (d.type === "wireframe") { wfLayout(diagram, d, cv); log("built " + d.name + " views=" + diagram.ownedViews.length); continue; }
      if (d.type === "erd") { erdLayout(diagram, d, cv); log("built " + d.name + " views=" + diagram.ownedViews.length); continue; }
      if (d.type === "sequence") { seqLayout(diagram, d, cv); app.diagrams.repaint(); log("built " + d.name + " views=" + diagram.ownedViews.length); continue; }
      diagram.arrangeDiagram(cv);
      const k = d.widthFactor || 1.12;
      for (const v of diagram.ownedViews) {
        if (v instanceof type.UMLStateView || v instanceof type.UMLClassView) { v.autoResize = false; v.width = Math.ceil(v.width * k) + 8; }
        if (type.UMLActionView && v instanceof type.UMLActionView) { v.autoResize = false; v.wordWrap = true; v.width = d.actionWidth || 150; }
        if (v instanceof type.UMLUseCaseView) { v.autoResize = false; v.width = Math.ceil(v.width * 1.05) + 10; }
      }
      if (d.type === "activity") gridLayout(diagram, d, cv); else dotLayout(diagram, d);
      diagram.arrangeDiagram(cv);
      app.diagrams.repaint();
      log("built " + d.name + " views=" + diagram.ownedViews.length);
    }
    const mainDgm = root.ownedElements.find((e) => e instanceof type.UMLClassDiagram && e.name === "Main");
    if (mainDgm) app.engine.deleteElements([mainDgm], []);
    app.project.save(spec.out);
    log("saved " + spec.out);
  } catch (err) { log("ERR " + err.stack); }
}
exports.init = function () { app.commands.register("nir:build", run); };
