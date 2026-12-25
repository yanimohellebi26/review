export function minutage(secondes: number): string {
	const s = Math.max(0, Math.floor(secondes));
	return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
}

/** Vers séparés par « / » dans le catalogue ; un texte en prose reste d'un bloc. */
export function lignes(extrait: string): string[] {
	return extrait.split(' / ');
}
