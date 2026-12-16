import type { Item } from './api.ts';

/**
 * Text položky na zobrazenie a prečítanie nahlas.
 * Vo vetách oddeľujú medzery dieliky na skladanie. Japončina sa píše bez medzier
 * (`spaced` = false), jazyky v latinke (`spaced` = true) s jednou medzerou medzi slovami.
 */
export function displayText(item: Pick<Item, 'kind' | 'text'>, spaced = false): string {
	return item.kind === 'sentences' || item.kind === 'texts'
		? sentenceTiles(item.text).join(spaced ? ' ' : '')
		: item.text;
}

/** Dieliky vety v správnom poradí. */
export function sentenceTiles(text: string): string[] {
	return text.split(/\s+/).filter((tile) => tile !== '');
}

/**
 * Čo sa má vysloviť pri položke. Samostatné kanji má viac čítaní,
 * preto zaznie prvé príkladové slovo (山 → やま).
 */
export function spokenText(item: Pick<Item, 'kind' | 'text' | 'examples'>, spaced = false): string {
	if (item.kind === 'kanji' && item.examples.length) return item.examples[0].text;
	return displayText(item, spaced);
}
