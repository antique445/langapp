<!--
	Jedno cvičenie pre položku v danej zručnosti:
	- reading:   vidíš znak, vyberáš výslovnosť,
	- listening: počuješ zvuk, vyberáš znak,
	- writing:   vidíš výslovnosť, píšeš znak naslepo.
	Po odpovedi ukáže spätnú väzbu; `onresult` dostane výsledok a `onnext` sa zavolá tlačidlom.
-->
<script lang="ts">
	import { onMount } from 'svelte';
	import type { Item, Skill } from '#lib/api.ts';
	import { buildOptions } from '#lib/exercises.ts';
	import { t } from '#lib/i18n.ts';
	import { speak } from '#lib/speech.ts';
	import Choice from './Choice.svelte';
	import SpeakButton from './SpeakButton.svelte';
	import StrokeAnimation from './StrokeAnimation.svelte';
	import WritingPad from './WritingPad.svelte';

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
	let showAnimation = $state(false);

	const options = $derived(
		skill === 'reading'
			? buildOptions(item, pool, 'reading')
			: skill === 'listening'
				? buildOptions(item, pool, 'text')
				: []
	);

	onMount(() => {
		if (skill === 'listening') speak(item.text, locale);
	});

	function finish(isCorrect: boolean, mistakes = 0) {
		answered = true;
		correct = isCorrect;
		onresult({ correct: isCorrect, mistakes });
		// Po odpovedi vždy zaznie správna výslovnosť – spája zvuk so znakom.
		if (skill !== 'listening') speak(item.text, locale);
	}
</script>

<section class="exercise">
	{#if skill === 'reading'}
		<p class="prompt">{t('exercise.reading')}</p>
		<p class="character" {lang}>{item.text}</p>
		<Choice {options} correct={item.reading} onanswer={(ok: boolean) => finish(ok)} />
	{:else if skill === 'listening'}
		<p class="prompt">{t('exercise.listening')}</p>
		<p><SpeakButton text={item.text} {locale} label={t('exercise.play')} /></p>
		<Choice {options} correct={item.text} {lang} large onanswer={(ok: boolean) => finish(ok)} />
	{:else if skill === 'writing'}
		<p class="prompt">{t('exercise.writing', { reading: item.reading })}</p>
		<p><SpeakButton text={item.text} {locale} /></p>
		<WritingPad
			strokes={item.strokes}
			ondone={(mistakes: number) => finish(mistakes <= 2, mistakes)}
		/>
		{#if !answered}
			<button type="button" class="link" onclick={() => (showAnimation = !showAnimation)}>
				{t('exercise.showAnimation')}
			</button>
			{#if showAnimation}
				<StrokeAnimation strokes={item.strokes} size={120} />
			{/if}
		{/if}
	{/if}

	{#if answered}
		<div class="feedback" class:ok={correct}>
			<p>
				{correct
					? t('exercise.correct')
					: t('exercise.wrong', { text: item.text, reading: item.reading })}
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

	.link {
		background: none;
		border: none;
		color: #0969da;
		cursor: pointer;
		font: inherit;
		padding: 0;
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
