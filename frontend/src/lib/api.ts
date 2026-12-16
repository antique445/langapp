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
	speech_locale: string | null;
	/** Píšu sa slová oddelene medzerami? (japončina nie) */
	word_spacing: boolean;
	/** Slovíčka sa píšu ťahmi znakov, alebo na klávesnici. */
	writing: 'strokes' | 'typing';
	/** Znaky navyše pri písaní na klávesnici (á, ñ, ¿…). */
	keyboard: string[];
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

// --- Obsah a opakovanie ------------------------------------------------------

export type Skill = 'reading' | 'writing' | 'listening' | 'speaking';

export interface Example {
	text: string;
	reading: string;
	meaning: string;
}

export interface Item {
	key: string;
	text: string;
	reading: string;
	/** Druh obsahu: znaky, slová, vety, kanji alebo vety textu (určuje typ cvičení). */
	kind: 'characters' | 'words' | 'sentences' | 'kanji' | 'texts';
	/** Význam (pri slovíčkach a vetách); pri znakoch kany chýba. */
	meaning: string | null;
	/** Bežný zápis s kanji, ak existuje. */
	kanji: string | null;
	/** Slovo zapísané kanji: jeho čítanie kanou (山 → やま). */
	kana: string | null;
	/** Kanji: čínske čítania (katakanou). */
	onyomi: string[];
	/** Kanji: japonské čítania (hiraganou, okurigana v zátvorke). */
	kunyomi: string[];
	note: string | null;
	examples: Example[];
	skills: Skill[];
	/** Ťahy samostatného znaku (pre animáciu). */
	strokes: string[];
	/** Ťahy po znakoch na písanie celej položky. */
	char_strokes: string[][];
}

export interface Group {
	id: string;
	title: string;
	note: string | null;
	/** Gramatický vzor, napr. „A は B です“. */
	pattern: string | null;
	/** Vysvetlenie gramatiky; odseky oddelené prázdnym riadkom. */
	explanation: string | null;
	/** Texty: nové slová, ktoré ešte neboli v slovíčkach. */
	glossary: Example[];
	/** Texty: otázky na porozumenie. */
	questions: Question[];
	/** Text na počúvanie: najprv len zvuk a otázky, text až potom. */
	listening: boolean;
	items: Item[];
}

export interface Question {
	question: string;
	options: string[];
	answer: string;
}

export interface GroupSummary {
	id: string;
	title: string;
	preview: string;
	item_count: number;
	learned: boolean;
}

export interface DeckSummary {
	id: string;
	title: string;
	description: string;
	level: string | null;
	groups: GroupSummary[];
}

export interface ReviewSummary {
	due: number;
	total: number;
	next_due: string | null;
}

export interface DueCard {
	card_id: number;
	skill: Skill;
	item: Item;
	distractors: Item[];
}

/** Hodnotenie pre FSRS: 1 znovu, 2 ťažké, 3 dobré, 4 ľahké. */
export type Rating = 1 | 2 | 3 | 4;

export const learningApi = {
	decks: (lang: string) => request<DeckSummary[]>('GET', `/languages/${lang}/decks`),
	group: (lang: string, deck: string, group: string) =>
		request<Group>('GET', `/languages/${lang}/decks/${deck}/groups/${group}`),
	learn: (lang: string, deck: string, group: string) =>
		request<{ created: number }>('POST', `/languages/${lang}/decks/${deck}/groups/${group}/learn`),
	summary: (lang: string) => request<ReviewSummary>('GET', `/reviews/summary?language=${lang}`),
	due: (lang: string, limit = 20) =>
		request<DueCard[]>('GET', `/reviews/due?language=${lang}&limit=${limit}`),
	/** Náhodné naučené vety na hovorenie (povedz vetu podľa prekladu). */
	speaking: (lang: string, count = 10) =>
		request<Item[]>('GET', `/languages/${lang}/speaking?count=${count}`),
	review: (cardId: number, rating: Rating, durationMs?: number) =>
		request<{ due: string }>('POST', `/reviews/${cardId}`, {
			rating,
			duration_ms: durationMs
		})
};

// --- Pokrok -----------------------------------------------------------------

export interface DeckProgress {
	id: string;
	title: string;
	learned: number;
	total: number;
}

export interface DayStats {
	/** Miestny dátum vo formáte YYYY-MM-DD. */
	date: string;
	reviews: number;
	correct: number;
}

export interface Progress {
	learned_items: number;
	total_items: number;
	due_now: number;
	reviews_30d: number;
	success_rate_30d: number | null;
	decks: DeckProgress[];
	daily: DayStats[];
}

export const progressApi = {
	/** Posun časovej zóny posielame, aby sa opakovania zaradili do miestnych dní. */
	get: (lang: string) =>
		request<Progress>(
			'GET',
			`/progress?language=${lang}&tz_offset=${new Date().getTimezoneOffset()}`
		)
};

// --- Hovorenie ----------------------------------------------------------------

export interface WordScore {
	word: string;
	accuracy: number | null;
	/** None, Omission (vynechané), Insertion (navyše), Mispronunciation (zle vyslovené). */
	error: string;
}

/** Výsledok hodnotenia výslovnosti (skóre 0–100). */
export interface Assessment {
	recognized: boolean;
	/** Čo rozpoznávanie reči naozaj počulo. */
	text: string;
	score: number | null;
	accuracy: number | null;
	fluency: number | null;
	completeness: number | null;
	words: WordScore[];
}

export const speechApi = {
	status: () => request<{ pronunciation: boolean }>('GET', '/speech/status'),
	/** Pošle nahrávku (WAV) na ohodnotenie voči položke `key`. */
	assess: async (language: string, key: string, wav: Blob): Promise<Assessment> => {
		const query = new URLSearchParams({ language, key });
		const path = `/speech/assess?${query}`;
		const response = await fetch(`${BASE_URL}${path}`, {
			method: 'POST',
			credentials: 'include',
			headers: { 'Content-Type': 'audio/wav' },
			body: wav
		});
		if (!response.ok) throw new ApiError(response.status, `API POST ${path}: ${response.status}`);
		return response.json() as Promise<Assessment>;
	}
};
