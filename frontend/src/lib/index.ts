// Identifiant anonyme du critique : généré une fois, gardé dans le navigateur.
const CLE = 'rawview.reviewer';

export function identifiantCritique(): string {
	let id = localStorage.getItem(CLE);
	if (!id || !/^[A-Za-z0-9-]{8,64}$/.test(id)) {
		// randomUUID n'existe qu'en contexte sécurisé (https ou localhost).
		id =
			typeof crypto.randomUUID === 'function'
				? crypto.randomUUID()
				: Array.from(crypto.getRandomValues(new Uint8Array(16)), (o) =>
						o.toString(16).padStart(2, '0')
					).join('');
		localStorage.setItem(CLE, id);
	}
	return id;
}

/** Repart de zéro : un nouvel identifiant, donc toutes les œuvres à redécouvrir. */
export function nouveauCritique(): string {
	localStorage.removeItem(CLE);
	return identifiantCritique();
}
