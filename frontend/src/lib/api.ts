import type { Langue } from './langue';

// Client de l'API RAWVIEW. Par défaut, même origine via /api (proxy nginx ou Vite).
const BASE = (import.meta.env.VITE_API_URL as string | undefined)?.replace(/\/$/, '') || '/api';

export type Media = {
	genre: 'audio' | 'video' | 'image';
	url: string;
	affiche: string | null;
	largeur: number | null;
	hauteur: number | null;
	duree: number | null;
	onde: number[] | null;
};
export type Credit = { texte: string; licence: string; licence_url: string; source: string };

export type OeuvreMasquee = {
	id: string;
	type: string;
	indice: string;
	media: Media | null;
	en: { indice: string } | null;
};
export type OeuvreRevelee = OeuvreMasquee & {
	titre: string;
	auteur: string;
	annee: number | null;
	credit: Credit | null;
	en: { indice: string; titre: string; credit: string } | null;
};

export type Terme = { terme: string; poids: number };
export type Signal = { code: string; libelle: string; explication: string; indices: string[] };

export type Communaute = {
	nb_avis: number;
	nb_exemples: number;
	moyenne: number | null;
	repartition: Record<string, number>;
	sentiments: Record<string, number>;
	signaux: Record<string, number>;
	avis: {
		note: number;
		texte: string;
		texte_en: string | null;
		sentiment: string;
		exemple: boolean;
	}[];
};

export type Revelation = {
	avis_id: number;
	note: number;
	analyse: {
		langue: string;
		/** null : texte dans une langue que le moteur ne lit pas. */
		sentiment: { score: number; label: string; termes: Terme[] } | null;
		signaux: Signal[];
	};
	oeuvre: OeuvreRevelee;
	communaute: Communaute;
	ecart: number | null;
};

export type Profil = {
	nb_avis: number;
	nb_comparables: number;
	note_moyenne: number | null;
	ecart_moyen: number | null;
	ecart_absolu_moyen: number | null;
	profil: string;
	description: string;
	signaux_frequents: { code: string; nb: number }[];
	historique: {
		oeuvre: string;
		oeuvre_en: string | null;
		type: string;
		note: number;
		moyenne_autres: number | null;
	}[];
};

export class ApiError extends Error {
	constructor(
		public status: number,
		message: string
	) {
		super(message);
	}
}

async function appel<T>(chemin: string, init?: RequestInit): Promise<T> {
	const reponse = await fetch(`${BASE}${chemin}`, {
		...init,
		headers: { 'Content-Type': 'application/json', ...(init?.headers ?? {}) }
	});
	if (!reponse.ok) {
		let message = `Erreur ${reponse.status}`;
		try {
			const corps = await reponse.json();
			if (typeof corps.detail === 'string') message = corps.detail;
		} catch {
			/* corps non JSON */
		}
		throw new ApiError(reponse.status, message);
	}
	return reponse.json() as Promise<T>;
}

export const oeuvreAleatoire = (reviewer: string, vues: string[]) =>
	appel<OeuvreMasquee>(
		`/oeuvre/aleatoire?${new URLSearchParams({ reviewer, vues: vues.join(',') })}`
	);

export const deposerAvis = (avis: {
	oeuvre_id: string;
	reviewer: string;
	note: number;
	texte: string;
	langue: Langue;
}) => appel<Revelation>('/avis/', { method: 'POST', body: JSON.stringify(avis) });

export const profil = (reviewer: string) =>
	appel<Profil>(`/profil/${encodeURIComponent(reviewer)}`);
