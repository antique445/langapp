import { describe, expect, it } from 'vitest';
import { displayText, sentenceTiles } from './text';

describe('displayText', () => {
	it('vetu zobrazí bez medzier', () => {
		expect(displayText({ kind: 'sentences', text: 'はい、 そう です' })).toBe('はい、そうです');
	});

	it('slová a znaky nemení', () => {
		expect(displayText({ kind: 'words', text: 'おはよう ございます' })).toBe('おはよう ございます');
	});
});

describe('sentenceTiles', () => {
	it('rozdelí vetu na dieliky', () => {
		expect(sentenceTiles('わたし は  がくせい です')).toEqual(['わたし', 'は', 'がくせい', 'です']);
	});
});

describe('displayText s medzerami', () => {
	it('vetu v latinke zobrazí s medzerami medzi slovami', () => {
		expect(displayText({ kind: 'sentences', text: 'Yo  soy estudiante.' }, true)).toBe(
			'Yo soy estudiante.'
		);
	});
});
