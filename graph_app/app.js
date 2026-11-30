// The page entry of the graph app (N-5, G-V4.VIEW and G-V4.EDIT, page-interface-note.md section 1): the viewer on IF-104 of this backend,
// with the editor and the replay part (G-V4.REPLAY) added to it.
import { createViewer } from './viewer.js';
import { createEditor } from './editor.js';
import { createReplay } from './replay.js';
import { httpApi } from './api.js';
import { visDrawing } from './drawing.js';
import { pageStorage } from './settings.js';
import { followTheme } from './theme.js';

followTheme(globalThis, document.documentElement);     // before the first drawing reads the tokens (A-176)

const api = httpApi((url, init) => fetch(url, { credentials: 'same-origin', ...init }));
const viewer = createViewer({
  document,
  root: document.getElementById('app'),
  api,
  storage: pageStorage(globalThis),
  makeDrawing: (container) => visDrawing(container, globalThis.vis),
});
const editor = createEditor({ document, viewer, api });
// the browser checks' read-only view of the editing session (G-V4.EDIT page-interface-note.md section 3)
globalThis.graphEditTest = { working: () => editor.state().working, entries: () => editor.state().entries };
const replay = createReplay({ document, viewer, api });
// the browser checks' read-only view of the replay part (G-V4.REPLAY page-interface-note.md section 3)
globalThis.graphReplayTest = { state: () => replay.state(), marks: () => replay.marks(), markColours: () => globalThis.graphViewTest?.markColours() };
viewer.start();
