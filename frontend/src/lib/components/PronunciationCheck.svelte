<!--
	Hovorenie: nahrá výslovnosť položky a ukáže hodnotenie z Azure.
	Zobrazí sa len vtedy, keď je na backende nastavený Azure Speech kľúč.
-->
<script lang="ts">
	import { onDestroy, onMount } from 'svelte';
	import { speechApi, type Assessment } from '#lib/api.ts';
	import { t } from '#lib/i18n.ts';
	import { loadPronunciation, pronunciation, verdict } from '#lib/pronunciation.svelte.ts';
	import { startRecording, type Recording } from '#lib/recorder.ts';

	let { language, itemKey }: { language: string; itemKey: string } = $props();

	/** Najdlhšie nahrávanie; potom sa zastaví samo. */
	const MAX_SECONDS = 8;

	let phase = $state<'idle' | 'recording' | 'sending' | 'done' | 'error'>('idle');
	let result = $state<Assessment | null>(null);
	let errorText = $state('');
	let recording: Recording | null = null;
	let timer: ReturnType<typeof setTimeout> | undefined;

	onMount(() => void loadPronunciation());
	onDestroy(() => {
		clearTimeout(timer);
		recording?.cancel();
	});

	async function start() {
		result = null;
		try {
			recording = await startRecording();
		} catch {
			phase = 'error';
			errorText = t('speaking.micDenied');
			return;
		}
		phase = 'recording';
		timer = setTimeout(() => void stop(), MAX_SECONDS * 1000);
	}

	async function stop() {
		clearTimeout(timer);
		if (!recording) return;
		const current = recording;
		recording = null;
		phase = 'sending';
		try {
			const wav = await current.stop();
			result = await speechApi.assess(language, itemKey, wav);
			phase = 'done';
		} catch {
			phase = 'error';
			errorText = t('speaking.failed');
		}
	}

	const scores = $derived(
		result?.recognized
			? [
					{ label: t('speaking.accuracy'), value: result.accuracy },
					{ label: t('speaking.fluency'), value: result.fluency },
					{ label: t('speaking.completeness'), value: result.completeness }
				].filter((score) => score.value !== null)
			: []
	);
	const level = $derived(result?.score != null ? verdict(result.score) : null);
</script>

{#if pronunciation.enabled}
	<section class="speaking" aria-live="polite">
		{#if phase === 'recording'}
			<button type="button" class="record active" onclick={stop}>
				<span class="dot" aria-hidden="true"></span>{t('speaking.stop')}
			</button>
			<span class="muted">{t('speaking.recording')}</span>
		{:else if phase === 'sending'}
			<span class="muted">{t('speaking.sending')}</span>
		{:else}
			<button type="button" class="record" onclick={start}>
				🎙 {phase === 'idle' ? t('speaking.start') : t('speaking.again')}
			</button>
		{/if}

		{#if phase === 'error'}
			<p class="error">{errorText}</p>
		{/if}

		{#if phase === 'done' && result}
			{#if !result.recognized}
				<p class="error">{t('speaking.notRecognized')}</p>
			{:else}
				<div class="result">
					{#if result.score !== null && level}
						<p class="total">
							<span class="badge {level}">
								{level === 'great' ? '✓' : level === 'good' ? '~' : '↻'}
								{t(`speaking.verdict.${level}`)}
							</span>
							<strong>{Math.round(result.score)}</strong><span class="muted"> / 100</span>
						</p>
					{/if}
					<ul class="meters">
						{#each scores as score (score.label)}
							<li>
								<span>{score.label}</span>
								<span class="track"><span class="fill" style:width="{score.value}%"></span></span>
								<span class="value">{Math.round(score.value ?? 0)}</span>
							</li>
						{/each}
					</ul>
					{#if result.words.length}
						<p class="words">
							{#each result.words as word, i (i)}
								<span
									class="word"
									class:weak={word.error !== 'None' || (word.accuracy ?? 100) < 60}
									lang={language}
									title={word.error !== 'None' ? t(`speaking.error.${word.error}`) : ''}
								>
									{word.word}
									<small>
										{word.error === 'Omission'
											? t('speaking.error.Omission')
											: Math.round(word.accuracy ?? 0)}
									</small>
								</span>
							{/each}
						</p>
					{/if}
					<p class="muted">{t('speaking.heard')} <span lang={language}>{result.text}</span></p>
				</div>
			{/if}
		{/if}
	</section>
{/if}

<style>
	.speaking {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 0.5rem;
		margin: 0.5rem 0;
	}

	.record {
		font: inherit;
		display: inline-flex;
		align-items: center;
		gap: 0.4rem;
		padding: 0.4rem 0.9rem;
		border-radius: 999px;
		border: 1px solid #d0d7de;
		background: #fff;
		cursor: pointer;
		color: inherit;
	}

	.record.active {
		border-color: #cf222e;
	}

	.dot {
		width: 0.6rem;
		height: 0.6rem;
		border-radius: 50%;
		background: #cf222e;
		animation: pulse 1s infinite alternate;
	}

	@keyframes pulse {
		to {
			opacity: 0.3;
		}
	}

	.muted {
		color: #57606a;
	}

	.error {
		color: #cf222e;
		margin: 0;
		width: 100%;
	}

	.result {
		width: 100%;
		max-width: 22rem;
	}

	.total {
		display: flex;
		align-items: baseline;
		gap: 0.5rem;
		margin: 0.25rem 0;
	}

	.total strong {
		font-size: 1.75rem;
	}

	.badge {
		font-size: 0.85rem;
		padding: 0.1rem 0.5rem;
		border-radius: 999px;
		color: #191919;
	}

	.badge.great {
		background: #dafbe1;
	}

	.badge.good {
		background: #fff8c5;
	}

	.badge.retry {
		background: #ffebe9;
	}

	.meters {
		list-style: none;
		padding: 0;
		margin: 0.25rem 0;
		display: grid;
		gap: 0.3rem;
	}

	.meters li {
		display: grid;
		grid-template-columns: 6.5rem 1fr 2rem;
		align-items: center;
		gap: 0.5rem;
		font-size: 0.9rem;
	}

	.track {
		height: 0.5rem;
		border-radius: 999px;
		background: #ddebfb;
		overflow: hidden;
	}

	.fill {
		display: block;
		height: 100%;
		background: #257de0;
		border-radius: 999px;
	}

	.value {
		text-align: right;
		color: #191919;
	}

	.words {
		display: flex;
		flex-wrap: wrap;
		gap: 0.35rem;
		margin: 0.5rem 0;
	}

	.word {
		padding: 0.15rem 0.5rem;
		border-radius: 6px;
		border: 1px solid #d0d7de;
		font-size: 1.1rem;
	}

	.word.weak {
		border-color: #cf222e;
		background: #ffebe9;
	}

	.word small {
		font-size: 0.7rem;
		color: #57606a;
		margin-left: 0.2rem;
	}
</style>
