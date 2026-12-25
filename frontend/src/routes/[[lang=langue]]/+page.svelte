<script lang="ts">
	import '@fontsource-variable/hanken-grotesk/index.css';
	import { onMount, tick } from 'svelte';
	import { resolve } from '$app/paths';
	import { page } from '$app/state';
	import {
		ApiError,
		deposerAvis,
		oeuvreAleatoire,
		profil as chargerProfil,
		type OeuvreMasquee,
		type Profil,
		type Revelation,
		type Terme
	} from '$lib/api';
	import { identifiantCritique, nouveauCritique, oeuvresVues, retenirVue } from '$lib';
	import { langueDe, PAGES } from '$lib/langue';
	import { lignes } from '$lib/texte';
	import { TEXTES, type Textes } from '$lib/textes';
	import Cartel from '$lib/Cartel.svelte';
	import Echelle from '$lib/Echelle.svelte';
	import Ecoute from '$lib/Ecoute.svelte';
	import Projection from '$lib/Projection.svelte';

	const TEXTE_MIN = 10;

	let reviewer = '';
	let oeuvre = $state<OeuvreMasquee | null>(null);
	let note = $state<number | null>(null);
	let texte = $state('');
	let revelation = $state<Revelation | null>(null);
	let monProfil = $state<Profil | null>(null);
	let fini = $state(false);
	let erreur = $state<keyof Textes['erreurs'] | null>(null);
	let chargement = $state(true);
	let titre = $state<HTMLElement | null>(null);

	const langue = $derived(langueDe(page.params.lang));
	const t = $derived(TEXTES[langue]);
	const autre = $derived(langue === 'fr' ? 'en' : 'fr');
	const indice = $derived((langue === 'en' && oeuvre?.en?.indice) || (oeuvre?.indice ?? ''));

	const manque = $derived(TEXTE_MIN - texte.trim().length);
	const pret = $derived(note !== null && manque <= 0 && !chargement);
	const aide = $derived(
		note === null
			? t.aideNote
			: manque === TEXTE_MIN
				? t.aideTexte
				: manque > 0
					? t.aideManque(manque)
					: t.aidePret
	);
	// Après la note, un tableau signé est montré sans la barre qui couvrait la signature.
	const media = $derived(revelation?.oeuvre.media ?? oeuvre?.media ?? null);

	// Changer de langue garde l'œuvre et le brouillon : seule la page change.
	$effect(() => {
		document.documentElement.lang = langue;
	});

	onMount(() => {
		reviewer = identifiantCritique();
		suivante();
		chargerProfil(reviewer)
			.then((p) => (monProfil ??= p))
			.catch(() => {});
	});

	async function suivante() {
		erreur = null;
		chargement = true;
		try {
			oeuvre = await oeuvreAleatoire(reviewer, oeuvresVues());
			retenirVue(oeuvre.id);
			note = null;
			texte = '';
			const enCours = revelation !== null;
			revelation = null;
			if (enCours) scrollTo({ top: 0 });
		} catch (e) {
			if (e instanceof ApiError && e.status === 404) {
				monProfil = await chargerProfil(reviewer).catch(() => monProfil);
				fini = true;
				scrollTo({ top: 0 });
			} else erreur = cause(e);
		} finally {
			chargement = false;
		}
	}

	async function envoyer(event: SubmitEvent) {
		event.preventDefault();
		if (!oeuvre || note === null || !pret) return;
		erreur = null;
		chargement = true;
		try {
			revelation = await deposerAvis({ oeuvre_id: oeuvre.id, reviewer, note, texte, langue });
			await tick();
			titre?.focus({ preventScroll: true });
			const doux = !matchMedia('(prefers-reduced-motion: reduce)').matches;
			titre?.scrollIntoView({ block: 'nearest', behavior: doux ? 'smooth' : 'auto' });
			monProfil = await chargerProfil(reviewer).catch(() => monProfil);
		} catch (e) {
			erreur = cause(e);
		} finally {
			chargement = false;
		}
	}

	function recommencer() {
		reviewer = nouveauCritique();
		monProfil = null;
		revelation = null;
		oeuvre = null;
		fini = false;
		suivante();
	}

	function mots(termes: Terme[], signe: 1 | -1): string {
		return termes
			.filter((t) => t.poids * signe > 0)
			.map((t) => t.terme)
			.join(', ');
	}

	// Sur 120 avis courts, le moteur s'est trompé surtout sous ce score (README, « Avis courts »).
	const SCORE_SUR = 0.8;

	function tonIncertain(s: NonNullable<Revelation['analyse']['sentiment']>): boolean {
		return (s.label === 'positif' || s.label === 'négatif') && Math.abs(s.score) < SCORE_SUR;
	}

	function cause(e: unknown): keyof Textes['erreurs'] {
		if (!(e instanceof ApiError) || e.status >= 500) return 'panne';
		if (e.status === 409) return 'deja';
		return e.status === 404 ? 'inconnue' : 'refus';
	}
</script>

<svelte:head>
	<title>{PAGES[langue].titre}</title>
</svelte:head>

<main>
	<div class="mur">
		<header class="texte-mural">
			<div class="enseigne">
				<p class="nom">RAWVIEW</p>
				<a
					href={resolve('/[[lang=langue]]', { lang: autre === 'en' ? 'en' : undefined })}
					lang={autre}
					hreflang={autre}
					data-sveltekit-noscroll
					data-sveltekit-replacestate>{t.autreLangue}</a
				>
			</div>
			<h1>{t.h1}</h1>
			{#if monProfil && monProfil.nb_avis > 0 && !fini}
				<p class="compteur">{t.oeuvresNotees(monProfil.nb_avis)}</p>
			{/if}
		</header>

		{#if fini}
			<section class="bilan">
				<h2>{t.fini}</h2>
				{#if monProfil}
					<p>{t.profil(monProfil.profil, monProfil.description)}</p>
					<table>
						<thead>
							<tr
								>{#each t.colonnes as c (c)}<th>{c}</th>{/each}</tr
							>
						</thead>
						<tbody>
							{#each monProfil.historique as h (h.oeuvre)}
								<tr>
									<td>{(langue === 'en' && h.oeuvre_en) || h.oeuvre}</td>
									<td class="moi">{h.note}</td>
									<td>{h.moyenne_autres === null ? '–' : t.decimal(h.moyenne_autres)}</td>
								</tr>
							{/each}
						</tbody>
					</table>
				{/if}
				<button type="button" onclick={recommencer}>{t.refaire}</button>
			</section>
		{:else if oeuvre}
			<div class="oeuvre" class:ecrite={!media}>
				{#key oeuvre.id}
					{#if media?.genre === 'image'}
						<img src={media.url} alt={indice} width={media.largeur} height={media.hauteur} />
					{:else if media?.genre === 'video'}
						<Projection {media} description={indice} {langue} />
					{:else if media?.genre === 'audio'}
						<Ecoute {media} {langue} />
					{:else}
						<blockquote class:prose={lignes(indice).length === 1}>
							{#each lignes(indice) as ligne, i (i)}<span>{ligne}</span>{/each}
						</blockquote>
					{/if}
				{/key}
			</div>
			<div class="place-cartel">
				<Cartel {oeuvre} revelee={revelation?.oeuvre ?? null} {langue} bind:titre />
			</div>
		{:else}
			<div class="oeuvre attente" aria-live="polite">
				{#if chargement}<p>{t.attente}</p>{/if}
			</div>
		{/if}
	</div>

	<div class="sol">
		{#if erreur}
			<div class="erreur" role="alert">
				<p>{t.erreurs[erreur]}</p>
				{#if !oeuvre || erreur === 'deja' || erreur === 'inconnue'}
					<button type="button" onclick={suivante} disabled={chargement}>
						{oeuvre ? t.suivante : t.reessayer}
					</button>
				{/if}
			</div>
		{/if}

		{#if oeuvre && !fini && !revelation}
			<form onsubmit={envoyer}>
				<div class="saisie">
					<Echelle bind:note {langue} />
					<label class="masque" for="texte">{t.texteLegende}</label>
					<textarea
						id="texte"
						bind:value={texte}
						rows="2"
						maxlength="2000"
						placeholder={t.texteExemple}
						aria-describedby="aide"
					></textarea>
				</div>
				<div class="envoi">
					<button type="submit" disabled={!pret}>
						{chargement ? t.envoi : t.envoyer}
					</button>
					<p id="aide" aria-live="polite">{aide}</p>
				</div>
			</form>
		{/if}

		{#if oeuvre && !fini && revelation}
			{@const r = revelation}
			{@const s = r.analyse.sentiment}
			{@const favorables = s ? mots(s.termes, 1) : ''}
			{@const defavorables = s ? mots(s.termes, -1) : ''}
			<div class="resultat">
				<div class="saisie">
					<Echelle {note} communaute={r.communaute} {langue} />
					<p class="bilan-note">
						<strong>{t.noteSurDix(r.note)}</strong>
						{t.ecart(r.ecart, r.communaute)}
					</p>
				</div>
				<div class="envoi">
					<button type="button" onclick={suivante} disabled={chargement}>{t.suivante}</button>
				</div>
			</div>

			<div class="lecture">
				<section>
					<h3>{t.tonAvis}</h3>
					<p class="citation">{t.citation(texte.trim())}</p>
					{#if s}
						<p>
							{t.ton(s.label, tonIncertain(s))}
							{#if favorables}{t.favorables(favorables)}{/if}
							{#if defavorables}{t.defavorables(defavorables)}{/if}
						</p>
						{#each r.analyse.signaux as brut (brut.code)}
							{@const signal = t.signal(brut)}
							<p>
								<strong>{signal.libelle}.</strong>
								{signal.explication}
								{#if signal.indices.length}({signal.indices.join(', ')}){/if}
							</p>
						{:else}
							<p>{t.aucunSignal}</p>
						{/each}
					{:else}
						<p>{t.nonLu}</p>
					{/if}
				</section>

				{#if r.communaute.avis.length}
					<section>
						<h3>{t.autres}</h3>
						<ul>
							{#each r.communaute.avis as a, i (i)}
								<li>
									<b>{a.note}</b>
									<span
										>{(langue === 'en' && a.texte_en) || a.texte}{#if a.exemple}&nbsp;<small
												>{t.exemple}</small
											>{/if}</span
									>
								</li>
							{/each}
						</ul>
					</section>
				{/if}

				{#if monProfil}
					<section>
						<h3>{t.facon}</h3>
						<p>{t.profil(monProfil.profil, monProfil.description)}</p>
						{#if monProfil.ecart_moyen === null}
							<p>{t.comparees(monProfil.nb_comparables)}</p>
						{:else}
							<p>{t.ecartMoyen(monProfil.ecart_moyen, monProfil.nb_comparables)}</p>
						{/if}
					</section>
				{/if}
			</div>
		{/if}
	</div>
</main>

<style>
	:global(:root) {
		--mur: #f2f5f7;
		--sol: #d9dcde;
		--gris: #555c62;
		--vermillon: #cb3216;
		--accrochage: 0 2px 3px rgb(20 30 40 / 0.22), 0 18px 28px -10px rgb(20 30 40 / 0.38);
		--hauteur-oeuvre: clamp(15rem, 54vh, 40rem);
	}

	:global(html) {
		background: var(--sol);
	}

	:global(body) {
		margin: 0;
		color: #000;
		font-family: 'Hanken Grotesk Variable', 'Helvetica Neue', Arial, sans-serif;
		font-size: 1rem;
		line-height: 1.45;
	}

	:global(button) {
		padding: 0.7rem 1.4rem;
		border: 0;
		border-radius: 0;
		background: #000;
		color: #fff;
		font: inherit;
		font-weight: 600;
		cursor: pointer;
	}

	:global(button:hover:not(:disabled)) {
		background: #33393e;
	}

	:global(button:active:not(:disabled)) {
		background: #555c62;
	}

	:global(button:disabled) {
		background: #83898e;
		cursor: not-allowed;
	}

	:global(:is(button, a, summary, textarea):focus-visible) {
		outline: 3px solid #000;
		outline-offset: 3px;
	}

	:global(a) {
		color: inherit;
	}

	main {
		display: flex;
		flex-direction: column;
		min-height: 100vh;
		min-height: 100dvh;
	}

	/* Le mur et le sol partagent les mêmes trois colonnes. */
	.mur,
	form,
	.resultat {
		display: grid;
		grid-template-columns: 13rem minmax(0, 1fr) 16rem;
		column-gap: clamp(1.5rem, 4vw, 4.5rem);
	}

	.mur {
		flex: 1;
		box-sizing: border-box;
		min-height: calc(100dvh - 12.5rem);
		align-items: center;
		padding: 2rem clamp(1rem, 3vw, 3rem) 2.5rem;
		background: var(--mur);
	}

	.texte-mural {
		align-self: start;
	}

	.enseigne {
		display: flex;
		align-items: baseline;
		justify-content: space-between;
		gap: 1rem;
		margin-bottom: 1rem;
	}

	.enseigne a {
		/* Cible de 44 px sans épaissir la ligne. */
		margin: -0.65rem -0.5rem;
		padding: 0.65rem 0.5rem;
		font-size: 0.9375rem;
	}

	.nom {
		margin: 0;
		font-weight: 800;
	}

	h1 {
		margin: 0;
		font-size: 1.375rem;
		line-height: 1.25;
		font-weight: 500;
		text-wrap: pretty;
	}

	.compteur {
		margin: 1rem 0 0;
		color: var(--gris);
	}

	.oeuvre {
		display: grid;
		place-items: center;
		min-height: var(--hauteur-oeuvre);
	}

	.oeuvre img {
		display: block;
		width: auto;
		height: auto;
		max-width: 100%;
		max-height: var(--hauteur-oeuvre);
		box-shadow: var(--accrochage);
	}

	.attente {
		grid-column: 2;
		color: var(--gris);
	}

	blockquote {
		margin: 0;
		font-size: clamp(1.35rem, 2.35vw, 2.4rem);
		line-height: 1.3;
		font-weight: 500;
		letter-spacing: -0.012em;
	}

	blockquote span {
		display: block;
		padding-left: 1.2em;
		text-indent: -1.2em;
	}

	blockquote.prose {
		max-width: 22em;
	}

	blockquote.prose span {
		padding: 0;
		text-indent: 0;
	}

	.place-cartel {
		align-self: end;
	}

	.sol {
		padding: 1.5rem clamp(1rem, 3vw, 3rem) 2rem;
		border-top: 6px solid #aeb4b8;
		background: var(--sol);
	}

	.saisie {
		grid-column: 2;
	}

	.envoi {
		grid-column: 3;
		align-self: end;
	}

	.resultat .envoi {
		align-self: start;
	}

	.envoi button {
		width: 100%;
		min-height: 3.25rem;
	}

	.envoi p {
		margin: 0.6rem 0 0;
		font-size: 0.875rem;
		min-height: 1.45em;
	}

	form .envoi {
		display: flex;
		flex-direction: column-reverse;
	}

	form .envoi p {
		margin: 0 0 0.6rem;
	}

	textarea {
		display: block;
		box-sizing: border-box;
		width: 100%;
		margin-top: 0.9rem;
		padding: 0.7rem 0.85rem;
		border: 0;
		border-radius: 0;
		background: #fff;
		color: inherit;
		font: inherit;
		resize: vertical;
	}

	textarea::placeholder {
		color: var(--gris);
		opacity: 1;
	}

	.bilan-note {
		margin: 0.5rem 0 0;
	}

	.lecture {
		display: grid;
		grid-template-columns: repeat(3, minmax(0, 1fr));
		gap: clamp(1.5rem, 4vw, 4.5rem);
		margin-top: 2.25rem;
	}

	h3 {
		margin: 0 0 0.5rem;
		font-size: 1.125rem;
	}

	.lecture p {
		margin: 0 0 0.6rem;
	}

	.citation {
		overflow-wrap: anywhere;
	}

	ul {
		margin: 0;
		padding: 0;
		list-style: none;
	}

	li {
		display: grid;
		grid-template-columns: 1.75rem 1fr;
		margin-bottom: 0.6rem;
	}

	small {
		color: var(--gris);
		font-size: 0.8125rem;
	}

	.bilan {
		grid-column: 2 / -1;
		max-width: 40rem;
	}

	.bilan h2 {
		margin: 0 0 0.5rem;
		font-size: 2.25rem;
		line-height: 1.15;
	}

	table {
		width: 100%;
		margin: 1.5rem 0;
		border-collapse: collapse;
		font-variant-numeric: tabular-nums;
	}

	th {
		font-weight: 500;
		color: var(--gris);
	}

	th,
	td {
		padding: 0.4rem 0;
		border-bottom: 1px solid #c4cacf;
		text-align: right;
	}

	:is(th, td):first-child {
		text-align: left;
	}

	.moi {
		color: var(--vermillon);
		font-weight: 700;
	}

	.erreur {
		display: flex;
		flex-wrap: wrap;
		gap: 0.75rem 1.5rem;
		align-items: center;
		margin-bottom: 1.25rem;
		padding: 0.75rem 1rem;
		background: #fff;
	}

	.erreur p {
		margin: 0;
	}

	.masque {
		position: absolute;
		width: 1px;
		height: 1px;
		overflow: hidden;
		clip-path: inset(50%);
	}

	/* Tablette : le texte mural passe au-dessus. */
	@media (max-width: 1100px) {
		.mur,
		form,
		.resultat {
			grid-template-columns: minmax(0, 1fr) 14rem;
			row-gap: 1.75rem;
		}

		.texte-mural {
			grid-column: 1 / -1;
		}

		.enseigne {
			margin-bottom: 0.35rem;
		}

		.saisie,
		.attente {
			grid-column: 1;
		}

		.envoi {
			grid-column: 2;
		}

		.bilan {
			grid-column: 1 / -1;
		}
	}

	/* Téléphone : œuvre, cartel, note et texte dans un même écran. */
	@media (max-width: 700px) {
		:global(:root) {
			--hauteur-oeuvre: clamp(12rem, 34vh, 20rem);
		}

		.mur,
		form,
		.resultat {
			grid-template-columns: minmax(0, 1fr);
			row-gap: 0.9rem;
		}

		.mur {
			min-height: 0;
			align-content: start;
			padding-block: 0.75rem 1rem;
		}

		.enseigne {
			margin-bottom: 0;
		}

		h1 {
			font-size: 1rem;
		}

		.compteur {
			display: none;
		}

		.oeuvre {
			min-height: 0;
		}

		.oeuvre.ecrite {
			min-height: 12rem;
			place-items: center start;
		}

		.sol {
			padding-block: 0.5rem 1rem;
		}

		.saisie,
		.envoi {
			grid-column: 1;
		}

		textarea {
			margin-top: 0.6rem;
		}

		.lecture {
			grid-template-columns: minmax(0, 1fr);
			margin-top: 1.5rem;
		}
	}
</style>
