// the film's plan: when each scene starts, all taken from the recording
const T = { open: 5.3, story: cue(1), dark: cue(3) - 0.35, ask: cue(5, "طب") - 0.35, books: cue(6) - 0.6, def: cue(8) - 0.45, end: cue(40) - 0.95, next: cue(43) - 0.75, bye: cue(44) - 0.55, go: end(44) - 0.05, off: end(44) + 1.05 };
const CARDS = [[10, "1", "Four Words"], [15, "2", "Leader or Manager?"], [21, "3", "Title or Trust?"], [27, "4", "Where Does Power", "Come From?"], [33, "5", "Use It Tomorrow"], [37, "", "Summary"]].map(([n, k, ...w]) => ({ n, k, w, a: end(n - 1) + 0.6, b: cue(n) - 0.45 }));
T.logo = T.off + 2.2; const WIPES = [T.ask, T.books, T.def, ...CARDS.flatMap((c) => [c.a, c.b]), T.end, T.next];
