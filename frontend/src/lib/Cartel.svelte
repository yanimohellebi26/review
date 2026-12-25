<script lang="ts">
	import type { OeuvreMasquee, OeuvreRevelee } from './api';
	import type { Langue } from './langue';
	import { TEXTES } from './textes';

	let {
		oeuvre,
		revelee,
		langue,
		titre = $bindable(null)
	}: {
		oeuvre: OeuvreMasquee;
		revelee: OeuvreRevelee | null;
		langue: Langue;
		titre?: HTMLElement | null;
	} = $props();

	const t = $derived(TEXTES[langue]);
	const anglais = $derived(langue === 'en' ? revelee?.en : null);
</script>

<!-- Avant la note, le titre n'est pas sous la barre : l'API ne l'a pas envoyé.
     Les barres ont une taille fixe, pour ne rien dire de sa longueur. -->
<div class="cartel" class:decouvert={revelee}>
	{#if revelee}
		<h2 class="ligne titre" tabindex="-1" bind:this={titre}>{anglais?.titre ?? revelee.titre}</h2>
		<p class="ligne auteur">{revelee.auteur}</p>
		<p class="ligne date">{revelee.annee ?? t.sansDate}</p>
	{:else}
		<h2 class="masque">{t.masque}</h2>
		<span class="barre titre" aria-hidden="true"></span>
		<span class="barre auteur" aria-hidden="true"></span>
		<span class="barre date" aria-hidden="true"></span>
	{/if}

	<p class="type">{t.type(oeuvre.type)}</p>

	{#if revelee?.credit}
		{@const c = revelee.credit}
		<p class="credit">
			{anglais?.credit ?? c.texte}. <a href={c.source} rel="external">{t.source}</a>,
			<a href={c.licence_url} rel="external"
				>{c.licence.toLowerCase().startsWith('cc') ? c.licence : t.domainePublic}</a
			>.
			{#if oeuvre.media?.genre !== 'image'}{t.extrait(Math.round(oeuvre.media?.duree ?? 30))}{/if}
		</p>
	{:else if anglais}
		<p class="credit">{anglais.credit}.</p>
	{:else if oeuvre.media}
		<details>
			<summary>{t.description}</summary>
			<p>{(langue === 'en' && oeuvre.en?.indice) || oeuvre.indice}</p>
		</details>
	{/if}
</div>

<style>
	.cartel {
		box-sizing: border-box;
		width: 100%;
		padding: 1.25rem 1.25rem 1.1rem;
		background: #fff;
		box-shadow: 0 1px 2px rgb(20 30 40 / 0.25);
		font-size: 0.9375rem;
		line-height: 1.35;
	}

	h2,
	p {
		margin: 0;
	}

	.barre {
		display: block;
		background: #000;
	}

	.barre.titre {
		height: 1.9rem;
		width: 100%;
	}

	.barre.auteur {
		height: 1.25rem;
		width: 72%;
		margin-top: 0.5rem;
	}

	.barre.date {
		height: 1.25rem;
		width: 30%;
		margin-top: 0.4rem;
	}

	.ligne {
		position: relative;
		width: fit-content;
		min-width: 30%;
	}

	h2.ligne {
		scroll-margin: 5rem 0 12rem;
		min-width: 100%;
		font-size: 1.4rem;
		line-height: 1.2;
		font-weight: 700;
		text-wrap: balance;
	}

	h2.ligne:focus {
		outline: none;
	}

	.ligne.auteur {
		min-width: 72%;
		margin-top: 0.5rem;
		font-size: 1rem;
	}

	.ligne.date {
		margin-top: 0.2rem;
		font-size: 1rem;
	}

	/* La révélation : chaque barre se retire vers la droite, l'une après l'autre. */
	.ligne::after {
		content: '';
		position: absolute;
		inset: -1px -2px;
		background: #000;
		transform: scaleX(0);
		transform-origin: right;
		animation: retirer 620ms cubic-bezier(0.7, 0, 0.2, 1) backwards;
	}

	.ligne.titre::after {
		animation-delay: 450ms;
	}

	.ligne.auteur::after {
		animation-delay: 1000ms;
	}

	.ligne.date::after {
		animation-delay: 1450ms;
	}

	@keyframes retirer {
		from {
			transform: scaleX(1);
		}
	}

	.type {
		margin-top: 0.9rem;
	}

	.type::first-letter {
		text-transform: uppercase;
	}

	.credit,
	details {
		margin-top: 0.35rem;
		font-size: 0.8125rem;
		color: var(--gris);
	}

	details p {
		margin-top: 0.35rem;
	}

	summary {
		cursor: pointer;
		padding: 0.25rem 0;
	}

	.masque {
		position: absolute;
		width: 1px;
		height: 1px;
		overflow: hidden;
		clip-path: inset(50%);
		white-space: nowrap;
	}

	@media (prefers-reduced-motion: reduce) {
		.ligne::after {
			animation: none;
		}
	}
</style>
