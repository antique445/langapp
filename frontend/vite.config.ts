import { defineConfig } from 'vitest/config';
import adapter from '@sveltejs/adapter-static';
import { sveltekit } from '@sveltejs/kit/vite';

export default defineConfig({
	plugins: [
		sveltekit({
			compilerOptions: {
				// Force runes mode for the project, except for libraries. Can be removed in svelte 6.
				runes: ({ filename }) =>
					filename.split(/[/\\]/).includes('node_modules') ? undefined : true
			},

			// Aplikácia beží ako SPA: build/ sú statické súbory (Cloudflare Pages),
			// dáta načítava z FastAPI backendu. index.html slúži ako záloha pre všetky cesty.
			adapter: adapter({ fallback: 'index.html' })
		})
	],
	server: {
		// Počas vývoja posiela volania /api na lokálny FastAPI backend (bez problémov s CORS).
		proxy: {
			'/api': 'http://localhost:8000'
		}
	},
	test: {
		expect: { requireAssertions: true },
		projects: [
			{
				extends: './vite.config.ts',
				server: {
					// Počas vývoja posiela volania /api na lokálny FastAPI backend (bez problémov s CORS).
					proxy: {
						'/api': 'http://localhost:8000'
					}
				},
				test: {
					name: 'server',
					environment: 'node',
					include: ['src/**/*.{test,spec}.{js,ts}'],
					exclude: ['src/**/*.svelte.{test,spec}.{js,ts}']
				}
			}
		]
	}
});
