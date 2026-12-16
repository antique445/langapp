<!--
	Opakovanie kariet, ktoré sú na rade podľa FSRS.
	Výsledok každého cvičenia sa hneď uloží; po dokončení dávky sa načíta ďalšia.
-->
<script lang="ts">
	import { resolve } from '$app/paths';
	import { page } from '$app/state';
	import { api, learningApi, type DueCard, type Language } from '#lib/api.ts';
	import Exercise from '#lib/components/Exercise.svelte';
	import { ratingFor } from '#lib/exercises.ts';
	import { shuffle } from '#lib/random.ts';
	import { t } from '#lib/i18n.ts';

	const lang = $derived(page.params.lang ?? '');

	let cards = $state<DueCard[]>([]);
	let loaded = $state(false);
	let reviewed = $state(0);
	let locale = $state('');
	let language = $state<Language | undefined>();
	let error = $state('');
	let run = $state(0);
	let startedAt = Date.now();

	async function loadBatch() {
		// Zamiešať, aby čítanie a písanie toho istého znaku nešli hneď po sebe.
		cards = shuffle(await learningApi.due(lang, 20));
		loaded = true;
		startedAt = Date.now();
	}

	$effect(() => {
		api
			.languages()
			.then((languages) => {
				language = languages.find((l) => l.code === lang);
				locale = language?.speech_locale ?? lang;
			})
			.then(loadBatch)
			.catch(() => (error = t('error.load')));
	});

	function onresult(card: DueCard, correct: boolean, mistakes: number) {
		const rating = ratingFor(card.skill, correct, mistakes);
		learningApi.review(card.card_id, rating, Date.now() - startedAt).catch(() => {
			error = t('error.load');
		});
		reviewed++;
	}

	async function next() {
		cards = cards.slice(1);
		run++;
		startedAt = Date.now();
		if (cards.length === 0) await loadBatch();
	}
</script>

<h1>{t('review.title')}</h1>

{#if error}
	<p class="error">{error}</p>
{:else if !loaded}
	<p>{t('home.loading')}</p>
{:else if cards.length === 0}
	<p>{reviewed > 0 ? t('review.done') : t('review.empty')}</p>
	<a href={resolve('/')}>{t('lesson.home')}</a>
{:else}
	<p class="muted">{t('review.remaining', { count: cards.length })}</p>
	{#key run}
		{@const card = cards[0]}
		<Exercise
			skill={card.skill}
			item={card.item}
			pool={[card.item, ...card.distractors]}
			{lang}
			{locale}
			spaced={language?.word_spacing ?? false}
			keyboard={language?.keyboard ?? []}
			onresult={(result: { correct: boolean; mistakes: number }) =>
				onresult(card, result.correct, result.mistakes)}
			onnext={next}
		/>
	{/key}
{/if}

<style>
	.muted {
		color: #57606a;
	}

	.error {
		color: #cf222e;
	}
</style>
