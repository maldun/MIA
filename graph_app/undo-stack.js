// Undo and redo over the states of one editing session (N-5, G-V4.EDIT, REQ-GA-063): pure and immutable; nothing is stored or recorded.
// A state is whatever the editor pushes (its working copy with the entries).

export const start = (present) => ({ past: [], present, future: [] });
/** a new state; what could be redone is dropped (REQ-GA-063) */
export const push = (h, present) => ({ past: [...h.past, h.present], present, future: [] });
export const undo = (h) => (h.past.length ? { past: h.past.slice(0, -1), present: h.past.at(-1), future: [h.present, ...h.future] } : h);
export const redo = (h) => (h.future.length ? { past: [...h.past, h.present], present: h.future[0], future: h.future.slice(1) } : h);
export const canUndo = (h) => h.past.length > 0;
export const canRedo = (h) => h.future.length > 0;
