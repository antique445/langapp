<!--
	Písanie celej položky znak po znaku (napr. slovo ねこ = ね, potom こ).
	Hotové znaky sa zobrazia vedľa plochy; ondone dostane súčet chýb.
-->
<script lang="ts">
	import { t } from '#lib/i18n.ts';
	import StrokeAnimation from './StrokeAnimation.svelte';
	import WritingPad from './WritingPad.svelte';

	let {
		text,
		charStrokes,
		lang,
		ondone
	}: {
		text: string;
		charStrokes: string[][];
		lang: string;
		ondone: (mistakes: number) => void;
	} = $props();

	// Znaky bez medzier, v rovnakom poradí ako charStrokes.
	const chars = $derived([...text].filter((c) => c.trim() !== ''));
	let index = $state(0);
	let total = 0;
	let showAnimation = $state(false);

	function charDone(mistakes: number) {
		total += mistakes;
		showAnimation = false;
		if (index + 1 < charStrokes.length) index++;
		else {
			index = charStrokes.length;
			ondone(total);
		}
	}
</script>

<div class="word">
	{#if charStrokes.length > 1}
		<p class="written" {lang}>
			{#each chars as char, i (i)}
				<span class:pending={i >= index}>{i < index ? char : '＿'}</span>
			{/each}
		</p>
		<p class="muted">
			{t('writing.char', { n: Math.min(index + 1, chars.length), total: chars.length })}
		</p>
	{/if}
	{#if index < charStrokes.length}
		{#key index}
			<WritingPad strokes={charStrokes[index]} ondone={charDone} />
		{/key}
		<button type="button" class="link" onclick={() => (showAnimation = !showAnimation)}>
			{t('exercise.showAnimation')}
		</button>
		{#if showAnimation}
			<StrokeAnimation strokes={charStrokes[index]} size={120} />
		{/if}
	{/if}
</div>

<style>
	.word {
		display: flex;
		flex-direction: column;
		align-items: flex-start;
		gap: 0.25rem;
	}

	.written {
		font-size: 2rem;
		margin: 0;
		letter-spacing: 0.1em;
	}

	.pending {
		color: #afb8c1;
	}

	.muted {
		color: #57606a;
		margin: 0;
		font-size: 0.875rem;
	}

	.link {
		background: none;
		border: none;
		color: #0969da;
		cursor: pointer;
		font: inherit;
		padding: 0;
	}
</style>
