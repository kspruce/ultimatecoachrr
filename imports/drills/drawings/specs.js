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
            {name: 'Give', notes: '{A} gives the disc to {B} and moves the instant it leaves their hand.',
             cuts: [['B', [10, 3.5]], ['A', [13, 10]], ['d:A', [11.4, 12.2]]], throw: [10, 3.5]},
            {name: 'Go', notes: '{B} gives it straight back to {A}, moving upfield. Short, stable throws.',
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
            {name: 'Inside break', notes: '{H} breaks the mark inside, onto C1\'s outside shoulder, so C1 can keep running.',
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
            ['o', 'A1', 14, 10], ['o', 'A2', 20, 5], ['o', 'A3', 24, 14], ['o', 'A4', 18, 16.5],
            ['o', 'N1', 2.5, 5], ['o', 'N2', 2.5, 9], ['o', 'N3', 2.5, 13], ['o', 'N4', 2.5, 17],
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

    // ---- Batch 2: the next most-used drills ----
    {
        key: 'herd-golden-arm', field: {...SMALL, force: 'down'},
        start: [
            ['text', '{G} = Golden Arm', 11, 2],
            ['o', 'H1', 16, 8], ['o', 'G', 11, 15], ['o', 'C1', 25, 6], ['o', 'C2', 27, 13], ['o', 'C3', 21, 17],
            ['d', 'H1', 17.9, 6.2], ['d', 'G', 12.8, 13.2], ['d', 'C1', 24, 8.4], ['d', 'C2', 26, 15.4],
            ['d', 'C3', 19.4, 18.8],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Back to the Golden Arm', notes: 'Each point, each team nominates a Golden Arm. The team makes space for them and gets the disc back to them.',
             cuts: [['G', [14, 15.5]], ['d:G', [15.8, 13.6]]], throw: [14, 15.5]},
            {name: 'Golden assist', notes: 'A goal thrown by the Golden Arm counts double. Change the nominee every point.',
             cuts: [['C2', [37, 12]], ['d:C2', [34.8, 14]]], throw: [37, 12]},
        ],
    },
    {
        key: 'herd-multi-disc', field: SMALL,
        start: [
            ['o', 'A1', 12, 6], ['o', 'A2', 20, 9], ['o', 'A3', 13, 15], ['o', 'A4', 25, 15],
            ['d', 'B1', 14, 4.2], ['d', 'B2', 22.4, 9.8], ['d', 'B3', 15, 16.8], ['d', 'B4', 27.4, 15.8],
            ['disc', 'A1'], ['disc', 'A3'],
        ],
        stages: [
            {name: 'Two discs live', notes: 'Two or three discs are in play at once: scan, talk and keep both moving.',
             cuts: [['A2', [23, 5]], ['A4', [23, 12]], ['B2', [24.6, 7]], ['B4', [25.4, 13.6]]],
             throw: [23, 5], throws: [[2, [23, 12]]]},
            {name: 'Any disc scores', notes: 'A goal with any disc counts. A dropped disc goes to the other team where it lands.',
             cuts: [['A1', [26, 8], [37, 6]], ['B1', [33.6, 8]]], throw: [37, 6]},
        ],
    },
    {
        key: 'herd-getting-off-the-sideline', field: {length: 30, width: 25, endzone: 5, force: 'down'},
        areas: [[5, 19, 30, 6, ZONE]],
        start: [
            ['cone', '', 5, 19], ['cone', '', 15, 19], ['cone', '', 25, 19], ['cone', '', 35, 19],
            ['text', 'Cone line 6 m in', 29, 21.5],
            ['o', 'H1', 14, 23.8], ['o', 'H2', 9, 17.5], ['o', 'C1', 21, 13],
            ['d', 'H1', 15.8, 21.9], ['d', 'H2', 10.4, 15.3], ['d', 'C1', 20, 15.4],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'First pass', notes: 'The disc starts on the sideline. The offence has two passes to get it past the cone line, at stall 5.',
             cuts: [['H2', [9, 21.5]], ['d:H2', [11, 19.6]]], throw: [9, 21.5]},
            {name: 'Past the line', notes: 'The second pass is caught past the cone line: off the sideline.',
             cuts: [['C1', [17, 10]], ['d:C1', [19.2, 11.6]]], throw: [17, 10]},
        ],
    },
    {
        key: 'herd-8-pull-zone-reps', field: FULL,
        start: [
            ['text', 'Pull x8', 92, 23],
            ['d', 'W1', 82, 3], ['d', 'Ch1', 82, 8.5], ['d', 'B', 82, 13.5], ['d', 'DD', 82, 18.5],
            ['d', 'SD', 82, 23.5], ['d', 'Ch2', 82, 28.5], ['d', 'W2', 82, 34],
            ['o', 'H1', 18, 18.5], ['o', 'H2', 18, 9], ['o', 'H3', 18, 28], ['o', 'C1', 18, 4],
            ['o', 'C2', 18, 14], ['o', 'C3', 18, 23], ['o', 'C4', 18, 33],
            ['disc', 'DD'],
        ],
        stages: [
            {name: 'Pull and set', notes: 'The same team pulls eight times in a row and sets its zone each time. Players keep one role for several pulls.',
             throw: [[60, 10], [30, 18.5]],
             cuts: [['H1', [30, 18.5]]],
             moves: [['Ch1', [33, 15.2]], ['Ch2', [33, 21.8]], ['B', [38, 18.5]], ['W1', [44, 8]],
                     ['W2', [44, 29]], ['SD', [52, 18.5]], ['DD', [64, 18.5]]]},
            {name: 'Zone set', notes: 'The zone is set before the offence moves. From week 25 the captain calls Bull or arrowhead by the wind before each pull.'},
        ],
    },
    {
        key: 'herd-arrowhead-walk-through', zone: true, field: {...FULL, view: 'half'},
        start: [
            ['o', 'H1', 60, 18.5], ['o', 'H2', 55, 10], ['o', 'H3', 55, 27], ['o', 'C1', 76, 5],
            ['o', 'C2', 78, 18.5], ['o', 'C3', 76, 32], ['o', 'C4', 90, 18.5],
            ['d', 'Ch', 62.4, 17.4], ['d', 'W1', 66, 14], ['d', 'W2', 67, 18.5], ['d', 'W3', 66, 23],
            ['d', 'T1', 71, 9], ['d', 'T2', 71, 28], ['d', 'D', 85, 18.5],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'The shape', notes: 'A wall in front of the disc denies the middle and forces to the sideline. Walk it first.'},
            {name: 'Line trap', notes: 'When the disc reaches the line, the chase and two tips close it. Build to half speed, then full speed against a live offence.',
             cuts: [['H3', [57, 33.5]]], throw: [57, 33.5],
             moves: [['Ch', [59.6, 31.8]], ['W1', [62, 24]], ['W2', [64, 28]], ['W3', [62.6, 33.6]],
                     ['T1', [68, 21]], ['T2', [67, 32]], ['D', [82, 26]]]},
        ],
    },
    {
        key: 'herd-gauntlet', field: {length: 40, width: 14, endzone: 0, markers: false},
        areas: [[1, 2, 10, 10, GOLD], [12, 3.5, 7, 7, GOLD], [23, 4.5, 5, 5, GOLD], [33, 5.5, 3, 3, GOLD]],
        start: [
            ['o', 'O1', 4, 8], ['o', 'O2', 8, 4.5], ['d', 'O1', 5.9, 9.8], ['d', 'O2', 9.6, 6.6],
            ['disc', 'O1'],
        ],
        stages: [
            {name: 'Box 2', notes: '2v2, stall 4. The offence works the disc from box to box; a catch outside the box sends the pair back to the start.',
             cuts: [['O2', [16, 6]], ['d:O2', [17.6, 8.2]]], throw: [16, 6]},
            {name: 'Box 3', notes: 'The boxes shrink, so pivots and fakes matter more.',
             cuts: [['O1', [25.5, 7]], ['d:O1', [24, 9]]], throw: [25.5, 7]},
            {name: 'Box 4', notes: 'The last box is 3 x 3 m. Then swap offence and defence.',
             cuts: [['O2', [34.5, 7]], ['d:O2', [32, 9.4]]], throw: [34.5, 7]},
        ],
    },
    {
        key: 'herd-front-force-only', field: {...SMALL, force: 'straight'},
        start: [
            ['o', 'H1', 15, 10], ['o', 'H2', 11, 15], ['o', 'C1', 25, 5], ['o', 'C2', 26, 15], ['o', 'C3', 30, 10],
            ['d', 'H1', 17.6, 10], ['d', 'H2', 12.8, 16.8], ['d', 'C1', 24, 7.4], ['d', 'C2', 25, 17.4],
            ['d', 'C3', 28, 11.8],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Both sides open', notes: 'Every mark stands straight in front and takes away only the straight-up throw. Both sides are open: see the whole field, pivot and fake.',
             cuts: [['C1', [21, 3.5]], ['C2', [22, 17]], ['d:C1', [22.4, 6]]], throw: [22, 17]},
        ],
    },
    {
        key: 'herd-long-and-short-bonus-points', field: {length: 50, width: 25, endzone: 10},
        start: [
            ['o', 'H1', 20, 12], ['o', 'H2', 16, 16], ['o', 'C1', 34, 8], ['o', 'C2', 40, 16], ['o', 'C3', 46, 10],
            ['d', 'H1', 22.4, 11], ['d', 'H2', 18, 17.6], ['d', 'C1', 33, 10.4], ['d', 'C2', 39, 18.4],
            ['d', 'C3', 45, 12.4],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Short', notes: 'A throw under 5 m.',
             cuts: [['H2', [17, 14]]], throw: [17, 14]},
            {name: 'Long', notes: 'A throw over 30 m. The defence plays neutral, so both throws are possible.',
             cuts: [['C1', [40, 6], [52, 5]], ['d:C1', [48, 7.4]]], throw: [52, 5]},
            {name: 'Score for 2', notes: 'A goal from a possession with a throw over 30 m and one under 5 m scores 2.',
             cuts: [['C3', [60, 10]], ['d:C3', [57.6, 12]]], throw: [60, 10]},
        ],
    },
    {
        key: 'herd-break-force-game', field: {...SMALL, force: 'down'},
        areas: [[5, 0, 30, 10, GOLD]],
        start: [
            ['cone', '', 5, 10], ['cone', '', 12.5, 10], ['cone', '', 20, 10], ['cone', '', 27.5, 10], ['cone', '', 35, 10],
            ['text', 'Break side: marker only', 20, 1.6],
            ['o', 'H1', 12, 12.5], ['o', 'H2', 10, 15], ['o', 'C1', 23, 14], ['o', 'C2', 29, 16],
            ['d', 'H1', 13.8, 10.6], ['d', 'H2', 12.4, 16.2], ['d', 'C1', 22, 16.4], ['d', 'C2', 28, 18.4],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Break side open', notes: 'Only the marker may enter the break-side half; everyone else defends the open side. A cut to the break side is free.',
             cuts: [['C1', [21, 5]], ['d:C1', [21, 11.6]]], throw: [21, 5]},
            {name: 'Keep breaking', notes: 'C2 cuts across into the break side too. Swap the open half at half time.',
             cuts: [['C2', [31, 5]], ['d:C2', [30, 11.4]]], throw: [31, 5]},
        ],
    },
    {
        key: 'herd-hockey-endzone', field: {length: 30, width: 20, endzone: 0},
        areas: [[25, 8.5, 3, 3, GOLD], [2, 8.5, 3, 3, GOLD]],
        start: [
            ['text', 'Goal', 26.5, 6.8], ['text', 'Goal', 3.5, 6.8],
            ['o', 'A1', 13, 10], ['o', 'A2', 20, 5], ['o', 'A3', 19, 15], ['o', 'A4', 9, 14],
            ['d', 'A1', 14.8, 8.2], ['d', 'A2', 21.4, 7.2], ['d', 'A3', 21.4, 15.8], ['d', 'A4', 10.4, 16.2],
            ['disc', 'A1'],
        ],
        stages: [
            {name: 'Behind the goal', notes: 'Play goes on around and behind the goal zone.',
             cuts: [['A2', [28.4, 13.5]], ['d:A2', [26.2, 15.4]]], throw: [28.4, 13.5]},
            {name: 'Score in the zone', notes: 'A goal is a catch inside the small zone (about 3 x 3 m).',
             cuts: [['A3', [26.5, 10]], ['d:A3', [24.4, 12.4]]], throw: [26.5, 10]},
        ],
    },
    {
        key: 'herd-keeping-margins', field: {view: 'blank'},
        start: [
            ['cone', '', 50, 15], ['cone', '', 60, 15], ['cone', '', 60, 25], ['cone', '', 50, 25],
            ['text', '10 x 10 m', 55, 13.4],
            ['o', 'R', 54, 19], ['d', 'D', 55.8, 20.8],
        ],
        stages: [
            {name: 'Stay close', notes: 'The runner jogs, cuts and stops at random; the defender stays within an arm\'s length (2-3 m) the whole time.',
             cuts: [['R', [58, 17], [52, 22]], ['D', [58.8, 19.4], [53.8, 23.8]]]},
            {name: 'Change of direction', notes: '3 x 40 s on, 20 s off, then swap.',
             cuts: [['R', [57, 23.5]]], moves: [['D', [55.6, 21.8]]]},
        ],
    },
    {
        key: 'herd-get-10', field: {view: 'blank', force: 'down'},
        start: [
            ['text', '10-15 m', 52.5, 22.5],
            ['o', 'T', 46, 20], ['d', 'M', 47.9, 18.2], ['o', 'R', 59, 20],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Ten past the mark', notes: 'The thrower tries to complete 10 throws past an active marker to a static receiver 10-15 m away. Count completions, then rotate.',
             throw: [58.4, 20]},
        ],
    },
    {
        key: 'herd-extended-mark', field: {view: 'blank', force: 'down'},
        start: [
            ['text', 'Stall 4', 47, 27],
            ['o', 'T', 46, 20], ['d', 'M', 48.2, 18.6], ['o', 'R', 60, 21],
            ['disc', 'T'], ['disc', '', 44, 23],
        ],
        stages: [
            {name: 'Break the extended mark', notes: 'The marker extends hard at stall 4. Two pivots, and never the same throw twice in a row. Getting point-blocked sometimes is the point.',
             cuts: [['R', [58, 24]]], throw: [[52, 25.5], [58, 24]]},
        ],
    },
    {
        key: 'herd-one-crossover-marking-game', field: {view: 'blank', force: 'down'},
        start: [
            ['o', 'T', 46, 20], ['d', 'M', 47.9, 18.2], ['o', 'R', 60, 21],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'One crossover', notes: 'The thrower may bring the disc across their midline once. A break without a pivot wins for the offence; with a pivot it\'s a tie; a turnover or two pivots wins for the defence.',
             cuts: [['R', [58, 15]]], throw: [[50, 13], [58, 15]]},
        ],
    },
    {
        key: 'herd-tram-line-game', field: {...SMALL, force: 'down'},
        areas: [[5, 0, 30, 3, LANE], [5, 17, 30, 3, LANE]],
        start: [
            ['cone', '', 5, 3], ['cone', '', 20, 3], ['cone', '', 35, 3],
            ['cone', '', 5, 17], ['cone', '', 20, 17], ['cone', '', 35, 17],
            ['o', 'H1', 14, 10], ['o', 'H2', 10, 14], ['o', 'C1', 24, 7], ['o', 'C2', 27, 13],
            ['d', 'H1', 15.8, 8.2], ['d', 'H2', 11.8, 12.2], ['d', 'C1', 23, 9.4], ['d', 'C2', 26, 15.4],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'The tram lines', notes: 'A narrow channel is marked down each side. Play with a one-way force, using the tram lines as Flik\'s lesson sets out; swap the force each round.',
             cuts: [['C2', [22, 18.5]], ['d:C2', [23.4, 16]]], throw: [22, 18.5]},
        ],
    },
    {
        key: 'herd-dominator-drill', field: {length: 40, width: 15, endzone: 0, markers: false},
        start: [
            ['cone', '', 9, 4], ['cone', '', 15, 11], ['cone', '', 21, 4], ['cone', '', 27, 11], ['cone', '', 33, 4],
            ['o', 'H1', 4, 10], ['o', 'H2', 6, 4],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Give', notes: 'Two handlers work the disc up through the cones with short give-and-go passes.',
             cuts: [['H2', [10, 6.5]], ['H1', [15, 9]]], throw: [10, 6.5]},
            {name: 'Go', notes: 'One handler takes every second pass.',
             cuts: [['H2', [21, 6.5]]], throw: [15, 9]},
            {name: 'Give again', notes: 'Keep it moving to the top. Then add a tired defender; in week 32 a poaching defender.',
             cuts: [['H1', [27, 9]]], throw: [21, 6.5]},
        ],
    },
    {
        key: 'herd-el-rondo', field: {view: 'blank'},
        start: [
            ['cone', '', 50, 15], ['cone', '', 60, 15], ['cone', '', 60, 25], ['cone', '', 50, 25],
            ['o', 'T1', 48.8, 13.8], ['o', 'T2', 61.2, 13.8], ['o', 'T3', 61.2, 26.2], ['o', 'T4', 48.8, 26.2],
            ['d', 'M', 51.2, 16.2], ['d', 'C1', 54.6, 15.4], ['d', 'C2', 52, 19.6],
            ['disc', 'T1'],
        ],
        stages: [
            {name: 'Swing', notes: 'Four throwers on the corners of a 10 m square keep the disc against a three-player cup. The cup slides with every throw.',
             throw: [61.2, 13.8],
             moves: [['M', [58.8, 16.2]], ['C1', [55.4, 15.4]], ['C2', [58, 19.6]]]},
            {name: 'Swing again', notes: 'A turnover sends the thrower who caused it into the cup.',
             throw: [61.2, 26.2],
             moves: [['M', [58.8, 23.8]], ['C1', [55.4, 24.6]], ['C2', [58, 20.4]]]},
        ],
    },
    {
        key: 'herd-triangle-forcing-in-fours', field: {view: 'blank'},
        start: [
            ['text', '{A}: 4 s', 58, 11.4], ['text', '{B}: 3 s', 58, 28.6],
            ['o', 'T', 46, 20], ['d', 'M', 48.1, 18.4], ['o', 'A', 58, 14], ['o', 'B', 58, 26],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Looking at the first', notes: 'The thrower looks at {A} for 4 seconds: the marker sets the triangle mark to take that throw away.'},
            {name: 'Looking at the second', notes: 'Then {B} for 3 seconds: the mark adjusts to the new look. About five forces each, then swap.',
             moves: [['M', [48.1, 21.6]]]},
        ],
    },
    {
        key: 'herd-distractor-tube', field: {view: 'blank'},
        areas: [[47, 17.5, 16, 5, LANE]],
        start: [
            ['o', 'R', 43, 20], ['o', 'T', 67, 20],
            ['d', 'X1', 50, 16], ['d', 'X2', 55, 24], ['d', 'X3', 60, 16],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Through the tube', notes: 'The receiver sprints through three flailing (non-blocking) distractors and catches at full speed.',
             cuts: [['R', [62, 20]]], throw: [62, 20]},
            {name: 'Pivot and return', notes: 'Pivot and return the disc. Score clean catches out of six: 3 out of 6 is a good score.',
             throw: [66.6, 20]},
        ],
    },
    {
        key: 'herd-3-handler-game', field: {...SMALL, force: 'down'},
        start: [
            ['o', 'H1', 14, 18.4], ['o', 'H2', 9, 14], ['o', 'H3', 19, 12],
            ['d', 'M', 15.8, 16.5], ['d', 'H2', 10.8, 12.2], ['d', 'H3', 20.8, 10.2],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Dump', notes: 'Three handlers against a mark and two defenders, starting near the sideline. Ten passes wins; a turnover swaps roles.',
             cuts: [['H2', [9, 17.5]], ['d:H2', [10.6, 15.4]]], throw: [9, 17.5]},
            {name: 'Swing', notes: 'Keep the disc moving across the handlers.',
             cuts: [['H3', [14, 10.5]], ['d:H3', [16.2, 9.2]]], throw: [14, 10.5]},
        ],
    },
    {
        key: 'herd-positive-and-negative-resets', field: {length: 40, width: 12, endzone: 6, force: 'down'},
        start: [
            ['o', 'T', 22, 6], ['o', 'R', 27, 9], ['d', 'T', 23.9, 4.3], ['d', 'R', 28.8, 10.8],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Open side: negative', notes: 'On the open side the reset sets negative: behind the disc, about 45°. Before stall 5 only an assist is legal; after stall 5 the reset is live.',
             cuts: [['R', [19, 9.5]], ['d:R', [21.4, 10.6]]], throw: [19, 9.5]},
            {name: 'Break side: positive', notes: 'On the break side the reset sets positive: ahead of the disc, about 30°.',
             cuts: [['T', [24, 3]], ['d:T', [25, 5.6]]], throw: [24, 3]},
        ],
    },
    {
        key: 'herd-bull-zone-walk-through', zone: true, field: {...FULL, view: 'half'},
        start: [
            ['o', 'H1', 60, 18.5], ['o', 'H2', 56, 9], ['o', 'H3', 56, 28], ['o', 'C1', 72, 5],
            ['o', 'C2', 74, 18.5], ['o', 'C3', 72, 32], ['o', 'C4', 86, 18.5],
            ['d', 'Ch1', 62, 16.4], ['d', 'Ch2', 62, 20.6], ['d', 'B', 66, 18.5], ['d', 'W1', 69, 10],
            ['d', 'W2', 69, 27], ['d', 'SD', 79, 13], ['d', 'DD', 92, 18.5],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'The shape', notes: 'Two chases force middle, the bull sits behind them, the wings stop shots over the top and the deeps stop hucks.'},
            {name: 'Swing', notes: 'As the disc swings, the whole zone slides with it. Then half speed, then live; "CRUMBLE" switches to person defence and everyone echoes it.',
             throw: [56, 9],
             moves: [['Ch1', [58.4, 7]], ['Ch2', [58.4, 11.4]], ['B', [62.5, 12.5]], ['W1', [67, 5.5]],
                     ['W2', [68, 22]], ['SD', [77, 9]], ['DD', [89, 14]]]},
        ],
    },
    {
        key: 'herd-around-throw-to-a-lateral-cut', field: {view: 'blank', force: 'down'},
        start: [
            ['o', 'T', 46, 20], ['d', 'M', 47.9, 18.2], ['o', 'C', 60, 25],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Around break', notes: 'The marker forces one way. The cutter moves laterally towards the break side; the thrower steps out and throws the around break. Rotate after five; then the inside break.',
             cuts: [['C', [58, 14]]], throw: [[49, 12], [58, 14]]},
        ],
    },
    {
        key: 'herd-vert-from-the-front', field: {length: 35, width: 25, endzone: 6, force: 'down'},
        start: [
            ['o', 'H1', 14, 12.5], ['o', 'H2', 10, 17], ['o', 'H3', 20, 12.5], ['o', 'C1', 24, 12.5],
            ['o', 'C2', 28, 12.5],
            ['d', 'H1', 15.8, 10.6], ['d', 'H2', 11.8, 18.8], ['d', 'H3', 19.6, 15.1], ['d', 'C1', 23.6, 15.1],
            ['d', 'C2', 27.6, 15.1],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Front cuts first', notes: 'The front of the stack (H3, the third handler) is the upfield reset: it cuts first, then clears wide.',
             cuts: [['H3', [18, 20]], ['d:H3', [19.4, 21.8]]], throw: [18, 20]},
            {name: 'Away and across', notes: 'The next cut goes away or across. A goal only counts if the scorer cleared at least once in the possession.',
             cuts: [['C1', [30, 6]], ['d:C1', [28.4, 8]]], throw: [30, 6]},
        ],
    },
    {
        key: 'herd-vert-pull-play', field: FULL,
        start: [
            ['o', 'H1', 25, 18.5], ['o', 'H2', 21, 25], ['o', 'C1', 32, 18.5], ['o', 'C2', 36, 18.5],
            ['o', 'C3', 40, 18.5], ['o', 'C4', 44, 18.5], ['o', 'C5', 48, 18.5],
            ['d', 'H1', 27, 16.6], ['d', 'H2', 22.8, 26.8], ['d', 'C1', 32, 21.1], ['d', 'C2', 36, 21.1],
            ['d', 'C3', 40, 21.1], ['d', 'C4', 44, 21.1], ['d', 'C5', 48, 21.1],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Clear', notes: 'Off the pull, the rest of the stack clears to the sidelines.',
             cuts: [['C2', [38, 5]], ['C3', [42, 32]], ['C4', [47, 5]], ['C5', [51, 32]]]},
            {name: 'Front goes deep', notes: 'The front of the stack cuts deep into the space. Walk it, then run it live from a pull.',
             cuts: [['C1', [40, 17], [70, 15]], ['d:C1', [40, 20], [66, 17.4]]], throw: [70, 15]},
        ],
    },

    // ---- Batch 3 ----
    {
        key: 'herd-poach-and-clog-near-the-disc', field: {...FULL, force: 'down'},
        start: [
            ['o', 'H1', 45, 18], ['o', 'H2', 41, 26], ['o', 'H3', 41, 10], ['o', 'C1', 55, 18.5],
            ['o', 'C2', 59, 18.5], ['o', 'C3', 63, 18.5], ['o', 'C4', 67, 18.5],
            ['d', 'H1', 46.9, 16.2], ['d', 'H2', 42.9, 24.2], ['d', 'H3', 42.6, 8], ['d', 'C1', 54.6, 21.1],
            ['d', 'C2', 58.6, 21.1], ['d', 'C3', 62.6, 21.1], ['d', 'C4', 66.6, 21.1],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Poach the lane', notes: 'The open-side dump defender leaves the dump and poaches the lane in front of the disc.',
             moves: [['d:H2', [49, 23.5]]]},
            {name: 'The mark rolls', notes: 'If the disc goes to the dump, the mark rolls with it onto the new thrower, and the poacher picks up H1 (a handler switch).',
             cuts: [['H2', [40, 22.5]]], throw: [40, 22.5],
             moves: [['d:H1', [41.8, 20.4]], ['d:H2', [46.6, 20]]]},
        ],
    },
    {
        key: 'herd-pulls-in-wind', field: FULL,
        start: [
            ['text', 'Wind →', 60, 2.4],
            ['d', 'P', 82, 18.5], ['d', 'D2', 82, 4], ['d', 'D3', 82, 9], ['d', 'D4', 82, 14],
            ['d', 'D5', 82, 23], ['d', 'D6', 82, 28], ['d', 'D7', 82, 33],
            ['o', 'R', 22, 19],
            ['disc', 'P'],
        ],
        stages: [
            {name: 'Upwind pull', notes: 'Into the wind: pull low, with extra IO. Downwind: keep it in. Then crosswind pulls.',
             throw: [[56, 28], [30, 20]], cuts: [['R', [30, 20]]],
             moves: [['D2', [58, 6]], ['D3', [57, 11]], ['D4', [56, 15.5]], ['D5', [56, 21.5]], ['D6', [57, 26]],
                     ['D7', [58, 31]]]},
            {name: 'Chase as a unit', notes: 'Everyone else chases as a unit and calls "central" or "sideline" as the disc lands.',
             moves: [['D2', [46, 8]], ['D3', [44, 13]], ['D4', [42, 17]], ['D5', [42, 23]], ['D6', [44, 27]],
                     ['D7', [46, 31]], ['P', [64, 18.5]]]},
        ],
    },
    {
        key: 'herd-repeated-sprints', field: {length: 60, width: 14, endzone: 0, markers: false},
        start: [
            ['cone', '', 4, 12.8], ['cone', '', 14, 12.8], ['cone', '', 24, 12.8], ['cone', '', 34, 12.8],
            ['cone', '', 54, 12.8],
            ['text', 'Start', 4, 1.4], ['text', '10 m', 14, 1.4], ['text', '20 m', 24, 1.4], ['text', '30 m', 34, 1.4],
            ['text', '50 m', 54, 1.4],
            ['o', 'A', 4, 3.6], ['o', 'B', 4, 7], ['o', 'C', 4, 10.4],
        ],
        stages: [
            {name: 'Sprints', notes: '2-3 sets of 3-6 maximal sprints over 10-50 m, with 20-30 s rest between sprints.',
             cuts: [['A', [14, 3.6]], ['B', [24, 7]], ['C', [34, 10.4]]]},
            {name: 'With a cut', notes: 'Add a cut or change of direction to some sprints. Full rest between sets.',
             sharp: true, cuts: [['C', [40, 10.4], [45, 5], [54, 5]]]},
        ],
    },
    {
        key: 'herd-space-invaders', field: {...FULL, force: 'down'},
        areas: [[44, 0, 26, 18.5, GOLD], [44, 18.5, 26, 18.5, '#69db7c'], [70, 0, 12, 37, LANE]],
        start: [
            ['text', 'Break: 2', 57, 2.2], ['text', 'Open under: 0', 57, 35], ['text', 'Deep: 1', 76, 2.2],
            ['o', 'H1', 40, 18.5], ['o', 'H2', 36, 26], ['o', 'H3', 36, 11], ['o', 'C1', 50, 18.5],
            ['o', 'C2', 54, 18.5], ['o', 'C3', 58, 18.5], ['o', 'C4', 62, 18.5],
            ['d', 'H1', 41.9, 16.7], ['d', 'H2', 37.9, 24.2], ['d', 'H3', 37.6, 9], ['d', 'C1', 49.6, 21.1],
            ['d', 'C2', 53.6, 21.1], ['d', 'C3', 57.6, 21.1], ['d', 'C4', 61.6, 21.1],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Open under: 0', notes: 'The defence scores by where the offence catches: a block, turnover or stall 3; a break 2; deep 1; an open-side under 0.',
             cuts: [['C1', [47, 28]], ['d:C1', [48.4, 30.2]]], throw: [47, 28]},
            {name: 'Deep: 1', notes: 'A catch deep scores 1 for the defence. Compare totals between teams after a set number of points.',
             cuts: [['C4', [70, 22], [76, 26]], ['d:C4', [72, 24.4]]], throw: [76, 26]},
        ],
    },
    {
        key: 'herd-pick-6', field: {...FULL, force: 'down'},
        start: [
            ['o', 'H1', 40, 18.5], ['o', 'H2', 36, 26], ['o', 'H3', 36, 11], ['o', 'C1', 50, 18.5],
            ['o', 'C2', 54, 18.5], ['o', 'C3', 58, 18.5], ['o', 'C4', 62, 18.5],
            ['d', 'H1', 41.9, 16.7], ['d', 'H2', 37.9, 24.2], ['d', 'H3', 37.6, 9], ['d', 'C1', 49.6, 21.1],
            ['d', 'C2', 53.6, 21.1], ['d', 'C3', 57.6, 21.1], ['d', 'C4', 61.6, 21.1],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Hunt the block', notes: 'C1 cuts under; their defender reads the throw and jumps the lane.',
             cuts: [['C1', [48, 28]], ['d:C1', [46.4, 25.4]]], throw: [46.6, 25.6]},
            {name: 'Pick 6', notes: 'A defender who catches a block scores a point for their team straight away. Play then carries on: the defence attacks.',
             cuts: [['d:C3', [40, 30]]], throw: [40, 30]},
        ],
    },
    {
        key: 'herd-help-the-helper', field: {...SMALL, force: 'down'},
        start: [
            ['o', 'H1', 14, 10], ['o', 'H2', 10, 14], ['o', 'C1', 23, 6], ['o', 'C2', 27, 13], ['o', 'C3', 31, 8],
            ['d', 'H1', 15.9, 8.2], ['d', 'H2', 11.8, 15.8], ['d', 'C1', 22, 8.4], ['d', 'C2', 28.4, 15.2],
            ['d', 'C3', 30, 10.4],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Beaten', notes: 'C2 beats their defender on an under cut.',
             cuts: [['C2', [20, 15]], ['d:C2', [24, 16.6]]]},
            {name: 'Help', notes: 'C1\'s defender leaves C1 and gets the block. A block by a defender who wasn\'t marking the receiver scores double.',
             cuts: [['d:C1', [20.6, 12.4]]], throw: [20.6, 12.6]},
        ],
    },
    {
        key: 'herd-redzone-continuous', field: {length: 20, width: 25, endzone: 8},
        start: [
            ['o', 'A1', 18, 12.5], ['o', 'A2', 24, 6], ['o', 'A3', 25, 18], ['o', 'A4', 15, 19],
            ['d', 'B1', 20, 10.8], ['d', 'B2', 26.4, 7.4], ['d', 'B3', 27.4, 16.8], ['d', 'B4', 17.4, 20.4],
            ['disc', 'A1'],
        ],
        stages: [
            {name: 'Score', notes: 'Messy endzone offence on a 20 m pitch.',
             cuts: [['A2', [31, 8]], ['B2', [30, 10.2]]], throw: [31, 8]},
            {name: 'Straight back', notes: 'The scored-on team picks up where the goal was caught and attacks the other way at once. Count goals in 3-minute rounds.',
             cuts: [['B3', [18, 22]], ['B1', [14, 8]], ['A3', [20, 20]]], throw: [18, 22]},
        ],
    },
    {
        key: 'herd-star-throws', field: {view: 'blank'},
        start: [
            ['cone', '', 52, 20], ['cone', '', 55, 20], ['cone', '', 49, 20], ['cone', '', 52, 17], ['cone', '', 52, 23],
            ['cone', '', 54.1, 17.9], ['cone', '', 54.1, 22.1], ['cone', '', 49.9, 17.9], ['cone', '', 49.9, 22.1],
            ['text', 'Pivot foot on the centre cone', 55, 12],
            ['o', 'T', 52, 20], ['o', 'R', 65, 20],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Touch, then throw', notes: 'Pivot foot on the centre cone: touch a point of the star with the other foot, then throw. Then touch two non-adjacent points (fakes) before each throw; then add a mark.',
             throw: [64.4, 20.4]},
        ],
    },
    {
        key: 'herd-box-of-death', field: {view: 'blank'},
        start: [
            ['cone', '', 52.5, 17.5], ['cone', '', 57.5, 17.5], ['cone', '', 57.5, 22.5], ['cone', '', 52.5, 22.5],
            ['text', 'Coach calls a cone', 55, 12.5],
            ['o', 'P', 55, 20],
        ],
        stages: [
            {name: 'To the called cone', notes: 'The coach calls or points to a cone; the player sprints to it.',
             cuts: [['P', [57.2, 17.8]]]},
            {name: 'Back to the middle', notes: 'Back to the middle at once, ready for the next call.',
             cuts: [['P', [55, 20]]]},
            {name: 'Next call', notes: 'Work for 20-30 s, then swap.',
             cuts: [['P', [52.8, 22.2]]]},
        ],
    },
    {
        key: 'herd-five-cone-cutting', field: {view: 'blank'},
        start: [
            ['cone', '', 45, 26], ['cone', '', 50, 21], ['cone', '', 56, 21], ['cone', '', 58, 15], ['cone', '', 63, 22],
            ['o', 'C', 43.5, 27.5], ['o', 'T', 47, 13],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Through the cones', notes: 'Five cones as change-of-direction points. Walk each cut family (explosion, commitment, shoulder) through them, then build to full speed.',
             sharp: true, cuts: [['C', [50, 21], [56, 21], [58, 15], [63, 22]]]},
            {name: 'Out of the last cone', notes: 'The thrower hits the cutter coming out of the last cone.',
             cuts: [['C', [66, 26]]], throw: [66, 26]},
        ],
    },
    {
        key: 'herd-gate-drill', field: {view: 'blank'},
        start: [
            ['cone', '', 55, 17.5], ['cone', '', 55, 22.5], ['text', 'Gate', 55, 15.2],
            ['o', 'T', 45, 20], ['o', 'C1', 63, 24], ['o', 'C2', 65.6, 24.8], ['o', 'C3', 68.2, 25.6],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Through the gate', notes: 'Cutters cut through the gate, so they see the space they are entering, and receive the throw beyond it. Move the gate between rounds.',
             cuts: [['C1', [55, 20], [50, 18]]], throw: [50, 18]},
        ],
    },
    {
        key: 'herd-sideline-power-position', field: {...SMALL, force: 'down'},
        start: [
            ['o', 'H1', 12, 15], ['o', 'H2', 10, 10], ['o', 'H3', 7, 15],
            ['disc', 'H3'],
        ],
        stages: [
            {name: 'Catch on the line', notes: 'H1 catches on the sideline, sets the pivot and looks up the line.',
             cuts: [['H1', [14, 18.8]]], throw: [14, 18.8]},
            {name: 'Power position', notes: 'H2 moves into the power position: off the line, level or slightly ahead, for the escape pass. Then add a trap mark, and the sideline wrinkle.',
             cuts: [['H2', [17, 13.5]]], throw: [17, 13.5]},
        ],
    },
    {
        key: 'herd-give-and-go-off-the-sideline', field: {...SMALL, force: 'down'},
        start: [
            ['o', 'H', 14, 18.8], ['o', 'R', 10, 14.5], ['d', 'D', 15.9, 17],
            ['disc', 'H'],
        ],
        stages: [
            {name: 'Give', notes: 'The handler starts on the sideline and passes to the reset.',
             cuts: [['R', [10, 13.5]]], throw: [10, 13.5]},
            {name: 'Go', notes: 'The handler cuts upfield at once, up the line or into the middle, for the return pass. Add a defender on the handler, then a mark.',
             cuts: [['H', [17, 18.2], [22, 17.5]], ['D', [21, 15.4]]], throw: [22, 17.5]},
        ],
    },
    {
        key: 'herd-dump-swing', field: {...SMALL, force: 'down'},
        start: [
            ['o', 'H', 17, 17.5], ['o', 'R', 13, 13], ['o', 'S', 12, 6],
            ['d', 'R', 14.6, 11],
            ['disc', 'H'],
        ],
        stages: [
            {name: 'Commit the defender', notes: 'The thrower squares up to the reset. The reset steps upfield to commit their defender.',
             cuts: [['R', [15.5, 12.5]]], moves: [['d:R', [17, 10.4]]]},
            {name: 'Dump', notes: 'The reset comes back into the backfield, away from the sideline, for the dump.',
             cuts: [['R', [11, 12.5]], ['d:R', [13.2, 10.6]]], throw: [11, 12.5]},
            {name: 'Swing', notes: 'Swing to the other side. Footwork without defence first, then with.',
             cuts: [['S', [10, 4.5]]], throw: [10, 4.5]},
        ],
    },
    {
        key: 'herd-dump-swing-continue', field: {...SMALL, force: 'down'},
        start: [
            ['o', 'H', 17, 17.5], ['o', 'R', 13, 13], ['o', 'S', 12, 6], ['o', 'F', 23, 12],
            ['disc', 'H'],
        ],
        stages: [
            {name: 'Dump', notes: 'Handler, reset and front-of-stack lines. The reset comes back into the backfield for the dump.',
             cuts: [['R', [11, 12.5]]], throw: [11, 12.5]},
            {name: 'Swing', notes: 'Swing to the other side.',
             cuts: [['S', [10, 4.5]]], throw: [10, 4.5]},
            {name: 'Continue', notes: 'The front of the stack attacks the space the swing opened, so the reset gains yards. Rotate lines after each rep.',
             cuts: [['F', [20, 7], [22, 3]]], throw: [22, 3]},
        ],
    },
    {
        key: 'herd-peppermills', field: FULL,
        start: [
            ['o', 'H1', 40, 18.5], ['o', 'H2', 37, 9], ['o', 'H3', 37, 28],
            ['o', 'C1', 50, 5], ['o', 'C2', 50, 14], ['o', 'C3', 50, 23], ['o', 'C4', 50, 32],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Equal and opposite', notes: 'The ho: cutters about 9 m apart, 8-12 m from the disc. The active pair in front of the disc cut equal and opposite: one under, one away.',
             cuts: [['C2', [45, 15]], ['C3', [64, 24]]], throw: [45, 15]},
            {name: 'Fill the space', notes: 'Each then fills the space the other left. Build to peppermill flow as the disc moves.',
             cuts: [['C3', [56, 15]], ['H1', [46, 22]]], throw: [56, 15]},
        ],
    },
    {
        key: 'herd-hollywood-squares', field: {view: 'blank'},
        start: [
            ['cone', '', 51.5, 16.5], ['cone', '', 58.5, 16.5], ['cone', '', 58.5, 23.5], ['cone', '', 51.5, 23.5],
            ['text', '7 m', 55, 14.6],
            ['o', 'P', 50, 15],
        ],
        stages: [
            {name: 'Z', notes: 'Z, C and X patterns between the cones. At each cone: chop, get low, plant the outside foot, explode.',
             sharp: true, cuts: [['P', [58.5, 16.5], [51.5, 23.5], [58.5, 23.5]]]},
            {name: 'C', notes: 'Technique before speed; then build up the pace.',
             sharp: true, cuts: [['P', [51.5, 23.5], [51.5, 16.5], [58.5, 16.5]]]},
            {name: 'X', notes: 'Both diagonals.',
             sharp: true, cuts: [['P', [51.5, 23.5], [51.5, 16.5], [58.5, 23.5]]]},
        ],
    },
    {
        key: 'herd-zig-zag-cuts', field: {view: 'blank'},
        start: [
            ['cone', '', 45, 22], ['cone', '', 48.5, 18.4], ['cone', '', 52, 22], ['cone', '', 55.5, 18.4],
            ['cone', '', 59, 22],
            ['o', 'C', 42, 23], ['o', 'T', 66, 14],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Chop at each cone', notes: 'A chop stop at each cone and five or six hard steps between them.',
             sharp: true, cuts: [['C', [45, 22], [48.5, 18.4], [52, 22], [55.5, 18.4], [59, 22]]]},
            {name: 'Out of the last cone', notes: 'The thrower hits the cutter out of the last cone.',
             cuts: [['C', [62, 25]]], throw: [62, 25]},
        ],
    },
    {
        key: 'herd-archery', field: {length: 40, width: 20, endzone: 0},
        areas: [[12, 8, 4, 4, GOLD], [22, 8, 4, 4, GOLD], [32, 8, 4, 4, GOLD]],
        start: [
            ['cone', '', 14, 10], ['cone', '', 24, 10], ['cone', '', 34, 10],
            ['text', '10 m', 14, 6], ['text', '20 m', 24, 6], ['text', '30 m', 34, 6],
            ['o', 'T', 4, 10], ['o', 'R', 37, 16],
            ['disc', 'T'], ['disc', '', 3, 13], ['disc', '', 5, 13],
        ],
        stages: [
            {name: 'Three targets', notes: 'Throw at the cone targets at 10, 20 and 30 m: a point for landing in the hoop zone. Rotate throwers and retrievers. For hucks, Herd scores +2 caught in stride, +1 overthrown, 0 if the cutter has to wait.',
             throw: [14.6, 10.6], throws: [[2, [24.4, 9.4]], [3, [20, 15], [34.6, 10.4]]]},
        ],
    },
    {
        key: 'herd-sideways-game', field: {length: 20, width: 30, endzone: 6, force: 'down'},
        start: [
            ['o', 'O1', 14, 15], ['o', 'O2', 12, 23], ['o', 'O3', 21, 9], ['o', 'O4', 20, 22],
            ['d', 'O1', 15.9, 13.2], ['d', 'O2', 13.9, 24.8], ['d', 'O3', 20.4, 11.6], ['d', 'O4', 21.9, 23.8],
            ['disc', 'O1'],
        ],
        stages: [
            {name: 'Around break', notes: 'The pitch is wider than it is long, with an endzone along each sideline. Most throws are lateral, so the around break moves the disc forward.',
             cuts: [['O3', [18, 4]], ['d:O3', [19.4, 6.4]]], throw: [[12, 8.5], [18, 4]]},
            {name: 'Score', notes: '4v4 with a one-way force; teams score in the endzones on either side.',
             cuts: [['O4', [28, 18]], ['d:O4', [26, 20.4]]], throw: [28, 18]},
        ],
    },
    {
        key: 'herd-christmas-tree-throwing-drill', field: {view: 'blank'},
        start: [
            ['cone', '', 64, 20], ['cone', '', 59, 16.5], ['cone', '', 59, 23.5], ['cone', '', 54, 13], ['cone', '', 54, 27],
            ['o', 'T', 44, 20], ['o', 'C1', 67, 21.5], ['o', 'C2', 69.2, 23],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'First cone', notes: 'Cutters run to the cones of the tree in order; the thrower hits each cut in stride, leading them into space.',
             cuts: [['C1', [59, 16.5], [53, 12.5]]], throw: [52.5, 12]},
            {name: 'Disc back', notes: 'The disc comes back to the thrower as the next cutter sets off.',
             cuts: [['C2', [60, 23.5]]], throw: [45.4, 19.4]},
            {name: 'Next cone', notes: 'The next cutter takes the next cone and is led into space. Rotate throwers.',
             cuts: [['C2', [53, 27.5]]], throw: [52.5, 28]},
        ],
    },
    {
        key: 'herd-drop-step-and-w-drill', field: {view: 'blank'},
        start: [
            ['cone', '', 47, 17], ['cone', '', 49.5, 21.5], ['cone', '', 52, 17], ['cone', '', 54.5, 21.5], ['cone', '', 57, 17],
            ['d', 'D', 45, 15],
        ],
        stages: [
            {name: 'The W', notes: 'Backpedal, drop step and open the hips at each cone, through a W of five cones about 5 m apart. Then defensive turning.',
             sharp: true, cuts: [['D', [47, 17], [49.5, 21.5], [52, 17], [54.5, 21.5], [57, 17]]]},
        ],
    },
    {
        key: 'herd-space-hopper', field: SMALL,
        areas: [[9, 2, 6, 6, GOLD], [21, 12, 6, 6, GOLD], [27, 2, 6, 5, GOLD], [14, 13, 5, 5, GOLD]],
        start: [
            ['o', 'O1', 10, 12], ['o', 'O2', 18, 8], ['o', 'O3', 24, 15], ['o', 'O4', 29, 9],
            ['d', 'O1', 11.9, 10.2], ['d', 'O2', 20, 9.6], ['d', 'O3', 22.2, 16.8], ['d', 'O4', 30.6, 11],
            ['disc', 'O1'],
        ],
        stages: [
            {name: 'Into a zone', notes: 'A pass only counts if it is caught inside a zone of open space: move into space, not to the disc.',
             cuts: [['O2', [12, 5]], ['d:O2', [14.4, 6.6]]], throw: [12, 5]},
            {name: 'Next zone', notes: 'Move the zones between rounds.',
             cuts: [['O4', [30, 4.5]], ['d:O4', [31, 7]]], throw: [30, 4.5]},
        ],
    },
    {
        key: 'herd-solving-sideline-traps', field: {...SMALL, force: 'down'},
        start: [
            ['o', 'T', 16, 18.8], ['o', 'R', 12, 13.5],
            ['d', 'T', 17.9, 17], ['d', 'R', 13.8, 11.6],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Square up', notes: 'Trapped on the line: the thrower squares up to the middle of the pitch.'},
            {name: 'Reset behind', notes: 'The reset comes behind the disc for the pass.',
             cuts: [['R', [11.5, 17.5]], ['d:R', [13.4, 15.6]]], throw: [11.5, 17.5]},
            {name: 'Bounce back', notes: 'The thrower moves off the line and gets it straight back. Then the double-team drill: two markers on the disc.',
             cuts: [['T', [17, 14]], ['d:T', [18.6, 12]]], throw: [17, 14]},
        ],
    },
    {
        key: 'herd-break-to-a-point', field: {view: 'blank', force: 'down'},
        start: [
            ['cone', '', 55, 13], ['text', 'Break-side cone', 55, 10.8],
            ['o', 'T', 45, 20], ['d', 'M', 46.9, 18.2], ['o', 'C1', 62, 23], ['o', 'C2', 64.6, 24], ['o', 'C3', 67.2, 25],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Break to the cone', notes: 'The cutter runs to the break-side cone and the thrower hits them in stride. Turnovers are fine: throw it.',
             cuts: [['C1', [57, 18], [55.6, 14.4]]], throw: [[50, 12], [55.6, 14.4]]},
            {name: 'Next cutter', notes: 'The next cutter goes as the first one catches; the disc comes back to the thrower and the first cutter rejoins the line.',
             cuts: [['C2', [58, 20]]], throw: [45.6, 21.4], moves: [['C1', [67, 27]]]},
            {name: 'Break again', notes: 'The thrower breaks to the cone again.',
             cuts: [['C2', [56.4, 15.6]]], throw: [[50, 12], [56.4, 15.6]]},
        ],
    },
];
