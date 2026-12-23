// Turns a short written description of a drill or play (a "spec") into a
// drill editor drawing, and a PNG and SVG of each stage, the same as saving
// it in the editor would. Used in headless Chromium by
// app/demo/build_diagrams.py and imports/drills/tools/build_drawings.py, with
// fabric 5.3.0 and drill_diagram.js loaded first. Exposes window.buildDrawing.
//
// Positions are in field units (yards; the Herd plan's metres use the same
// numbers), from the top-left corner of the whole field, defending endzone
// included, attacking to the right. With `field: {length: 30, width: 20,
// endzone: 5}` the playing field runs from x = 5 to x = 35.
//
// A spec:
//   key, field (as the editor's: length, width, endzone, view, force, ...)
//   areas:  [[x, y, w, h, colour]]  shaded zones and lanes (stay every stage)
//   start:  [type, label, x, y]     type o, d, cone or text (label is the
//                                   text); ['disc', holder] puts the disc in
//                                   a player's hand, ['disc', '', x, y] on
//                                   the ground
//   stages: [{name, notes,
//             cuts:  [[label, [x, y], ...]]  where a player runs (solid),
//                                            through any bends
//             moves: [[label, [x, y], ...]]  a jog, shuffle or reposition
//                                            (dotted)
//             throw: [x, y] or [[x, y], [x, y]]  where the disc is caught
//                                            (through a bend for a curve)
//             throws: [[n, [x, y], ...]]     the same for disc n (1 = the
//                                            first in start), when several
//                                            discs are in play
//             sharp: true                    keep every bend exactly where it
//                                            is written (cone patterns)}]
//
// Players run straight and plant to change direction, as cutters do: a cut
// or move is straight lines between its bends, never a curve. Unless the
// stage is `sharp`, each bend is also set to a coaching angle: a turn under
// 25 degrees is dropped (the run goes straight), others become 45, 90 or 135
// degrees, whichever is nearest, and a turn near 180 (an in-out cut) is kept.
// The run's start and end stay put; only the plant point moves. Throws are
// still drawn as curves, since discs curve.
// A cut's label is the player's; for a defender with the same label as an
// attacker, write d:LABEL.
//
// The labels in a spec are for writing it (H1, C2, M for the marker...). The
// drawing labels players the way the editor does: attackers O1, O2... in the
// order of `start`, and each defender D with the number of the attacker they
// mark: the attacker with the same label, or else the nearest attacker within
// 3 m. Defenders marking nobody (poachers, zones, cups) take the numbers after
// the attackers' (from D1 if nobody is marked). With `zone: true` the
// defenders mark spaces, not players, and are numbered D1, D2... in order.
// In notes and text, a spec label
// of two or more characters is replaced by its drawing label; write a
// one-letter label as {A}.
(function () {
    function drawingLabels(spec) {
        const players = spec.start.filter(s => s[0] === 'o' || s[0] === 'd');
        const offence = players.filter(s => s[0] === 'o');
        const number = {};
        offence.forEach((s, i) => { number[s[1]] = i + 1; });
        const map = {};
        offence.forEach(s => { map['o:' + s[1]] = 'O' + number[s[1]]; });
        const taken = new Set();
        const defence = players.filter(s => s[0] === 'd');
        const marks = {};
        defence.forEach(s => {
            if (!spec.zone && number[s[1]]) { marks[s[1]] = number[s[1]]; taken.add(number[s[1]]); }
        });
        defence.forEach(s => {
            if (spec.zone || marks[s[1]]) return;
            let best = null;
            offence.forEach(o => {
                const d = Math.hypot(o[2] - s[2], o[3] - s[3]);
                if (d <= 3 && !taken.has(number[o[1]]) && (!best || d < best.d)) best = {d, n: number[o[1]]};
            });
            if (best) { marks[s[1]] = best.n; taken.add(best.n); }
        });
        let next = taken.size ? offence.length : 0;
        defence.forEach(s => { map['d:' + s[1]] = 'D' + (marks[s[1]] || ++next); });
        return map;
    }

    // Spec labels in notes and text -> drawing labels
    function relabelText(text, map) {
        if (!text) return text;
        const byName = {};
        Object.keys(map).forEach(k => {
            const name = k.slice(2);
            if (!byName[name] || k.startsWith('o:')) byName[name] = map[k];
        });
        text = text.replace(/\{(\w+)\}/g, (m, name) => byName[name] || m);
        const names = Object.keys(byName).filter(n => n.length > 1).sort((a, b) => b.length - a.length);
        if (!names.length) return text;
        return text.replace(new RegExp(`\\b(${names.join('|')})\\b`, 'g'), m => byName[m]);
    }

    window.buildDrawing = async function (spec) {
        const DD = window.DrillDiagram;
        const Y = DD.PX_PER_YARD;
        const field = DD.withDefaults(spec.field);
        const shown = drawingLabels(spec);
        let n = 0;
        const newId = () => `${spec.key}-${++n}`;
        const at = (x, y) => ({x: x * Y, y: y * Y});

        function player(type, label, x, y) {
            const fill = type === 'player-o' ? field.colours.offense : field.colours.defense;
            const circle = new fabric.Circle({radius: 12, fill, stroke: '#ffffff', strokeWidth: 2,
                originX: 'center', originY: 'center'});
            const text = new fabric.Text(label, {fontSize: 11, fontWeight: 'bold', fill: DD.textOn(fill),
                fontFamily: 'Arial', originX: 'center', originY: 'center'});
            return new fabric.Group([circle, text], {left: x, top: y, originX: 'center', originY: 'center',
                herdType: type, herdLabel: label, herdId: newId()});
        }
        const plain = o => JSON.parse(JSON.stringify(o.toObject(DD.EXTRA_PROPS)));
        const rgba = (hex, alpha) => {
            const h = hex.replace('#', '');
            const [r, g, b] = [0, 2, 4].map(i => parseInt(h.substr(i, 2), 16));
            return `rgba(${r},${g},${b},${alpha})`;
        };

        let objects = [];
        // Areas first, so they lie under everything else (as in the editor)
        (spec.areas || []).forEach(([x, y, w, h, colour]) => {
            colour = colour || '#ffd43b';
            const p = at(x, y);
            objects.push(plain(new fabric.Rect({left: p.x, top: p.y, width: w * Y, height: h * Y, rx: 4, ry: 4,
                strokeWidth: 1.5, strokeUniform: true, fill: rgba(colour, 0.25), stroke: rgba(colour, 0.8),
                herdColour: colour, herdType: 'area', herdId: newId()})));
        });
        const byLabel = {};
        spec.start.forEach(([type, label, x, y]) => {
            if (type === 'disc') return;
            const p = at(x, y);
            let o;
            if (type === 'cone') {
                o = new fabric.Triangle({left: p.x, top: p.y, width: 14, height: 14, fill: DD.COLOURS.cone,
                    stroke: '#7a3e00', strokeWidth: 1, originX: 'center', originY: 'center',
                    herdType: 'cone', herdId: newId()});
            } else if (type === 'text') {
                o = new fabric.IText(relabelText(label, shown), {left: p.x, top: p.y, fontSize: 14, fill: '#ffffff',
                    fontFamily: 'Arial', fontWeight: 'bold', originX: 'center', originY: 'center',
                    herdType: 'text', shadow: 'rgba(0,0,0,0.6) 1px 1px 2px', herdId: newId()});
            } else if (type === 'o' || type === 'd') {
                o = player(type === 'o' ? 'player-o' : 'player-d', shown[type + ':' + label], p.x, p.y);
            } else {
                throw new Error(`${spec.key}: unknown type ${type}`);
            }
            objects.push(plain(o));
            if (label && type !== 'text') {
                const key = (type === 'd' ? 'd:' : '') + label;
                if (byLabel[key]) throw new Error(`${spec.key}: two players called ${label}`);
                byLabel[key] = objects[objects.length - 1].herdId;
            }
        });
        spec.start.filter(s => s[0] === 'disc').forEach(([, holder, x, y], i) => {
            let p;
            if (holder) {
                const h = objects.find(o => o.herdId === (byLabel[holder] || byLabel['d:' + holder]));
                if (!h) throw new Error(`${spec.key}: no ${holder} to hold the disc`);
                p = {x: h.left + 10, y: h.top - 10};
            } else {
                p = at(x, y);
            }
            const disc = new fabric.Circle({left: p.x, top: p.y, radius: 7, fill: DD.COLOURS.disc,
                stroke: '#000', strokeWidth: 2, originX: 'center', originY: 'center', herdType: 'disc',
                herdId: newId()});
            objects.push(plain(disc));
            byLabel['disc' + (i + 1)] = objects[objects.length - 1].herdId;
            if (i === 0) byLabel.disc = byLabel.disc1;
        });

        const find = label => {
            // Defenders' labels can match attackers' (W1): a defender's is d:W1,
            // and a cut by a label only a defender has goes to the defender
            const id = byLabel[label] || byLabel['d:' + label];
            return objects.find(o => o.herdId === id);
        };
        const turnAt = (a, b, c) => {
            const v1 = {x: b.x - a.x, y: b.y - a.y}, v2 = {x: c.x - b.x, y: c.y - b.y};
            const cos = (v1.x * v2.x + v1.y * v2.y) / ((Math.hypot(v1.x, v1.y) * Math.hypot(v2.x, v2.y)) || 1);
            return Math.acos(Math.max(-1, Math.min(1, cos))) * 180 / Math.PI;
        };
        // Move b so the run turns by `turn` degrees there, keeping a and c:
        // the points where it does lie on a circle through a and c, so take
        // the one nearest b, on b's side of the line a-c
        const snapBend = (a, b, c, turn) => {
            const L = Math.hypot(c.x - a.x, c.y - a.y);
            if (!L) return b;
            const m = {x: (a.x + c.x) / 2, y: (a.y + c.y) / 2};
            let n = {x: -(c.y - a.y) / L, y: (c.x - a.x) / L};
            if ((b.x - m.x) * n.x + (b.y - m.y) * n.y < 0) n = {x: -n.x, y: -n.y};
            const phi = (180 - turn) * Math.PI / 180;   // the angle inside the bend
            const R = L / (2 * Math.sin(phi));
            const o = {x: m.x + n.x * L / (2 * Math.tan(phi)), y: m.y + n.y * L / (2 * Math.tan(phi))};
            const d = Math.hypot(b.x - o.x, b.y - o.y);
            let p = d ? {x: o.x + (b.x - o.x) * R / d, y: o.y + (b.y - o.y) * R / d} : {x: o.x + n.x * R, y: o.y + n.y * R};
            if ((p.x - m.x) * n.x + (p.y - m.y) * n.y <= 0) p = {x: o.x + n.x * R, y: o.y + n.y * R};
            return p;
        };
        const plantCuts = pts => {
            pts = pts.slice();
            for (let i = 1; i < pts.length - 1;) {
                const turn = turnAt(pts[i - 1], pts[i], pts[i + 1]);
                if (turn < 25) { pts.splice(i, 1); continue; }
                if (turn < 157.5) {
                    const target = [45, 90, 135].reduce((best, t) => Math.abs(t - turn) < Math.abs(best - turn) ? t : best);
                    pts[i] = snapBend(pts[i - 1], pts[i], pts[i + 1], target);
                }
                i++;
            }
            return pts;
        };
        const line = (from, points, style, sharp) => {
            const l = new DD.HerdLine({points: [], lineStyle: style, smooth: style === 'throw' && points.length > 2, arrow: true,
                herdFrom: from.herdId, delay: style === 'throw' ? 0.5 : 0, herdId: newId()});
            l.setAbsolutePoints(points.map(p => new fabric.Point(p.x, p.y)));
            return plain(l);
        };

        const stages = [];
        for (const s of spec.stages) {
            const arrows = [];
            [['cut', s.cuts], ['move', s.moves]].forEach(([style, list]) => {
                (list || []).forEach(([label, ...pts]) => {
                    const o = find(label);
                    if (!o) throw new Error(`${spec.key}: no ${label}`);
                    const run = [{x: o.left, y: o.top}, ...pts.map(([x, y]) => at(x, y))];
                    arrows.push(line(o, s.sharp ? run : plantCuts(run), style));
                });
            });
            const throws = (s.throws || []).slice();
            if (s.throw) throws.unshift([1, ...(Array.isArray(s.throw[0]) ? s.throw : [s.throw])]);
            throws.forEach(([n, ...pts]) => {
                const disc = objects.find(o => o.herdId === byLabel['disc' + n]);
                if (!disc) throw new Error(`${spec.key}: a throw but no disc ${n}`);
                arrows.push(line(disc, [{x: disc.left, y: disc.top}, ...pts.map(([x, y]) => at(x, y))], 'throw'));
            });
            // Arrows under the players and cones (as the editor layers them),
            // so they come out from beneath them and never cover a label
            const areas = objects.filter(o => o.herdType === 'area');
            const stageObjects = [...areas, ...arrows, ...objects.filter(o => o.herdType !== 'area')];
            stages.push({name: s.name, notes: relabelText(s.notes || '', shown), objects: stageObjects});
            objects = DD.nextStageObjects(stageObjects);
        }
        const editor = {version: 2, field, stages};
        const images = [];
        for (const st of stages) images.push(await DD.exportStage(field, st.objects));
        return {editor, images: images.map(i => ({png: i.png.split(',')[1], svg: i.svg}))};
    };
})();
