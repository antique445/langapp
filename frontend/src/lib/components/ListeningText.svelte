<!--
	Počúvanie s porozumením: rozhovor najprv len zaznie (text je skrytý),
	nasledujú otázky a až potom sa ukáže prepis s latinkou a prekladom.
	Na konci zavolá `onfinish`.
-->
<script lang="ts">
	import type { Group } from '#lib/api.ts';
	import { onDestroy } from 'svelte';
	import { t } from '#lib/i18n.ts';
	import { shuffle } from '#lib/random.ts';
	import { speakDialogue, stopSpeaking } from '#lib/speech.ts';
	import { displayText } from '#lib/text.ts';
	import Choice from './Choice.svelte';
	import TextReading from './TextReading.svelte';

	let {
		group,
		lang,
		locale,
		spaced = false,
		onfinish
	}: {
		group: Group;
		lang: string;
		locale: string;
		spaced?: boolean;
		onfinish: () => void;
	} = $props();

	let phase = $state<'listen' | 'questions' | 'transcript'>('listen');
	let playing = $state<number | null>(null);
	let plays = $state(0);
	let answers = $state<(boolean | null)[]>([]);

	const lines = $derived(
		group.items.map((item) => ({ text: displayText(item, spaced), speaker: item.note }))
	);
	const speakers = $derived([...new Set(group.items.map((item) => item.note).filter(Boolean))]);
	const questions = $derived(
		group.questions.map((question) => ({ ...question, options: shuffle(question.options) }))
	);
	const answered = $derived(answers.filter((answer) => answer !== null).length);
	const correctCount = $derived(answers.filter((answer) => answer === true).length);

	function play(rate: number) {
		plays++;
		speakDialogue(
			lines,
			locale,
			rate,
			(index) => (playing = index),
			() => (playing = null)
		);
	}

	function stop() {
		stopSpeaking();
		playing = null;
	}

	function toQuestions() {
		answers = group.questions.map(() => null);
		phase = 'questions';
	}

	function toTranscript() {
		stop();
		phase = 'transcript';
		window.scrollTo({ top: 0 });
	}

	onDestroy(stopSpeaking);
</script>

{#if phase === 'transcript'}
	<p class="muted">
		{t('listen.transcriptIntro', { correct: correctCount, total: questions.length })}
	</p>
	<TextReading {group} {lang} {locale} {spaced} questionsDone {onfinish} />
{:else}
	{#if group.note}<p class="situation">{group.note}</p>{/if}
	{#if speakers.length}
		<p class="muted small">{t('listen.speakers', { speakers: speakers.join(', ') })}</p>
	{/if}

	<div class="player">
		<button type="button" class="primary" onclick={() => play(0.85)}>▶ {t('listen.play')}</button>
		<button type="button" onclick={() => play(0.6)}>🐢 {t('listen.slow')}</button>
		{#if playing !== null}
			<button type="button" onclick={stop}>■ {t('listen.stop')}</button>
			<span class="muted" aria-live="polite">
				{t('listen.line', { n: playing + 1, total: lines.length })}
			</span>
		{/if}
	</div>

	{#if phase === 'listen'}
		<p class="muted small">{t('listen.hint')}</p>
		{#if group.glossary.length}
			<h2>{t('text.glossary')}</h2>
			<ul class="glossary">
				{#each group.glossary as word (word.text)}
					<li>
						<span {lang}>{word.text}</span>
						{#if word.reading}<span class="muted">{word.reading}</span>{/if} – {word.meaning}
					</li>
				{/each}
			</ul>
		{/if}
		<nav class="buttons">
			<button type="button" class="primary" disabled={plays === 0} onclick={toQuestions}>
				{t('text.toQuestions')}
			</button>
		</nav>
	{:else}
		<p class="muted">{t('listen.questionsIntro')}</p>
		<ol class="questions">
			{#each questions as question, i (question.question)}
				<li>
					<p class="question">{question.question}</p>
					<Choice
						options={question.options}
						correct={question.answer}
						onanswer={(ok: boolean) => (answers[i] = ok)}
					/>
				</li>
			{/each}
		</ol>
		{#if answered === questions.length}
			<p class="result">
				{t('text.result', { correct: correctCount, total: questions.length })}
			</p>
			<nav class="buttons">
				<button type="button" class="primary" onclick={toTranscript}>
					{t('listen.showTranscript')}
				</button>
			</nav>
		{/if}
	{/if}
{/if}

<style>
	.muted {
		color: #57606a;
	}

	.small {
		font-size: 0.875rem;
	}

	.situation {
		background: #fff8c5;
		padding: 0.5rem 0.75rem;
		border-radius: 6px;
	}

	.player {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 0.5rem;
		margin: 1rem 0;
	}

	.player button,
	.buttons button {
		font: inherit;
		padding: 0.5rem 1rem;
		border-radius: 6px;
		border: 1px solid #d0d7de;
		background: #f6f8fa;
		cursor: pointer;
	}

	.player .primary,
	.buttons .primary {
		background: #1f883d;
		border-color: #1f883d;
		color: #fff;
	}

	.buttons .primary:disabled {
		opacity: 0.5;
		cursor: default;
	}

	.glossary {
		padding-left: 1.25rem;
	}

	.questions {
		padding-left: 1.25rem;
	}

	.question {
		font-weight: 600;
		margin: 1rem 0 0.5rem;
	}

	.result {
		font-weight: 600;
	}

	.buttons {
		display: flex;
		gap: 0.5rem;
		margin-top: 1rem;
	}
</style>
