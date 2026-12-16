/**
 * Výslovnosť cez syntézu reči v prehliadači (Web Speech API).
 *
 * Dočasné riešenie, kým nebudú vopred vygenerované nahrávky z Azure.
 * Kvalita závisí od hlasov v systéme; Chrome a Edge majú japonský hlas vstavaný.
 */

export function speechSupported(): boolean {
	return typeof window !== 'undefined' && 'speechSynthesis' in window;
}

function findVoice(locale: string): SpeechSynthesisVoice | undefined {
	const voices = window.speechSynthesis.getVoices();
	const lang = locale.toLowerCase();
	return (
		voices.find((v) => v.lang.toLowerCase() === lang) ??
		voices.find((v) => v.lang.toLowerCase().startsWith(lang.split('-')[0]))
	);
}

/** Je k dispozícii hlas pre daný jazyk? (Zoznam hlasov sa môže načítať až po chvíli.) */
export function hasVoice(locale: string): boolean {
	return speechSupported() && findVoice(locale) !== undefined;
}

export function speak(text: string, locale = 'ja-JP', rate = 0.8): void {
	if (!speechSupported()) return;
	const synth = window.speechSynthesis;
	synth.cancel(); // nové prehratie preruší predchádzajúce
	const utterance = new SpeechSynthesisUtterance(text);
	utterance.lang = locale;
	utterance.rate = rate;
	const voice = findVoice(locale);
	if (voice) utterance.voice = voice;
	synth.speak(utterance);
}

/** Jedna replika rozhovoru: text a (voliteľne) rečník. */
export interface Line {
	text: string;
	speaker?: string | null;
}

/**
 * Prehrá rozhovor repliku po replike. Rôzni rečníci dostanú rôzne hlasy
 * (ak ich systém má viac), inak aspoň inú výšku hlasu, aby sa dali rozlíšiť.
 * `online` dostane index práve hranej repliky, `onend` sa zavolá na konci.
 */
export function speakDialogue(
	lines: Line[],
	locale: string,
	rate = 0.8,
	online?: (index: number) => void,
	onend?: () => void
): void {
	if (!speechSupported()) return;
	const synth = window.speechSynthesis;
	synth.cancel();
	const lang = locale.toLowerCase();
	const voices = window.speechSynthesis
		.getVoices()
		.filter((v) => v.lang.toLowerCase().replace('_', '-') === lang);
	const speakers = [...new Set(lines.map((line) => line.speaker ?? ''))];
	const pitches = [1, 1.3, 0.8, 1.15];
	lines.forEach((line, index) => {
		const utterance = new SpeechSynthesisUtterance(line.text);
		const who = speakers.indexOf(line.speaker ?? '');
		utterance.lang = locale;
		utterance.rate = rate;
		if (voices.length) utterance.voice = voices[who % voices.length];
		// Pri jedinom hlase rozlíši rečníkov výška hlasu.
		if (voices.length < speakers.length) utterance.pitch = pitches[who % pitches.length];
		utterance.onstart = () => online?.(index);
		if (index === lines.length - 1) utterance.onend = () => onend?.();
		synth.speak(utterance);
	});
}

/** Zastaví prehrávanie. */
export function stopSpeaking(): void {
	if (speechSupported()) window.speechSynthesis.cancel();
}
