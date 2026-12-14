/**
 * Je zapnuté hodnotenie výslovnosti (Azure)? Zisťuje sa raz, pri prvom použití.
 */
import { speechApi } from './api.ts';
import { recordingSupported } from './recorder.ts';

export const pronunciation = $state<{ enabled: boolean; loaded: boolean }>({
	enabled: false,
	loaded: false
});

let loading: Promise<void> | null = null;

export function loadPronunciation(): Promise<void> {
	loading ??= speechApi
		.status()
		.then((status) => {
			pronunciation.enabled = status.pronunciation && recordingSupported();
		})
		.catch(() => {
			pronunciation.enabled = false;
		})
		.finally(() => {
			pronunciation.loaded = true;
		});
	return loading;
}

/** Slovné hodnotenie celkového skóre 0–100. */
export function verdict(score: number): 'great' | 'good' | 'retry' {
	if (score >= 85) return 'great';
	return score >= 60 ? 'good' : 'retry';
}
