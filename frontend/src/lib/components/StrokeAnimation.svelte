<!--
	Animácia poradia ťahov: ťahy sa kreslia postupne v správnom poradí a smere.
	Čísla pri začiatku ťahov ukazujú poradie.
-->
<script lang="ts">
	import { t } from '#lib/i18n.ts';

	let { strokes, size = 160 }: { strokes: string[]; size?: number } = $props();

	// Zmena kľúča prekreslí SVG a tým spustí animáciu odznova.
	let run = $state(0);

	/** Začiatočný bod ťahu z SVG cesty ("M31.01,33c..."), pre číslo ťahu. */
	function start(d: string): { x: number; y: number } {
		const match = /M\s*([\d.]+)[ ,]([\d.]+)/.exec(d);
		return match ? { x: Number(match[1]), y: Number(match[2]) } : { x: 0, y: 0 };
	}
</script>

<div class="wrap">
	{#key run}
		<svg viewBox="0 0 109 109" width={size} height={size} aria-label={t('strokes.animation')}>
			<path class="grid" d="M54.5 0V109M0 54.5H109" />
			{#each strokes as d, i (i)}
				<path class="ghost" {d} />
				<path class="stroke" {d} pathLength="1" style:animation-delay="{i * 0.7}s" />
				<text x={start(d).x - 6} y={start(d).y - 2} class="number">{i + 1}</text>
			{/each}
		</svg>
	{/key}
	<button type="button" class="link" onclick={() => run++}>{t('strokes.replay')}</button>
</div>

<style>
	.wrap {
		display: inline-flex;
		flex-direction: column;
		align-items: center;
		gap: 0.25rem;
	}

	svg {
		background: #fff;
		border: 1px solid #d0d7de;
		border-radius: 8px;
	}

	path {
		fill: none;
		stroke-linecap: round;
		stroke-linejoin: round;
	}

	.grid {
		stroke: #eaeef2;
		stroke-width: 0.5;
		stroke-dasharray: 2 2;
	}

	.ghost {
		stroke: #eaeef2;
		stroke-width: 4;
	}

	.stroke {
		stroke: #1f2328;
		stroke-width: 4;
		stroke-dasharray: 1;
		stroke-dashoffset: 1;
		animation: draw 0.6s ease-in-out forwards;
	}

	.number {
		font-size: 7px;
		fill: #cf222e;
	}

	@keyframes draw {
		to {
			stroke-dashoffset: 0;
		}
	}

	.link {
		background: none;
		border: none;
		color: #0969da;
		cursor: pointer;
		font: inherit;
		font-size: 0.875rem;
	}
</style>
