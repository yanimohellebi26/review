import type { Handle } from '@sveltejs/kit';
import { langueDe, PAGES, SITE } from '$lib/langue';

const echapper = (s: string) =>
	s.replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;');

/** Au build, remplit les repères %rv.…% de app.html dans la langue de la page. */
export const handle: Handle = ({ event, resolve }) => {
	const langue = langueDe(event.params.lang);
	const page = PAGES[langue];
	const valeurs: Record<string, string> = {
		...page,
		langue,
		url: SITE + page.chemin,
		urlFr: SITE + PAGES.fr.chemin,
		urlEn: SITE + PAGES.en.chemin,
		image: SITE + page.image
	};
	return resolve(event, {
		transformPageChunk: ({ html }) =>
			html.replace(/%rv\.(\w+)%/g, (_, cle: string) => echapper(valeurs[cle] ?? ''))
	});
};
