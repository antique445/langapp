<script lang="ts">
	import { resolve } from '$app/paths';
	import {
		api,
		learningApi,
		type DeckSummary,
		type Language,
		type ReviewSummary
	} from '#lib/api.ts';
	import { t } from '#lib/i18n.ts';

	// Prehľad: pre každý jazyk opakovanie na dnes a lekcie v balíčkoch.
	interface Overview {
		language: Language;
		summary: ReviewSummary;
		decks: DeckSummary[];
	}

	const overview: Promise<Overview[]> = api.languages().then((languages) =>
		Promise.all(
			languages.map(async (language) => ({
				language,
				summary: await learningApi.summary(language.code),
				decks: await learningApi.decks(language.code)
			}))
		)
	);

	function formatTime(iso: string): string {
		return new Date(iso).toLocaleString('sk-SK', {
			weekday: 'short',
			hour: '2-digit',
			minute: '2-digit'
		});
	}

	/** Prvá nenaučená lekcia v balíčku je odporúčaná ďalšia. */
	function nextGroupId(deck: DeckSummary): string | undefined {
		return deck.groups.find((group) => !group.learned)?.id;
	}
</script>

{#await overview}
	<p>{t('home.loading')}</p>
{:then list}
	{#each list as { language, summary, decks } (language.code)}
		<section>
			<h1>
				{language.name}
				<span lang={language.code} class="native">{language.native_name}</span>
			</h1>

			<div class="review">
				<h2>
					{t('home.review')}
					<a class="progress-link" href={resolve('/speak/[lang]', { lang: language.code })}>
						🎙 {t('nav.speaking')}
					</a>
					<a class="progress-link" href={resolve('/progress/[lang]', { lang: language.code })}>
						{t('nav.progress')} →
					</a>
				</h2>
				{#if summary.due > 0}
					<p>{t('home.reviewDue', { count: summary.due })}</p>
					<a class="primary" href={resolve('/review/[lang]', { lang: language.code })}>
						{t('home.reviewStart')}
					</a>
				{:else}
					<p>{t('home.reviewNone')}</p>
					{#if summary.next_due}
						<p class="muted">{t('home.reviewNext', { time: formatTime(summary.next_due) })}</p>
					{/if}
				{/if}
			</div>

			{#each decks as deck (deck.id)}
				{@const next = nextGroupId(deck)}
				<h2>{deck.title} <small class="muted">{deck.level}</small></h2>
				<p class="muted">{deck.description}</p>
				<ul class="groups">
					{#each deck.groups as group (group.id)}
						<li class:next={group.id === next}>
							<a
								href={resolve('/learn/[lang]/[deck]/[group]', {
									lang: language.code,
									deck: deck.id,
									group: group.id
								})}
							>
								<span class="preview" lang={language.code}>{group.preview}</span>
								<span class="title">{group.title}</span>
								{#if group.learned}
									<span class="badge done">✓ {t('home.learned')}</span>
								{:else if group.id === next}
									<span class="badge">{t('home.next')}</span>
								{/if}
							</a>
						</li>
					{/each}
				</ul>
			{/each}
		</section>
	{/each}
{:catch}
	<p class="error">{t('error.load')}</p>
{/await}

<style>
	h1 {
		margin-bottom: 0.5rem;
	}

	.native {
		font-weight: 400;
		color: #57606a;
		margin-left: 0.5rem;
	}

	.muted {
		color: #57606a;
	}

	.error {
		color: #cf222e;
	}

	.review {
		background: #fff;
		border: 1px solid #d0d7de;
		border-radius: 8px;
		padding: 0.75rem 1rem 1rem;
		margin-bottom: 1.5rem;
	}

	.review h2 {
		margin: 0 0 0.25rem;
		font-size: 1.1rem;
		display: flex;
		justify-content: space-between;
		align-items: baseline;
	}

	.progress-link {
		font-size: 0.875rem;
		font-weight: 400;
		color: #0969da;
		text-decoration: none;
	}

	.review p {
		margin: 0 0 0.5rem;
	}

	.primary {
		display: inline-block;
		padding: 0.5rem 1rem;
		border-radius: 6px;
		background: #1f883d;
		color: #fff;
		text-decoration: none;
	}

	.groups {
		list-style: none;
		padding: 0;
		display: grid;
		gap: 0.5rem;
	}

	.groups a {
		display: flex;
		flex-wrap: wrap;
		gap: 0.75rem;
		align-items: center;
		padding: 0.6rem 0.9rem;
		background: #fff;
		border: 1px solid #d0d7de;
		border-radius: 8px;
		color: inherit;
		text-decoration: none;
	}

	.groups li.next a {
		border-color: #1f883d;
		box-shadow: 0 0 0 1px #1f883d;
	}

	.preview {
		font-size: 1.4rem;
		min-width: 9rem;
	}

	.title {
		flex: 1;
	}

	.badge {
		font-size: 0.8rem;
		padding: 0.1rem 0.5rem;
		border-radius: 999px;
		background: #ddf4ff;
		color: #0969da;
	}

	.badge.done {
		background: #dafbe1;
		color: #1a7f37;
	}
</style>
