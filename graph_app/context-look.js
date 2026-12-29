// The page-side look of a context graph's categories (N-5, G-V4.CONTEXT T-06, REQ-GA-052, 053; A-230 note, section "Page interface").
// A shape vis-network draws with the label inside and a design token as colour (the border of the step and of its legend swatch, so the
// text keeps the contrast of every step); a category the table does not list gets the default (D-639). The tokens follow light and dark.
export const LOOK = {
  categories: {
    claim: { shape: 'box', color: '--accent-text' },
    source: { shape: 'database', color: '--ok' },
    topic: { shape: 'ellipse', color: '--warn' },
  },
  default: { shape: 'box', color: '--text-muted' },
};
