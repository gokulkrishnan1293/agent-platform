import { isBlobRef, type JsonSchema, unwrapNullable } from './jsonSchema';

export type FieldKind = 'string' | 'integer' | 'number' | 'boolean' | 'enum' | 'blob' | 'json';

export type FormField = {
  name: string;
  label: string;
  kind: FieldKind;
  required: boolean;
  description?: string;
  options?: string[];
  minimum?: number;
};

function kindOf(schema: JsonSchema): FieldKind {
  if (isBlobRef(schema)) return 'blob';
  if (schema.enum?.every((value) => typeof value === 'string')) return 'enum';
  const type = schema.type;
  if (type === 'string' || type === 'integer' || type === 'number' || type === 'boolean') return type;
  return 'json';
}

/** One field per top-level property of a tool's input schema, required ones first. */
export function formFields(root: JsonSchema): FormField[] {
  const required = new Set(root.required ?? []);
  const fields = Object.entries(root.properties ?? {}).map(([name, property]): FormField => {
    const [schema] = unwrapNullable(property, root);
    return {
      name,
      label: name,
      kind: kindOf(schema),
      required: required.has(name),
      description: schema.description,
      options: schema.enum as string[] | undefined,
      minimum: schema.minimum,
    };
  });
  return fields.sort((a, b) => Number(b.required) - Number(a.required));
}
