import { describe, expect, it } from 'vitest';
import { t } from './i18n';

describe('t', () => {
	it('vráti slovenský text', () => {
		expect(t('app.name')).toBe('Linguara');
	});

	it('doplní premenné', () => {
		expect(t('home.levels', { levels: 'N5, N4' })).toBe('Úrovne: N5, N4');
	});

	it('pri chýbajúcom kľúči vráti kľúč', () => {
		expect(t('neexistuje')).toBe('neexistuje');
	});
});
