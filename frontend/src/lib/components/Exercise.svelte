<!--
	Jedno cvičenie pre položku v danej zručnosti.

	Znaky (bez významu):
	- reading:   vidíš znak, vyberáš výslovnosť,
	- listening: počuješ zvuk, vyberáš znak,
	- writing:   vidíš výslovnosť, píšeš znak naslepo.
	Slovíčka a vety (majú význam):
	- reading:   vidíš slovo/vetu, vyberáš význam,
	- listening: počuješ slovo/vetu, vyberáš význam,
	- writing:   slovo píšeš kanou znak po znaku, vetu skladáš z dielikov.
	Po odpovedi ukáže spätnú väzbu; `onresult` dostane výsledok a `onnext` sa zavolá tlačidlom.
-->
<script lang="ts">
	import { onMount } from 'svelte';
	import type { Item, Skill } from '#lib/api.ts';
	import { buildOptions } from '#lib/exercises.ts';
	import { t } from '#lib/i18n.ts';
	import { speak } from '#lib/speech.ts';
	import { displayText } from '#lib/text.ts';
	import Choice from './Choice.svelte';
	import SentenceBuilder from './SentenceBuilder.svelte';
	import SpeakButton from './SpeakButton.svelte';
	import WordWriting from './WordWriting.svelte';

	let {
		skill,
		item,
		pool,
		lang,
		locale,
		onresult,
		onnext
	}: {
		skill: Skill;
		item: Item;
		/** Položky, z ktorých sa berú nesprávne možnosti. */
		pool: Item[];
		lang: string;
		locale: string;
		onresult: (result: { correct: boolean; mistakes: number }) => void;
		onnext: () => void;
	} = $props();

	let answered = $state(false);
	let correct = $state(false);

	const isWord = $derived(item.kind !== 'characters');
	const isSentence = $derived(item.kind === 'sentences');
	const shown = $derived(displayText(item));
	const answerField = $derived(
		isWord ? 'meaning' : skill === 'reading' ? 'reading' : skill === 'listening' ? 'text' : null
	);
	const options = $derived(answerField ? buildOptions(item, pool, answerField) : []);
	const correctOption = $derived(answerField ? (item[answerField] ?? '') : '');

	onMount(() => {
		if (skill === 'listening') speak(shown, locale);
	});

	function finish(isCorrect: boolean, mistakes = 0) {
		answered = true;
		correct = isCorrect;
		onresult({ correct: isCorrect, mistakes });
		// Po odpovedi vždy zaznie správna výslovnosť – spája zvuk so zápisom.
		if (skill !== 'listening') speak(shown, locale);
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
				: isWord
					? t('exercise.meaning')
					: t('exercise.reading')}
		</p>
		<p class="character" class:word={isWord} class:sentence={isSentence} {lang}>{shown}</p>
		<Choice {options} correct={correctOption} onanswer={(ok: boolean) => finish(ok)} />
	{:else if skill === 'listening'}
		<p class="prompt">{isWord ? t('exercise.listeningMeaning') : t('exercise.listening')}</p>
		<p><SpeakButton text={shown} {locale} label={t('exercise.play')} /></p>
		<Choice
			{options}
			correct={correctOption}
			lang={isWord ? undefined : lang}
			large={!isWord}
			onanswer={(ok: boolean) => finish(ok)}
		/>
	{:else if skill === 'writing'}
		{#if isSentence}
			<p class="prompt">{t('exercise.buildSentence', { meaning: item.meaning ?? '' })}</p>
			<SentenceBuilder text={item.text} {lang} ondone={(ok: boolean) => finish(ok, ok ? 0 : 3)} />
		{:else}
			<p class="prompt">
				{isWord
					? t('exercise.writeWord', { meaning: item.meaning ?? '' })
					: t('exercise.writing', { reading: item.reading })}
			</p>
			<p><SpeakButton text={shown} {locale} /></p>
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
				{#if correct}
					{t('exercise.correct')}
					{#if isWord}<span {lang}>{shown}</span> ({item.reading}) = {item.meaning}{/if}
				{:else if isWord}
					{t('exercise.wrongWord', {
						text: shown,
						reading: item.reading,
						meaning: item.meaning ?? ''
					})}
				{:else}
					{t('exercise.wrong', { text: item.text, reading: item.reading })}
				{/if}
			</p>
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
