<!--
	Hovorenie: vidíš preklad naučenej vety a povieš ju nahlas v cudzom jazyku.
	S Azure sa nahrávka ohodnotí voči správnej vete; bez neho si odpoveď overíš sám.
	Nie je to karta FSRS: je to voľné precvičovanie toho, čo už poznáš.
-->
<script lang="ts">
	import { resolve } from '$app/paths';
	import { page } from '$app/state';
	import { api, learningApi, type Item, type Language } from '#lib/api.ts';
	import PronunciationCheck from '#lib/components/PronunciationCheck.svelte';
	import SpeakButton from '#lib/components/SpeakButton.svelte';
	import { t } from '#lib/i18n.ts';
	import { loadPronunciation, pronunciation } from '#lib/pronunciation.svelte.ts';
	import { shuffle } from '#lib/random.ts';
	import { displayText, sentenceTiles } from '#lib/text.ts';

	const lang = $derived(page.params.lang ?? '');

	let items = $state<Item[]>([]);
	let language = $state<Language | undefined>();
	let loaded = $state(false);
	let error = $state('');
	let index = $state(0);
	let showHint = $state(false);
	let revealed = $state(false);

	const spaced = $derived(language?.word_spacing ?? false);
	const locale = $derived(language?.speech_locale ?? lang);
	const item = $derived(items[index]);
	const isSentence = $derived(item?.kind === 'sentences' || item?.kind === 'texts');
	// Nápoveda: slová vety v náhodnom poradí (pri slovíčku prvé písmeno).
	const hint = $derived(
		item
			? isSentence
				? shuffle(sentenceTiles(item.text).map((tile) => tile.replace(/[。、？！.,?!¿¡]/g, '')))
				: [`${[...item.text][0]}…`]
			: []
	);

	async function load() {
		loaded = false;
		index = 0;
		reset();
		items = await learningApi.speaking(lang, 10);
		loaded = true;
	}

	function reset() {
		showHint = false;
		revealed = false;
	}

	function next() {
		index++;
		reset();
	}

	$effect(() => {
		void loadPronunciation();
		api
			.languages()
			.then((languages) => (language = languages.find((l) => l.code === lang)))
			.then(load)
			.catch(() => (error = t('error.load')));
	});
</script>

<h1>🎙 {t('speak.title')}</h1>

{#if error}
	<p class="error">{error}</p>
{:else if !loaded}
	<p>{t('home.loading')}</p>
{:else if items.length === 0}
	<p>{t('speak.empty')}</p>
	<a href={resolve('/')}>{t('lesson.home')}</a>
{:else if !item}
	<p>{t('speak.done', { count: items.length })}</p>
	<nav class="buttons">
		<button type="button" class="primary" onclick={() => void load()}>{t('speak.again')}</button>
		<a href={resolve('/')}>{t('lesson.home')}</a>
	</nav>
{:else}
	<p class="muted">
		{t('speak.intro')}
		{#if pronunciation.enabled}{t('speak.introAzure')}{/if}
	</p>
	<p class="muted">{t('speak.of', { n: index + 1, total: items.length })}</p>

	{#key item.key}
		<article class="card">
			<p class="prompt">{t('speak.say', { meaning: item.meaning ?? '' })}</p>

			{#if showHint}
				<p class="muted small">{t('speak.hintWords')}</p>
				<p class="hint" {lang}>
					{#each hint as word, i (i)}<span>{word}</span>{/each}
				</p>
			{:else if !revealed}
				<button type="button" onclick={() => (showHint = true)}>💡 {t('speak.hint')}</button>
			{/if}

			<PronunciationCheck language={lang} itemKey={item.key} />

			{#if revealed}
				<div class="answer">
					<p class="text" {lang}>{displayText(item, spaced)}</p>
					{#if item.kana}<p class="muted" {lang}>{item.kana}</p>{/if}
					{#if item.reading}<p class="muted">{item.reading}</p>{/if}
					<SpeakButton text={displayText(item, spaced)} {locale} />
				</div>
				<nav class="buttons">
					<button type="button" class="primary" onclick={next}>{t('speak.next')}</button>
				</nav>
			{:else}
				<nav class="buttons">
					<button type="button" class="primary" onclick={() => (revealed = true)}>
						{t('speak.reveal')}
					</button>
				</nav>
			{/if}
		</article>
	{/key}
{/if}

<style>
	.muted {
		color: #57606a;
	}

	.small {
		font-size: 0.875rem;
		margin-bottom: 0.25rem;
	}

	.error {
		color: #cf222e;
	}

	.card {
		display: flex;
		flex-direction: column;
		align-items: flex-start;
		gap: 0.75rem;
		padding: 1rem;
		background: #fff;
		border: 1px solid #d0d7de;
		border-radius: 8px;
	}

	.prompt {
		font-size: 1.25rem;
		font-weight: 600;
		margin: 0;
	}

	.hint {
		display: flex;
		flex-wrap: wrap;
		gap: 0.4rem;
		margin: 0;
		font-size: 1.25rem;
	}

	.hint span {
		padding: 0.15rem 0.5rem;
		border: 1px dashed #d0d7de;
		border-radius: 6px;
	}

	.answer {
		width: 100%;
		padding: 0.75rem 1rem;
		border-radius: 8px;
		background: #dafbe1;
		box-sizing: border-box;
	}

	.answer p {
		margin: 0 0 0.25rem;
	}

	.answer .text {
		font-size: 1.75rem;
	}

	.buttons {
		display: flex;
		align-items: center;
		gap: 0.75rem;
	}

	button {
		font: inherit;
		padding: 0.5rem 1rem;
		border-radius: 6px;
		border: 1px solid #d0d7de;
		background: #f6f8fa;
		cursor: pointer;
	}

	.primary {
		background: #1f883d;
		border-color: #1f883d;
		color: #fff;
	}
</style>
