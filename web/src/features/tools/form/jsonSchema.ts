/** The subset of JSON Schema the Try it form reads (pydantic's output for tool inputs). */
export type JsonSchema = {
  type?: string | string[];
  title?: string;
  description?: string;
  default?: unknown;
  enum?: unknown[];
  minimum?: number;
  maximum?: number;
  properties?: Record<string, JsonSchema>;
  required?: string[];
  items?: JsonSchema;
  anyOf?: JsonSchema[];
  $ref?: string;
  $defs?: Record<string, JsonSchema>;
};

/** Follow a local `#/$defs/<name>` reference, keeping the referring schema's own keys (description…). */
export function resolve(schema: JsonSchema, root: JsonSchema): JsonSchema {
  if (!schema.$ref) return schema;
  const name = schema.$ref.replace('#/$defs/', '');
  const rest = { ...schema };
  delete rest.$ref;
  return { ...resolve(root.$defs?.[name] ?? {}, root), ...rest };
}

/** `anyOf: [X, {type: null}]` is pydantic's `X | None`: X, and whether null is allowed. */
export function unwrapNullable(schema: JsonSchema, root: JsonSchema): [JsonSchema, boolean] {
  const options = schema.anyOf?.map((option) => resolve(option, root));
  if (!options) return [resolve(schema, root), false];
  const present = options.filter((option) => option.type !== 'null');
  const rest = { ...schema };
  delete rest.anyOf;
  return [
    { ...(present.length === 1 ? present[0] : { anyOf: present }), ...rest },
    present.length < options.length,
  ];
}

/** An object with required `blob_id` and `sha256`: a reference to an uploaded file. */
export function isBlobRef(schema: JsonSchema): boolean {
  const required = schema.required ?? [];
  return schema.type === 'object' && required.includes('blob_id') && required.includes('sha256');
}
