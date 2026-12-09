<script lang="ts">
	import { api } from '#lib/api.ts';
	import { t } from '#lib/i18n.ts';

	// Úvodná stránka kostry: overí spojenie s backendom a vypíše dostupné jazyky.
	const health = api.health();
	const languages = api.languages();
</script>

<h1>{t('app.name')}</h1>
<p>{t('app.tagline')}</p>

<h2>{t('home.languages')}</h2>
{#await languages}
	<p>{t('home.loading')}</p>
{:then list}
	<ul>
		{#each list as language (language.code)}
			<li>
				<strong>{language.name}</strong>
				<span lang={language.code}>{language.native_name}</span>
				<small>{t('home.levels', { levels: language.levels.map((l) => l.id).join(', ') })}</small>
			</li>
		{/each}
	</ul>
{:catch}
	<p>{t('api.down')}</p>
{/await}

<p class="status">
	{t('api.status')}:
	{#await health}
		…
	{:then}
		{t('api.ok')}
	{:catch}
		{t('api.down')}
	{/await}
</p>

<style>
	li {
		display: flex;
		flex-wrap: wrap;
		gap: 0.5rem;
		align-items: baseline;
	}

	.status {
		color: #57606a;
		font-size: 0.875rem;
	}
</style>
