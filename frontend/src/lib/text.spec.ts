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
