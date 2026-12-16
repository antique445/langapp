<!--
	Písanie slova na klávesnici (jazyky v latinke). Pod poľom sú tlačidlá
	so znakmi, ktoré na bežnej klávesnici chýbajú (á, ñ, ¿…).
	Po kontrole zavolá ondone(počet chýb): 0 = presne, 1 = len diakritika, 3 = zle.
-->
<script lang="ts">
	import { t } from '#lib/i18n.ts';
	import { compareTyped, typedMistakes, type TypedResult } from '#lib/typing.ts';

	let {
		answer,
		lang,
		keyboard = [],
		ondone
	}: {
		answer: string;
		lang: string;
		keyboard?: string[];
		ondone: (mistakes: number) => void;
	} = $props();

	let value = $state('');
	let result = $state<TypedResult | null>(null);
	let input: HTMLInputElement | undefined = $state();

	/** Vloží znak na miesto kurzora a vráti doň zameranie. */
	function insert(char: string) {
		if (!input || result) return;
		const start = input.selectionStart ?? value.length;
		const end = input.selectionEnd ?? value.length;
		value = value.slice(0, start) + char + value.slice(end);
		const position = start + char.length;
		queueMicrotask(() => {
			input?.focus();
			input?.setSelectionRange(position, position);
		});
	}

	function check(event: SubmitEvent) {
		event.preventDefault();
		if (result || value.trim() === '') return;
		result = compareTyped(value, answer);
		ondone(typedMistakes(result));
	}
</script>

<form class="typing" onsubmit={check}>
	<input
		bind:this={input}
		bind:value
		{lang}
		autocomplete="off"
		autocapitalize="off"
		spellcheck="false"
		readonly={result !== null}
		aria-label={t('exercise.typeHere')}
		placeholder={t('exercise.typeHere')}
	/>
	{#if keyboard.length && !result}
		<div class="keys">
			{#each keyboard as char (char)}
				<button type="button" onclick={() => insert(char)}>{char}</button>
			{/each}
		</div>
	{/if}
	{#if !result}
		<button type="submit" class="check" disabled={value.trim() === ''}>
			{t('exercise.check')}
		</button>
	{:else if result === 'accents'}
		<p class="hint">{t('exercise.accents', { answer })}</p>
	{/if}
</form>

<style>
	.typing {
		display: flex;
		flex-direction: column;
		gap: 0.5rem;
		width: 100%;
		max-width: 22rem;
	}

	input {
		font: inherit;
		font-size: 1.5rem;
		padding: 0.4rem 0.6rem;
		border: 1px solid #d0d7de;
		border-radius: 6px;
	}

	.keys {
		display: flex;
		flex-wrap: wrap;
		gap: 0.35rem;
	}

	.keys button {
		font: inherit;
		min-width: 2.5rem;
		padding: 0.35rem 0.5rem;
		border: 1px solid #d0d7de;
		border-radius: 6px;
		background: #f6f8fa;
		cursor: pointer;
	}

	.check {
		align-self: flex-start;
		font: inherit;
		padding: 0.5rem 1rem;
		border-radius: 6px;
		border: none;
		background: #0969da;
		color: #fff;
		cursor: pointer;
	}

	.check:disabled {
		opacity: 0.5;
		cursor: default;
	}

	.hint {
		margin: 0;
		color: #9a6700;
	}
</style>
