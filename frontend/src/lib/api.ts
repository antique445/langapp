/**
 * Volania backendu (FastAPI).
 *
 * Počas vývoja ide /api cez proxy vo vite.config.ts. V produkcii sa adresa
 * backendu nastaví premennou VITE_API_URL (napr. https://linguara-api.onrender.com).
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

async function get<T>(path: string): Promise<T> {
	const response = await fetch(BASE_URL + path, { credentials: 'include' });
	if (!response.ok) throw new Error(`API ${path}: ${response.status}`);
	return response.json() as Promise<T>;
}

export const api = {
	health: () => get<{ status: string }>('/health'),
	languages: () => get<Language[]>('/languages')
};
