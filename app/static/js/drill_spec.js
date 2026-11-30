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
//                                            (through a bend for a curve)}]
// A cut's label is the player's; for a defender with the same label as an
// attacker, write d:LABEL.
(function () {
    window.buildDrawing = async function (spec) {
        const DD = window.DrillDiagram;
        const Y = DD.PX_PER_YARD;
        const field = DD.withDefaults(spec.field);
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
                o = new fabric.IText(label, {left: p.x, top: p.y, fontSize: 14, fill: '#ffffff',
                    fontFamily: 'Arial', fontWeight: 'bold', originX: 'center', originY: 'center',
                    herdType: 'text', shadow: 'rgba(0,0,0,0.6) 1px 1px 2px', herdId: newId()});
            } else if (type === 'o' || type === 'd') {
                o = player(type === 'o' ? 'player-o' : 'player-d', label, p.x, p.y);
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
            if (i === 0) byLabel.disc = objects[objects.length - 1].herdId;
        });

        const find = label => {
            // Defenders' labels can match attackers' (W1): a defender's is d:W1,
            // and a cut by a label only a defender has goes to the defender
            const id = byLabel[label] || byLabel['d:' + label];
            return objects.find(o => o.herdId === id);
        };
        const line = (from, points, style) => {
            const l = new DD.HerdLine({points: [], lineStyle: style, smooth: points.length > 2, arrow: true,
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
                    arrows.push(line(o, [{x: o.left, y: o.top}, ...pts.map(([x, y]) => at(x, y))], style));
                });
            });
            if (s.throw) {
                const disc = objects.find(o => o.herdId === byLabel.disc);
                if (!disc) throw new Error(`${spec.key}: a throw but no disc`);
                const pts = Array.isArray(s.throw[0]) ? s.throw : [s.throw];
                arrows.push(line(disc, [{x: disc.left, y: disc.top}, ...pts.map(([x, y]) => at(x, y))], 'throw'));
            }
            const stageObjects = [...objects, ...arrows];
            stages.push({name: s.name, notes: s.notes || '', objects: stageObjects});
            objects = DD.nextStageObjects(stageObjects);
        }
        const editor = {version: 2, field, stages};
        const images = [];
        for (const st of stages) images.push(await DD.exportStage(field, st.objects));
        return {editor, images: images.map(i => ({png: i.png.split(',')[1], svg: i.svg}))};
    };
})();
