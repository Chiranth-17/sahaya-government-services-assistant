const TOKEN_KEY = 'sahaya.session';
export const getToken = () => sessionStorage.getItem(TOKEN_KEY);
export const setToken = (value: string | null) =>
  value ? sessionStorage.setItem(TOKEN_KEY, value) : sessionStorage.removeItem(TOKEN_KEY);

export class ApiError extends Error {
  constructor(
    public status: number,
    public code: string,
    message: string,
  ) {
    super(message);
  }
}

export async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers);
  const token = getToken();
  if (token) headers.set('X-Session-ID', token);
  if (init.body && !(init.body instanceof FormData))
    headers.set('Content-Type', 'application/json');
  let response: Response;
  try {
    response = await fetch(`/api${path}`, { ...init, headers, cache: 'no-store' });
  } catch {
    throw new ApiError(
      0,
      'OFFLINE',
      'Cannot reach the service. Check your connection and that the backend is running, then try again.',
    );
  }
  if (!response.ok) {
    const data = await response.json().catch(() => null);
    throw new ApiError(
      response.status,
      data?.error?.code ?? 'REQUEST_FAILED',
      data?.error?.message ??
        `The request could not be completed (${response.status}). Please try again.`,
    );
  }
  return response.json() as Promise<T>;
}

export async function download(path: string, filename: string) {
  const response = await fetch(`/api${path}`, {
    headers: { 'X-Session-ID': getToken() ?? '' },
    cache: 'no-store',
  });
  if (!response.ok) {
    const data = await response.json().catch(() => null);
    throw new Error(
      data?.error?.message ?? 'The download is not available. Complete your review first.',
    );
  }
  const url = URL.createObjectURL(await response.blob());
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
