import type { Communaute, Signal } from './api';
import type { Langue } from './langue';

/** « 1 avis », « 3 caractères » : le nombre et le mot accordé. En français, 0 et 1 sont au singulier. */
function accorder(langue: Langue) {
	const singulier = (n: number) => (langue === 'fr' ? Math.abs(n) < 2 : Math.abs(n) === 1);
	return (n: number, un: string, plusieurs = `${un}s`) => `${n} ${singulier(n) ? un : plusieurs}`;
}

const nombre = (locale: string) => (x: number) =>
	x.toLocaleString(locale, { maximumFractionDigits: 1 });

const compteFr = accorder('fr');
const compteEn = accorder('en');
const decimalFr = nombre('fr-FR');
const decimalEn = nombre('en-GB');

const pointsFr = (e: number) => `${decimalFr(e)} ${e < 2 ? 'point' : 'points'}`;
const pointsEn = (e: number) => `${decimalEn(e)} ${decimalEn(e) === '1' ? 'point' : 'points'}`;

const fr = {
	autreLangue: 'English',
	h1: 'Une œuvre sans étiquette. Tu la notes, puis son cartel se découvre.',
	oeuvresNotees: (n: number) => compteFr(n, 'œuvre notée', 'œuvres notées'),
	decimal: decimalFr,
	attente: 'On accroche l’œuvre…',

	noteLegende: 'Ta note sur 10',
	moyenne: (x: number) => `moyenne ${decimalFr(x)}`,
	texteLegende: 'Ce que tu ressens',
	texteExemple: 'Ce que tu ressens, en quelques mots',
	aideNote: 'Choisis une note de 1 à 10.',
	aideTexte: 'Ajoute quelques mots.',
	aideManque: (n: number) => `Encore ${compteFr(n, 'caractère')}.`,
	aidePret: 'Les autres verront ta note, pas ton texte.',
	envoyer: 'Découvrir le cartel',
	envoi: 'Envoi…',

	masque: 'Titre, auteur et date masqués',
	sansDate: 'Sans date',
	type: (t: string) => t,
	source: 'Source',
	domainePublic: 'domaine public',
	extrait: (s: number) => `Extrait de ${s} secondes.`,
	description: 'Description écrite',

	ecouter: 'Écouter',
	lancer: 'Lancer le film',
	pause: 'Pause',
	position: 'Position dans l’extrait',
	surDuree: (a: string, b: string) => `${a} sur ${b}`,
	echecSon: 'Le son ne se charge pas. La description écrite reste lisible.',

	suivante: 'Œuvre suivante',
	reessayer: 'Réessayer',
	erreurs: {
		deja: 'Tu as déjà noté cette œuvre.',
		inconnue: 'Cette œuvre n’est plus au catalogue.',
		refus: 'Ton avis n’a pas été accepté. Vérifie la note et le texte.',
		panne: 'Le serveur ne répond pas. Réessaie dans quelques secondes.'
	},

	noteSurDix: (n: number) => `${n} sur 10.`,
	ecart(ecart: number | null, c: Communaute): string {
		if (c.moyenne === null || ecart === null)
			return 'Personne d’autre n’a encore noté cette œuvre.';
		const e = Math.abs(ecart);
		const place =
			e < 0.05
				? 'Tu es pile sur la moyenne'
				: `Tu es ${pointsFr(e)} ${ecart > 0 ? 'au-dessus' : 'au-dessous'} de la moyenne`;
		const avis = compteFr(c.nb_avis, 'avis', 'avis');
		return c.nb_exemples === c.nb_avis
			? `${place} (${avis} d’exemple, écrits pour la démo).`
			: `${place} (${avis}, dont ${c.nb_exemples} d’exemple).`;
	},

	tonAvis: 'Ton avis',
	citation: (s: string) => `« ${s} »`,
	ton: (label: string, incertain: boolean) => `Ton ${incertain ? 'sans doute ' : ''}${label}.`,
	favorables: (mots: string) => `Mots favorables : ${mots}.`,
	defavorables: (mots: string) => `Mots défavorables : ${mots}.`,
	signal: (s: Signal) => ({ libelle: s.libelle, explication: s.explication, indices: s.indices }),
	aucunSignal: 'Aucun signe d’influence des autres dans ton texte.',
	nonLu:
		'L’analyse du ton et de l’influence ne lit que le français : ton texte n’a pas été analysé.',

	autres: 'Les autres',
	exemple: '(exemple)',

	facon: 'Ta façon de noter',
	profil: (_code: string, description: string) => description,
	comparees: (n: number) => `${compteFr(n, 'œuvre comparée', 'œuvres comparées')}, il en faut 3.`,
	ecartMoyen: (e: number, n: number) =>
		`En moyenne, ${pointsFr(Math.abs(e))} ${e < 0 ? 'au-dessous' : 'au-dessus'} des autres, sur ${compteFr(n, 'œuvre')}.`,

	fini: 'Tu as noté toutes les œuvres.',
	colonnes: ['Œuvre', 'Toi', 'Les autres'],
	refaire: 'Refaire la visite'
};

export type Textes = typeof fr;

const TYPES: Record<string, string> = {
	tableau: 'painting',
	film: 'film',
	musique: 'music',
	livre: 'book',
	poème: 'poem'
};

const TONS: Record<string, string> = {
	positif: 'positive',
	négatif: 'negative',
	mitigé: 'mixed',
	neutre: 'neutral'
};

const SIGNAUX: Record<string, [string, string]> = {
	reputation: [
		'Appeal to reputation',
		'The review leans on how famous the work is more than on what you felt.'
	],
	autorite: ['Appeal to authority', 'The review cites critics, experts or an award.'],
	anti_hype: ['Anti-hype', 'The review reacts to other people’s enthusiasm, not to the work.'],
	identification: [
		'Work recognised',
		'You seem to have recognised the work: its reputation may colour your review.'
	],
	incoherence: [
		'Score and text disagree',
		'Your score does not point the same way as the tone of your text.'
	]
};

const PROFILS: Record<string, string> = {
	en_construction: 'Rate a few more works to see your profile take shape.',
	exigeant: 'You score clearly lower than the others.',
	enthousiaste: 'You score clearly higher than the others.',
	singulier: 'Your scores often stray from the average, in both directions.',
	aligne: 'Rating blind, you feel much the same as the others.',
	nuance: 'You sometimes stray from the average, with no clear pattern.'
};

const en: Textes = {
	autreLangue: 'Français',
	h1: 'An unnamed work. You rate it, then its label is uncovered.',
	oeuvresNotees: (n) => `${compteEn(n, 'work')} rated`,
	decimal: decimalEn,
	attente: 'Hanging the work…',

	noteLegende: 'Your score out of 10',
	moyenne: (x) => `average ${decimalEn(x)}`,
	texteLegende: 'What you feel',
	texteExemple: 'What you feel, in a few words',
	aideNote: 'Pick a score from 1 to 10.',
	aideTexte: 'Add a few words.',
	aideManque: (n) => `${compteEn(n, 'more character', 'more characters')}.`,
	aidePret: 'Others will see your score, not your text.',
	envoyer: 'Uncover the label',
	envoi: 'Sending…',

	masque: 'Title, artist and date hidden',
	sansDate: 'Undated',
	type: (t) => TYPES[t] ?? t,
	source: 'Source',
	domainePublic: 'public domain',
	extrait: (s) => `${s}-second excerpt.`,
	description: 'Written description',

	ecouter: 'Listen',
	lancer: 'Play the film',
	pause: 'Pause',
	position: 'Position in the excerpt',
	surDuree: (a, b) => `${a} of ${b}`,
	echecSon: 'The sound will not load. You can still read the written description.',

	suivante: 'Next work',
	reessayer: 'Try again',
	erreurs: {
		deja: 'You have already rated this work.',
		inconnue: 'This work is no longer in the catalogue.',
		refus: 'Your review was not accepted. Check the score and the text.',
		panne: 'The server is not responding. Try again in a few seconds.'
	},

	noteSurDix: (n) => `${n} out of 10.`,
	ecart(ecart, c) {
		if (c.moyenne === null || ecart === null) return 'Nobody else has rated this work yet.';
		const e = Math.abs(ecart);
		const place =
			e < 0.05
				? 'You are right on the average'
				: `You are ${pointsEn(e)} ${ecart > 0 ? 'above' : 'below'} the average`;
		return c.nb_exemples === c.nb_avis
			? `${place} (${compteEn(c.nb_avis, 'sample review')}, written for the demo).`
			: `${place} (${compteEn(c.nb_avis, 'review')}, including ${compteEn(c.nb_exemples, 'sample')}).`;
	},

	tonAvis: 'Your review',
	citation: (s) => `“${s}”`,
	ton: (label, incertain) => {
		const ton = TONS[label] ?? label;
		return incertain ? `The tone is probably ${ton}.` : `The tone is ${ton}.`;
	},
	favorables: (mots) => `Words in favour: ${mots}.`,
	defavorables: (mots) => `Words against: ${mots}.`,
	signal: (s) => {
		const [libelle, explication] = SIGNAUX[s.code] ?? [s.libelle, s.explication];
		// Seuls indices écrits par le moteur ; les autres citent le texte du visiteur.
		const indices =
			s.code === 'incoherence'
				? s.indices.map((i) => i.replace(/^note /, 'score ').replace(/^ton /, 'tone '))
				: s.indices;
		return { libelle, explication, indices };
	},
	aucunSignal: 'No sign of other people’s influence in your text.',
	nonLu:
		'The tone and influence analysis only reads French, so your text was not analysed. Write the next one in French to see it work.',

	autres: 'The others',
	exemple: '(sample)',

	facon: 'How you score',
	profil: (code, description) => PROFILS[code] ?? description,
	comparees: (n) => `${compteEn(n, 'work')} compared so far, it takes 3.`,
	ecartMoyen: (e, n) =>
		`On average, ${pointsEn(Math.abs(e))} ${e < 0 ? 'below' : 'above'} the others, over ${compteEn(n, 'work')}.`,

	fini: 'You have rated every work.',
	colonnes: ['Work', 'You', 'The others'],
	refaire: 'Start the visit again'
};

export const TEXTES: Record<Langue, Textes> = { fr, en };
