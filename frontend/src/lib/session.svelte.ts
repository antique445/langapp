/**
 * Stav prihlásenia zdieľaný celou aplikáciou.
 *
 * `session.user` je null, kým nie je nikto prihlásený; `session.ready` hovorí,
 * či už prebehlo prvé overenie u backendu.
 */
import { api, ApiError, type User } from './api.ts';

export const session = $state<{ user: User | null; ready: boolean }>({ user: null, ready: false });

/** Zistí u backendu, kto je prihlásený (podľa cookie). */
export async function loadSession(): Promise<void> {
	try {
		session.user = await api.me();
	} catch (error) {
		if (!(error instanceof ApiError && error.status === 401)) throw error;
		session.user = null;
	} finally {
		session.ready = true;
	}
}

export async function login(username: string, password: string): Promise<void> {
	session.user = await api.login(username, password);
}

export async function logout(): Promise<void> {
	await api.logout();
	session.user = null;
}
