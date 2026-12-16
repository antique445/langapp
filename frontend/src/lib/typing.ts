/**
 * Kontrola slova napísaného na klávesnici (jazyky v latinke).
 *
 * - exact:   zhoda (na veľkých písmenách, medzerách a interpunkcii nezáleží),
 * - accents: líši sa len diakritikou (á → a, ñ → n): ráta sa ako 1 chyba,
 * - wrong:   iné slovo.
 */
export type TypedResult = 'exact' | 'accents' | 'wrong';

/** Malé písmená, jedna medzera medzi slovami, bez interpunkcie na okrajoch. */
export function normalizeTyped(text: string): string {
	return text
		.normalize('NFC')
		.toLocaleLowerCase()
		.replace(/[.,;:!?¡¿"'«»()]/g, ' ')
		.replace(/\s+/g, ' ')
		.trim();
}

/** Text bez diakritiky (rozloží znaky a zahodí znamienka). */
export function stripAccents(text: string): string {
	return text.normalize('NFD').replace(/\p{M}/gu, '').normalize('NFC');
}

export function compareTyped(input: string, answer: string): TypedResult {
	const typed = normalizeTyped(input);
	const expected = normalizeTyped(answer);
	if (typed === expected) return 'exact';
	if (typed !== '' && stripAccents(typed) === stripAccents(expected)) return 'accents';
	return 'wrong';
}

/** Počet chýb pre hodnotenie písania (0 = dobre, 1–2 = ťažké, viac = znovu). */
export function typedMistakes(result: TypedResult): number {
	return result === 'exact' ? 0 : result === 'accents' ? 1 : 3;
}
