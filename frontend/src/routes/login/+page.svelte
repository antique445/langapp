<script lang="ts">
	import { goto } from '$app/navigation';
	import { resolve } from '$app/paths';
	import { ApiError } from '#lib/api.ts';
	import { t } from '#lib/i18n.ts';
	import { login } from '#lib/session.svelte.ts';

	let username = $state('');
	let password = $state('');
	let error = $state('');
	let submitting = $state(false);

	async function onSubmit(event: SubmitEvent) {
		event.preventDefault();
		error = '';
		submitting = true;
		try {
			await login(username, password);
			await goto(resolve('/'));
		} catch (e) {
			error = e instanceof ApiError && e.status === 401 ? t('auth.invalid') : t('auth.error');
		} finally {
			submitting = false;
		}
	}
</script>

<h1>{t('app.name')}</h1>
<p>{t('app.tagline')}</p>

<form onsubmit={onSubmit}>
	<h2>{t('auth.title')}</h2>
	<label>
		{t('auth.username')}
		<input bind:value={username} name="username" autocomplete="username" required />
	</label>
	<label>
		{t('auth.password')}
		<input
			bind:value={password}
			name="password"
			type="password"
			autocomplete="current-password"
			required
		/>
	</label>
	{#if error}
		<p class="error" role="alert">{error}</p>
	{/if}
	<button type="submit" disabled={submitting}>
		{submitting ? t('auth.submitting') : t('auth.submit')}
	</button>
</form>

<style>
	form {
		display: grid;
		gap: 0.75rem;
		max-width: 20rem;
	}

	label {
		display: grid;
		gap: 0.25rem;
	}

	input {
		padding: 0.5rem;
		font: inherit;
	}

	.error {
		color: #cf222e;
		margin: 0;
	}
</style>
