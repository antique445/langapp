<!--
	Skladanie vety z dielikov (tvorba viet). Ťuknutím sa dielik presunie do vety,
	ďalším ťuknutím späť. Po kontrole sa zavolá ondone(správne?).
-->
<script lang="ts">
	import { t } from '#lib/i18n.ts';
	import { shuffle } from '#lib/random.ts';
	import { sentenceTiles } from '#lib/text.ts';

	let { text, lang, ondone }: { text: string; lang: string; ondone: (correct: boolean) => void } =
		$props();

	interface Tile {
		id: number;
		value: string;
	}

	const correctTiles = $derived(sentenceTiles(text));
	// Dieliky dostanú id, aby sa dali rozlíšiť aj rovnaké slová (napr. dvakrát は).
	let available = $state<Tile[]>([]);
	let chosen = $state<Tile[]>([]);
	let checked = $state(false);

	$effect(() => {
		available = shuffle(correctTiles.map((value, id) => ({ id, value })));
		chosen = [];
		checked = false;
	});

	function pick(tile: Tile) {
		if (checked) return;
		available = available.filter((other) => other.id !== tile.id);
		chosen = [...chosen, tile];
	}

	function unpick(tile: Tile) {
		if (checked) return;
		chosen = chosen.filter((other) => other.id !== tile.id);
		available = [...available, tile];
	}

	function check() {
		checked = true;
		ondone(chosen.map((tile) => tile.value).join(' ') === correctTiles.join(' '));
	}
</script>

<div class="builder">
	<div class="sentence" {lang} aria-live="polite">
		{#each chosen as tile (tile.id)}
			<button type="button" class="tile chosen" onclick={() => unpick(tile)} disabled={checked}>
				{tile.value}
			</button>
		{:else}
			<span class="placeholder">…</span>
		{/each}
	</div>
	<div class="tiles" {lang}>
		{#each available as tile (tile.id)}
			<button type="button" class="tile" onclick={() => pick(tile)}>{tile.value}</button>
		{/each}
	</div>
	{#if !checked}
		<button type="button" class="check" disabled={available.length > 0} onclick={check}>
			{t('exercise.check')}
		</button>
	{/if}
</div>

<style>
	.builder {
		display: flex;
		flex-direction: column;
		gap: 0.75rem;
		width: 100%;
		max-width: 26rem;
	}

	.sentence {
		display: flex;
		flex-wrap: wrap;
		gap: 0.35rem;
		min-height: 3rem;
		padding: 0.5rem;
		border-bottom: 2px solid #d0d7de;
	}

	.placeholder {
		color: #afb8c1;
		align-self: center;
	}

	.tiles {
		display: flex;
		flex-wrap: wrap;
		gap: 0.5rem;
		min-height: 2.75rem;
	}

	.tile {
		font: inherit;
		font-size: 1.25rem;
		padding: 0.35rem 0.75rem;
		background: #fff;
		border: 1px solid #d0d7de;
		border-radius: 8px;
		cursor: pointer;
		color: inherit;
	}

	.tile.chosen {
		background: #ddf4ff;
		border-color: #54aeff;
	}

	.tile:disabled {
		cursor: default;
	}

	.check {
		align-self: flex-start;
		font: inherit;
		padding: 0.5rem 1rem;
		border-radius: 6px;
		border: none;
		background: #1f883d;
		color: #fff;
		cursor: pointer;
	}

	.check:disabled {
		background: #94d3a2;
		cursor: default;
	}
</style>
