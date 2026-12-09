import { describe, expect, it } from 'vitest';
import { checkStroke, resample, type Point } from './strokes';

const line = (x1: number, y1: number, x2: number, y2: number): Point[] => [
	{ x: x1, y: y1 },
	{ x: x2, y: y2 }
];

describe('resample', () => {
	it('rozloží body rovnomerne po dĺžke', () => {
		const points = resample(line(0, 0, 100, 0), 5);
		expect(points.map((p) => p.x)).toEqual([0, 25, 50, 75, 100]);
	});

	it('zvládne jediný bod (ťuknutie)', () => {
		expect(resample([{ x: 5, y: 5 }], 3)).toHaveLength(3);
	});
});

describe('checkStroke', () => {
	const model = line(20, 50, 90, 50); // vodorovný ťah zľava doprava

	it('uzná mierne nepresný ťah', () => {
		const drawn = [
			{ x: 24, y: 53 },
			{ x: 55, y: 47 },
			{ x: 86, y: 55 }
		];
		expect(checkStroke(drawn, model).ok).toBe(true);
	});

	it('odmietne ťah na inom mieste', () => {
		expect(checkStroke(line(20, 90, 90, 90), model).ok).toBe(false);
	});

	it('odmietne ťah opačným smerom a povie prečo', () => {
		const result = checkStroke(line(90, 50, 20, 50), model);
		expect(result.ok).toBe(false);
		expect(result.reversed).toBe(true);
	});

	it('odmietne zvislý ťah namiesto vodorovného', () => {
		expect(checkStroke(line(55, 15, 55, 85), model).ok).toBe(false);
	});
});
