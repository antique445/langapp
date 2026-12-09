<script lang="ts">
	import { goto } from '$app/navigation';
	import { resolve } from '$app/paths';
	import { page } from '$app/state';
	import type { LayoutProps } from './$types';
	import { t } from '#lib/i18n.ts';
	import { loadSession, logout, session } from '#lib/session.svelte.ts';

	let { children }: LayoutProps = $props();

	// Pri štarte zistíme, kto je prihlásený.
	loadSession().catch(() => {
		// Server nebeží: stránka sa zobrazí a ukáže stav servera.
	});

	// Neprihláseného používateľa pošleme na prihlásenie, prihláseného preč z neho.
	$effect(() => {
		if (!session.ready) return;
		const onLogin = page.url.pathname === '/login';
		if (!session.user && !onLogin) void goto(resolve('/login'));
		if (session.user && onLogin) void goto(resolve('/'));
	});

	async function onLogout() {
		await logout();
		await goto(resolve('/login'));
	}
</script>

<svelte:head>
	<title>{t('app.name')}</title>
</svelte:head>

{#if session.user}
	<header>
		<a href={resolve('/')} class="brand">{t('app.name')}</a>
		<span>{t('auth.greeting', { name: session.user.display_name })}</span>
		<button type="button" onclick={onLogout}>{t('auth.logout')}</button>
	</header>
{/if}

<main>
	{#if session.ready}
		{@render children()}
	{:else}
		<p>{t('home.loading')}</p>
	{/if}
</main>

<style>
	:global(body) {
		margin: 0;
		font-family: system-ui, sans-serif;
		line-height: 1.5;
		color: #1f2328;
		background: #fafafa;
	}

	header {
		display: flex;
		gap: 1rem;
		align-items: center;
		max-width: 48rem;
		margin: 0 auto;
		padding: 0.75rem 1rem;
		border-bottom: 1px solid #d0d7de;
	}

	.brand {
		margin-right: auto;
		font-weight: 700;
		color: inherit;
		text-decoration: none;
	}

	main {
		max-width: 48rem;
		margin: 0 auto;
		padding: 1.5rem 1rem;
	}
</style>
