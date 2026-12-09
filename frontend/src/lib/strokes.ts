/**
 * Kontrola ručne písaného ťahu voči vzorovému ťahu (KanjiVG).
 *
 * Oba ťahy sa prevzorkujú na rovnaký počet bodov rovnomerne po dĺžke
 * a porovná sa priemerná vzdialenosť zodpovedajúcich bodov. Smer sa
 * overí tak, že ťah písaný naopak musí vyjsť horšie ako ťah písaný správne.
 * Súradnice sú v systéme KanjiVG (0–109).
 */

export type Point = { x: number; y: number };

export const SAMPLE_POINTS = 24;
/** Maximálna priemerná odchýlka (v jednotkách 0–109), ktorú ešte uznáme. */
export const MAX_DISTANCE = 16;

function distance(a: Point, b: Point): number {
	return Math.hypot(a.x - b.x, a.y - b.y);
}

/** Prevzorkuje lomenú čiaru na `count` bodov rovnomerne rozložených po jej dĺžke. */
export function resample(points: Point[], count = SAMPLE_POINTS): Point[] {
	if (points.length === 0) return [];
	if (points.length === 1) return Array.from({ length: count }, () => ({ ...points[0] }));

	const lengths = [0];
	for (let i = 1; i < points.length; i++) {
		lengths.push(lengths[i - 1] + distance(points[i - 1], points[i]));
	}
	const total = lengths[lengths.length - 1];
	if (total === 0) return Array.from({ length: count }, () => ({ ...points[0] }));

	const result: Point[] = [];
	let segment = 1;
	for (let i = 0; i < count; i++) {
		const target = (total * i) / (count - 1);
		while (segment < points.length - 1 && lengths[segment] < target) segment++;
		const start = lengths[segment - 1];
		const span = lengths[segment] - start || 1;
		const t = Math.min(1, Math.max(0, (target - start) / span));
		const a = points[segment - 1];
		const b = points[segment];
		result.push({ x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t });
	}
	return result;
}

function meanDistance(a: Point[], b: Point[]): number {
	let sum = 0;
	for (let i = 0; i < a.length; i++) sum += distance(a[i], b[i]);
	return sum / a.length;
}

export interface StrokeCheck {
	ok: boolean;
	/** Priemerná odchýlka od vzoru. */
	distance: number;
	/** Ťah má správny tvar, ale je písaný opačným smerom. */
	reversed: boolean;
}

/** Porovná ťah používateľa so vzorovým ťahom (oba ako body v súradniciach 0–109). */
export function checkStroke(drawn: Point[], model: Point[]): StrokeCheck {
	const a = resample(drawn);
	const b = resample(model);
	const forward = meanDistance(a, b);
	const backward = meanDistance(a, [...b].reverse());
	const reversed = backward < forward && backward <= MAX_DISTANCE;
	return { ok: forward <= MAX_DISTANCE && !reversed, distance: forward, reversed };
}

/** Vzorkuje SVG cestu (v prehliadači) na body. */
export function samplePath(path: SVGPathElement, count = SAMPLE_POINTS): Point[] {
	const length = path.getTotalLength();
	return Array.from({ length: count }, (_, i) => {
		const p = path.getPointAtLength((length * i) / (count - 1));
		return { x: p.x, y: p.y };
	});
}
