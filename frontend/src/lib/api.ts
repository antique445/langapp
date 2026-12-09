/**
 * Volania backendu (FastAPI).
 *
 * Počas vývoja ide /api cez proxy vo vite.config.ts. V produkcii sa adresa
 * backendu nastaví premennou VITE_API_URL (napr. https://linguara-api.onrender.com).
 * Prihlásenie drží backend v HttpOnly cookie, preto posielame `credentials: 'include'`.
 */
const BASE_URL = (import.meta.env.VITE_API_URL ?? '') + '/api';

export interface Level {
	id: string;
	name: string;
}

export interface Language {
	code: string;
	name: string;
	native_name: string;
	level_system: string;
	levels: Level[];
}

export interface User {
	username: string;
	display_name: string;
	ui_locale: string;
}

/** Chyba z API so stavovým kódom (napr. 401 = neprihlásený). */
export class ApiError extends Error {
	constructor(
		public status: number,
		message: string
	) {
		super(message);
	}
}

async function request<T>(method: string, path: string, body?: unknown): Promise<T> {
	const response = await fetch(BASE_URL + path, {
		method,
		credentials: 'include',
		headers: body === undefined ? undefined : { 'Content-Type': 'application/json' },
		body: body === undefined ? undefined : JSON.stringify(body)
	});
	if (!response.ok)
		throw new ApiError(response.status, `API ${method} ${path}: ${response.status}`);
	if (response.status === 204) return undefined as T;
	return response.json() as Promise<T>;
}

export const api = {
	health: () => request<{ status: string }>('GET', '/health'),
	languages: () => request<Language[]>('GET', '/languages'),
	me: () => request<User>('GET', '/auth/me'),
	login: (username: string, password: string) =>
		request<User>('POST', '/auth/login', { username, password }),
	logout: () => request<void>('POST', '/auth/logout')
};
