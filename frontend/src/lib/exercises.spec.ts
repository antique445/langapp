import { describe, expect, it } from 'vitest';
import type { Item } from './api';
import { buildOptions, lessonExercises, ratingFor } from './exercises';

const item = (text: string, reading: string, skills: Item['skills'] = ['reading']): Item => ({
	key: `x:${reading}`,
	text,
	reading,
	kind: 'characters',
	meaning: null,
	kanji: null,
	note: null,
	examples: [],
	skills,
	strokes: [],
	char_strokes: []
});

describe('buildOptions', () => {
	const pool = [
		item('あ', 'a'),
		item('い', 'i'),
		item('う', 'u'),
		item('え', 'e'),
		item('お', 'o')
	];

	it('obsahuje správnu odpoveď a 3 iné', () => {
		const options = buildOptions(pool[0], pool, 'reading');
		expect(options).toHaveLength(4);
		expect(options).toContain('a');
		expect(new Set(options).size).toBe(4);
	});

	it('pri malej skupine vráti menej možností', () => {
		expect(buildOptions(pool[0], pool.slice(0, 2), 'text')).toHaveLength(2);
	});
});

describe('buildOptions pre slovíčka', () => {
	it('ponúka významy', () => {
		const words = ['pes', 'mačka', 'ryba', 'vták'].map((meaning, i) => ({
			...item(`w${i}`, `r${i}`),
			meaning
		}));
		const options = buildOptions(words[1], words, 'meaning');
		expect(options).toContain('mačka');
		expect(options).toHaveLength(4);
	});
});

describe('ratingFor', () => {
	it('písanie podľa počtu chýb', () => {
		expect(ratingFor('writing', true, 0)).toBe(3);
		expect(ratingFor('writing', true, 2)).toBe(2);
		expect(ratingFor('writing', true, 5)).toBe(1);
	});

	it('výber odpovede', () => {
		expect(ratingFor('reading', true)).toBe(3);
		expect(ratingFor('listening', false)).toBe(1);
	});
});

describe('lessonExercises', () => {
	it('zoradí zručnosti a vynechá tie, ktoré položka nemá', () => {
		const items = [item('あ', 'a', ['reading', 'writing']), item('きゃ', 'kya', ['reading'])];
		const skills = lessonExercises(items).map((e) => e.skill);
		expect(skills).toEqual(['reading', 'reading', 'writing']);
	});
});
