/**
 * Nahrávanie hlasu z mikrofónu pre hodnotenie výslovnosti.
 *
 * Prehliadač nahráva vo svojom formáte (zvyčajne WebM/Opus); po skončení sa
 * nahrávka dekóduje, prevzorkuje na 16 kHz mono a zakóduje do WAV.
 */
import { encodeWav } from './wav.ts';

const TARGET_RATE = 16000;

export function recordingSupported(): boolean {
	return (
		typeof window !== 'undefined' &&
		'MediaRecorder' in window &&
		!!navigator.mediaDevices?.getUserMedia
	);
}

export interface Recording {
	/** Ukončí nahrávanie a vráti WAV (16 kHz, mono). */
	stop: () => Promise<Blob>;
	/** Zruší nahrávanie bez výsledku. */
	cancel: () => void;
}

export async function startRecording(): Promise<Recording> {
	const stream = await navigator.mediaDevices.getUserMedia({
		audio: { channelCount: 1, echoCancellation: true, noiseSuppression: true }
	});
	const recorder = new MediaRecorder(stream);
	const chunks: Blob[] = [];
	recorder.ondataavailable = (event) => chunks.push(event.data);
	const stopped = new Promise<void>((resolve) => (recorder.onstop = () => resolve()));
	recorder.start();

	const release = () => stream.getTracks().forEach((track) => track.stop());

	return {
		async stop() {
			recorder.stop();
			await stopped;
			release();
			const encoded = await new Blob(chunks).arrayBuffer();
			return new Blob([await toWav(encoded)], { type: 'audio/wav' });
		},
		cancel() {
			if (recorder.state !== 'inactive') recorder.stop();
			release();
		}
	};
}

async function toWav(encoded: ArrayBuffer): Promise<ArrayBuffer> {
	const context = new AudioContext();
	try {
		const decoded = await context.decodeAudioData(encoded);
		// Prevzorkovanie a zmiešanie do mono zariadi OfflineAudioContext s 1 kanálom.
		const length = Math.ceil(decoded.duration * TARGET_RATE);
		const offline = new OfflineAudioContext(1, length, TARGET_RATE);
		const source = offline.createBufferSource();
		source.buffer = decoded;
		source.connect(offline.destination);
		source.start();
		const rendered = await offline.startRendering();
		return encodeWav(rendered.getChannelData(0), TARGET_RATE);
	} finally {
		void context.close();
	}
}
