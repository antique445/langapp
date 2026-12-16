<!--
	Lekcia jednej skupiny (napr. riadok か):
	1. predstavenie každej položky (znak, výslovnosť, poradie ťahov, písanie podľa predlohy),
	2. precvičovanie (čítanie, počúvanie, písanie naslepo); chybné cvičenia sa vrátia na koniec,
	   (text sa namiesto toho číta celý naraz a nasledujú otázky na porozumenie),
	3. uloženie: položky sa zaradia do opakovania s rozostupmi.
-->
<script lang="ts">
	import { resolve } from '$app/paths';
	import { page } from '$app/state';
	import { api, learningApi, type Group, type Language } from '#lib/api.ts';
	import Exercise from '#lib/components/Exercise.svelte';
	import PronunciationCheck from '#lib/components/PronunciationCheck.svelte';
	import SpeakButton from '#lib/components/SpeakButton.svelte';
	import StrokeAnimation from '#lib/components/StrokeAnimation.svelte';
	import ListeningText from '#lib/components/ListeningText.svelte';
	import TextReading from '#lib/components/TextReading.svelte';
	import WritingPad from '#lib/components/WritingPad.svelte';
	import { lessonExercises, type Exercise as ExerciseData } from '#lib/exercises.ts';
	import { t } from '#lib/i18n.ts';
	import { hasVoice } from '#lib/speech.ts';
	import { displayText } from '#lib/text.ts';

	const lang = $derived(page.params.lang ?? '');
	const deck = $derived(page.params.deck ?? '');
	const groupId = $derived(page.params.group ?? '');

	let group = $state<Group | null>(null);
	let locale = $state('');
	let language = $state<Language | undefined>();
	const spaced = $derived(language?.word_spacing ?? false);
	let error = $state('');
	let voiceMissing = $state(false);

	let phase = $state<'intro' | 'practice' | 'done'>('intro');
	let index = $state(0);
	let queue = $state<ExerciseData[]>([]);
	let exerciseRun = $state(0); // kľúč, aby sa každé cvičenie vykreslilo odznova
	let lastCorrect = true;
	let saving = $state(false);

	$effect(() => {
		Promise.all([learningApi.group(lang, deck, groupId), api.languages()])
			.then(([loaded, languages]) => {
				group = loaded;
				language = languages.find((l) => l.code === lang);
				locale = language?.speech_locale ?? lang;
				// Zoznam hlasov sa v prehliadači načíta s oneskorením.
				setTimeout(() => (voiceMissing = !hasVoice(locale)), 800);
			})
			.catch(() => (error = t('error.load')));
	});

	const item = $derived(group?.items[index]);
	// Text sa číta celý naraz; cvičenia po vetách sa preskočia (vety pôjdu rovno do opakovania).
	const isText = $derived(item?.kind === 'texts');

	function startPractice() {
		if (!group) return;
		queue = lessonExercises(group.items);
		phase = 'practice';
	}

	function nextExercise() {
		const [current, ...rest] = queue;
		// Chybné cvičenie sa zopakuje na konci, kým nebude správne.
		queue = lastCorrect ? rest : [...rest, current];
		exerciseRun++;
		if (queue.length === 0) void finish();
	}

	async function finish() {
		phase = 'done';
		saving = true;
		try {
			await learningApi.learn(lang, deck, groupId);
		} catch {
			error = t('error.load');
		} finally {
			saving = false;
		}
	}
</script>

{#if error}
	<p class="error">{error}</p>
{:else if !group || !item}
	<p>{t('home.loading')}</p>
{:else}
	<h1>{group.title}</h1>
	{#if voiceMissing}
		<p class="warning">
			{t('speech.noVoice', { language: (language?.name ?? lang).toLocaleLowerCase('sk') })}
		</p>
	{/if}

	{#if phase === 'intro' && isText && group.listening}
		<ListeningText {group} {lang} {locale} {spaced} onfinish={() => void finish()} />
	{:else if phase === 'intro' && isText}
		<TextReading {group} {lang} {locale} {spaced} onfinish={() => void finish()} />
	{:else if phase === 'intro'}
		<p class="muted">
			{t('lesson.intro')} · {t('lesson.of', { n: index + 1, total: group.items.length })}
		</p>
		{#if group.note && index === 0}
			<p class="note">{group.note}</p>
		{/if}
		{#if group.explanation}
			<!-- Vysvetlenie gramatiky: na začiatku rozbalené, potom na kliknutie. -->
			<details class="grammar" open={index === 0}>
				<summary>
					{t('lesson.grammar')}{#if group.pattern}: <span {lang}>{group.pattern}</span>{/if}
				</summary>
				{#each group.explanation.split(/\n\s*\n/) as paragraph, i (i)}
					<p>{paragraph}</p>
				{/each}
			</details>
		{/if}

		{#key item.key}
			<article class="item">
				<div class="head" class:word={item.kind === 'words' || item.kind === 'sentences'}>
					<span class="character" class:sentence={item.kind === 'sentences'} {lang}>
						{displayText(item, spaced)}
					</span>
					<div>
						{#if item.kind === 'kanji'}
							<p class="meaning">{item.meaning}</p>
							<dl class="readings">
								{#if item.onyomi.length}
									<dt>{t('lesson.onyomi')}</dt>
									<dd {lang}>{item.onyomi.join('、')}</dd>
								{/if}
								{#if item.kunyomi.length}
									<dt>{t('lesson.kunyomi')}</dt>
									<dd {lang}>{item.kunyomi.join('、')}</dd>
								{/if}
							</dl>
							<p class="muted">{item.reading}</p>
						{:else}
							{#if item.kana}<p class="reading" {lang}>{item.kana}</p>{/if}
							{#if item.reading}
								<p class={item.kana ? 'muted' : 'reading'}>{item.reading}</p>
							{/if}
							{#if item.meaning}
								<p class="meaning">{item.meaning}</p>
							{/if}
							<SpeakButton text={displayText(item, spaced)} {locale} />
						{/if}
					</div>
				</div>
				{#if item.kanji}
					<p class="muted">{t('lesson.kanji', { kanji: item.kanji })}</p>
				{/if}
				<PronunciationCheck language={lang} itemKey={item.key} />
				{#if item.kind === 'kanji' && index === 0}
					<p class="muted">{t('lesson.readingsHelp')}</p>
				{/if}
				{#if item.note}
					<p class="note">{item.note}</p>
				{/if}
				{#if item.examples.length}
					<h2>{t('lesson.examples')}</h2>
					<ul class="examples">
						{#each item.examples as example (example.text)}
							<li>
								<span {lang}>{example.text}</span>
								{#if example.reading}<span class="muted">{example.reading}</span>{/if} – {example.meaning}
								<SpeakButton text={example.text} {locale} />
							</li>
						{/each}
					</ul>
				{/if}
				{#if item.strokes.length}
					<div class="writing">
						<StrokeAnimation strokes={item.strokes} />
						<div>
							<p class="muted">{t('lesson.tryWriting')}</p>
							<WritingPad strokes={item.strokes} guide size={200} ondone={() => {}} />
						</div>
					</div>
				{/if}
			</article>
		{/key}

		<nav class="buttons">
			<button type="button" disabled={index === 0} onclick={() => index--}>
				{t('lesson.back')}
			</button>
			{#if index < group.items.length - 1}
				<button type="button" class="primary" onclick={() => index++}>{t('lesson.next')}</button>
			{:else}
				<button type="button" class="primary" onclick={startPractice}>
					{t('lesson.startPractice')}
				</button>
			{/if}
		</nav>
	{:else if phase === 'practice' && queue.length}
		<p class="muted">{t('lesson.practice')} · {t('review.remaining', { count: queue.length })}</p>
		{#key exerciseRun}
			<Exercise
				skill={queue[0].skill}
				item={queue[0].item}
				pool={group.items}
				{lang}
				{locale}
				{spaced}
				keyboard={language?.keyboard ?? []}
				onresult={(result: { correct: boolean }) => (lastCorrect = result.correct)}
				onnext={nextExercise}
			/>
		{/key}
	{:else if phase === 'done'}
		<h2>{t('lesson.done')}</h2>
		{#if saving}
			<p>{t('lesson.saving')}</p>
		{:else}
			<p>{t('lesson.doneText')}</p>
			<a class="primary" href={resolve('/')}>{t('lesson.home')}</a>
		{/if}
	{/if}
{/if}

<style>
	.muted {
		color: #57606a;
	}

	.note {
		background: #fff8c5;
		padding: 0.5rem 0.75rem;
		border-radius: 6px;
	}

	.warning {
		background: #fff8c5;
		padding: 0.5rem 0.75rem;
		border-radius: 6px;
		font-size: 0.875rem;
	}

	.error {
		color: #cf222e;
	}

	.head {
		display: flex;
		gap: 1.5rem;
		align-items: center;
	}

	.character {
		font-size: 6rem;
		line-height: 1;
	}

	.reading {
		font-size: 2rem;
		margin: 0 0 0.25rem;
	}

	/* Slová sú dlhšie ako jeden znak: menšie písmo, výslovnosť a význam pod slovom. */
	.head.word {
		flex-direction: column;
		align-items: flex-start;
		gap: 0.5rem;
	}

	.head.word .character {
		font-size: 3rem;
	}

	.head.word .reading {
		font-size: 1.25rem;
		color: #57606a;
	}

	.head.word .character.sentence {
		font-size: 1.75rem;
	}

	.grammar {
		background: #fff;
		border: 1px solid #d0d7de;
		border-radius: 8px;
		padding: 0.5rem 1rem;
		margin-bottom: 1rem;
	}

	.grammar summary {
		font-weight: 600;
		cursor: pointer;
	}

	.grammar p {
		margin: 0.5rem 0;
		white-space: pre-line; /* zachová riadky so zoznamom (•) vo vysvetlení */
	}

	.readings {
		display: grid;
		grid-template-columns: auto 1fr;
		gap: 0.15rem 0.6rem;
		margin: 0.25rem 0;
	}

	.readings dt {
		font-size: 0.75rem;
		font-weight: 600;
		color: #57606a;
		align-self: center;
	}

	.readings dd {
		margin: 0;
		font-size: 1.1rem;
	}

	.meaning {
		font-size: 1.5rem;
		font-weight: 600;
		margin: 0 0 0.5rem;
	}

	h2 {
		font-size: 1rem;
		margin: 1rem 0 0.25rem;
	}

	.examples {
		padding-left: 1.25rem;
		margin: 0;
	}

	.examples li {
		margin-bottom: 0.25rem;
	}

	.writing {
		display: flex;
		flex-wrap: wrap;
		gap: 1.5rem;
		align-items: flex-start;
		margin-top: 1rem;
	}

	.writing p {
		margin: 0 0 0.25rem;
	}

	.buttons {
		display: flex;
		gap: 0.5rem;
		margin-top: 1.5rem;
	}

	button,
	a.primary {
		font: inherit;
		padding: 0.5rem 1rem;
		border-radius: 6px;
		border: 1px solid #d0d7de;
		background: #f6f8fa;
		color: inherit;
		cursor: pointer;
		text-decoration: none;
		display: inline-block;
	}

	.primary {
		background: #1f883d;
		border-color: #1f883d;
		color: #fff;
	}

	/* a.primary má vyššiu špecifickosť ako .primary, preto farby zopakujeme. */
	a.primary {
		color: #fff;
		background: #1f883d;
		border-color: #1f883d;
	}
</style>
