<!--
	Prehľad pokroku v jazyku: súhrnné čísla, naučené položky po balíčkoch
	a počet opakovaní za posledných 30 dní.
-->
<script lang="ts">
	import { page } from '$app/state';
	import { progressApi, type Progress } from '#lib/api.ts';
	import DailyChart from '#lib/components/DailyChart.svelte';
	import { t } from '#lib/i18n.ts';

	const lang = $derived(page.params.lang ?? '');
	let data = $state<Progress | null>(null);
	let error = $state('');

	$effect(() => {
		progressApi
			.get(lang)
			.then((loaded) => (data = loaded))
			.catch(() => (error = t('error.load')));
	});

	const percent = (value: number) => `${Math.round(value * 100)} %`;
</script>

<h1>{t('progress.title')}</h1>

{#if error}
	<p class="error">{error}</p>
{:else if !data}
	<p>{t('home.loading')}</p>
{:else}
	<div class="tiles">
		<div class="tile">
			<span class="label">{t('progress.learned')}</span>
			<span class="value">{data.learned_items}</span>
			<span class="sub">{t('progress.learnedOf', { total: data.total_items })}</span>
		</div>
		<div class="tile">
			<span class="label">{t('progress.due')}</span>
			<span class="value">{data.due_now}</span>
		</div>
		<div class="tile">
			<span class="label">{t('progress.reviews')}</span>
			<span class="value">{data.reviews_30d}</span>
		</div>
		<div class="tile">
			<span class="label">{t('progress.success')}</span>
			<span class="value">
				{data.success_rate_30d === null
					? t('progress.successNone')
					: percent(data.success_rate_30d)}
			</span>
		</div>
	</div>

	<h2>{t('progress.decks')}</h2>
	<ul class="meters">
		{#each data.decks as deck (deck.id)}
			<li>
				<span class="name">{deck.title}</span>
				<span class="track" aria-hidden="true">
					<span class="fill" style:width="{(deck.learned / Math.max(1, deck.total)) * 100}%"></span>
				</span>
				<span class="figure">{deck.learned} / {deck.total}</span>
			</li>
		{/each}
	</ul>

	<h2>{t('progress.daily')}</h2>
	{#if data.reviews_30d === 0}
		<p class="muted">{t('progress.empty')}</p>
	{:else}
		<DailyChart days={data.daily} />
	{/if}
{/if}

<style>
	.error {
		color: #cf222e;
	}

	.muted {
		color: #666666;
	}

	.tiles {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(9rem, 1fr));
		gap: 0.75rem;
	}

	.tile {
		display: flex;
		flex-direction: column;
		background: #fff;
		border: 1px solid #d0d7de;
		border-radius: 8px;
		padding: 0.75rem 1rem;
	}

	.label {
		font-size: 0.8rem;
		color: #666666;
	}

	.value {
		font-size: 1.75rem;
		font-weight: 600;
		color: #191919;
	}

	.sub {
		font-size: 0.8rem;
		color: #666666;
	}

	h2 {
		font-size: 1.1rem;
		margin-top: 1.5rem;
	}

	.meters {
		list-style: none;
		padding: 0;
		display: grid;
		gap: 0.6rem;
	}

	.meters li {
		display: grid;
		grid-template-columns: minmax(8rem, 14rem) 1fr auto;
		gap: 0.75rem;
		align-items: center;
	}

	/* Na úzkej obrazovke ide pruh pod názov. */
	@media (max-width: 32rem) {
		.meters li {
			grid-template-columns: 1fr auto;
		}

		.track {
			grid-column: 1 / -1;
			grid-row: 2;
		}
	}

	.track {
		height: 8px;
		background: #ddebfb; /* svetlý krok tej istej modrej ako výplň */
		border-radius: 4px;
		overflow: hidden;
	}

	.fill {
		display: block;
		height: 100%;
		background: #257de0;
		border-radius: 4px;
	}

	.figure {
		font-variant-numeric: tabular-nums;
		color: #191919;
		font-size: 0.875rem;
	}
</style>
