// Les deux langues de l'interface. Rien d'autre ici : ce fichier sert aussi à préparer les pages au build.
export type Langue = 'fr' | 'en';

export const SITE = 'https://rawview-kappa.vercel.app';

/** Ce que le HTML dit de la page avant tout script : titre, description, aperçu d'un lien partagé. */
export const PAGES = {
	fr: {
		chemin: '/',
		locale: 'fr_FR',
		titre: 'RAWVIEW, noter une œuvre avant de savoir laquelle',
		description:
			'Un tableau, un air, un film ou un texte sans titre ni auteur. Tu le notes, puis le cartel se découvre.',
		image: '/partage.jpg',
		imageAlt: 'Un tableau au mur, à côté d’un cartel dont le titre et l’auteur sont caviardés',
		sansScript: 'RAWVIEW a besoin de JavaScript pour accrocher les œuvres.'
	},
	en: {
		chemin: '/en/',
		locale: 'en_GB',
		titre: 'RAWVIEW, rate a work before you know what it is',
		description:
			'A painting, a tune, a film or a text with no title and no name. You rate it, then its label is uncovered.',
		image: '/partage-en.jpg',
		imageAlt: 'A painting on a wall, beside a label whose title and artist are blacked out',
		sansScript: 'RAWVIEW needs JavaScript to hang the works.'
	}
} as const;

export const langueDe = (parametre: string | undefined): Langue =>
	parametre === 'en' ? 'en' : 'fr';
