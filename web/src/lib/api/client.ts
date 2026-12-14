// The one HTTP client. Every feature's api.ts calls through here.
const BASE = '/api';

/** A failed call. `code` and `details` come from the API's error shape when it sent one (docs/12-api.md). */
export class ApiError extends Error {
  constructor(
    readonly status: number,
    message: string,
    readonly code?: string,
    readonly details?: unknown,
  ) {
    super(message);
  }
}

type Options = { acceptStatus?: number[] };
type ErrorBody = { error?: { code?: string; message?: string; details?: unknown } };

async function request<T>(method: string, path: string, init: RequestInit, acceptStatus: number[] = []) {
  const response = await fetch(`${BASE}${path}`, {
    ...init,
    method,
    headers: { Accept: 'application/json', ...init.headers },
  });
  if (!response.ok && !acceptStatus.includes(response.status)) {
    const body = (await response.json().catch(() => ({}))) as ErrorBody;
    const message = body.error?.message ?? `${method} ${path} failed with ${response.status}`;
    throw new ApiError(response.status, message, body.error?.code, body.error?.details);
  }
  if (response.status === 204) return undefined as T;
  return (await response.json()) as T;
}

/** GET a JSON body. Statuses in `acceptStatus` return their body instead of throwing (e.g. 503 from /health). */
export function apiGet<T>(path: string, { acceptStatus = [] }: Options = {}): Promise<T> {
  return request<T>('GET', path, {}, acceptStatus);
}

/** POST a JSON body. */
export function apiPost<T>(path: string, body: unknown): Promise<T> {
  const headers = { 'Content-Type': 'application/json' };
  return request<T>('POST', path, { body: JSON.stringify(body), headers });
}

/** PUT a JSON body. */
export function apiPut<T>(path: string, body: unknown): Promise<T> {
  const headers = { 'Content-Type': 'application/json' };
  return request<T>('PUT', path, { body: JSON.stringify(body), headers });
}

/** POST a file as multipart form data, field `file`. */
export function apiUpload<T>(path: string, file: File): Promise<T> {
  const form = new FormData();
  form.append('file', file);
  return request<T>('POST', path, { body: form });
}

/** PATCH a JSON body. */
export function apiPatch<T>(path: string, body: unknown): Promise<T> {
  const headers = { 'Content-Type': 'application/json' };
  return request<T>('PATCH', path, { body: JSON.stringify(body), headers });
}

export const apiDelete = (path: string) => request<unknown>('DELETE', path, {});
