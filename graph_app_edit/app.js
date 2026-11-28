// PROTOTYPE round 05 CP24 (G-V4.EDIT, D-609): VIEW's page (graph_app/app.js) with the editor in one of two layouts; `?layout=A` or `?layout=B`
// chooses the first one, the switch in the actions row changes it and writes it back into the address.
import { createViewer } from './viewer.js';
import { createEditor } from './editor.js';
import { editApi } from './api.js';
import { visDrawing } from './drawing.js';
import { pageStorage } from './settings.js';
import { followTheme } from './theme.js';

followTheme(globalThis, document.documentElement);

const api = editApi((url, init) => fetch(url, { credentials: 'same-origin', ...init }));
const viewer = createViewer({
  document,
  root: document.getElementById('app'),
  api,
  storage: pageStorage(globalThis),
  makeDrawing: (container) => visDrawing(container, globalThis.vis),
});
const params = new URLSearchParams(location.search);
const editor = createEditor({
  document, viewer, api,
  layout: (params.get('layout') ?? 'A').toUpperCase(),
  onLayout: (name) => { params.set('layout', name); history.replaceState(null, '', `${location.pathname}?${params}`); },
});
globalThis.mia = { viewer, editor };      // for the browser check
viewer.start().then(() => editor.start());
