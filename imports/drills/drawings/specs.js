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
            ['o', 'H1', 15, 18.4], ['o', 'H2', 10, 13], ['o', 'H3', 12, 6], ['o', 'C1', 25, 9], ['o', 'C2', 28, 14],
            ['d', 'H1', 16.6, 16.4], ['d', 'H2', 11.8, 11.2], ['d', 'H3', 13.8, 4.2], ['d', 'C1', 24, 10.5],
            ['d', 'C2', 27, 15.4],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Poach the dump lane', notes: 'The disc is in a trap zone, so H2\'s defender leaves them and poaches the dump lane until stall 6. The reset isn\'t there, but H2 is free.',
             moves: [['d:H2', [12.4, 16.4]]]},
            {name: 'Square up', notes: 'H1 squares up to the middle and finds H2, who moves into space away from the poacher.',
             cuts: [['H2', [12, 9], [18, 10]]], throw: [[21, 14], [18, 10]]},
            {name: 'Off the line', notes: 'Off the line within two passes: a goal from here scores 2. At stall 6 the poacher has to pick their player up again.',
             cuts: [['C1', [29, 5.5]], ['d:C1', [27.6, 7]]], moves: [['d:H2', [19.8, 8.2]]], throw: [29, 5.5]},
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
             cuts: [['H3', [15, 10]], ['d:H3', [16.4, 11]]], throw: [[6, 14], [15, 10]]},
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
             cuts: [['H2', [13, 10]]], moves: [['d:H2', [14.8, 8.2]]], throw: [13, 10]},
            {name: 'Swing', notes: 'The dump buys time and the swing follows. From week 14 a completed dump and swing scores a bonus point.',
             cuts: [['H1', [16, 16.5]], ['d:H1', [19, 15.6]]], throw: [16, 16.5]},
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
            {name: 'Get open by stall 6', notes: 'The cutter has until stall 6 to get open, under or away. Here they step deep to set the defender up, plant, and cut under; the thrower has to get the disc past the mark. Then rotate one place.',
             cuts: [['C', [64.5, 17], [52, 25]], ['D', [65.4, 15], [53.8, 26.4]]], throw: [52, 25]},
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
            {name: 'Second option', notes: 'The poach takes the first look away, so the play goes to its second option: C2, left by the poacher, sets up under then breaks deep.',
             cuts: [['C2', [67, 16.5], [80, 9]], ['C3', [57, 26]]], throw: [80, 9]},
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
            {name: 'Bounce back', notes: 'The thrower moves off the line and gets it straight back. Then the dump-poach drill: the reset\'s defender poaches the dump lane, so the thrower squares up and finds the reset in new space.',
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

    // ---- Batch 4 ----
    {
        key: 'herd-sideline-wrinkle', field: {...SMALL, force: 'down'},
        start: [
            ['o', 'H1', 14, 18.8], ['o', 'R', 9, 14], ['o', 'C1', 24, 9],
            ['d', 'H1', 15.9, 17], ['d', 'R', 10.6, 12], ['d', 'C1', 23, 11.4],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Trapped', notes: 'The disc is trapped on the sideline, with a trap mark and a dump defender.'},
            {name: 'Off the line and upfield', notes: 'The reset moves to take the disc off the line and upfield in one pass, rather than just back, as Flik\'s lesson sets out.',
             cuts: [['R', [13, 13], [19, 14]], ['d:R', [17.4, 12.2]]], throw: [19, 14]},
        ],
    },
    {
        key: 'herd-three-person-dump-cut-drill', field: {view: 'blank', force: 'down'},
        start: [
            ['o', 'T', 55, 20], ['d', 'M', 56.9, 18.2], ['o', 'R', 58, 25],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Dump cut', notes: 'The dump starts a few metres away and cuts to get open behind or level with the disc; the thrower resets by stall 5 (2s: stall 7). Open side first, then from the sideline.',
             cuts: [['R', [60, 23], [52, 24.5]]], throw: [52, 24.5]},
        ],
    },
    {
        key: 'herd-continuous-dump-play', field: {...SMALL, force: 'down'},
        start: [
            ['o', 'H1', 17, 10], ['o', 'H2', 12, 15], ['o', 'H3', 12, 5],
            ['d', 'H1', 18.9, 8.2], ['d', 'H2', 13.8, 16.8], ['d', 'H3', 13.8, 3.2],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Look upfield', notes: 'Three handlers against three defenders. The thrower looks upfield for 3 seconds.'},
            {name: 'Dump', notes: 'Then dumps.',
             cuts: [['H2', [10, 12.5]], ['d:H2', [11.8, 14.4]]], throw: [10, 12.5]},
            {name: 'And again', notes: 'The new thrower looks upfield for 3 seconds, then dumps. Five passes, then swap; points for every huck or break threat created.',
             cuts: [['H3', [7, 7]], ['d:H3', [9, 5.6]]], throw: [7, 7]},
        ],
    },
    {
        key: 'herd-look-forward-once-then-dump', field: {...SMALL, force: 'down'},
        start: [
            ['o', 'H1', 16, 10], ['o', 'R', 12, 14.5], ['o', 'C1', 26, 6], ['o', 'C2', 28, 14],
            ['d', 'H1', 17.9, 8.2], ['d', 'R', 13.8, 16.4], ['d', 'C1', 25, 8.4], ['d', 'C2', 27, 16.4],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Look forward once', notes: 'On the catch, the handler throws or fakes forward. Here the under is covered.',
             cuts: [['C1', [22, 9]], ['d:C1', [22.4, 11.4]]]},
            {name: 'Dump', notes: 'Nothing on, so straight to the dump, by stall 5 (2s: stall 7). Rotate roles.',
             cuts: [['R', [11, 11.5]], ['d:R', [12.4, 13.6]]], throw: [11, 11.5]},
        ],
    },
    {
        key: 'herd-under-lead-drill', field: {view: 'blank'},
        start: [
            ['o', 'T', 44, 20], ['o', 'C1', 62, 20], ['o', 'C2', 64.6, 20.8], ['o', 'C3', 67.2, 21.6],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Under and lead', notes: 'The cutter cuts under, 15-20 m from the thrower, and the throw leads them into space.',
             cuts: [['C1', [56, 22], [51, 25]]], throw: [50.4, 25.6]},
            {name: 'Return', notes: 'The cutter catches and returns the disc; the next cutter goes. The 1s add a defender on the cutter.',
             throw: [44.6, 19.6]},
        ],
    },
    {
        key: 'herd-shoulder-drill', field: {view: 'blank'},
        start: [
            ['cone', '', 56, 20],
            ['o', 'T', 44, 20], ['o', 'C1', 64, 22.5], ['o', 'C2', 66.6, 23.3],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Point to a shoulder', notes: 'The cutter runs to the cone and points to the shoulder they want the disc on.',
             cuts: [['C1', [57, 22]]]},
            {name: 'Hit the shoulder', notes: 'The thrower hits that shoulder. Rotate. (The plan gives this in outline; check the full version in its source.)',
             throw: [56.2, 20.8]},
        ],
    },
    {
        key: 'herd-clear-cut-drill', field: {view: 'blank'},
        start: [
            ['o', 'T', 44, 20], ['o', 'C1', 54, 20], ['o', 'C2', 58, 20], ['o', 'C3', 62, 20],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Cut', notes: 'A cutter makes a cut and isn\'t thrown to.',
             cuts: [['C1', [50, 26]]]},
            {name: 'Clear', notes: 'They clear hard out of the lane.',
             cuts: [['C1', [56, 28], [64, 25]]]},
            {name: 'Cut again', notes: 'The clear turns into their next cut, from a new space. Rotate through the line.',
             cuts: [['C1', [60, 16], [52, 13]]], throw: [52, 13]},
        ],
    },
    {
        key: 'herd-1v1-name-your-cut', field: {view: 'blank'},
        start: [
            ['text', '"Under!"', 59, 14.6],
            ['o', 'T', 44, 20], ['o', 'C', 59, 20], ['d', 'D', 60.8, 18.2],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Call it, then win it', notes: 'The cutter calls the cut out loud, then runs it against a live defender; the thrower hits them if they are open. First to five clean catches; rotate.',
             cuts: [['C', [55, 23], [50, 25]], ['D', [53, 24.4]]], throw: [50, 25]},
        ],
    },
    {
        key: 'herd-away-then-under-1v1', field: {view: 'blank'},
        start: [
            ['o', 'T', 44, 20], ['o', 'C', 58, 20], ['d', 'D', 56.4, 22],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Away', notes: 'From 15 m the cutter drives away for five or six steps. The defender starts a step off.',
             cuts: [['C', [66, 18]], ['D', [63.6, 20]]]},
            {name: 'Under', notes: 'Then comes under. First to five clean catches; rotate.',
             cuts: [['C', [56, 23.5]], ['D', [58.6, 25]]], throw: [56, 23.5]},
        ],
    },
    {
        key: 'herd-cut-families-with-a-defender', field: {view: 'blank', force: 'down'},
        start: [
            ['o', 'T', 44, 20], ['d', 'M', 45.9, 18.2], ['o', 'C', 58, 20], ['d', 'D', 59.8, 21.8],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'In-out', notes: '2v2: thrower and marker, cutter and defender. The cutter runs in-out, out-in and lateral cuts.',
             cuts: [['C', [54, 21], [64, 17]], ['D', [56, 23], [62.6, 19.4]]]},
            {name: 'Out-in', notes: 'The cutter has to be open while the throw is still possible: the defence scores for a stall at 6.',
             cuts: [['C', [68, 16], [56, 24]], ['D', [58.4, 25.6]]], throw: [56, 24]},
        ],
    },
    {
        key: 'herd-triangle-cutting', field: {view: 'blank'},
        start: [
            ['cone', '', 56, 13.5], ['cone', '', 56, 26.5], ['cone', '', 65, 20],
            ['o', 'T', 44, 20], ['o', 'C1', 57.6, 14.6], ['o', 'C2', 57.6, 25.4], ['o', 'C3', 66.6, 20],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'First cut', notes: 'Three cutters on the corners of a triangle. One cuts for the disc; the others rotate round to fill the corners.',
             cuts: [['C1', [50, 15]]], throw: [50, 15], moves: [['C3', [57.6, 14.6]], ['C2', [66.6, 20]]]},
            {name: 'Next cut', notes: 'Then the next cutter goes; then team triangle cutting. (The plan gives this in outline; check the full version in its source.)',
             cuts: [['C2', [64, 25], [56, 27]]], throw: [56, 27]},
        ],
    },
    {
        key: 'herd-line-cutting-drill', field: {view: 'blank'},
        start: [
            ['cone', '', 46, 20], ['cone', '', 52, 20], ['cone', '', 58, 20], ['cone', '', 64, 20],
            ['o', 'R', 55, 22.4], ['d', 'D', 55, 17.8],
        ],
        stages: [
            {name: 'Fake', notes: 'The runner fakes between the two inner cones; the defender stays tight.',
             sharp: true, cuts: [['R', [53, 22.4], [57, 22.4]], ['D', [53.4, 17.8], [56.6, 17.8]]]},
            {name: 'Race to an outer cone', notes: 'The runner wins by reaching an outer cone 2 m ahead of the defender. Then add a thrower 10 m away.',
             cuts: [['R', [64, 22]], ['D', [61, 18]]]},
        ],
    },
    {
        key: 'herd-continuation-pairs', field: {length: 35, width: 25, endzone: 6, force: 'down'},
        start: [
            ['text', 'Gold O2, silver O3', 22, 2],
            ['o', 'H', 14, 12.5], ['o', 'G', 22, 12.5], ['o', 'S', 26, 12.5], ['o', 'C3', 30, 12.5],
            ['disc', 'H'],
        ],
        stages: [
            {name: 'Gold cuts', notes: 'The gold cutter cuts for the first throw.',
             cuts: [['G', [18, 19]]], throw: [18, 19]},
            {name: 'Silver times it', notes: 'The silver cutter times their cut off the gold\'s catch, for the continuation throw. Swap roles and lanes.',
             cuts: [['S', [30, 8], [34, 5]]], throw: [34, 5]},
        ],
    },
    {
        key: 'herd-vert-from-the-back-cut-and-clear', field: {length: 35, width: 25, endzone: 6, force: 'down'},
        start: [
            ['o', 'H1', 12, 12.5], ['o', 'H2', 9, 17], ['o', 'C1', 20, 12.5], ['o', 'C2', 24, 12.5],
            ['o', 'C3', 28, 12.5], ['o', 'C4', 32, 12.5],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Back cuts', notes: 'The back of the stack cuts.',
             cuts: [['C4', [30, 19], [22, 20.5]]]},
            {name: 'Clear', notes: 'Not thrown to, so they clear out of the lane.',
             cuts: [['C4', [27, 23], [34, 22]]]},
            {name: 'Next from the back', notes: 'The new back of the stack cuts and is thrown to. Run it in both lanes, then add continuation.',
             cuts: [['C3', [26, 18], [20, 19.5]]], throw: [20, 19.5]},
        ],
    },
    {
        key: 'herd-vert-stack-game', field: {length: 35, width: 25, endzone: 6, force: 'down'},
        start: [
            ['o', 'H1', 14, 12.5], ['o', 'H2', 10, 17], ['o', 'C1', 22, 12.5], ['o', 'C2', 26, 12.5], ['o', 'C3', 30, 12.5],
            ['d', 'H1', 15.9, 10.7], ['d', 'H2', 11.8, 18.8], ['d', 'C1', 21.6, 15.1], ['d', 'C2', 25.6, 15.1],
            ['d', 'C3', 29.6, 15.1],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Cut from the back', notes: 'Cuts come from the back only. A pass caught in stride scores a bonus point.',
             cuts: [['C3', [30, 19], [22, 21.5]], ['d:C3', [24.6, 22.8]]], throw: [21.4, 21.8]},
            {name: 'Cutter to cutter', notes: 'Harder round: a goal only counts if the possession included a cutter-to-cutter pass.',
             cuts: [['C2', [34, 7], [43, 6]], ['d:C2', [40.4, 7.8]]], throw: [43, 6]},
        ],
    },
    {
        key: 'herd-static-start-game', field: {length: 35, width: 25, endzone: 6, force: 'down'},
        areas: [[16, 0, 25, 9, LANE], [16, 16, 25, 9, LANE]],
        start: [
            ['text', 'Break lane', 36, 2], ['text', 'Open lane', 36, 23],
            ['o', 'H1', 12, 12.5], ['o', 'H2', 9, 17], ['o', 'C1', 22, 12.5], ['o', 'C2', 26, 12.5], ['o', 'C3', 30, 12.5],
            ['d', 'H1', 13.9, 10.7], ['d', 'C1', 21.6, 15.1], ['d', 'C2', 25.6, 15.1], ['d', 'C3', 29.6, 15.1],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Stack set', notes: 'Every possession restarts with the stack set. 5v4, then 7v7.'},
            {name: 'One cutter per lane', notes: 'Two cutters in the same lane is a turnover: one cuts in the open lane, the other in the break lane.',
             cuts: [['C1', [19, 20]], ['C3', [32, 5]], ['d:C1', [20.4, 21.8]]], throw: [19, 20]},
        ],
    },
    {
        key: 'herd-vert-initiation', field: {...FULL, force: 'down'},
        start: [
            ['o', 'H1', 36, 18.5], ['o', 'H2', 32, 25], ['o', 'H3', 32, 11], ['o', 'C1', 46, 18.5],
            ['o', 'C2', 50, 18.5], ['o', 'C3', 54, 18.5], ['o', 'C4', 58, 18.5],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Front: open, then break', notes: 'A set order for the first three cuts. The front of the stack cuts to the open side, then to the break side.',
             cuts: [['C1', [42, 27], [44, 11]]]},
            {name: 'Second: deep, then open under', notes: 'The second goes deep, then comes under to the open side.',
             cuts: [['C2', [64, 25], [52, 28]]]},
            {name: 'Third: under', notes: 'The third cuts under. Then 7v7 in vert, scoring on a break, with the Golden Arm rotation.',
             cuts: [['C3', [44, 22]]], throw: [44, 22]},
        ],
    },
    {
        key: 'herd-ho-cutting-shapes', field: {...FULL, force: 'down'},
        start: [
            ['o', 'H1', 36, 18.5], ['o', 'H2', 33, 9], ['o', 'H3', 33, 28], ['o', 'C1', 48, 5],
            ['o', 'C2', 48, 14], ['o', 'C3', 48, 23], ['o', 'C4', 48, 32],
            ['disc', 'H1'],
        ],
        stages: [
            {name: '45° open-side dump', notes: 'The cuts the horizontal stack uses, one at a time. First the dump, back at 45° on the open side.',
             cuts: [['H3', [31, 24]]], throw: [31, 24]},
            {name: 'Away to open under', notes: 'A cutter drives away, then comes under on the open side.',
             cuts: [['C3', [58, 25], [46, 29]]], throw: [46, 29]},
            {name: 'Away to break under', notes: 'Away, then under on the break side. (The plan gives this in outline; check the full version in its source.)',
             cuts: [['C2', [58, 13], [44, 9]]], throw: [44, 9]},
        ],
    },
    {
        key: 'herd-break-to-the-active-pair', field: {length: 40, width: 30, endzone: 6, force: 'down'},
        start: [
            ['o', 'H1', 14, 15], ['o', 'H2', 11, 24], ['o', 'C1', 26, 10], ['o', 'C2', 26, 20], ['o', 'C3', 26, 28],
            ['d', 'H1', 15.9, 13.2], ['d', 'H2', 12.8, 25.8], ['d', 'C1', 25, 12.4], ['d', 'C2', 25, 22.4],
            ['d', 'C3', 24, 26.2],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'The active pair', notes: 'Only the two cutters in front of the disc (O3 and O4) may receive the first pass.'},
            {name: 'Break to them', notes: 'O3 cuts under on the break side and O1 breaks the mark to them: a break to either scores a bonus point.',
             cuts: [['C1', [20, 7]], ['d:C1', [21.4, 9.6]]], throw: [[17, 6], [20, 7]]},
        ],
    },
    {
        key: 'herd-ho-spacing-walk-through', field: {...FULL, force: 'down'},
        start: [
            ['o', 'H1', 36, 18.5], ['o', 'H2', 33, 9], ['o', 'H3', 33, 28], ['o', 'C1', 48, 5],
            ['o', 'C2', 48, 14], ['o', 'C3', 48, 23], ['o', 'C4', 48, 32],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Who cuts', notes: 'The two in front of the disc, one on each side of the thrower, cut. The others stay wide.',
             cuts: [['C2', [42, 13]], ['C3', [60, 24]]], throw: [42, 13]},
            {name: 'New active pair', notes: 'The disc has moved, so the two in front of it now are the active pair. Then 7v7 in ho with live breaks to the active pair.',
             cuts: [['C1', [56, 6], [50, 8.5]]], moves: [['C3', [48, 23]]], throw: [50, 8.5]},
        ],
    },
    {
        key: 'herd-dominator-from-the-ho', field: {...FULL, force: 'down'},
        start: [
            ['o', 'H1', 36, 18.5], ['o', 'H2', 36, 12], ['o', 'H3', 33, 26], ['o', 'C1', 50, 5],
            ['o', 'C2', 50, 14], ['o', 'C3', 50, 23], ['o', 'C4', 50, 32],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Cutters clear', notes: 'The cutters clear vertically, out of the handlers\' way.',
             moves: [['C2', [66, 12]], ['C3', [66, 25]]]},
            {name: 'Give', notes: 'Two or three handlers play give-and-go in front.',
             cuts: [['H2', [40, 13]], ['H1', [45, 19]]], throw: [40, 13]},
            {name: 'Go', notes: 'The cutters become options when the handlers stop. Then 7v7 in ho, with the dominator called whenever the disc stalls.',
             cuts: [['H2', [50, 14]]], throw: [45, 19]},
        ],
    },
    {
        key: 'herd-zipper', field: FULL,
        start: [
            ['o', 'H1', 36, 18.5], ['o', 'H2', 33, 9], ['o', 'H3', 33, 28], ['o', 'C1', 48, 5],
            ['o', 'C2', 48, 14], ['o', 'C3', 48, 23], ['o', 'C4', 48, 32],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Away', notes: 'The first ho cutting pattern, with no defence to start. Away…',
             cuts: [['C2', [60, 14]]]},
            {name: 'Under', notes: '…then under…',
             cuts: [['C2', [44, 15.5]]], throw: [44, 15.5]},
            {name: 'Up-and-under', notes: '…then up-and-under. Then walk ho spacing: the two in front of the disc cut, the rest stay wide. (The plan gives this in outline; check the full version in its source.)',
             cuts: [['C3', [56, 24], [47, 22]]], throw: [47, 22]},
        ],
    },
    {
        key: 'herd-banana-play', field: {...FULL, force: 'down'},
        start: [
            ['text', 'Deep poach', 72, 15.6],
            ['o', 'H1', 36, 8], ['o', 'H2', 33, 18.5], ['o', 'H3', 33, 29], ['o', 'C1', 50, 5],
            ['o', 'C2', 50, 14], ['o', 'C3', 50, 23], ['o', 'C4', 50, 32],
            ['d', 'H1', 37.9, 9.8], ['d', 'H2', 34.9, 20.3], ['d', 'H3', 34.9, 30.8], ['d', 'C1', 49.6, 7.6],
            ['d', 'C2', 49.6, 16.6], ['d', 'C3', 72, 18.5], ['d', 'C4', 49.6, 34.4],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Both handlers upline', notes: 'Against a deep poach, both handlers go upline together.',
             cuts: [['H2', [46, 20]], ['H3', [46, 28]], ['d:H2', [44.6, 22]], ['d:H3', [44.6, 30]]]},
            {name: 'Big swing', notes: 'That opens the big swing to the far side; attack from there.',
             cuts: [['C3', [40, 30]]], throw: [[30, 22], [40, 30]]},
        ],
    },
    {
        key: 'herd-bucket-and-swing', zone: true, field: {...FULL, view: 'half'},
        start: [
            ['o', 'H1', 56, 7], ['o', 'H2', 54, 18.5], ['o', 'H3', 56, 30], ['o', 'P1', 66, 15], ['o', 'P2', 66, 22],
            ['o', 'W1', 80, 5], ['o', 'W2', 80, 32],
            ['d', 'C1', 58.4, 8.4], ['d', 'C2', 59, 12], ['d', 'M1', 64, 9], ['d', 'M2', 68, 18.5], ['d', 'M3', 64, 28],
            ['d', 'D1', 82, 13], ['d', 'D2', 82, 24],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Swing', notes: 'Against a 2-3-2. Bucket swings: the handlers swing the disc the full width and back, and the zone has to slide each time.',
             throw: [54, 18.5], moves: [['C1', [56.4, 17]], ['C2', [57.4, 21]], ['M1', [64, 12]], ['M3', [64, 26]]]},
            {name: 'Full width', notes: 'Across to the far side, then back and race it.',
             throw: [56, 30], moves: [['C1', [58.4, 28.6]], ['C2', [58, 25]], ['M1', [62, 17]], ['M2', [68, 22]], ['M3', [64, 33]]]},
            {name: 'Pop pass', notes: 'Then pop passes in and out of the small space in the middle. Then 3v2 minis and 7v7 drives against a 2-3-2.',
             cuts: [['P2', [63, 22.5]]], throw: [63, 22.5]},
        ],
    },
    {
        key: 'herd-offset-lateral-cuts', field: {length: 35, width: 25, endzone: 6, force: 'down'},
        areas: [[24, 18, 17, 7, LANE]],
        start: [
            ['text', 'Undefended channel', 33, 23.5],
            ['o', 'H1', 14, 12.5], ['o', 'H2', 10, 17], ['o', 'C1', 22, 12.5], ['o', 'C2', 26, 12.5], ['o', 'C3', 30, 12.5],
            ['d', 'H1', 15.9, 10.7], ['d', 'H2', 11.8, 18.8], ['d', 'C1', 21.6, 15.1], ['d', 'C2', 25.6, 15.1],
            ['d', 'C3', 29.6, 15.1],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Offset lateral cut', notes: 'From the stack, a cutter runs across the pitch at an angle away from the disc, into the undefended channel; the thrower hits them there. From the open side, the same cut takes an inside pass.',
             cuts: [['C2', [28, 17], [34, 20.5]], ['d:C2', [31, 18]]], throw: [34, 20.5]},
        ],
    },

    // ---- Batch 5 ----
    {
        key: 'herd-triangle-mark-game', field: {...SMALL, force: 'down'},
        start: [
            ['text', 'Point block', 9.5, 6.4],
            ['o', 'H1', 14, 10], ['o', 'H2', 10, 14.5], ['o', 'C1', 24, 6], ['o', 'C2', 27, 14],
            ['d', 'H1', 15.9, 8.2], ['d', 'H2', 11.8, 16.3], ['d', 'C1', 23, 8.4], ['d', 'C2', 26, 16.4],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Point block', notes: 'Every mark is a triangle mark. The thrower tries the break and the mark gets a hand to it: the defence scores for a stall or a point block. 1s, 4v4: also for a possession with no break thrown.',
             cuts: [['C1', [21, 3.5]]], throw: [18.4, 5.6]},
        ],
    },
    {
        key: 'herd-triangle-marking-progression', field: {view: 'blank', force: 'down'},
        start: [
            ['o', 'T', 46, 20], ['d', 'M', 47.9, 18.2], ['o', 'C', 59, 21],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Zero pivot', notes: 'The thrower can\'t pivot: the mark learns its position.'},
            {name: 'One pivot', notes: 'One pivot allowed: the mark has to move with it.',
             moves: [['M', [47.4, 21.6]]]},
            {name: 'The full triangle drill', notes: 'Live, with a cutter: a win for the mark is any throw that doesn\'t hit the cutter in stride.',
             cuts: [['C', [55, 14]]], moves: [['M', [47.9, 18.2]]], throw: [[50, 12], [55, 14]]},
        ],
    },
    {
        key: 'herd-last-back-poach-practice', field: {length: 35, width: 25, endzone: 6, force: 'down'},
        start: [
            ['o', 'H1', 12, 12.5], ['o', 'C1', 20, 12.5], ['o', 'C2', 24, 12.5], ['o', 'C3', 28, 12.5], ['o', 'C4', 32, 12.5],
            ['d', 'H1', 13.9, 10.7], ['d', 'C1', 19.6, 15.1], ['d', 'C2', 23.6, 15.1], ['d', 'C3', 27.6, 15.1],
            ['d', 'C4', 33.4, 14.8],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Last-back poach', notes: 'The defender on the back of the stack leaves them and poaches the lane.',
             moves: [['d:C4', [25, 19.5]]]},
            {name: 'Front of the stack', notes: 'Front-of-stack defence: get in front of the first cutter.',
             moves: [['d:C1', [17.4, 14]], ['d:C4', [33.4, 14.8]]]},
            {name: 'Flash poach', notes: 'A flash poach: step into the lane to show the thrower a body, then get back. (The plan gives this in outline; check the full version in its source.)',
             moves: [['d:C2', [21, 18.5]]]},
        ],
    },
    {
        key: 'herd-team-defence-by-stack', field: {...FULL, force: 'down'},
        start: [
            ['o', 'H1', 36, 18.5], ['o', 'H2', 32, 25], ['o', 'H3', 32, 11], ['o', 'C1', 46, 18.5],
            ['o', 'C2', 50, 18.5], ['o', 'C3', 54, 18.5], ['o', 'C4', 58, 18.5],
            ['d', 'H1', 37.6, 16.4], ['d', 'H2', 33.9, 23.2], ['d', 'H3', 33.8, 9.2], ['d', 'C1', 45.6, 21.1],
            ['d', 'C2', 49.6, 21.1], ['d', 'C3', 53.6, 21.1], ['d', 'C4', 57.6, 21.1],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Against vert', notes: 'A 45° mark, and the dump defender poaches the lane.',
             moves: [['d:H2', [41, 23.5]]]},
            {name: 'Against ho', notes: 'A flatter mark, and the open-side handler defender sags. The last back talks. Then 7v7: the offence alternates vert and ho, and the defence calls the stack before the first pass.',
             moves: [['C1', [48, 5]], ['C2', [48, 14]], ['C3', [48, 23]], ['C4', [48, 32]], ['H2', [33, 28]], ['H3', [33, 9]],
                     ['d:H1', [38.6, 18.5]], ['d:H2', [37, 26.5]], ['d:H3', [34.8, 7.6]], ['d:C1', [46.6, 7.2]],
                     ['d:C2', [46.6, 16.2]], ['d:C3', [46.6, 25.2]], ['d:C4', [46.6, 34]]]},
        ],
    },
    {
        key: 'herd-defensive-positioning-drill', field: {view: 'blank', force: 'down'},
        start: [
            ['cone', '', 54, 16], ['cone', '', 60, 16], ['cone', '', 60, 24], ['cone', '', 54, 24],
            ['o', 'T', 44, 20], ['o', 'C', 57, 20], ['d', 'D', 58.8, 21.8],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Attack a cone', notes: 'The cutter attacks each cone of the box, trying to get to the open side; the defender stops them.',
             cuts: [['C', [54.6, 23]], ['D', [56.2, 24.4]]]},
            {name: 'Next cone', notes: 'The thrower throws if the cutter gets open. Rotate.',
             cuts: [['C', [60.4, 23]], ['D', [61.6, 25]]]},
        ],
    },
    {
        key: 'herd-poaching-footwork-in-pairs', field: {view: 'blank'},
        start: [
            ['o', 'T', 44, 20], ['o', 'A', 60, 23], ['d', 'D', 61.6, 21],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Poach', notes: 'The defender leaves their player and poaches the lane.',
             moves: [['D', [54, 20]]]},
            {name: 'Recover', notes: 'The attacker cuts and the defender recovers to them: a recovery that beats the throw scores a point.',
             cuts: [['A', [55, 26]], ['D', [56.2, 24]]], throw: [55, 26]},
        ],
    },
    {
        key: 'herd-two-on-two-with-switching', field: {view: 'blank'},
        start: [
            ['text', '"Switch!"', 62, 12.4],
            ['o', 'T', 44, 20], ['o', 'C1', 58, 15], ['o', 'C2', 58, 25], ['d', 'C1', 59.8, 16.8], ['d', 'C2', 59.8, 23.2],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'The cutters cross', notes: 'Two cutters cross.',
             cuts: [['C1', [53, 25]], ['C2', [53, 15]]]},
            {name: 'Call and switch', notes: 'The defenders call it and swap: each picks up the cutter coming into their space.',
             moves: [['d:C1', [55, 16.6]], ['d:C2', [55, 23.4]]]},
        ],
    },
    {
        key: 'herd-bull-zone-the-bulls-role-in-pairs', field: {view: 'blank'},
        start: [
            ['o', 'T', 46, 20], ['d', 'B', 49.4, 20], ['o', 'A', 62, 15], ['o', 'C', 62, 25],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Force it high', notes: 'One thrower, one bull, two targets. The bull takes away the flat throws, so any throw has to go high. Rotate after five throws.',
             throw: [[54, 11], [61.4, 15.6]]},
        ],
    },
    {
        key: 'herd-line-trap-in-fours', field: {...SMALL, force: 'down'},
        start: [
            ['o', 'T', 16, 18.8], ['o', 'R', 12, 15],
            ['d', 'Ch', 17.9, 17], ['d', 'T1', 22, 15], ['d', 'T2', 13.4, 11.6],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Close the line', notes: 'A thrower and a reset on the sideline. The chase and two tips close the line: one tip takes the line, the other the reset. (In fours, one tip.) Rotate roles.',
             moves: [['T1', [19.6, 17.6]], ['T2', [13.2, 16.4]]]},
        ],
    },
    {
        key: 'herd-mark-and-downfield-d-together', field: {view: 'blank', force: 'down'},
        start: [
            ['o', 'T', 45, 20], ['d', 'M', 46.9, 18.2], ['o', 'C1', 57, 15], ['o', 'C2', 59, 24],
            ['d', 'C1', 56, 17.4], ['d', 'C2', 58, 26.4],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'One defence', notes: 'The mark takes the break side, so the downfield defenders protect the open side. The defence scores for a stall at 8 or a throw into a downfield defender.',
             cuts: [['C2', [53, 27]], ['d:C2', [54.2, 28.8]], ['C1', [52, 13]], ['d:C1', [52.4, 15.6]]]},
        ],
    },
    {
        key: 'herd-box-hucking', field: {length: 60, width: 20, endzone: 0},
        areas: [[42, 5, 10, 10, GOLD]],
        start: [
            ['text', 'Box, about 75% of range', 47, 3.2],
            ['o', 'T', 5, 10], ['o', 'R', 8, 15], ['o', 'X', 55, 16],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Huck to the box', notes: 'A huck that lands in the box scores 1; one the runner catches in stride in the box scores 2. Five hucks each, then rotate thrower, runner and retriever.',
             cuts: [['R', [28, 14], [47, 10]]], throw: [[26, 3], [47, 10]]},
        ],
    },
    {
        key: 'herd-deep-running-drill', field: {length: 50, width: 16, endzone: 0},
        start: [
            ['o', 'T', 5, 8], ['o', 'R', 14, 9], ['d', 'D', 16.4, 8.2],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Deep', notes: 'The runner goes deep; the defender stays goal-side. First two reps at 80%. One sprint cue per rep: lean forward, pull the rope, look at the horizon.',
             cuts: [['R', [33, 9]], ['D', [35.4, 8.2]]]},
            {name: 'In-cut option', notes: 'Week 28: an in-cut after 20-25 m.',
             cuts: [['R', [27, 13]], ['D', [29.4, 11.4]]], throw: [27, 13]},
        ],
    },
    {
        key: 'herd-dishy-huck', field: {...FULL, view: 'half', force: 'down'},
        start: [
            ['o', 'H1', 60, 26], ['o', 'H2', 56, 20], ['o', 'C', 72, 18],
            ['d', 'H1', 61.9, 24.2], ['d', 'H2', 57.8, 18.2], ['d', 'C', 70.4, 19.8],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Dish', notes: 'A dish to the handler moving upfield, into power position. The deep cutter waits.',
             cuts: [['H2', [63, 21]], ['d:H2', [64.8, 19.2]]], throw: [63, 21]},
            {name: 'Deep shot', notes: 'Then the deep shot: a huck caught in stride scores 2; a stop scores 1 for the defence.',
             cuts: [['C', [76, 15], [94, 14]], ['d:C', [74, 17], [91, 16]]], throw: [94, 14]},
        ],
    },
    {
        key: 'herd-deep-cut-timing-with-a-dish', field: {...FULL, view: 'half'},
        start: [
            ['o', 'H1', 60, 26], ['o', 'H2', 56, 20], ['o', 'C', 72, 18],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'The dish', notes: 'The handler takes a dish and is in power position. The deep cutter waits, starting shallow.',
             cuts: [['H2', [63, 21]], ['C', [70, 19]]], throw: [63, 21]},
            {name: 'Go', notes: 'Then they are decisive: go.',
             cuts: [['C', [76, 16], [94, 14]]], throw: [94, 14]},
        ],
    },
    {
        key: 'herd-ho-deep-shots', field: {...FULL, force: 'down'},
        start: [
            ['o', 'H1', 36, 18.5], ['o', 'H2', 33, 9], ['o', 'H3', 33, 28], ['o', 'C1', 48, 5],
            ['o', 'C2', 48, 14], ['o', 'C3', 48, 23], ['o', 'C4', 48, 32],
            ['d', 'H1', 37.9, 16.7], ['d', 'H2', 34.9, 7.2], ['d', 'H3', 34.9, 29.8], ['d', 'C1', 46.4, 7],
            ['d', 'C2', 46.4, 16], ['d', 'C3', 46.4, 25], ['d', 'C4', 46.4, 34],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Isolate', notes: 'Clear space around one cutter on the open side.',
             cuts: [['C3', [52, 18]], ['d:C3', [50.4, 20]]]},
            {name: 'Diagonal scoring cut', notes: 'The isolated cutter runs a diagonal from the open side to the break-side back corner. Walk it, then 7v7 in ho.',
             cuts: [['C4', [62, 28], [86, 8]], ['d:C4', [60, 30], [83, 10.4]]], throw: [86, 8]},
        ],
    },
    {
        key: 'herd-back-of-stack-goes-deep-from-vert', field: {...FULL, force: 'down'},
        start: [
            ['o', 'H1', 36, 18.5], ['o', 'H2', 32, 25], ['o', 'H3', 32, 11], ['o', 'C1', 46, 18.5],
            ['o', 'C2', 50, 18.5], ['o', 'C3', 54, 18.5], ['o', 'C4', 58, 18.5],
            ['d', 'H1', 37.9, 16.7], ['d', 'H2', 33.9, 26.8], ['d', 'H3', 33.8, 9.2], ['d', 'C1', 45.6, 21.1],
            ['d', 'C2', 49.6, 21.1], ['d', 'C3', 53.6, 21.1], ['d', 'C4', 57.6, 21.1],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'The trigger', notes: 'The front of the stack cuts under and catches: that is the trigger.',
             cuts: [['C1', [42, 26]], ['d:C1', [43.6, 28]]], throw: [42, 26]},
            {name: 'Back of the stack goes deep', notes: 'On the trigger, the back of the stack goes deep. Then 7v7 in vert, with Three new handlers.',
             cuts: [['C4', [64, 22], [80, 26]], ['d:C4', [62, 23.6], [77, 27.4]]], throw: [80, 26]},
        ],
    },
    {
        key: 'herd-fielding-the-pull', field: FULL,
        start: [
            ['text', '"1"', 24, 15.6], ['text', '"2"', 20, 28.2],
            ['d', 'P', 82, 18.5], ['d', 'Ch', 82, 23],
            ['o', 'One', 24, 18.5], ['o', 'Two', 20, 25],
            ['disc', 'P'],
        ],
        stages: [
            {name: 'Secure it', notes: 'The "1" moves forwards onto the pull and secures it.',
             throw: [[58, 8], [34, 17]], cuts: [['One', [34, 17]]], moves: [['Ch', [56, 21]]]},
            {name: 'Centre it', notes: 'The "2" checks their shoulder, gets open and the disc is centred to them. Reps against a chasing defender.',
             cuts: [['Two', [30, 24]], ['Ch', [40, 20]]], throw: [30, 24]},
        ],
    },
    {
        key: 'herd-ho-pull-play', field: {...FULL, force: 'down'},
        start: [
            ['o', 'H1', 30, 18.5], ['o', 'H2', 27, 9], ['o', 'H3', 27, 28], ['o', 'C1', 44, 5],
            ['o', 'C2', 44, 14], ['o', 'C3', 44, 23], ['o', 'C4', 44, 32],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'The slash', notes: 'The 1s\' first ho pull play. The two central cutters slash to the break side.',
             cuts: [['C2', [54, 6]], ['C3', [57, 11]]]},
            {name: 'Into the cleared space', notes: 'The break-side cutter attacks the space they cleared, or bounces back for a 7-cut. Walk it, then run it live from a pull.',
             cuts: [['C1', [42, 12], [38, 17]]], throw: [38, 17]},
        ],
    },
    {
        key: 'herd-pulling-game', field: FULL,
        areas: [[0, 24.7, 82, 12.3, GOLD]],
        start: [
            ['text', 'Target third', 50, 30.8],
            ['d', 'P1', 82, 10], ['d', 'P2', 82, 18.5], ['d', 'P3', 82, 27],
            ['disc', 'P2'],
        ],
        stages: [
            {name: 'Scored pulls', notes: 'Each puller throws nine pulls, each scored 0-4: in bounds, the right shape, in the target third, into the endzone. Everyone else practises the chase.',
             throw: [[48, 35], [12, 31]]},
        ],
    },
    {
        key: 'herd-endzone-from-10-m', field: {...FULL, view: 'endzone', force: 'down'},
        start: [
            ['cone', '', 88, 32.5], ['text', 'Open-side cone', 88, 35.4], ['text', '10 m out', 72, 2.6],
            ['o', 'H1', 72, 18.5], ['o', 'H2', 74, 26], ['o', 'H3', 68, 11], ['o', 'C1', 86, 18.5],
            ['o', 'C2', 90, 18.5], ['o', 'C3', 94, 18.5], ['o', 'C4', 98, 18.5],
            ['d', 'H1', 73.9, 16.7], ['d', 'H2', 75.9, 24.2], ['d', 'H3', 69.8, 9.2], ['d', 'C1', 85.6, 21.1],
            ['d', 'C2', 89.6, 21.1], ['d', 'C3', 93.6, 21.1], ['d', 'C4', 97.6, 21.1],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'The set', notes: 'Start 10 m out: vert stack in the endzone, the open-side cone and an upfield dump.'},
            {name: 'Score', notes: 'Aim to score 3 out of 5. Then scrimmage with a zone on every pull.',
             cuts: [['C1', [84, 26], [88, 30.5]], ['d:C1', [86.4, 28]]], throw: [88, 30.5]},
        ],
    },
    {
        key: 'herd-endzone-basics', field: {length: 20, width: 37, endzone: 18, force: 'down'},
        start: [
            ['cone', '', 44, 32.5], ['text', 'Open-side cone', 44, 35.4],
            ['o', 'H1', 28, 18.5], ['o', 'H2', 30, 26], ['o', 'C1', 42, 18.5], ['o', 'C2', 46, 18.5], ['o', 'C3', 50, 18.5],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Walk the set', notes: 'The 2s\' endzone set: vert stack, open-side cone, upfield dump.'},
            {name: 'Score', notes: 'Then Redzone Continuous on a 20 m pitch.',
             cuts: [['C1', [40, 26], [44, 30.5]]], throw: [44, 30.5]},
        ],
    },
    {
        key: 'herd-throwing-over-the-cup', field: {view: 'blank'},
        start: [
            ['o', 'T', 46, 20], ['d', 'M', 48.4, 18.8], ['d', 'C1', 50.6, 16.4], ['d', 'C2', 50.6, 23.4],
            ['o', 'R', 62, 20],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Over the cup', notes: 'Hammers and blades over a cup of three to a target behind it. Rotate.',
             throw: [[54, 11], [61.4, 19.4]]},
        ],
    },
    {
        key: 'herd-controller-walk-through', zone: true, field: {...FULL, view: 'half'},
        start: [
            ['o', 'H1', 56, 10], ['o', 'H2', 54, 18.5], ['o', 'H3', 56, 27], ['o', 'P', 66, 18.5],
            ['d', 'M', 58.2, 11.8], ['d', 'C1', 59.4, 15.6], ['d', 'C2', 61, 10.6],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'To the controller', notes: 'The controller (the middle handler) gets every second pass; the cup of three slides with the disc.',
             throw: [54, 18.5], moves: [['M', [56.4, 17]], ['C1', [57.6, 21]], ['C2', [58.6, 15]]]},
            {name: 'Swing', notes: 'Out to the next handler, and the cup slides again.',
             throw: [56, 27], moves: [['M', [58.2, 25.2]], ['C1', [58.6, 21.6]], ['C2', [61, 27.4]]]},
            {name: 'Crash the cup', notes: 'A popper crashes the cup for a short pass. If the crash isn\'t thrown to, the popper gets out.',
             cuts: [['P', [60.6, 21.4]]], throw: [60.6, 21.4]},
        ],
    },
    {
        key: 'herd-quickly-setting-up-the-dump', field: {...SMALL, force: 'down'},
        start: [
            ['o', 'T', 12, 18.8], ['o', 'R', 8, 15.5], ['d', 'T', 13.9, 17], ['d', 'R', 9.8, 13.7],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Up the line', notes: 'The dump runs up the line and catches.',
             cuts: [['R', [10, 19.2], [20, 19]], ['d:R', [17, 16]]], throw: [20, 19]},
            {name: 'New dump', notes: 'The thrower immediately sets up as the new dump, and it goes again. Then the marker calls "shift" at stall 5 and the dump defender closes the upfield option.',
             cuts: [['T', [15.5, 15]]], moves: [['d:T', [21.9, 17.2]], ['d:R', [17.4, 12.6]]]},
        ],
    },
    {
        key: 'herd-3h-cutting', field: {length: 35, width: 25, endzone: 6, force: 'down'},
        start: [
            ['o', 'H1', 12, 12.5], ['o', 'H2', 9, 18], ['o', 'H3', 18, 12.5], ['o', 'C1', 23, 12.5],
            ['o', 'C2', 27, 12.5], ['o', 'C3', 31, 12.5],
            ['disc', 'H1'],
        ],
        stages: [
            {name: '3H cut', notes: 'The third handler, at the front of the stack, cuts for the disc.',
             cuts: [['H3', [16, 20]]], throw: [16, 20]},
            {name: 'Then the power play', notes: 'Then the 3H clear-dump power play. (The plan gives this in outline; check the full version in its source.)',
             cuts: [['C1', [27, 7], [32, 4]]], throw: [32, 4]},
        ],
    },

    // ---- Batch 6 ----
    {
        key: 'herd-zone-with-a-crumble-call', zone: true, field: {...FULL, view: 'half'},
        start: [
            ['text', '"CRUMBLE!"', 66, 2.4],
            ['o', 'H1', 60, 18.5], ['o', 'H2', 56, 9], ['o', 'H3', 56, 28], ['o', 'C1', 72, 5],
            ['o', 'C2', 74, 18.5], ['o', 'C3', 72, 32], ['o', 'C4', 86, 18.5],
            ['d', 'Ch1', 62, 16.4], ['d', 'Ch2', 62, 20.6], ['d', 'B', 66, 18.5], ['d', 'W1', 69, 10],
            ['d', 'W2', 69, 27], ['d', 'SD', 79, 13], ['d', 'DD', 92, 18.5],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Bull zone', notes: 'The defence is in the Bull zone.'},
            {name: 'CRUMBLE', notes: 'On the call, everyone switches to person defence, matching up deepest first. Then 7v7 where the captain calls CRUMBLE at any moment.',
             moves: [['DD', [88, 20.6]], ['SD', [76.2, 20.4]], ['W1', [73.8, 7.2]], ['W2', [73.8, 30]],
                     ['B', [57.9, 10.8]], ['Ch2', [57.9, 26.2]], ['Ch1', [61.9, 16.7]]]},
        ],
    },
    {
        key: 'herd-disruptive-poach', field: {...FULL, force: 'down'},
        start: [
            ['o', 'H1', 36, 18.5], ['o', 'H2', 32, 25], ['o', 'H3', 32, 11], ['o', 'C1', 46, 18.5],
            ['o', 'C2', 50, 18.5], ['o', 'C3', 54, 18.5], ['o', 'C4', 58, 18.5],
            ['d', 'H1', 37.9, 16.7], ['d', 'H2', 33.9, 26.8], ['d', 'H3', 33.8, 9.2], ['d', 'C1', 45.6, 21.1],
            ['d', 'C2', 49.6, 21.1], ['d', 'C3', 53.6, 21.1], ['d', 'C4', 57.6, 21.1],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Plant in the open lane', notes: 'A planned poach off the pull: one defender leaves their player and plants in the open lane.',
             moves: [['d:C2', [43, 24.5]]]},
            {name: 'The others cover', notes: 'The others cover the player the poacher left. Then 7v7 from pulls with a planned poach.',
             moves: [['d:C1', [47.4, 22]], ['d:C3', [52, 20.6]]]},
        ],
    },
    {
        key: 'herd-poaching-as-a-team', field: {...FULL, force: 'down'},
        start: [
            ['o', 'H1', 36, 18.5], ['o', 'H2', 32, 25], ['o', 'H3', 32, 11], ['o', 'C1', 46, 18.5],
            ['o', 'C2', 50, 18.5], ['o', 'C3', 54, 18.5], ['o', 'C4', 58, 18.5],
            ['d', 'H1', 37.9, 16.7], ['d', 'H2', 33.9, 26.8], ['d', 'H3', 33.8, 9.2], ['d', 'C1', 45.6, 21.1],
            ['d', 'C2', 49.6, 21.1], ['d', 'C3', 53.6, 21.1], ['d', 'C4', 57.6, 21.1],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'One poaches', notes: 'One defender poaches the lane nearest the disc.',
             moves: [['d:C3', [44, 25]]]},
            {name: 'Everyone shifts', notes: 'Everyone else shifts to cover the gap. Reset, and repeat from a new disc position.',
             moves: [['d:C2', [52, 21]], ['d:C4', [56.4, 21.4]], ['d:C1', [46.6, 21.4]]]},
        ],
    },
    {
        key: 'herd-zone-blocks', zone: true, field: {...FULL, view: 'half'},
        start: [
            ['text', 'Block by a wing or the middle: 2', 72, 35.2],
            ['o', 'H1', 60, 18.5], ['o', 'H2', 56, 9], ['o', 'H3', 56, 28], ['o', 'C1', 72, 5],
            ['o', 'C2', 74, 18.5], ['o', 'C3', 72, 32], ['o', 'C4', 86, 18.5],
            ['d', 'Ch1', 62, 16.4], ['d', 'Ch2', 62, 20.6], ['d', 'B', 66, 18.5], ['d', 'W1', 69, 10],
            ['d', 'W2', 69, 27], ['d', 'SD', 79, 13], ['d', 'DD', 92, 18.5],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Read the forced throw', notes: 'The cup forces a slow, high throw. The wing reads it and goes for the block: in the 8-pull, a block by a wing or the middle on a forced throw scores 2; any other turnover scores 1.',
             cuts: [['W1', [70.8, 6.8]]], throw: [[64, 4], [70.6, 6.6]]},
        ],
    },
    {
        key: 'herd-deep-cutters-drag-the-deep-defenders', zone: true, field: {...FULL, view: 'half'},
        start: [
            ['o', 'H1', 60, 18.5], ['o', 'H2', 56, 9], ['o', 'H3', 56, 28], ['o', 'C1', 72, 5],
            ['o', 'C2', 74, 18.5], ['o', 'C3', 72, 32], ['o', 'C4', 86, 18.5],
            ['d', 'Ch1', 62, 16.4], ['d', 'Ch2', 62, 20.6], ['d', 'B', 66, 18.5], ['d', 'W1', 69, 10],
            ['d', 'W2', 69, 27], ['d', 'SD', 79, 13], ['d', 'DD', 92, 18.5],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Drag the deeps', notes: 'Deep cutters drag the deep defenders back.',
             cuts: [['C4', [96, 22]], ['C2', [88, 13]]], moves: [['DD', [96.4, 19]], ['SD', [86, 15.4]]]},
            {name: 'Over the top', notes: 'The middle space opens for the over-the-top throw. Walked, then at pace.',
             cuts: [['C3', [76, 20]]], throw: [[68, 9], [76, 20]]},
        ],
    },
    {
        key: 'herd-zone-offence-over-the-top', zone: true, field: {...FULL, view: 'half'},
        start: [
            ['o', 'H1', 60, 18.5], ['o', 'H2', 56, 9], ['o', 'H3', 56, 28], ['o', 'C1', 74, 5],
            ['o', 'C2', 80, 26], ['o', 'C3', 74, 32], ['o', 'C4', 95, 18.5],
            ['d', 'Ch1', 62, 16.4], ['d', 'Ch2', 62, 20.6], ['d', 'B', 66, 18.5], ['d', 'W1', 69, 10],
            ['d', 'W2', 69, 27], ['d', 'SD', 84, 22], ['d', 'DD', 96, 21],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Over the top', notes: 'Eight pulls against the Bull zone. With the deeps dragged back, look for the throw over the top into the middle.',
             cuts: [['C2', [78, 17]]], throw: [[68, 8], [78, 17]]},
            {name: 'Or around, or through', notes: 'If it isn\'t on, go around or through.'},
        ],
    },
    {
        key: 'herd-line-trap-game', zone: true, field: {...FULL, view: 'half', force: 'none'},
        start: [
            ['o', 'H1', 60, 20], ['o', 'H2', 55, 12], ['o', 'H3', 57, 33.5], ['o', 'C1', 74, 6],
            ['o', 'C2', 76, 18.5], ['o', 'C3', 72, 29], ['o', 'C4', 88, 18.5],
            ['d', 'Ch', 59.4, 31.4], ['d', 'W1', 63, 17], ['d', 'W2', 66, 22], ['d', 'W3', 62, 26],
            ['d', 'T1', 67, 33], ['d', 'T2', 54, 29], ['d', 'D', 84, 24],
            ['disc', 'H3'],
        ],
        stages: [
            {name: 'The line trap', notes: 'Both teams play a zone with a chase and two tips in the lanes. Once the disc reaches the line, the chase and two tips trap it there.',
             moves: [['T1', [61.4, 34]], ['T2', [54.6, 31.2]]]},
        ],
    },
    {
        key: 'herd-upwind-downwind-game', field: {length: 40, width: 25, endzone: 6},
        start: [
            ['text', '← Wind', 26, 1.8], ['text', 'Upwind goal: 3 →', 42, 23.4], ['text', '← Downwind goal: 1', 11, 23.4],
            ['o', 'O1', 22, 12.5], ['o', 'O2', 18, 17], ['o', 'O3', 30, 8], ['o', 'O4', 32, 15], ['o', 'O5', 35, 17.5],
            ['d', 'O1', 23.9, 10.7], ['d', 'O2', 19.8, 18.8], ['d', 'O3', 31.4, 10.2], ['d', 'O4', 33.6, 17.2],
            ['d', 'O5', 36.6, 19.7],
            ['disc', 'O1'],
        ],
        stages: [
            {name: 'Score upwind', notes: '5v5 along the wind. A goal into the wind scores 3; a goal with it scores 1.',
             cuts: [['O3', [44, 8]], ['d:O3', [42.4, 10.2]]], throw: [44, 8]},
        ],
    },
    {
        key: 'herd-safe-vert-in-wind', field: {length: 40, width: 25, endzone: 6, force: 'down'},
        start: [
            ['text', '← Wind', 24, 1.8],
            ['o', 'H1', 12, 12.5], ['o', 'H2', 9, 17], ['o', 'C1', 18, 12.5], ['o', 'C2', 21, 12.5], ['o', 'C3', 24, 12.5],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Short stack, big under', notes: 'A short stack, and big under cuts into the space in front of it.',
             cuts: [['C1', [17, 21]]], throw: [17, 21]},
            {name: 'Back it up', notes: 'Back up every throw: someone follows the disc in case it drops or blows away.',
             cuts: [['C2', [28, 17], [32, 19]], ['H2', [14, 22.5]]], throw: [32, 19]},
        ],
    },
    {
        key: 'herd-pull-chase-and-first-pass-defence', field: FULL,
        start: [
            ['text', '"1"', 24, 15.6], ['text', '"2"', 20, 28.2],
            ['d', 'P', 82, 18.5], ['d', 'D2', 82, 4], ['d', 'D3', 82, 9], ['d', 'D4', 82, 14],
            ['d', 'D5', 82, 23], ['d', 'D6', 82, 28], ['d', 'D7', 82, 33],
            ['o', 'One', 24, 18.5], ['o', 'Two', 20, 25],
            ['disc', 'P'],
        ],
        stages: [
            {name: 'Chase as a unit', notes: 'The pulling line chases as a unit and calls "central" or "sideline". The "1" moves onto the pull and secures it.',
             throw: [[58, 8], [34, 17]], cuts: [['One', [34, 17]]],
             moves: [['D2', [56, 7]], ['D3', [54, 12]], ['D4', [52, 16]], ['D5', [52, 22]], ['D6', [54, 26]],
                     ['D7', [56, 31]], ['P', [64, 18.5]]]},
            {name: 'First pass', notes: 'The "2" gets open and the first pass is played out against the chase.',
             cuts: [['Two', [30, 24]], ['D5', [36.4, 18.4]], ['D6', [34, 26.4]]], throw: [30, 24]},
        ],
    },
    {
        key: 'herd-pull-play-into-system', field: {...FULL, force: 'down'},
        start: [
            ['o', 'H1', 36, 18.5], ['o', 'H2', 32, 25], ['o', 'H3', 32, 11], ['o', 'C1', 46, 18.5],
            ['o', 'C2', 50, 18.5], ['o', 'C3', 54, 18.5], ['o', 'C4', 58, 18.5],
            ['d', 'H1', 37.9, 16.7], ['d', 'H2', 33.9, 26.8], ['d', 'H3', 33.8, 9.2], ['d', 'C1', 45.6, 21.1],
            ['d', 'C2', 49.6, 21.1], ['d', 'C3', 53.6, 21.1], ['d', 'C4', 57.6, 21.1],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'First look taken away', notes: 'The defence takes away the pull play\'s first look on purpose: the under is covered.',
             cuts: [['C1', [42, 26]], ['d:C1', [41.4, 23.6]]]},
            {name: 'Swing', notes: 'So swing, to flip the field.',
             cuts: [['H3', [30, 8]]], throw: [30, 8]},
            {name: 'Play the system', notes: 'From the new side, play the system: here a cut into the other lane.',
             cuts: [['C2', [44, 10]], ['d:C2', [45.6, 12]]], throw: [44, 10]},
        ],
    },
    {
        key: 'herd-string', field: {...FULL, force: 'down'},
        start: [
            ['text', 'Called: O4, then O6', 47, 2.4],
            ['o', 'H1', 36, 18.5], ['o', 'H2', 32, 25], ['o', 'H3', 32, 11], ['o', 'C1', 46, 18.5],
            ['o', 'C2', 50, 18.5], ['o', 'C3', 54, 18.5], ['o', 'C4', 58, 18.5],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'First cut', notes: 'The first and second cuts are named in the huddle, so continuation knows who to look for. The first goes.',
             cuts: [['C1', [42, 27]]], throw: [42, 27]},
            {name: 'Second cut', notes: 'The second times their cut off that catch. Walk it, then 5-pull with the play called in the huddle.',
             cuts: [['C3', [60, 26], [66, 31]]], throw: [66, 31]},
        ],
    },
    {
        key: 'herd-3h-shape-walk-through', field: {length: 35, width: 25, endzone: 6, force: 'down'},
        start: [
            ['o', 'H1', 12, 12.5], ['o', 'H2', 9, 6], ['o', 'H3', 9, 19], ['o', 'F', 20, 12.5], ['o', 'C1', 24, 12.5],
            ['o', 'C2', 28, 12.5], ['o', 'C3', 32, 12.5],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'The shape', notes: 'Three handlers at the back; the front of the stack is an upfield reset.',
             cuts: [['F', [17, 8]]], throw: [17, 8]},
            {name: 'Away or across', notes: 'Cuts go away from the disc or across the pitch.',
             cuts: [['C2', [26, 20]]], throw: [26, 20]},
        ],
    },
    {
        key: 'herd-3h-against-person-d', field: {length: 35, width: 25, endzone: 6, force: 'down'},
        start: [
            ['o', 'H1', 12, 12.5], ['o', 'H2', 9, 6], ['o', 'H3', 9, 19], ['o', 'F', 20, 12.5], ['o', 'C1', 26, 12.5],
            ['d', 'H1', 13.9, 10.7], ['d', 'H2', 10.8, 4.2], ['d', 'H3', 10.8, 20.8], ['d', 'F', 19.6, 15.1], ['d', 'C1', 25.6, 15.1],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Only away or across', notes: '5v5 in the 3H shape. Only cuts away from the disc or across the pitch may be thrown to. Then 7v7 with live defence on the handlers.',
             cuts: [['C1', [30, 6], [34, 4]], ['d:C1', [32, 6.4]]], throw: [34, 4]},
        ],
    },
    {
        key: 'herd-vert-on-the-sideline', field: {...FULL, force: 'down'},
        start: [
            ['o', 'H1', 40, 35.5], ['o', 'H2', 36, 31], ['o', 'H3', 34, 23], ['o', 'C1', 47, 31],
            ['o', 'C2', 51, 28], ['o', 'C3', 55, 25], ['o', 'C4', 59, 22],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Angle the stack', notes: 'With the disc on the line, the stack angles to face it, so both lanes stay open.'},
            {name: 'Either lane', notes: 'A cut up the line or into the middle both have room. Then 7v7 in vert from the sideline, with Three new handlers.',
             cuts: [['C1', [50, 35]], ['C2', [47, 22]]], throw: [50, 35]},
        ],
    },
    {
        key: 'herd-positioning-the-vertical-stack', field: {...FULL, force: 'down'},
        start: [
            ['cone', '', 36, 21], ['cone', '', 34, 7], ['text', 'Disc positions', 35, 2.6],
            ['o', 'H1', 36, 18.5], ['o', 'H2', 32, 25], ['o', 'H3', 33, 10], ['o', 'C1', 46, 18.5],
            ['o', 'C2', 50, 18.5], ['o', 'C3', 54, 18.5], ['o', 'C4', 58, 18.5],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'The disc swings', notes: 'As the disc swings, the stack moves across with it, staying in line with the disc.',
             throw: [33, 10], moves: [['C1', [46, 13]], ['C2', [50, 13]], ['C3', [54, 13]], ['C4', [58, 13]]]},
            {name: 'Then string', notes: 'Then string: the first and second cuts are called, so continuation knows who to look for. (The plan gives this in outline; check the full version in its source.)',
             cuts: [['C1', [42, 6]]], throw: [42, 6]},
        ],
    },
    {
        key: 'herd-fast-break-game', field: SMALL,
        start: [
            ['text', 'Whistle!', 20, 1.6],
            ['o', 'A1', 16, 8], ['o', 'A2', 24, 12], ['o', 'A3', 28, 5], ['o', 'A4', 18, 16],
            ['d', 'B1', 22.4, 10.2], ['d', 'B2', 26, 13.8], ['d', 'B3', 29.6, 7], ['d', 'B4', 19.6, 17.8],
            ['disc', '', 21, 9],
        ],
        stages: [
            {name: 'Turnover', notes: 'The coach\'s whistle is a turnover: the closest player picks the disc up at once.',
             cuts: [['B1', [21.4, 9.4]]]},
            {name: 'Fast break', notes: 'The new offence attacks before the defence sets: a goal within 10 seconds of the whistle scores 2.',
             cuts: [['B4', [3, 14]], ['A4', [5.6, 15.4]]], throw: [3, 14]},
        ],
    },
    {
        key: 'herd-five-pass-game', field: {view: 'blank'},
        start: [
            ['cone', '', 50, 15], ['cone', '', 60, 15], ['cone', '', 60, 25], ['cone', '', 50, 25],
            ['text', '10 x 10 m', 55, 13.2],
            ['o', 'A1', 52, 17], ['o', 'A2', 58, 18], ['o', 'A3', 55, 23],
            ['d', 'B1', 53.6, 19], ['d', 'B2', 56.6, 16.4], ['d', 'B3', 57.6, 22],
            ['disc', 'A1'],
        ],
        stages: [
            {name: 'Pass', notes: '3v3 in a 10 x 10 m square at stall 5.',
             cuts: [['A2', [58.4, 16.6]]], throw: [58.4, 16.6]},
            {name: 'And pass', notes: 'Five completed passes wins; the winners stay on.',
             cuts: [['A3', [52.4, 23.2]]], throw: [52.4, 23.2]},
        ],
    },
    {
        key: 'herd-3v3-possession', field: {view: 'blank'},
        start: [
            ['cone', '', 45, 10.6], ['cone', '', 65, 10.6], ['cone', '', 65, 29.4], ['cone', '', 45, 29.4],
            ['o', 'A1', 50, 15], ['o', 'A2', 60, 17], ['o', 'A3', 54, 26],
            ['d', 'B1', 51.8, 16.8], ['d', 'B2', 58.2, 18.8], ['d', 'B3', 55.8, 24.2],
            ['disc', 'A1'],
        ],
        stages: [
            {name: 'Keep it', notes: '3v3 in a 20 x 20 m square: ten passes scores a point.',
             cuts: [['A2', [61, 13]], ['B2', [59.4, 15]]], throw: [61, 13]},
            {name: 'To a new player', notes: 'Every third throw must go to a new player, so the disc keeps finding all three.',
             cuts: [['A3', [57, 27], [52, 26.4]], ['B3', [54, 24.6]]], throw: [52, 26.4]},
        ],
    },
    {
        key: 'herd-box-give-and-go', field: {view: 'blank'},
        start: [
            ['cone', '', 51, 16], ['cone', '', 59, 16], ['cone', '', 59, 24], ['cone', '', 51, 24],
            ['o', 'A', 49.6, 14.6], ['o', 'B', 60.4, 14.6], ['o', 'C', 60.4, 25.4],
            ['disc', 'A'],
        ],
        stages: [
            {name: 'Throw and move', notes: 'Three players, four cones. After every throw, move to the free cone.',
             throw: [60.4, 14.6], cuts: [['A', [49.6, 25.4]]]},
            {name: 'Keep it moving', notes: 'There is always a free cone to move to.',
             throw: [60.4, 25.4], cuts: [['B', [49.6, 14.6]]]},
        ],
    },
    {
        key: 'herd-random-calls', field: {view: 'blank'},
        start: [
            ['text', 'Coach calls: switch, poach or stay', 55, 11.4],
            ['o', 'T', 44, 20], ['o', 'C1', 58, 15], ['o', 'C2', 58, 25], ['d', 'C1', 59.8, 16.8], ['d', 'C2', 59.8, 23.2],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'The rep', notes: 'A 2v2 rep: both cutters go.',
             cuts: [['C1', [53, 13]], ['C2', [54, 27]], ['d:C1', [54.6, 15]], ['d:C2', [55.6, 25.4]]]},
            {name: '"Poach!"', notes: 'Mid-rep the coach calls "switch", "poach" or "stay", and the defenders react at once. Here: poach.',
             moves: [['d:C2', [51, 21]]]},
        ],
    },
    {
        key: 'herd-mini-3v3-with-a-controller', field: {length: 25, width: 18, endzone: 5},
        start: [
            ['text', 'Controller: O2', 22, 16.8],
            ['o', 'A', 10, 5], ['o', 'K', 12, 10], ['o', 'B', 10, 15],
            ['d', 'A', 11.8, 6.8], ['d', 'K', 14.4, 10.6], ['d', 'B', 11.8, 13.2],
            ['disc', 'A'],
        ],
        stages: [
            {name: 'To the controller', notes: 'The controller must get every second pass.',
             cuts: [['K', [13, 9]], ['d:K', [15.4, 9.6]]], throw: [13, 9]},
            {name: 'Out', notes: 'Out to a teammate…',
             cuts: [['B', [16, 15]], ['d:B', [17.4, 12.8]]], throw: [16, 15]},
            {name: 'Back to the controller', notes: '…and straight back to the controller. Swap the controller each point.',
             cuts: [['K', [20, 10]], ['d:K', [21.6, 8]]], throw: [20, 10]},
        ],
    },
    {
        key: 'herd-boxing-out-and-finding-the-body', field: {length: 40, width: 16, endzone: 0},
        start: [
            ['o', 'T', 4, 8], ['o', 'C', 13, 8.5], ['d', 'D', 15, 7],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Race for the space', notes: 'The cutter and defender race deep.',
             cuts: [['C', [29, 8.5]], ['D', [30, 6.4]]]},
            {name: 'Box out, find the body', notes: 'The offence keeps their body between the disc and the defender; the defence touches the cutter first, then goes for the disc. Three rounds: nobody jumps, offence jumps, both jump.',
             cuts: [['C', [31.5, 8]], ['D', [33.4, 9.2]]], throw: [[20, 3], [31.6, 7.6]]},
        ],
    },
    {
        key: 'herd-field-assessment-drill', field: {length: 50, width: 20, endzone: 0},
        start: [
            ['o', 'T', 6, 10], ['o', 'C', 18, 10], ['o', 'R', 36, 9], ['d', 'DD', 37.6, 11.2],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Gut pass', notes: 'A cutter with their back to the field cuts in for a gut pass.',
             cuts: [['C', [13, 10.5]]], throw: [13, 10.5]},
            {name: 'Read and throw', notes: 'They turn, read which side the deep defender is on, and throw long to the safe shoulder.',
             cuts: [['R', [44, 5]], ['DD', [43.4, 8.6]]], throw: [44, 5]},
        ],
    },
    {
        key: 'herd-throws-against-a-trap', field: {length: 30, width: 25, endzone: 5, force: 'down'},
        start: [
            ['o', 'T', 12, 23.8], ['d', 'M', 13.9, 22], ['o', 'R', 22, 18],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Off the trap', notes: 'The throws that get the disc off a trapped sideline, a few minutes each: big around backhand and forehand; IO forehand; IO high and low backhands; a fast off-hand pass. Here the big around.',
             throw: [[17, 24.3], [21.4, 18.6]]},
        ],
    },

    // ---- Batch 7 ----
    {
        key: 'herd-windmill-pull-play', field: {...FULL, force: 'down'},
        start: [
            ['o', 'H1', 30, 18.5], ['o', 'H2', 27, 9], ['o', 'H3', 27, 28], ['o', 'C1', 44, 5],
            ['o', 'C2', 44, 14], ['o', 'C3', 44, 23], ['o', 'C4', 44, 32],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Windmill under', notes: 'Off the pull, the cutters rotate through under cuts in a set order; the next cutter fills the space each one leaves.',
             cuts: [['C2', [37, 14]]], moves: [['C1', [44, 12]]], throw: [37, 14]},
            {name: 'Windmill away', notes: 'Then the windmill away: the next in the order goes deep. Add defence, then run it from a real pull.',
             cuts: [['C3', [56, 24], [66, 26]]], throw: [66, 26]},
        ],
    },
    {
        key: 'herd-handler-weave', field: {...SMALL, force: 'down'},
        start: [
            ['text', 'Strike · Swing · Dump · Chill · Fill', 20, 1.8],
            ['o', 'H1', 16, 10], ['o', 'H2', 12, 14.5], ['o', 'H3', 12, 5.5],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Dump', notes: 'Handlers weave around the disc, calling each role out loud as they take it: Strike, Swing, Dump, Chill, Fill. First the dump.',
             cuts: [['H2', [11, 12]]], throw: [11, 12]},
            {name: 'Swing and strike', notes: 'Then the swing, while the old thrower strikes upfield. Then 5v5 where a goal only counts after a dump and a swing. (The plan gives this in outline; check the full version in its source.)',
             cuts: [['H3', [9, 6.5]], ['H1', [20, 7], [24, 6]]], throw: [9, 6.5]},
        ],
    },
    {
        key: 'herd-ho-game-with-3-lives', field: {length: 35, width: 30, endzone: 6, force: 'down'},
        start: [
            ['text', 'Three lives each', 23.5, 1.8],
            ['o', 'H1', 14, 15], ['o', 'H2', 11, 23], ['o', 'C1', 25, 6], ['o', 'C2', 25, 15], ['o', 'C3', 25, 24],
            ['d', 'H1', 15.9, 13.2], ['d', 'H2', 12.8, 24.8], ['d', 'C1', 23.6, 8], ['d', 'C2', 23.6, 17], ['d', 'C3', 23.6, 26],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Spacing', notes: 'Each team has three lives (turnovers) before the point ends.',
             cuts: [['C2', [20, 17]], ['d:C2', [21.4, 19]]], throw: [20, 17]},
            {name: 'Same lane costs a life', notes: 'Two cutters in the same lane cost a life. 7v7 round: two lives and stall 6.',
             cuts: [['C1', [32, 6], [36, 10]], ['C3', [31, 13.5]]], throw: [36, 10]},
        ],
    },
    {
        key: 'herd-2v2-deep-space', field: {length: 50, width: 15, endzone: 0},
        start: [
            ['o', 'T', 5, 7.5], ['o', 'C1', 20, 5], ['o', 'C2', 22, 10.5],
            ['d', 'C1', 22.4, 4.4], ['d', 'C2', 24.4, 10],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Stop the deep', notes: 'The defence stops the deep first: both defenders start goal-side.',
             cuts: [['C1', [36, 5]], ['d:C1', [38.4, 5.4]]]},
            {name: 'Then the under', notes: 'The under is what is left. Then Blocks Only, 5v5.',
             cuts: [['C2', [15, 11]], ['d:C2', [17, 13]]], throw: [15, 11]},
        ],
    },
    {
        key: 'herd-battle-for-field-sense', field: {view: 'blank'},
        start: [
            ['cone', '', 47.5, 12.5], ['cone', '', 62.5, 12.5], ['cone', '', 62.5, 27.5], ['cone', '', 47.5, 27.5],
            ['text', '15 m box', 55, 11],
            ['o', 'R1', 50, 15], ['o', 'R2', 50, 25], ['d', 'R1', 51.8, 16.8], ['d', 'R2', 51.8, 23.2],
        ],
        stages: [
            {name: 'The runners cross', notes: 'Two runners cross inside a 15 m box.',
             cuts: [['R1', [60, 25]], ['R2', [60, 15]]]},
            {name: 'Switch or stay', notes: 'The defenders decide whether to switch. Then the four-cut-point drill: steal looks without losing your player.',
             moves: [['d:R1', [58.2, 16.8]], ['d:R2', [58.2, 23.2]]]},
        ],
    },
    {
        key: 'herd-3v2-game', field: {...SMALL, force: 'down'},
        start: [
            ['text', 'In a bib', 22, 11.6],
            ['o', 'A1', 14, 10], ['o', 'A2', 22, 5.5], ['o', 'BB', 22, 14],
            ['d', 'A1', 15.9, 8.2], ['d', 'A2', 23.4, 7.6],
            ['disc', 'A1'],
        ],
        stages: [
            {name: 'Perpetual attacker', notes: 'Three attack, two defend. The player in the bib stays on offence all the time, so the defenders have to talk and switch.',
             cuts: [['BB', [27, 16]]], throw: [27, 16]},
            {name: 'Switch', notes: 'The defence scores for a stall or a turnover. Rotate the bib every few points.',
             moves: [['d:A2', [28.6, 14.2]], ['d:A1', [20.4, 8]]]},
        ],
    },
    {
        key: 'herd-picking-up-players', field: {view: 'blank'},
        areas: [[48, 11, 9, 8, LANE], [48, 21, 9, 8, LANE]],
        start: [
            ['o', 'A1', 64, 13], ['o', 'A2', 64, 27], ['d', 'D1', 52.5, 15], ['d', 'D2', 52.5, 25],
        ],
        stages: [
            {name: 'Through your area', notes: 'Defenders hold an area each; attackers move through them, and each defender picks up the player in their area.',
             cuts: [['A1', [52, 13], [44, 14]], ['D1', [50, 15], [45, 16]]]},
            {name: 'Sideways on', notes: 'Then with a sideways body position, so you can see the disc as well. (The plan gives this in outline; check the full version in its source.)',
             cuts: [['A2', [52, 27], [44, 26]], ['D2', [50, 25], [45, 24]]]},
        ],
    },
    {
        key: 'herd-circle-throwing', field: {view: 'blank'},
        start: [
            ['o', 'T1', 63, 20], ['o', 'T2', 59, 26.9], ['o', 'T3', 51, 26.9], ['o', 'T4', 47, 20], ['o', 'T5', 51, 13.1],
            ['o', 'T6', 59, 13.1],
            ['d', 'X1', 55, 20], ['d', 'X2', 55, 11.6], ['d', 'X3', 55, 28.4],
            ['disc', 'T1'],
        ],
        stages: [
            {name: 'Past one', notes: 'Throwers in a big circle; each must hit the player opposite, past a defender inside the circle.',
             throw: [[55, 16.2], [47.6, 19.6]]},
            {name: 'Past three', notes: 'Then two, then three defenders inside.',
             moves: [['X2', [55, 16.4]], ['X3', [55, 23.6]]], throw: [[55, 26], [62.4, 20.4]]},
        ],
    },
    {
        key: 'herd-endzone-setup-and-endzone-play', field: {...FULL, view: 'endzone', force: 'down'},
        start: [
            ['o', 'H1', 72, 18.5], ['o', 'H2', 66, 26], ['o', 'H3', 68, 10], ['o', 'C1', 78, 12],
            ['o', 'C2', 80, 24], ['o', 'C3', 76, 30], ['o', 'C4', 82, 7],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Set up fast', notes: 'The disc is dropped near the endzone and the new offence sets up the endzone stack at once.',
             moves: [['C1', [86, 18.5]], ['C2', [90, 18.5]], ['C3', [94, 18.5]], ['C4', [98, 18.5]], ['H2', [73, 26]], ['H3', [70, 11]]]},
            {name: '"Spread"', notes: 'Then 4v4 from 10 m (aim: 4 out of 5) and 7v7 "Spread" reps: three handlers dominate at the front, four spread across the back, against a defence told to poach.',
             moves: [['C1', [97, 5]], ['C2', [97, 14]], ['C3', [97, 23]], ['C4', [97, 32]], ['H2', [74, 25]], ['H3', [74, 12]]],
             cuts: [['H1', [77, 18.5]]]},
        ],
    },
    {
        key: 'herd-retention-game', field: {...FULL, force: 'down'},
        start: [
            ['o', 'H1', 36, 18.5], ['o', 'H2', 32, 25], ['o', 'H3', 32, 11], ['o', 'C1', 46, 18.5],
            ['o', 'C2', 50, 18.5], ['o', 'C3', 54, 18.5], ['o', 'C4', 58, 18.5],
            ['d', 'H1', 37.9, 16.7], ['d', 'H2', 33.9, 26.8], ['d', 'H3', 33.8, 9.2], ['d', 'C1', 45.6, 21.1],
            ['d', 'C2', 49.6, 21.1], ['d', 'C3', 53.6, 21.1], ['d', 'C4', 57.6, 21.1],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Only to the free player', notes: 'O4 is covered; O6 is free. A throw to a covered player scores a point for the defence even if it is caught.',
             cuts: [['C1', [42, 27]], ['d:C1', [42.6, 25]], ['C3', [48, 11]], ['d:C3', [51, 13.6]]], throw: [48, 11]},
            {name: 'Keep it', notes: 'A goal without a turnover scores 2.'},
        ],
    },
    {
        key: 'herd-escape-game', field: {...FULL, force: 'down'},
        start: [
            ['text', 'Scouting card: poach', 47, 2.4],
            ['o', 'H1', 36, 18.5], ['o', 'H2', 32, 25], ['o', 'H3', 32, 11], ['o', 'C1', 46, 18.5],
            ['o', 'C2', 50, 18.5], ['o', 'C3', 54, 18.5], ['o', 'C4', 58, 18.5],
            ['d', 'H1', 37.9, 16.7], ['d', 'H2', 33.9, 26.8], ['d', 'H3', 33.8, 9.2], ['d', 'C1', 45.6, 21.1],
            ['d', 'C2', 49.6, 21.1], ['d', 'C3', 53.6, 21.1], ['d', 'C4', 57.6, 21.1],
            ['disc', 'H1'],
        ],
        stages: [
            {name: 'Their look', notes: 'The defence plays the looks from the scouting cards: poaches, junk, a zone. Here, a poach in the lane.',
             moves: [['d:C3', [42, 24]]]},
            {name: 'Escape it', notes: 'The offence escapes the look: the poached player is free. A score without a turnover counts double.',
             cuts: [['C3', [62, 22], [70, 24]]], throw: [70, 24]},
        ],
    },
    {
        key: 'herd-piggy-in-the-middle', field: {view: 'blank'},
        start: [
            ['o', 'T1', 50, 20], ['o', 'T2', 60, 20], ['d', 'M', 51.9, 18.4],
            ['disc', 'T1'],
        ],
        stages: [
            {name: 'Pass', notes: 'Two throwers 10 m apart, the marker between them.',
             throw: [59.4, 20.4], moves: [['M', [58.1, 18.4]]]},
            {name: 'Mark the catch', notes: 'The marker shuffles to mark each catch and tries to block. A block swaps the marker with the thrower.',
             throw: [50.6, 20.4], moves: [['M', [51.9, 18.4]]]},
        ],
    },
    {
        key: 'herd-four-person-break-force', field: {view: 'blank', force: 'down'},
        start: [
            ['o', 'T', 46, 20], ['d', 'M', 47.9, 18.2], ['o', 'R1', 59, 26], ['o', 'R2', 59, 14],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Choose the break', notes: 'Thrower, marker and two receivers, one on each side. The marker forces one way and the thrower chooses: here the break. Then break force elimination: marks lose a life for each break they give up.',
             cuts: [['R2', [57, 15]]], throw: [[50, 12], [57, 15]]},
        ],
    },
    {
        key: 'herd-three-person-break-force', field: {view: 'blank', force: 'down'},
        start: [
            ['o', 'T', 46, 20], ['d', 'M', 47.9, 18.2], ['o', 'R', 59, 20],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Break the mark', notes: 'The marker sets a one-way force; the thrower breaks it, around or inside, to the receiver 10-15 m away. 1s stall 4, 2s stall 7. Rotate after five throws.',
             cuts: [['R', [58, 15.5]]], throw: [[50, 12], [58, 15.5]]},
        ],
    },
    {
        key: 'herd-heads-on-drill', field: {view: 'blank'},
        start: [
            ['o', 'T', 46, 20], ['o', 'R1', 63, 20], ['o', 'R2', 65.6, 20], ['o', 'R3', 68.2, 20],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Heads-on', notes: 'Receivers sprint straight at the thrower and catch heads-on. Count clean catches and compare with week 1\'s test; then the square drill, catching on the move.',
             cuts: [['R1', [52, 20]]], throw: [52.6, 20]},
        ],
    },
    {
        key: 'herd-shuttle-throw', field: {view: 'blank'},
        start: [
            ['o', 'A1', 48, 20], ['o', 'A2', 45.4, 20], ['o', 'B1', 61, 20], ['o', 'B2', 63.6, 20],
            ['disc', 'A1'],
        ],
        stages: [
            {name: 'Throw and follow', notes: 'Throw to the front of the opposite line, then sprint to the back of that line.',
             throw: [60.4, 20], cuts: [['A1', [55, 23.5], [66.2, 22]]]},
            {name: 'Keep it moving', notes: 'And back the other way. Add a second disc when it flows.',
             throw: [46, 20], cuts: [['B1', [55, 16.5], [42.8, 18]]]},
        ],
    },
    {
        key: 'herd-star-drill', field: {view: 'blank'},
        start: [
            ['cone', '', 55, 14.5], ['cone', '', 60.2, 18.3], ['cone', '', 58.2, 24.4], ['cone', '', 51.8, 24.4], ['cone', '', 49.8, 18.3],
            ['o', 'P', 65, 20], ['d', 'D', 55, 20],
        ],
        stages: [
            {name: 'To the call', notes: 'A star of cones around the defender; the partner calls or points to a cone (with a tennis ball), and the defender reacts to it and back.',
             cuts: [['D', [57.8, 23.4]]]},
            {name: 'Back and again', notes: 'Back to the middle, ready for the next call. Then reactive marking: marks react to a point, a voice or a fake. (The plan gives this in outline; check the full version in its source.)',
             cuts: [['D', [55, 20]]]},
        ],
    },
    {
        key: 'herd-zig-zag-and-tunnel-drills', field: {view: 'blank'},
        start: [
            ['cone', '', 46, 23], ['cone', '', 50, 17], ['cone', '', 54, 23], ['cone', '', 58, 17], ['cone', '', 62, 23],
            ['o', 'C', 43, 23], ['d', 'D', 43, 19.8],
        ],
        stages: [
            {name: 'Zig-zag', notes: 'The defender stays with a cutter who changes direction at each cone.',
             sharp: true, cuts: [['C', [46, 23], [50, 17], [54, 23], [58, 17], [62, 23]],
                                 ['D', [46.6, 20.2], [50.4, 14.4], [54.6, 20.2], [58.4, 14.4], [62.6, 20.2]]]},
            {name: 'Then the tunnel', notes: 'Then the tunnel: keep position on a cutter running a narrow lane. Then Blocks Only, 5v5, where any touch by the defence counts. (The plan gives this in outline; check the full version in its source.)'},
        ],
    },
    {
        key: 'herd-chop-stop-progression', field: {view: 'blank'},
        start: [
            ['cone', '', 45, 14], ['cone', '', 55, 14], ['cone', '', 45, 20], ['cone', '', 55, 20], ['cone', '', 45, 26], ['cone', '', 55, 26],
            ['text', '10 m', 50, 11.6],
            ['o', 'P1', 43.4, 14], ['o', 'P2', 43.4, 20], ['o', 'P3', 43.4, 26],
        ],
        stages: [
            {name: 'Chop stop', notes: 'Walk, jog, then sprint into a chop stop and plant at the cone, without a hard plant on one leg.',
             cuts: [['P1', [54, 14]], ['P2', [54, 20]], ['P3', [54, 26]]]},
            {name: 'Then lateral', notes: 'Then the hockey stop, then a 5-10 lateral.',
             sharp: true, cuts: [['P2', [54, 23], [54, 17]]]},
        ],
    },
    {
        key: 'herd-buffering', field: {view: 'blank'},
        areas: [[45, 15, 22, 10, LANE]],
        start: [
            ['text', '10 m lane', 56, 13.4],
            ['o', 'C', 47, 21], ['d', 'D', 49.4, 19],
        ],
        stages: [
            {name: 'Keep the string', notes: 'The cutter jogs, then runs at full pace through the lane; the defender keeps the "string from belly button to belly button" between them. Then the diamond drill. (The plan gives this in outline; check the full version in its source.)',
             cuts: [['C', [52, 17], [57, 23], [63, 17]], ['D', [54.4, 15.6], [59, 21], [65, 16.6]]]},
        ],
    },
    {
        key: 'herd-updog', field: {view: 'blank'},
        start: [
            ['text', 'Offence: catch 1. Defence: block 1, catch 2.', 55, 28.4],
            ['o', 'T', 46, 22], ['o', 'A', 52, 16], ['d', 'D', 54, 17.6],
            ['o', 'A2', 47, 12], ['o', 'A3', 44.4, 12], ['d', 'D2', 47, 15.4], ['d', 'D3', 44.4, 15.4],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Up it goes', notes: 'A thrower puts up a high disc; one attacker and one defender contest it. Teams take turns on offence and defence.',
             cuts: [['A', [60, 14]], ['D', [61, 16.4]]], throw: [[53, 12.5], [60, 14]]},
        ],
    },
    {
        key: 'herd-first-to-disc', field: {view: 'blank'},
        start: [
            ['text', 'Coach', 46, 17.4],
            ['o', 'P1', 47.4, 22.6], ['d', 'P2', 47.4, 25.2],
            ['disc', '', 46, 20],
        ],
        stages: [
            {name: 'The race', notes: 'Two players start side by side next to the coach. The coach throws into space; both chase. The first to catch scores for their side; the other tries to block.',
             cuts: [['P1', [62, 15]], ['P2', [63.4, 17]]], throw: [[54, 12], [62, 15]]},
        ],
    },
    {
        key: 'herd-finding-dump-spaces', field: {view: 'blank', force: 'down'},
        start: [
            ['o', 'T', 54, 20], ['d', 'M', 55.9, 18.2], ['o', 'R', 58, 25], ['d', 'R', 59.8, 26.8],
            ['disc', 'T'],
        ],
        stages: [
            {name: 'Set up the dump', notes: 'The marker picks a force at the check; the dump has 3 seconds to set up behind the disc on the open side.',
             cuts: [['R', [52, 25], [49.5, 23.5]], ['d:R', [51.4, 26.4]]], throw: [49.5, 23.5]},
            {name: 'Play it out', notes: 'Play the reset out; rotate.'},
        ],
    },
];
