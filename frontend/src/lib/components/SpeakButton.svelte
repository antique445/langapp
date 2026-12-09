<!-- Tlačidlo, ktoré nahlas prečíta text v cieľovom jazyku. -->
<script lang="ts">
	import { t } from '#lib/i18n.ts';
	import { speak } from '#lib/speech.ts';

	let {
		text,
		locale = 'ja-JP',
		label
	}: { text: string; locale?: string; label?: string } = $props();
</script>

<button type="button" class="speak" onclick={() => speak(text, locale)} title={t('speech.play')}>
	🔊 {label ?? ''}
</button>

<style>
	.speak {
		font: inherit;
		background: #f6f8fa;
		border: 1px solid #d0d7de;
		border-radius: 999px;
		padding: 0.25rem 0.75rem;
		cursor: pointer;
		color: inherit;
	}
</style>
