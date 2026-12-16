<!--
	Čítanie textu: celý text naraz (s voliteľnou latinkou a prekladom po vetách),
	nové slová a potom otázky na porozumenie. Na konci zavolá `onfinish`.
-->
<script lang="ts">
	import type { Group } from '#lib/api.ts';
	import { onMount } from 'svelte';
	import { t } from '#lib/i18n.ts';
	import { loadPronunciation, pronunciation } from '#lib/pronunciation.svelte.ts';
	import { shuffle } from '#lib/random.ts';
	import { displayText, sentenceTiles } from '#lib/text.ts';
	import Choice from './Choice.svelte';
	import PronunciationCheck from './PronunciationCheck.svelte';
	import SpeakButton from './SpeakButton.svelte';

	let {
		group,
		lang,
		locale,
		spaced = false,
		questionsDone = false,
		onfinish
	}: {
		group: Group;
		lang: string;
		locale: string;
		/** Píše jazyk slová oddelene medzerami (latinka)? */
		spaced?: boolean;
		/** Otázky už boli zodpovedané (počúvanie): na konci len Dokončiť. */
		questionsDone?: boolean;
		onfinish: () => void;
	} = $props();

	let showKana = $state(false);
	let showReading = $state(false);
	let showMeaning = $state(false);
	/** Vety, pri ktorých si používateľ rozbalil preklad. */
	let opened = $state<Record<string, boolean>>({});
	let phase = $state<'read' | 'questions'>('read');
	let answers = $state<(boolean | null)[]>([]);

	/** Texty s kanji majú pri vetách aj zápis kanou. */
	const hasKana = $derived(group.items.some((item) => item.kana));
	/** Latinku (výslovnosť) majú len jazyky, ktoré sa nepíšu latinkou. */
	const hasReading = $derived(group.items.some((item) => item.reading));
	const fullText = $derived(
		group.items.map((item) => displayText(item, spaced)).join(spaced ? ' ' : '')
	);
	// Možnosti sa zamiešajú raz, aby sa pri prekreslení nepresúvali.
	const questions = $derived(
		group.questions.map((question) => ({ ...question, options: shuffle(question.options) }))
	);
	const answered = $derived(answers.filter((answer) => answer !== null).length);
	const correctCount = $derived(answers.filter((answer) => answer === true).length);

	onMount(() => void loadPronunciation());

	function startQuestions() {
		answers = group.questions.map(() => null);
		phase = 'questions';
		window.scrollTo({ top: 0 });
	}
</script>

{#if phase === 'read'}
	{#if group.note}<p class="muted">{group.note}</p>{/if}

	<div class="toolbar">
		<SpeakButton text={fullText} {locale} label={t('text.readAll')} />
		{#if hasKana}
			<label><input type="checkbox" bind:checked={showKana} /> {t('text.showKana')}</label>
		{/if}
		{#if hasReading}
			<label><input type="checkbox" bind:checked={showReading} /> {t('text.showReading')}</label>
		{/if}
		<label><input type="checkbox" bind:checked={showMeaning} /> {t('text.showMeaning')}</label>
	</div>

	<article class="passage">
		{#each group.items as item (item.key)}
			<div class="sentence">
				{#if item.note}<span class="speaker">{item.note}:</span>{/if}
				<div class="body">
					<button
						type="button"
						class="japanese"
						{lang}
						title={t('text.tapForMeaning')}
						onclick={() => (opened[item.key] = !opened[item.key])}
					>
						{displayText(item, spaced)}
					</button>
					{#if showKana && item.kana}
						<p class="kana" {lang}>{sentenceTiles(item.kana).join('')}</p>
					{/if}
					{#if showReading}<p class="reading">{item.reading}</p>{/if}
					{#if showMeaning || opened[item.key]}<p class="meaning">{item.meaning}</p>{/if}
				</div>
				<SpeakButton text={displayText(item, spaced)} {locale} />
			</div>
		{/each}
	</article>
	<p class="muted small">{t('text.hint')}</p>

	{#if group.glossary.length}
		<h2>{t('text.glossary')}</h2>
		<ul class="glossary">
			{#each group.glossary as word (word.text)}
				<li>
					<span {lang}>{word.text}</span>
					<span class="muted">{word.reading}</span> – {word.meaning}
				</li>
			{/each}
		</ul>
	{/if}

	{#if pronunciation.enabled}
		<details class="speaking">
			<summary>{t('text.speaking')}</summary>
			{#each group.items as item (item.key)}
				<div class="speak-line">
					<span {lang}>{displayText(item, spaced)}</span>
					<PronunciationCheck language={lang} itemKey={item.key} />
				</div>
			{/each}
		</details>
	{/if}

	<nav class="buttons">
		{#if questions.length && !questionsDone}
			<button type="button" class="primary" onclick={startQuestions}>
				{t('text.toQuestions')}
			</button>
		{:else}
			<button type="button" class="primary" onclick={onfinish}>{t('text.finish')}</button>
		{/if}
	</nav>
{:else}
	<p class="muted">{t('text.questionsIntro')}</p>
	<details class="reminder">
		<summary>{t('text.showText')}</summary>
		<p {lang}>{fullText}</p>
	</details>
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
			<button type="button" onclick={() => (phase = 'read')}>{t('text.backToText')}</button>
			<button type="button" class="primary" onclick={onfinish}>{t('text.finish')}</button>
		</nav>
	{/if}
{/if}

<style>
	.muted {
		color: #57606a;
	}

	.small {
		font-size: 0.875rem;
	}

	.toolbar {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 0.5rem 1rem;
		margin: 0.5rem 0 1rem;
	}

	.passage {
		display: flex;
		flex-direction: column;
		gap: 0.75rem;
		padding: 1rem;
		background: #fff;
		border: 1px solid #d0d7de;
		border-radius: 8px;
	}

	.sentence {
		display: flex;
		align-items: flex-start;
		gap: 0.5rem;
	}

	.speaker {
		font-size: 0.8rem;
		color: #57606a;
		min-width: 4.5rem;
		padding-top: 0.45rem;
	}

	.body {
		flex: 1;
		min-width: 0;
	}

	.japanese {
		font: inherit;
		font-size: 1.5rem;
		line-height: 1.5;
		text-align: left;
		background: none;
		border: none;
		padding: 0;
		cursor: pointer;
		color: inherit;
		overflow-wrap: anywhere;
	}

	.kana {
		margin: 0.1rem 0 0;
		font-size: 1.1rem;
		color: #57606a;
	}

	.reading,
	.meaning {
		margin: 0.1rem 0 0;
	}

	.reading {
		color: #57606a;
	}

	.glossary {
		padding-left: 1.25rem;
	}

	.speaking {
		margin: 1rem 0;
	}

	.speak-line {
		margin: 0.5rem 0;
	}

	.questions {
		padding-left: 1.25rem;
	}

	.question {
		font-weight: 600;
	}

	.reminder p {
		font-size: 1.25rem;
	}

	.result {
		font-weight: 600;
	}

	.buttons {
		display: flex;
		gap: 0.5rem;
		margin-top: 1rem;
	}

	.buttons button {
		font: inherit;
		padding: 0.5rem 1rem;
		border-radius: 6px;
		border: 1px solid #d0d7de;
		background: #f6f8fa;
		cursor: pointer;
	}

	.buttons .primary {
		background: #1f883d;
		border-color: #1f883d;
		color: #fff;
	}
</style>
