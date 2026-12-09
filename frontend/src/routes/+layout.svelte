<script lang="ts">
	import type { LayoutProps } from './$types';
	import { t } from '#lib/i18n.ts';

	let { children }: LayoutProps = $props();
</script>

<svelte:head>
	<title>{t('app.name')}</title>
</svelte:head>

<main>
	{@render children()}
</main>

<style>
	:global(body) {
		margin: 0;
		font-family: system-ui, sans-serif;
		line-height: 1.5;
		color: #1f2328;
		background: #fafafa;
	}

	main {
		max-width: 48rem;
		margin: 0 auto;
		padding: 1.5rem 1rem;
	}
</style>
