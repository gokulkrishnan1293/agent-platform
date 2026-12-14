// The one HTTP client. Every feature's api.ts calls through here.
const BASE = '/api';

export class ApiError extends Error {
  constructor(
    readonly status: number,
    message: string,
  ) {
    super(message);
  }
}

type Options = { acceptStatus?: number[] };

/** GET a JSON body. Statuses in `acceptStatus` return their body instead of throwing (e.g. 503 from /health). */
export async function apiGet<T>(path: string, { acceptStatus = [] }: Options = {}): Promise<T> {
  const response = await fetch(`${BASE}${path}`, { headers: { Accept: 'application/json' } });
  if (!response.ok && !acceptStatus.includes(response.status)) {
    throw new ApiError(response.status, `GET ${path} failed with ${response.status}`);
  }
  return (await response.json()) as T;
}
