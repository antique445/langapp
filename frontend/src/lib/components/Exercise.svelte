<!--
	Jedno cvičenie pre položku v danej zručnosti.

	Znaky (bez významu):
	- reading:   vidíš znak, vyberáš výslovnosť,
	- listening: počuješ zvuk, vyberáš znak,
	- writing:   vidíš výslovnosť, píšeš znak naslepo.
	Slovíčka a vety (majú význam):
	- reading:   vidíš slovo/vetu, vyberáš význam,
	- listening: počuješ slovo/vetu, vyberáš význam,
	- writing:   slovo píšeš kanou znak po znaku, vetu skladáš z dielikov;
	             v jazykoch v latinke (položka bez ťahov) sa slovo píše na klávesnici.
	Slovíčka zapísané kanji (majú `kana`):
	- reading:   vidíš slovo (山), vyberáš čítanie kanou (やま),
	- listening: počuješ slovo, vyberáš jeho zápis,
	- writing:   vidíš význam a čítanie, píšeš slovo s kanji.
	Kanji:
	- reading:   vidíš kanji, vyberáš význam,
	- listening: počuješ slovo z príkladu (山 → やま), vyberáš kanji, ktoré obsahuje,
	- writing:   vidíš význam a čítania, píšeš kanji.
	Po odpovedi ukáže spätnú väzbu; `onresult` dostane výsledok a `onnext` sa zavolá tlačidlom.
-->
<script lang="ts">
	import { onMount } from 'svelte';
	import type { Item, Skill } from '#lib/api.ts';
	import { buildOptions, listeningPool } from '#lib/exercises.ts';
	import { t } from '#lib/i18n.ts';
	import { speak } from '#lib/speech.ts';
	import { displayText, spokenText } from '#lib/text.ts';
	import Choice from './Choice.svelte';
	import PronunciationCheck from './PronunciationCheck.svelte';
	import SentenceBuilder from './SentenceBuilder.svelte';
	import SpeakButton from './SpeakButton.svelte';
	import WordTyping from './WordTyping.svelte';
	import WordWriting from './WordWriting.svelte';

	let {
		skill,
		item,
		pool,
		lang,
		locale,
		spaced = false,
		keyboard = [],
		onresult,
		onnext
	}: {
		skill: Skill;
		item: Item;
		/** Položky, z ktorých sa berú nesprávne možnosti. */
		pool: Item[];
		lang: string;
		locale: string;
		/** Píše jazyk slová oddelene medzerami (latinka)? */
		spaced?: boolean;
		/** Znaky navyše pri písaní na klávesnici (á, ñ…). */
		keyboard?: string[];
		onresult: (result: { correct: boolean; mistakes: number }) => void;
		onnext: () => void;
	} = $props();

	let answered = $state(false);
	let correct = $state(false);

	const isKanji = $derived(item.kind === 'kanji');
	const isSentence = $derived(item.kind === 'sentences' || item.kind === 'texts');
	const isWord = $derived(item.kind === 'words' || isSentence);
	const isKanjiWord = $derived(item.kind === 'words' && !!item.kana);
	// Slovo bez ťahov sa píše na klávesnici (jazyky v latinke).
	const isTyped = $derived(!isSentence && item.char_strokes.length === 0);
	const readingLabel = $derived([item.kana, item.reading].filter((part) => part).join(', '));
	const shown = $derived(displayText(item, spaced));
	const spoken = $derived(spokenText(item, spaced));
	const heard = $derived(isKanji ? item.examples[0] : undefined);
	const readings = $derived([...item.onyomi, ...item.kunyomi].join('、'));
	const answerField = $derived(
		isKanjiWord
			? skill === 'reading'
				? 'kana'
				: skill === 'listening'
					? 'text'
					: null
			: isWord || (isKanji && skill === 'reading')
				? 'meaning'
				: skill === 'reading'
					? 'reading'
					: skill === 'listening'
						? 'text'
						: null
	);
	const options = $derived(
		answerField
			? buildOptions(item, skill === 'listening' ? listeningPool(item, pool) : pool, answerField)
			: []
	);
	const correctOption = $derived(answerField ? (item[answerField] ?? '') : '');

	onMount(() => {
		if (skill === 'listening') speak(spoken, locale);
	});

	function finish(isCorrect: boolean, mistakes = 0) {
		answered = true;
		correct = isCorrect;
		onresult({ correct: isCorrect, mistakes });
		// Po odpovedi vždy zaznie správna výslovnosť – spája zvuk so zápisom.
		if (skill !== 'listening') speak(spoken, locale);
	}

	/** Pri písaní slova sa chyby prepočítajú na znak, aby dlhé slová neboli prísnejšie. */
	function finishWriting(mistakes: number) {
		const perChar = Math.round(mistakes / Math.max(1, item.char_strokes.length));
		finish(perChar <= 2, perChar);
	}
</script>

<section class="exercise">
	{#if skill === 'reading'}
		<p class="prompt">
			{isSentence
				? t('exercise.sentenceMeaning')
				: isKanjiWord
					? t('exercise.kanjiWordReading')
					: isWord
						? t('exercise.meaning')
						: isKanji
							? t('exercise.kanjiMeaning')
							: t('exercise.reading')}
		</p>
		<p class="character" class:word={isWord} class:sentence={isSentence} {lang}>{shown}</p>
		<Choice
			{options}
			correct={correctOption}
			lang={isKanjiWord ? lang : undefined}
			onanswer={(ok: boolean) => finish(ok)}
		/>
	{:else if skill === 'listening'}
		<p class="prompt">
			{isKanjiWord
				? t('exercise.kanjiWordListening')
				: isWord
					? t('exercise.listeningMeaning')
					: isKanji
						? t('exercise.kanjiListening')
						: t('exercise.listening')}
		</p>
		<p><SpeakButton text={spoken} {locale} label={t('exercise.play')} /></p>
		<Choice
			{options}
			correct={correctOption}
			lang={isWord && !isKanjiWord ? undefined : lang}
			large={!isWord || isKanjiWord}
			onanswer={(ok: boolean) => finish(ok)}
		/>
	{:else if skill === 'writing'}
		{#if isSentence}
			<p class="prompt">{t('exercise.buildSentence', { meaning: item.meaning ?? '' })}</p>
			<SentenceBuilder text={item.text} {lang} ondone={(ok: boolean) => finish(ok, ok ? 0 : 3)} />
		{:else if isTyped}
			<!-- Bez prehrania zvuku: v latinke by výslovnosť prezradila pravopis. -->
			<p class="prompt">{t('exercise.typeWord', { meaning: item.meaning ?? item.reading })}</p>
			<WordTyping
				answer={item.text}
				{lang}
				{keyboard}
				ondone={(mistakes: number) => finish(mistakes <= 2, mistakes)}
			/>
		{:else}
			<p class="prompt">
				{isKanjiWord
					? t('exercise.kanjiWordWriting', { meaning: item.meaning ?? '', kana: item.kana ?? '' })
					: isWord
						? t('exercise.writeWord', { meaning: item.meaning ?? '' })
						: isKanji
							? t('exercise.kanjiWriting', { meaning: item.meaning ?? '' })
							: t('exercise.writing', { reading: item.reading })}
			</p>
			{#if isKanji}<p class="readings" {lang}>{readings}</p>{/if}
			<p><SpeakButton text={spoken} {locale} /></p>
			<WordWriting
				text={item.text}
				charStrokes={item.char_strokes}
				{lang}
				ondone={(mistakes: number) => finishWriting(mistakes)}
			/>
		{/if}
	{/if}

	{#if answered}
		<div class="feedback" class:ok={correct}>
			<p>
				{#if isKanji}
					{correct ? t('exercise.correct') : t('exercise.wrongShort')}
					{t('exercise.kanjiAnswer', {
						text: item.text,
						meaning: item.meaning ?? '',
						reading: readings
					})}
				{:else if correct}
					{t('exercise.correct')}
					{#if isWord}<span {lang}>{shown}</span>
						{#if readingLabel}({readingLabel}){/if} = {item.meaning}{/if}
				{:else if isWord}
					{readingLabel
						? t('exercise.wrongWord', {
								text: shown,
								reading: readingLabel,
								meaning: item.meaning ?? ''
							})
						: t('exercise.wrongPlain', { text: shown, meaning: item.meaning ?? '' })}
				{:else}
					{t('exercise.wrong', { text: item.text, reading: item.reading })}
				{/if}
			</p>
			{#if heard}
				<p class="muted">
					{t('exercise.heardWord', {
						text: heard.text,
						reading: heard.reading,
						meaning: heard.meaning
					})}
				</p>
			{/if}
			<PronunciationCheck language={lang} itemKey={item.key} />
			<button type="button" class="primary" onclick={onnext}>{t('exercise.continue')}</button>
		</div>
	{/if}
</section>

<style>
	.exercise {
		display: flex;
		flex-direction: column;
		align-items: flex-start;
		gap: 0.5rem;
	}

	.prompt {
		font-weight: 600;
		margin: 0;
	}

	.character {
		font-size: 5rem;
		line-height: 1.2;
		margin: 0;
	}

	.character.word {
		font-size: 2.5rem;
	}

	/* Vety sú dlhé: menšie písmo a zalomenie, aby sa zmestili aj na mobil. */
	.character.sentence {
		font-size: 1.75rem;
		overflow-wrap: anywhere;
	}

	.readings {
		margin: 0;
		color: #57606a;
	}

	.muted {
		color: #57606a;
	}

	.feedback {
		margin-top: 0.5rem;
		padding: 0.75rem 1rem;
		border-radius: 8px;
		background: #ffebe9;
		width: 100%;
		max-width: 22rem;
		box-sizing: border-box;
	}

	.feedback.ok {
		background: #dafbe1;
	}

	.feedback p {
		margin: 0 0 0.5rem;
	}

	.primary {
		font: inherit;
		padding: 0.5rem 1rem;
		border-radius: 6px;
		border: none;
		background: #1f883d;
		color: #fff;
		cursor: pointer;
	}
</style>
