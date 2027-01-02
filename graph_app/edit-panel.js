// The form part of the editor's side panel (N-5, G-V4.EDIT T-05, page-interface-note.md section 3): the form of the selected step or connection,
// built only from the profile of the kinds answer and the list answers (HR-001, REQ-GA-072 to 077). It names no kind, type or field; the checks
// are edit-model.js's. Every value goes in through `.value` or as text, never as markup. Round 05's module (prototype/g-v4 4e9b9777),
// rewritten test-first.
import { fieldText, fieldValue, groupProblem, otherFields, withOtherFields, choiceOptions } from './edit-model.js';

/** a broken rule in words: its name, its text and the parts it names */
export const ruleText = (r) => `${r.rule}: ${r.text} (${(r.parts ?? []).join(', ')})`;

/** an option of a select; its value is set as the property, which the browser reflects into the attribute */
export function option(el, value, text) {
  const o = el('option', {}, text);
  o.value = value;
  return o;
}

/** a field of the profile as an input (text, number), a select (choice) or a textarea (json, or a text field marked `multiline`, D-659),
 *  inside a label with the field's label */
export function fieldControl(el, field, text, attrs, lists) {
  const tag = field.input === 'json' || field.multiline ? 'textarea' : field.input === 'choice' ? 'select' : 'input';
  const input = el(tag, attrs);
  if (tag === 'input') input.setAttribute('type', 'text');
  if (tag === 'select') input.append(...choiceOptions(field, lists, text).map((o) => option(el, o.value, o.text)));
  input.value = text;
  return { input, label: el('label', {}, `${field.label ?? field.name} `, input) };
}

/**
 * The elements of the form of one step or connection: a heading, one field per field of the profile (a step: its type's fields), for a step the
 * other-fields text, the place of the `need_one_of` message, and Remove. A value that does not fit is named beside its field and `apply` is not
 * called (REQ-GA-074); otherwise `apply(data)` gets the new content.
 */
export function itemForm(el, { what, item, profile, lists, apply, remove }) {
  const data = item.data ?? {};
  const nodeType = what === 'step' ? (profile.node_types ?? []).find((t) => t.type === data.type) : null;
  const fields = what === 'step' ? nodeType?.fields ?? [] : profile.connection_fields ?? [];
  const errorOf = (name) => el('span', { 'data-form-error': name, class: 'form-error', role: 'alert' });
  const groupError = errorOf('need_one_of');
  const rows = fields.map((field) => {
    const { input, label } = fieldControl(el, field, fieldText(field, data), { 'data-form-field': field.name }, lists);
    const error = errorOf(field.name);
    input.addEventListener('change', () => {
      const typed = fieldValue(field, data, String(input.value));
      const group = typed.error ? null : groupProblem(nodeType, typed.data, field.name);
      error.textContent = typed.error ?? '';
      groupError.textContent = group ?? '';
      if (!typed.error && !group) apply(typed.data);
    });
    return el('div', { class: 'form-field' }, label, error);
  });
  if (what === 'step') rows.push(otherFieldsRow(el, fields, data, apply, errorOf('other')));
  const removeButton = el('button', { type: 'button' }, `Remove ${what}`);
  removeButton.addEventListener('click', remove);
  return [el('h3', {}, `${what} ${item.id}`), ...rows, groupError, removeButton];
}

/** the keys no field names as one JSON text; typed back, the form's fields are kept, so changing `type` there switches the form (D-662) */
function otherFieldsRow(el, fields, data, apply, error) {
  const text = el('textarea', { 'data-other-fields': '' });
  text.value = JSON.stringify(otherFields(fields, data));
  text.addEventListener('change', () => {
    const typed = withOtherFields(fields, data, String(text.value));
    error.textContent = typed.error ?? '';
    if (!typed.error) apply(typed.data);
  });
  return el('div', { class: 'form-field other-fields' }, el('label', {}, 'other fields (JSON) ', text), error);
}

/**
 * The header part of a graph whose step types come from its header (G-V4.CONTEXT, A-230 note "Header part"): the header as JSON text with
 * the place of its message (REQ-GA-049, 050), and the copy of categories and relations from another graph of `sources` (REQ-GA-051).
 * `setText(text)` gets the typed header text, `copy(from, categories, relations)` the chosen graph and the typed IDs and names.
 */
export function headerPart(el, { sources, setText, copy }) {
  const text = el('textarea', { 'data-header-text': '', rows: '8' });
  const error = el('span', { 'data-header-error': '', class: 'form-error', role: 'alert' });
  const from = el('select', { 'data-copy-from': '' });
  from.append(option(el, '', ''), ...sources.map((id) => option(el, id, id)));
  const categories = el('input', { type: 'text', 'data-copy-categories': '', placeholder: 'IDs or names, separated by commas' });
  const relations = el('input', { type: 'text', 'data-copy-relations': '', placeholder: 'names, separated by commas' });
  const add = el('button', { id: 'copy-add', type: 'button' }, 'Copy');
  const message = el('p', { 'data-copy-message': '', role: 'status' });
  const words = (input) => String(input.value).split(',').map((w) => w.trim()).filter(Boolean);
  text.addEventListener('change', () => setText(String(text.value)));
  add.addEventListener('click', () => { if (from.value) copy(from.value, words(categories), words(relations)); });
  const part = el('section', { 'data-part': 'header', class: 'edit-part header' }, el('h3', {}, 'Header'),
    el('div', { class: 'form-field' }, el('label', {}, 'categories, relations, budget (JSON) ', text), error),
    el('h4', {}, 'Copy from another graph'), el('label', {}, 'graph ', from), el('label', {}, 'categories ', categories),
    el('label', {}, 'relations ', relations), add, message);
  return { part, text, error, message };
}
