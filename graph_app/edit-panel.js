// The form part of the editor's side panel (N-5, G-V4.EDIT T-05, page-interface-note.md section 3): the form of the selected step or connection,
// built only from the profile of the kinds answer and the list answers (HR-001, REQ-GA-072 to 077). It names no kind, type or field; the checks
// are edit-model.js's. Every value goes in through `.value` or as text, never as markup. Round 05's module (prototype/g-v4 4e9b9777),
// rewritten test-first.
import { fieldText, fieldValue, groupProblem, otherFields, withOtherFields, choiceOptions } from './edit-model.js';

/** an option of a select; its value is set as the property, which the browser reflects into the attribute */
export function option(el, value, text) {
  const o = el('option', {}, text);
  o.value = value;
  return o;
}

/** a field of the profile as an input (text, number), a select (choice) or a textarea (json), inside a label with the field's label */
export function fieldControl(el, field, text, attrs, lists) {
  const tag = field.input === 'json' ? 'textarea' : field.input === 'choice' ? 'select' : 'input';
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
