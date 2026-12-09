<!--
	Otázka s výberom z možností. Po kliknutí ukáže, čo bolo správne,
	a zavolá onanswer(správne?). Možnosti sa zobrazujú v poradí, v akom prídu.
-->
<script lang="ts">
	let {
		options,
		correct,
		lang,
		large = false,
		onanswer
	}: {
		options: string[];
		correct: string;
		/** Jazyk textu možností (kvôli správnemu písmu a čítačkám). */
		lang?: string;
		large?: boolean;
		onanswer: (correct: boolean) => void;
	} = $props();

	let chosen: string | null = $state(null);

	function choose(option: string) {
		if (chosen !== null) return;
		chosen = option;
		onanswer(option === correct);
	}
</script>

<div class="options" class:large>
	{#each options as option (option)}
		<button
			type="button"
			{lang}
			class:correct={chosen !== null && option === correct}
			class:wrong={chosen === option && option !== correct}
			disabled={chosen !== null}
			onclick={() => choose(option)}
		>
			{option}
		</button>
	{/each}
</div>

<style>
	.options {
		display: grid;
		grid-template-columns: repeat(2, 1fr);
		gap: 0.5rem;
		max-width: 22rem;
	}

	button {
		padding: 0.75rem;
		font: inherit;
		font-size: 1.25rem;
		background: #fff;
		border: 1px solid #d0d7de;
		border-radius: 8px;
		cursor: pointer;
		color: inherit;
	}

	.large button {
		font-size: 2rem;
	}

	button:disabled {
		cursor: default;
	}

	.correct {
		background: #dafbe1;
		border-color: #1a7f37;
	}

	.wrong {
		background: #ffebe9;
		border-color: #cf222e;
	}
</style>
