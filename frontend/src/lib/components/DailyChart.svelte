<!--
	Stĺpcový graf počtu opakovaní za deň (jedna séria, jedna farba).
	Stĺpce majú zaoblený vrch a 2 px medzery; pri prechode myšou alebo
	fokuse sa ukáže popis s dátumom a počtami. Pod grafom je tabuľka.
-->
<script lang="ts">
	import type { DayStats } from '#lib/api.ts';
	import { t } from '#lib/i18n.ts';

	let { days }: { days: DayStats[] } = $props();

	const HEIGHT = 120;
	const max = $derived(Math.max(1, ...days.map((d) => d.reviews)));
	let active = $state<number | null>(null);

	function label(day: DayStats): string {
		const date = new Date(day.date + 'T00:00:00').toLocaleDateString('sk-SK', {
			day: 'numeric',
			month: 'numeric'
		});
		return t('progress.tooltip', { date, reviews: day.reviews, correct: day.correct });
	}

	/** Výška stĺpca v px; nenulová hodnota má aspoň 2 px, aby bola viditeľná. */
	function barHeight(value: number): number {
		return value === 0 ? 0 : Math.max(2, Math.round((value / max) * HEIGHT));
	}
</script>

<div class="viz-root">
	<div class="plot" style:height="{HEIGHT}px">
		{#each days as day, i (day.date)}
			<!-- Celý stĺpec (aj prázdny) je cieľ pre myš, nielen vyfarbená časť. -->
			<button
				type="button"
				class="slot"
				aria-label={label(day)}
				onmouseenter={() => (active = i)}
				onmouseleave={() => (active = null)}
				onfocus={() => (active = i)}
				onblur={() => (active = null)}
			>
				<div class="bar" style:height="{barHeight(day.reviews)}px"></div>
				{#if active === i}
					<div class="tooltip" class:left={i > days.length / 2}>{label(day)}</div>
				{/if}
			</button>
		{/each}
	</div>
	<div class="axis">
		<span>
			{new Date(days[0].date + 'T00:00:00').toLocaleDateString('sk-SK', {
				day: 'numeric',
				month: 'numeric'
			})}
		</span>
		<span>{t('progress.count')}: max {max}</span>
		<span>
			{new Date(days[days.length - 1].date + 'T00:00:00').toLocaleDateString('sk-SK', {
				day: 'numeric',
				month: 'numeric'
			})}
		</span>
	</div>

	<details>
		<summary>{t('progress.table')}</summary>
		<table>
			<thead>
				<tr>
					<th>{t('progress.date')}</th>
					<th>{t('progress.count')}</th>
					<th>{t('progress.correct')}</th>
				</tr>
			</thead>
			<tbody>
				{#each days.filter((d) => d.reviews > 0) as day (day.date)}
					<tr>
						<td>{day.date}</td>
						<td>{day.reviews}</td>
						<td>{day.correct}</td>
					</tr>
				{/each}
			</tbody>
		</table>
	</details>
</div>

<style>
	.viz-root {
		--surface-1: #ffffff;
		--text-primary: #191919;
		--text-secondary: #666666;
		--series-1: #257de0;
		--grid: #eaeef2;
	}

	.plot {
		display: flex;
		align-items: flex-end;
		gap: 2px; /* medzera medzi stĺpcami vo farbe pozadia */
		padding: 0 2px;
		background: var(--surface-1);
		border-bottom: 1px solid var(--grid);
	}

	.slot {
		/* tlačidlo bez vlastného vzhľadu: slúži len ako cieľ pre myš a klávesnicu */
		appearance: none;
		background: none;
		border: none;
		padding: 0;
		cursor: default;
		position: relative;
		flex: 1;
		height: 100%;
		display: flex;
		align-items: flex-end;
		outline: none;
	}

	.slot:focus-visible {
		box-shadow: 0 0 0 2px var(--series-1);
	}

	.bar {
		width: 100%;
		background: var(--series-1);
		border-radius: 4px 4px 0 0; /* zaoblený je len vrch, spodok sedí na osi */
	}

	.tooltip {
		position: absolute;
		bottom: calc(100% + 4px);
		left: 0;
		z-index: 1;
		white-space: nowrap;
		background: var(--text-primary);
		color: var(--surface-1);
		font-size: 0.75rem;
		padding: 0.25rem 0.5rem;
		border-radius: 4px;
		pointer-events: none;
	}

	.tooltip.left {
		left: auto;
		right: 0;
	}

	.axis {
		display: flex;
		justify-content: space-between;
		font-size: 0.75rem;
		color: var(--text-secondary);
		margin-top: 0.25rem;
	}

	details {
		margin-top: 0.5rem;
		font-size: 0.875rem;
	}

	summary {
		cursor: pointer;
		color: #0969da;
	}

	table {
		border-collapse: collapse;
		margin-top: 0.5rem;
	}

	th,
	td {
		text-align: right;
		padding: 0.15rem 0.75rem;
		border-bottom: 1px solid var(--grid);
	}

	th:first-child,
	td:first-child {
		text-align: left;
	}
</style>
