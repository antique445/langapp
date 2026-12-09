/**
 * Jednoduché preklady textov rozhrania.
 *
 * Texty sú v src/i18n/<jazyk>.json. Nový jazyk rozhrania = nový JSON súbor
 * s rovnakými kľúčmi, pridaný do `messages` nižšie.
 */
import sk from '../i18n/sk.json';

export type Messages = Record<string, string>;

const messages: Record<string, Messages> = { sk };

let locale = 'sk';

export function setLocale(code: string): void {
	if (!(code in messages)) throw new Error(`Neznámy jazyk rozhrania: ${code}`);
	locale = code;
}

/** Vráti preložený text; {premenné} v texte nahradí hodnotami z `params`. */
export function t(key: string, params: Record<string, string | number> = {}): string {
	const text = messages[locale][key] ?? key; // chýbajúci kľúč je vidno priamo v UI
	return text.replace(/\{(\w+)\}/g, (match, name: string) =>
		name in params ? String(params[name]) : match
	);
}
