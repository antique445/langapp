/**
 * Príprava cvičení: výber možností pre otázky a hodnotenie odpovedí pre FSRS.
 */
import type { Item, Rating, Skill } from './api.ts';
import { shuffle } from './random.ts';

/**
 * Možnosti pre otázku: správna odpoveď a až `count - 1` iných z `pool`.
 * Hodnota sa berie z poľa `field` (napr. 'reading' pri čítaní, 'text' pri počúvaní).
 */
export function buildOptions(
	item: Item,
	pool: Item[],
	field: 'reading' | 'text' | 'meaning',
	count = 4
): string[] {
	const correct = item[field] ?? '';
	const others = [...new Set(pool.map((other) => other[field] ?? ''))].filter(
		(value) => value !== '' && value !== correct
	);
	return shuffle([correct, ...shuffle(others).slice(0, count - 1)]);
}

/** Hodnotenie pre FSRS podľa výsledku cvičenia. */
export function ratingFor(skill: Skill, correct: boolean, mistakes = 0): Rating {
	if (skill === 'writing') {
		if (mistakes === 0) return 3;
		return mistakes <= 2 ? 2 : 1;
	}
	return correct ? 3 : 1;
}

export interface Exercise {
	skill: Skill;
	item: Item;
}

/**
 * Cvičenia na konci lekcie: najprv čítanie, potom počúvanie, nakoniec písanie;
 * v rámci každej zručnosti v náhodnom poradí.
 */
export function lessonExercises(items: Item[]): Exercise[] {
	const order: Skill[] = ['reading', 'listening', 'writing'];
	return order.flatMap((skill) =>
		shuffle(items.filter((item) => item.skills.includes(skill))).map((item) => ({ skill, item }))
	);
}
