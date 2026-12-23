/** « 1 avis », « 3 caractères » : le nombre et le mot accordé. En français, 0 et 1 sont au singulier. */
export function compte(n: number, singulier: string, pluriel = `${singulier}s`): string {
	return `${n} ${Math.abs(n) < 2 ? singulier : pluriel}`;
}

export function decimal(x: number, chiffres = 1): string {
	return x.toLocaleString('fr-FR', { maximumFractionDigits: chiffres });
}

export function minutage(secondes: number): string {
	const s = Math.max(0, Math.floor(secondes));
	return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
}

/** Vers séparés par « / » dans le catalogue ; un texte en prose reste d'un bloc. */
export function lignes(extrait: string): string[] {
	return extrait.split(' / ');
}
