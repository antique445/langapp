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
