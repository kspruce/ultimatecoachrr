// Drill diagrams for the Herd drill library, written the way the drill
// editor draws them (format: app/static/js/drill_spec.js). Each key is the
// drill's external_id. imports/drills/tools/build_drawings.py draws them into
// <key>.json next to this file and links each one from its drill.
//
// Positions are in metres from the back of the defending endzone (x) and the
// top sideline (y), attacking to the right. Red is the offence, blue the
// defence; a defender has the label of the player they mark.
// view: 'blank' shows a 30 x 20 patch of grass, x 40-70 and y 10-30.

const SMALL = {length: 30, width: 20, endzone: 5};  // 40 x 20 in all
const FULL = {length: 64, width: 37, endzone: 18};  // 100 x 37 in all
const ZONE = '#e64980', LANE = '#74c0fc', GOLD = '#ffd43b';

window.DRAWINGS = [
    // ---- The 13 Herd games (Drills tab, "New games written for this plan") ----
    {
        key: 'herd-jedi-lanes-game', field: {length: 40, width: 36, endzone: 10, force: 'down'},
        areas: [[10, 0, 40, 12, LANE], [10, 24, 40, 12, LANE]],
        start: [
            ['text', 'Left lane', 44, 2], ['text', 'Middle lane', 44, 14], ['text', 'Right lane', 44, 34],
            ['o', 'H1', 26, 30], ['o', 'H2', 22, 21], ['o', 'C1', 36, 7], ['o', 'C2', 38, 17], ['o', 'C3', 40, 28],
            ['d', 'H1', 27.8, 28.2], ['d', 'H2', 23.9, 19.2], ['d', 'C1', 34.6, 9.2], ['d', 'C2', 36.7, 19.3],
            ['d', 'C3', 38.2, 29.8],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Dump', notes: 'H1 is stuck in the right lane. The dump to H2 loses yards, so it is free.',
             cuts: [['H2', [20, 19]], ['d:H2', [21.6, 17.8]]], throw: [20, 19]},
            {name: 'Swing to a new lane', notes: 'The next pass goes into another lane, caught upfield of where the dump was thrown from: a Jedi, worth 1 straight away.',
             cuts: [['C1', [33, 5], [30, 7]], ['d:C1', [31.6, 9]], ['H1', [27, 25]]], throw: [30, 7]},
        ],
    },
    {
        key: 'herd-double-team-trap-game', field: {...SMALL, force: 'down'},
        areas: [[5, 0, 30, 3, ZONE], [5, 17, 30, 3, ZONE]],
        start: [
            ['cone', '', 5, 3], ['cone', '', 20, 3], ['cone', '', 35, 3],
            ['cone', '', 5, 17], ['cone', '', 20, 17], ['cone', '', 35, 17],
            ['o', 'H1', 15, 18.4], ['o', 'H2', 10, 13], ['o', 'H3', 12, 7], ['o', 'C1', 25, 9], ['o', 'C2', 28, 14],
            ['d', 'H1', 16.6, 16.4], ['d', 'X', 14, 8.5], ['d', 'H2', 12.4, 12.1], ['d', 'C1', 23.6, 11.2],
            ['d', 'C2', 26.5, 16.1],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Double team', notes: 'The disc is in a trap zone, so a second defender joins the mark until stall 6. Someone is left free.',
             cuts: [['X', [13.4, 16.2]]]},
            {name: 'Square up', notes: 'H1 squares up to the middle and finds H3, the player the double team left.',
             cuts: [['H3', [17, 9]]], throw: [17, 9]},
            {name: 'Off the line', notes: 'Out of the double team within two passes: a goal from here scores 2.',
             cuts: [['C1', [29, 5.5]], ['d:C1', [27.6, 7]]], throw: [29, 5.5]},
        ],
    },
    {
        key: 'herd-deep-shot-game', field: {length: 64, width: 18, endzone: 18, force: 'down'},
        start: [
            ['o', 'H1', 40, 9], ['o', 'H2', 35, 13.5], ['o', 'C1', 52, 5], ['o', 'C2', 56, 13], ['o', 'C3', 64, 8],
            ['d', 'H1', 41.8, 7.1], ['d', 'H2', 36.9, 11.7], ['d', 'C1', 50.2, 6.8], ['d', 'C2', 54.0, 14.7],
            ['d', 'C3', 61.9, 9.6],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Clear the space', notes: 'C1 and C2 clear under; C3 starts shallow and waits for the space to open.',
             cuts: [['C1', [46, 3]], ['C2', [47, 15.5]], ['C3', [59, 10]], ['d:C1', [47.4, 4.4]],
                    ['d:C2', [48.4, 14]], ['d:C3', [58, 11]]]},
            {name: 'Deep shot', notes: 'C3 turns deep with room in front: a huck over 30 m caught in stride scores 3.',
             cuts: [['C3', [64, 7], [90, 9]], ['d:C3', [62, 9], [84, 10.5]]], throw: [90, 9]},
        ],
    },
    {
        key: 'herd-mark-call-game', field: {...SMALL, view: 'sideline'},
        start: [
            ['o', 'H1', 18, 13], ['o', 'H2', 13, 17], ['o', 'C1', 25, 9], ['o', 'C2', 27, 16],
            ['d', 'H1', 19.8, 11.2], ['d', 'H2', 14.8, 15.2], ['d', 'C1', 23.5, 11.1], ['d', 'C2', 25.5, 18.1],
            ['d', 'CL', 12, 23], ['text', '"Flat!"', 16.5, 23],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Triangle mark', notes: 'Every possession starts in the triangle mark. The defending caller waits on the sideline.',
             cuts: [['C2', [23, 18]], ['d:C2', [23.6, 16.6]]]},
            {name: 'Call: flat', notes: 'The caller shouts "flat": the mark changes within a second, and the downfield defenders shift to the new open side.',
             moves: [['d:H1', [19.8, 13]], ['d:C1', [24.4, 8]]]},
        ],
    },
    {
        key: 'herd-back-shoulder-game', field: {length: 35, width: 20, endzone: 5, force: 'down'},
        start: [
            ['o', 'H1', 17, 10], ['o', 'H2', 13, 13.5], ['o', 'C1', 27, 8], ['o', 'C2', 29, 14],
            ['d', 'H1', 18.8, 8.2], ['d', 'H2', 14.8, 11.7], ['d', 'C1', 29.0, 9.7], ['d', 'C2', 31.0, 15.7],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Deep shoulder', notes: 'Defenders start every cut on the cutter\'s deep, open-side shoulder.'},
            {name: 'Give the under', notes: 'The under is what this defence gives: catching it costs the defence nothing.',
             cuts: [['C1', [22, 14]], ['d:C1', [24, 12.2]]], throw: [22, 14]},
            {name: 'Stop the deep', notes: 'The deep cut is the one to stop. A deep catch scores 2; a block scores 2 for the defence.',
             cuts: [['C2', [38, 16.6]], ['d:C2', [35.6, 14]]], throw: [35.6, 14]},
        ],
    },
    {
        key: 'herd-cut-and-clear-game', field: {length: 35, width: 25, endzone: 5, force: 'down'},
        start: [
            ['o', 'H1', 12, 12.5], ['o', 'H2', 9, 17], ['o', 'C1', 20, 12.5], ['o', 'C2', 24, 12.5],
            ['o', 'C3', 28, 12.5],
            ['d', 'H1', 13.8, 10.7], ['d', 'H2', 10.8, 15.2], ['d', 'C1', 19.4, 15.0], ['d', 'C2', 23.4, 15.0],
            ['d', 'C3', 27.4, 15.0],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Cut', notes: 'C1 cuts under to the open side and isn\'t thrown to.',
             cuts: [['C1', [17, 19]], ['d:C1', [18, 20.4]]]},
            {name: 'Clear', notes: 'C1 clears through the break side before anyone else cuts. A throw to a cutter who went early is a turnover.',
             cuts: [['C1', [15, 12], [20, 5]], ['d:C1', [16.4, 13], [21, 6.6]]]},
            {name: 'Next cut', notes: 'The lane is clear, so C2 goes. C1\'s clear becomes the next cut: a goal by a player who cleared scores 2.',
             cuts: [['C2', [18, 18]], ['d:C2', [19.4, 19]], ['C1', [30, 6]]], throw: [18, 18]},
        ],
    },
    {
        key: 'herd-sideline-trap-game', field: {length: 30, width: 25, endzone: 5, force: 'down'},
        start: [
            ['o', 'H1', 14, 23.6], ['o', 'H2', 10, 19], ['o', 'H3', 12, 12], ['o', 'C1', 24, 16], ['o', 'C2', 26, 8],
            ['d', 'H1', 15.7, 21.6], ['d', 'H2', 11.8, 17.2], ['d', 'H3', 14.4, 13.0], ['d', 'C1', 23.1, 18.4],
            ['d', 'C2', 25.1, 10.4],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Trapped', notes: 'Every possession starts on the trap sideline with a trap mark set. H2 gets the dump early, before the defence can call "shift" at stall 5.',
             cuts: [['H2', [9, 21.5]]], throw: [9, 21.5]},
            {name: 'Off the line', notes: 'H3 comes into the middle: an escape to the middle or break side within two passes scores a bonus point.',
             cuts: [['H3', [15, 10]], ['d:H3', [16.4, 11]]], throw: [15, 10]},
        ],
    },
    {
        key: 'herd-sideline-start-game', field: {...SMALL, force: 'down'},
        start: [
            ['o', 'H1', 12, 18.6], ['o', 'H2', 9, 14], ['o', 'C1', 20, 12], ['o', 'C2', 24, 6], ['o', 'C3', 26, 15],
            ['d', 'H1', 13.7, 16.6], ['d', 'C1', 19.4, 14.5], ['d', 'C2', 23.4, 8.5], ['d', 'C3', 25.4, 17.5],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Off the line', notes: 'Every possession starts on a sideline and the first pass must leave it. With a spare attacker, the dump is always on.',
             cuts: [['H2', [10, 10]]], throw: [10, 10]},
            {name: 'Don\'t go back', notes: 'A goal scored without the disc going back to the starting sideline scores 2.',
             cuts: [['C2', [21, 3.5]], ['d:C2', [22, 5]], ['H1', [16, 15]]], throw: [21, 3.5]},
        ],
    },
    {
        key: 'herd-forward-backward-stall-game', field: {...SMALL, force: 'down'},
        start: [
            ['text', 'Back: stall 10', 11, 2], ['text', 'Forward: stall 4', 29, 2],
            ['o', 'H1', 18, 9], ['o', 'H2', 14, 13], ['o', 'C1', 27, 7], ['o', 'C2', 28, 15],
            ['d', 'H1', 19.8, 7.2], ['d', 'H2', 16.0, 11.3], ['d', 'C1', 25.5, 9.1], ['d', 'C2', 26.5, 17.1],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Turn round', notes: 'Nothing forward by stall 4, so H1 turns to the dump. A pass backwards allows stall 10.',
             cuts: [['H2', [13, 10]]], throw: [13, 10]},
            {name: 'Swing', notes: 'The dump buys time and the swing follows. From week 14 a completed dump and swing scores a bonus point.',
             cuts: [['H1', [16, 16]], ['d:H1', [17.4, 14.6]]], throw: [16, 16]},
        ],
    },
    {
        key: 'herd-1v1-from-the-stack-spot', field: {view: 'blank', force: 'down'},
        start: [
            ['cone', '', 59, 22.4],
            ['o', 'T', 44, 20], ['d', 'M', 45.8, 18.2], ['o', 'C', 59, 20], ['d', 'D', 60.8, 18.2],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Set-up', notes: 'The cutter starts on a stack spot 15 m out with the defender on their back shoulder. The thrower has a live mark.'},
            {name: 'Get open by stall 6', notes: 'The cutter has until stall 6 to get open, under or away; the thrower has to get the disc past the mark. Then rotate one place.',
             cuts: [['C', [56, 22.5], [51, 25]], ['D', [57, 22], [52.4, 25.8]]], throw: [51, 25]},
        ],
    },
    {
        key: 'herd-out-of-timeout-game', field: FULL,
        start: [
            ['o', 'H1', 50, 18.5], ['o', 'H2', 46, 9], ['o', 'H3', 46, 28], ['o', 'C1', 64, 5], ['o', 'C2', 64, 14],
            ['o', 'C3', 64, 23], ['o', 'C4', 64, 32],
            ['d', 'H1', 51.8, 16.7], ['d', 'H2', 48.2, 10.4], ['d', 'H3', 48.2, 26.6], ['d', 'C1', 61.8, 6.4],
            ['d', 'C2', 61.8, 15.4], ['d', 'C3', 61.8, 24.4], ['d', 'C4', 61.8, 30.6],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Timeout', notes: 'Every possession starts from a timeout, here mid-pitch at stall 7. The defence may poach the nearest lane for three seconds.',
             moves: [['d:C2', [56, 16]]]},
            {name: 'Second option', notes: 'The poach takes the first look away, so the play goes to its second option: C2, left by the poacher.',
             cuts: [['C2', [68, 12], [80, 10]], ['C3', [57, 26]]], throw: [80, 10]},
        ],
    },
    {
        key: 'herd-dominator-3v3', field: {length: 30, width: 20, endzone: 0},
        areas: [[20, 0, 10, 20, GOLD]],
        start: [
            ['text', '15 m gained', 25, 1.6],
            ['o', 'A', 4, 10], ['o', 'B', 7, 5], ['o', 'C', 7, 15],
            ['d', 'A', 6.2, 8.6], ['d', 'B', 9.4, 6], ['d', 'C', 9.4, 14],
            ['disc', 'A'],
        ],
        stages: [
            {name: 'Give', notes: 'A gives the disc to B and moves the instant it leaves their hand.',
             cuts: [['B', [10, 3.5]], ['A', [13, 10]], ['d:A', [11.4, 12.2]]], throw: [10, 3.5]},
            {name: 'Go', notes: 'B gives it straight back to A, moving upfield. Short, stable throws.',
             cuts: [['A', [16, 9]], ['B', [19, 4]], ['d:B', [16.6, 6]], ['C', [13, 16]]], throw: [16, 9]},
            {name: '15 m gained', notes: 'Into the zone 15 m from the start: a 15 m gain made with give-and-go scores as a goal.',
             cuts: [['B', [23, 5]], ['d:B', [20.6, 7.4]]], throw: [23, 5]},
        ],
    },
    {
        key: 'herd-inside-break-then-continuation', field: {length: 25, width: 20, endzone: 5, force: 'down'},
        start: [
            ['o', 'H', 10, 11], ['o', 'C1', 18, 14], ['o', 'C2', 22, 6],
            ['d', 'H', 11.8, 9.2], ['d', 'C1', 17.1, 16.4], ['d', 'C2', 21.1, 8.4],
            ['disc', 'H'],
        ],
        stages: [
            {name: 'Inside break', notes: 'H breaks the mark inside, onto C1\'s outside shoulder, so C1 can keep running.',
             cuts: [['C1', [17, 10], [18, 6.5]], ['d:C1', [16.4, 11.6], [16.4, 8.4]]], throw: [[14, 6], [18.5, 6]]},
            {name: 'Continuation', notes: 'C2 goes as C1 catches. A goal only counts after an inside break and then a pass to a different cutter.',
             cuts: [['C2', [26, 10], [28, 14]], ['d:C2', [25, 9.4], [26.6, 13]], ['H', [14, 12]]], throw: [28, 14]},
        ],
    },

    // ---- The drills used most in the 2027/28 sessions ----
    {
        key: 'herd-4v4-continuous', field: SMALL,
        start: [
            ['o', 'A1', 29, 7], ['o', 'A2', 24, 12], ['o', 'A3', 30, 15], ['o', 'A4', 18, 6],
            ['d', 'B1', 31.2, 8.4], ['d', 'B2', 25.8, 10.2], ['d', 'B3', 32.4, 14], ['d', 'B4', 20.2, 7.4],
            ['disc', 'A2'],
        ],
        stages: [
            {name: 'Score', notes: 'Red scores in the right-hand endzone.',
             cuts: [['A1', [37, 9]], ['B1', [36, 10.6]]], throw: [37, 9]},
            {name: 'Straight back', notes: 'No pull: the team that conceded picks the disc up and attacks the other way at once.',
             cuts: [['B3', [24, 16]], ['B4', [12, 8]], ['A3', [25.6, 14.4]], ['A1', [35.4, 7.2]]], throw: [24, 16]},
        ],
    },
    {
        key: 'herd-5-pull', field: FULL,
        start: [
            ['text', 'Pull x5', 92, 23],
            ['d', 'P', 82, 18.5], ['d', 'D2', 82, 4], ['d', 'D3', 82, 9], ['d', 'D4', 82, 14],
            ['d', 'D5', 82, 23], ['d', 'D6', 82, 28], ['d', 'D7', 82, 33],
            ['o', 'H1', 18, 18.5], ['o', 'H2', 18, 9], ['o', 'H3', 18, 28], ['o', 'C1', 18, 4],
            ['o', 'C2', 18, 14], ['o', 'C3', 18, 23], ['o', 'C4', 18, 33],
            ['disc', 'P'],
        ],
        stages: [
            {name: 'Pull', notes: 'One team pulls five times in a row. The pulling team runs down; the receivers set up.',
             throw: [[60, 10], [30, 18]],
             moves: [['D2', [52, 6]], ['D3', [50, 11]], ['D4', [48, 15]], ['D5', [48, 22]], ['D6', [50, 27]],
                     ['D7', [52, 31]], ['P', [70, 18.5]]],
             cuts: [['H1', [30, 18]]]},
            {name: 'Pull play', notes: 'The receiving team runs its pull play every time. Then swap, and review one thing after each set of five.',
             cuts: [['H2', [27, 10]], ['H3', [27, 27]], ['C1', [44, 5]], ['C2', [44, 14]], ['C3', [44, 23]],
                    ['C4', [44, 32]]],
             throw: [27, 10]},
        ],
    },
    {
        key: 'herd-4v3-mini', field: SMALL,
        start: [
            ['text', 'Next four', 3.5, 1.5],
            ['o', 'N1', 2.5, 5], ['o', 'N2', 2.5, 9], ['o', 'N3', 2.5, 13], ['o', 'N4', 2.5, 17],
            ['o', 'A1', 14, 10], ['o', 'A2', 20, 5], ['o', 'A3', 24, 14], ['o', 'A4', 18, 16.5],
            ['d', 'A1', 15.8, 8.2], ['d', 'A2', 21.8, 6.8], ['d', 'A3', 26.0, 12.3],
            ['disc', 'A1'],
        ],
        stages: [
            {name: 'Find the free player', notes: 'Four against three: someone is always free. Know who before you catch.',
             cuts: [['A4', [22, 17.5]]], throw: [22, 17.5]},
            {name: 'Score', notes: 'One possession each: score or turn it over, then jog off while the next four start from their back line.',
             cuts: [['A2', [33, 7], [37, 9]], ['d:A2', [32, 8.6]]], throw: [37, 9]},
        ],
    },
    {
        key: 'herd-break-throw-bonus-point', field: {length: 35, width: 25, endzone: 8, force: 'down'},
        areas: [[43, 0, 8, 12.5, GOLD], [0, 0, 8, 12.5, GOLD]],
        start: [
            ['cone', '', 43, 12.5], ['cone', '', 51, 12.5], ['cone', '', 0, 12.5], ['cone', '', 8, 12.5],
            ['text', 'Break: 2', 47, 2], ['text', 'Open: 1', 47, 23],
            ['o', 'H1', 28, 15], ['o', 'H2', 24, 19], ['o', 'C1', 36, 9], ['o', 'C2', 37, 19], ['o', 'C3', 33, 4],
            ['d', 'H1', 29.8, 13.2], ['d', 'H2', 25.8, 17.2], ['d', 'C1', 35.1, 11.4], ['d', 'C2', 36.1, 21.4],
            ['d', 'C3', 32.1, 6.4],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Set-up', notes: 'Cones split each endzone into an open side and a break side. The defence plays a normal one-way force.'},
            {name: 'Break for 2', notes: 'C1 cuts to the break side and H1 breaks the mark: a goal caught in the break-side half scores 2.',
             cuts: [['C1', [40, 8], [46, 5]], ['d:C1', [40, 10], [44.6, 7]]], throw: [46, 5]},
        ],
    },
    {
        key: 'herd-blocks-only', field: {...SMALL, force: 'down'},
        start: [
            ['o', 'H1', 14, 10], ['o', 'H2', 10, 14], ['o', 'C1', 25, 6], ['o', 'C2', 27, 13], ['o', 'C3', 21, 17],
            ['d', 'H1', 15.8, 8.2], ['d', 'H2', 11.8, 12.2], ['d', 'C1', 23.5, 8.1], ['d', 'C2', 25.5, 15.1],
            ['d', 'C3', 19.3, 19.0],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Only blocks count', notes: 'A drop or a throwaway is replayed. The defence only wins the disc with a block: here C2\'s defender gets a hand to it.',
             cuts: [['C2', [20.6, 13.4]], ['d:C2', [21.8, 11]]], throw: [21.8, 11]},
        ],
    },
    {
        key: 'herd-variable-stall-count', field: {length: 30, width: 25, endzone: 5, force: 'down'},
        areas: [[5, 0, 30, 4, ZONE], [5, 21, 30, 4, ZONE]],
        start: [
            ['text', 'Stall 2', 30, 2], ['text', 'Stall 2', 30, 23], ['text', 'Stall 10', 30, 12.5],
            ['o', 'H1', 15, 22.6], ['o', 'H2', 11, 16], ['o', 'C1', 22, 13], ['o', 'C2', 24, 7], ['o', 'C3', 26, 18],
            ['d', 'H1', 16.7, 20.6], ['d', 'H2', 12.8, 14.2], ['d', 'C1', 21.4, 15.5], ['d', 'C2', 23.4, 9.5],
            ['d', 'C3', 25.4, 20.5],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'In the wing zone', notes: 'The defence has pushed H1 into a wing zone: stall 2. The disc has to leave the line at once.',
             cuts: [['H2', [11, 19]]], throw: [11, 19]},
            {name: 'Back in the middle', notes: 'Out of the wing zone the stall is 10 again: time to look upfield.',
             cuts: [['C2', [20, 10]], ['d:C2', [21.4, 10.2]]], throw: [20, 10]},
        ],
    },
    {
        key: 'herd-throwing-under-pressure', field: {view: 'blank', force: 'down'},
        start: [
            ['o', 'T', 47, 20], ['d', 'M', 48.8, 18.2], ['o', 'R', 60, 20],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Throw past the mark', notes: 'Thrower, marker and receiver; stall 4. Pivot and throw past the mark. Rotate roles every few throws.',
             cuts: [['R', [58, 23]]], throw: [58, 23]},
        ],
    },
    {
        key: 'herd-asymmetric-offence', field: {length: 25, width: 20, endzone: 4, force: 'down'},
        start: [
            ['o', 'O1', 12, 10], ['o', 'O2', 8, 14.5], ['o', 'O3', 18, 5], ['o', 'O4', 21, 12], ['o', 'O5', 18, 17],
            ['d', 'O1', 13.8, 8.2], ['d', 'O3', 20.0, 6.7], ['d', 'O4', 23.1, 13.5], ['d', 'O2', 9.8, 12.6],
            ['disc', 'O1'],
        ],
        stages: [
            {name: 'Find the free player', notes: 'Five against four: one player is always free. O5 moves into space rather than waiting.',
             cuts: [['O5', [16, 15.5]]], throw: [16, 15.5]},
            {name: 'Score', notes: 'Score or turn it over, then the next five start from their own back line.',
             cuts: [['O3', [26, 4], [31, 6]], ['d:O3', [25, 6]]], throw: [31, 6]},
        ],
    },
    {
        key: 'herd-7v6', field: {...FULL, force: 'down'},
        start: [
            ['o', 'H1', 45, 18], ['o', 'H2', 41, 25], ['o', 'H3', 41, 10], ['o', 'C1', 55, 18.5],
            ['o', 'C2', 59, 18.5], ['o', 'C3', 63, 18.5], ['o', 'C4', 67, 18.5],
            ['d', 'H1', 46.8, 16.2], ['d', 'H2', 42.8, 23.2], ['d', 'C1', 54.4, 21.0], ['d', 'C2', 58.4, 21.0],
            ['d', 'C3', 62.4, 21.0], ['d', 'P', 60, 9],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Clog the lane', notes: 'Six against seven: the spare defender sits in the lane nearest the disc instead of marking anyone.',
             moves: [['P', [50, 12]]]},
            {name: 'Who has the spare?', notes: 'The unmarked cutter tries the lane the poacher is in. Talk: who has the spare?',
             cuts: [['C4', [62, 14], [54, 10]], ['P', [53, 11.4]]]},
        ],
    },
    {
        key: 'herd-win-the-box', field: {view: 'blank'},
        areas: [[54, 17.5, 5, 5, GOLD]],
        start: [
            ['cone', '', 54, 17.5], ['cone', '', 59, 17.5], ['cone', '', 59, 22.5], ['cone', '', 54, 22.5],
            ['cone', '', 67, 20], ['text', 'Cushion', 67, 17.4],
            ['o', 'T', 44, 20], ['o', 'A1', 62, 16], ['o', 'A2', 62, 24], ['d', 'D', 60.4, 20],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Set-up', notes: 'A box of cones about 10 m from the thrower, a cushion cone behind it. Two attackers against one defender.'},
            {name: 'Two threats', notes: 'The offence wins with a catch in the box or by reaching the cushion cone first. The defender takes the most dangerous option first.',
             cuts: [['A1', [57, 19]], ['A2', [66, 21.6]], ['D', [58.6, 20.6]]]},
        ],
    },
    {
        key: 'herd-threat-position', field: {view: 'blank', force: 'down'},
        start: [
            ['o', 'T', 44, 20], ['o', 'R', 60, 21], ['d', 'M', 54, 14],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Catch as a threat', notes: 'The receiver catches on the run and lands facing upfield, ready to throw. The marker runs in to set the mark.',
             cuts: [['R', [53, 22]]], moves: [['M', [54.4, 20.6]]], throw: [53, 22]},
            {name: 'Break', notes: 'One pivot to the break side and throw, before the mark is set.',
             cuts: [['T', [59, 14]]], throw: [59, 14]},
        ],
    },
    {
        key: 'herd-asymmetric-defence', field: {length: 30, width: 25, endzone: 5, force: 'down'},
        start: [
            ['o', 'O1', 14, 12.5], ['o', 'O2', 10, 17], ['o', 'O3', 22, 7], ['o', 'O4', 24, 17],
            ['d', 'O1', 15.8, 10.7], ['d', 'O2', 11.8, 15.2], ['d', 'O3', 23.5, 9.1], ['d', 'O4', 25.5, 14.9],
            ['d', 'S', 28, 11],
            ['disc', 'O1'],
        ],
        stages: [
            {name: 'Agree the space', notes: 'Five defenders against four attackers. Decide together which space is most dangerous and take it away first.',
             moves: [['S', [20, 12]]]},
            {name: 'The spare helps', notes: 'The spare sits in the lane nearest the disc. O3 cuts into it and meets two defenders. Talk early.',
             cuts: [['O3', [19, 10]], ['d:O3', [20.4, 9]]]},
        ],
    },
];
