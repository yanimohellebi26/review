import { sveltekit } from '@sveltejs/kit/vite';
import { defineConfig } from 'vite';

// En développement (`npm run dev`), /api est relayé vers l'API locale,
// comme le fait nginx dans le conteneur.
const apiCible = process.env.RAWVIEW_API_PROXY ?? 'http://localhost:8000';

export default defineConfig({
	plugins: [sveltekit()],
	server: {
		proxy: {
			'/api': {
				target: apiCible,
				changeOrigin: true,
				rewrite: (path) => path.replace(/^\/api/, '')
			}
		}
	}
});
