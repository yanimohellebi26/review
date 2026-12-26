import adapter from '@sveltejs/adapter-static';
import { vitePreprocess } from '@sveltejs/vite-plugin-svelte';

/** @type {import('@sveltejs/kit').Config} */
const config = {
	preprocess: vitePreprocess(),
	kit: {
		// Le build est un dossier statique (une page par langue) servi par nginx,
		// qui relaie /api vers le backend FastAPI.
		// Dossier donné en clair : sans option, l'adaptateur détecte Vercel et écrit dans `.vercel/output`,
		// alors que `vercel.json` attend `frontend/build`.
		adapter: adapter({ pages: 'build', assets: 'build' }),
		// Seuls les scripts du site s'exécutent ; SvelteKit ajoute l'empreinte de celui qui lance la page.
		csp: { mode: 'hash', directives: { 'script-src': ['self'] } }
	}
};

export default config;
