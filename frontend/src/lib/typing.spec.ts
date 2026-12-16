import { describe, expect, it } from 'vitest';
import { compareTyped, normalizeTyped, typedMistakes } from './typing';

describe('compareTyped', () => {
	it('nezáleží na veľkých písmenách, medzerách a interpunkcii', () => {
		expect(compareTyped('  El  Libro ', 'el libro')).toBe('exact');
		expect(compareTyped('como estas', '¿Cómo estás?')).toBe('accents');
		expect(compareTyped('¿cómo estás', '¿Cómo estás?')).toBe('exact');
	});

	it('chýbajúca diakritika je menšia chyba', () => {
		expect(compareTyped('manana', 'mañana')).toBe('accents');
		expect(compareTyped('cafe', 'café')).toBe('accents');
	});

	it('iné slovo je chyba', () => {
		expect(compareTyped('la libro', 'el libro')).toBe('wrong');
		expect(compareTyped('', 'sí')).toBe('wrong');
	});
});

describe('normalizeTyped', () => {
	it('odstráni španielske otázniky a výkričníky', () => {
		expect(normalizeTyped('¡Hola!')).toBe('hola');
	});
});

describe('typedMistakes', () => {
	it('prevedie výsledok na počet chýb', () => {
		expect([typedMistakes('exact'), typedMistakes('accents'), typedMistakes('wrong')]).toEqual([
			0, 1, 3
		]);
	});
});
