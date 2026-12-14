import { describe, expect, it } from 'vitest';
import { encodeWav } from './wav';

describe('encodeWav', () => {
	it('zapíše hlavičku WAV a 16-bitové vzorky', () => {
		const wav = encodeWav(new Float32Array([0, 1, -1, 2]), 16000);
		const view = new DataView(wav);
		const ascii = (start: number, end: number) =>
			String.fromCharCode(...new Uint8Array(wav.slice(start, end)));
		expect(wav.byteLength).toBe(44 + 8);
		expect(ascii(0, 4)).toBe('RIFF');
		expect(ascii(8, 12)).toBe('WAVE');
		expect(view.getUint32(24, true)).toBe(16000);
		expect(view.getUint16(34, true)).toBe(16);
		expect(view.getUint32(40, true)).toBe(8);
		// 0, maximum, minimum a orezaná hodnota 2 → maximum
		expect([0, 1, 2, 3].map((i) => view.getInt16(44 + i * 2, true))).toEqual([
			0, 32767, -32768, 32767
		]);
	});
});
