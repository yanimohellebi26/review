// Tout se passe côté navigateur : l'identifiant anonyme vit dans localStorage.
// Le build n'écrit que la coquille de chaque page, avec son titre et son aperçu de partage.
export const ssr = false;
export const prerender = true;
export const trailingSlash = 'always';
