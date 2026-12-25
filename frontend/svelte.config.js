import adapter from '@sveltejs/adapter-static';
import { vitePreprocess } from '@sveltejs/vite-plugin-svelte';

/** @type {import('@sveltejs/kit').Config} */
const config = {
	preprocess: vitePreprocess(),
	kit: {
		// Application monopage : le build est un dossier statique servi par nginx,
		// qui relaie /api vers le backend FastAPI.
		adapter: adapter({ fallback: 'index.html' }),
		// Seuls les scripts du site s'exécutent ; SvelteKit ajoute l'empreinte de celui qui lance la page.
		csp: { mode: 'hash', directives: { 'script-src': ['self'] } }
	}
};

export default config;
