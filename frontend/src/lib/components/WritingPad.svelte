<!--
	Plocha na písanie znaku prstom alebo myšou.

	Každý ťah sa hneď skontroluje voči ďalšiemu vzorovému ťahu (tvar, poloha, smer).
	Správny ťah sa vykreslí úhľadne podľa vzoru, nesprávny zmizne a započíta sa chyba.
	Po dvoch chybách na tom istom ťahu sa ukáže nápoveda.
-->
<script lang="ts">
	import { t } from '#lib/i18n.ts';
	import { checkStroke, samplePath, type Point } from '#lib/strokes.ts';

	let {
		strokes,
		guide = false,
		size = 260,
		ondone
	}: {
		strokes: string[];
		/** Zobraziť vzor na obťahovanie (pri učení), alebo písať naslepo (pri opakovaní). */
		guide?: boolean;
		size?: number;
		ondone: (mistakes: number) => void;
	} = $props();

	let svg: SVGSVGElement;
	let modelPaths: SVGPathElement[] = $state([]);

	let done = $state(0); // počet správne napísaných ťahov
	let mistakes = $state(0);
	let mistakesOnStroke = $state(0);
	let current: Point[] = $state([]);
	let message = $state('');
	let finished = $state(false);

	function toSvgPoint(event: PointerEvent): Point {
		const matrix = svg.getScreenCTM();
		if (!matrix) return { x: 0, y: 0 };
		const p = new DOMPoint(event.clientX, event.clientY).matrixTransform(matrix.inverse());
		return { x: p.x, y: p.y };
	}

	function onDown(event: PointerEvent) {
		if (finished) return;
		svg.setPointerCapture(event.pointerId);
		current = [toSvgPoint(event)];
		message = '';
	}

	function onMove(event: PointerEvent) {
		if (current.length === 0) return;
		current = [...current, toSvgPoint(event)];
	}

	function onUp() {
		if (current.length === 0) return;
		const result = checkStroke(current, samplePath(modelPaths[done]));
		current = [];
		if (result.ok) {
			done++;
			mistakesOnStroke = 0;
			if (done === strokes.length) {
				finished = true;
				ondone(mistakes);
			}
		} else {
			mistakes++;
			mistakesOnStroke++;
			message = result.reversed ? t('writing.reversed') : t('writing.wrong');
		}
	}

	export function reset() {
		done = 0;
		mistakes = 0;
		mistakesOnStroke = 0;
		current = [];
		message = '';
		finished = false;
	}

	const polyline = $derived(current.map((p) => `${p.x},${p.y}`).join(' '));
</script>

<div class="pad">
	<svg
		bind:this={svg}
		viewBox="0 0 109 109"
		width={size}
		height={size}
		role="img"
		aria-label={t('writing.pad')}
		onpointerdown={onDown}
		onpointermove={onMove}
		onpointerup={onUp}
		onpointercancel={onUp}
	>
		<path class="grid" d="M54.5 0V109M0 54.5H109" />
		{#each strokes as d, i (i)}
			<!-- Neviditeľné vzory slúžia na kontrolu ťahov. -->
			<path bind:this={modelPaths[i]} {d} class="model" />
			{#if guide && i >= done}
				<path {d} class="guide" />
			{/if}
			{#if i === done && mistakesOnStroke >= 2 && !finished}
				<path {d} class="hint" />
			{/if}
			{#if i < done}
				<path {d} class="written" />
			{/if}
		{/each}
		{#if polyline}
			<polyline points={polyline} class="drawing" />
		{/if}
	</svg>
	<p class="status" aria-live="polite">
		{#if message}
			<span class="error">{message}</span>
		{:else if finished}
			{mistakes === 0 ? t('writing.perfect') : t('writing.done', { mistakes })}
		{:else}
			{t('writing.progress', { done, total: strokes.length })}
		{/if}
	</p>
</div>

<style>
	.pad {
		display: inline-flex;
		flex-direction: column;
		align-items: center;
	}

	svg {
		background: #fff;
		border: 1px solid #d0d7de;
		border-radius: 8px;
		touch-action: none; /* na mobile sa pri písaní nebude posúvať stránka */
		cursor: crosshair;
		max-width: 100%;
		height: auto;
	}

	path,
	polyline {
		fill: none;
		stroke-linecap: round;
		stroke-linejoin: round;
	}

	.grid {
		stroke: #eaeef2;
		stroke-width: 0.5;
		stroke-dasharray: 2 2;
	}

	.model {
		stroke: none;
	}

	.guide {
		stroke: #d8dee4;
		stroke-width: 5;
	}

	.hint {
		stroke: #fd8c73;
		stroke-width: 3;
		stroke-dasharray: 3 3;
	}

	.written {
		stroke: #1f2328;
		stroke-width: 4;
	}

	.drawing {
		stroke: #0969da;
		stroke-width: 4;
	}

	.status {
		min-height: 1.5em;
		margin: 0.25rem 0 0;
		font-size: 0.875rem;
		color: #57606a;
	}

	.error {
		color: #cf222e;
	}
</style>
