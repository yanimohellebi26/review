<script lang="ts">
	import { onMount } from 'svelte';
	import {
		ApiError,
		deposerAvis,
		oeuvreAleatoire,
		profil as chargerProfil,
		type OeuvreMasquee,
		type Profil,
		type Revelation
	} from '$lib/api';
	import { identifiantCritique } from '$lib';

	type Etape = 'accueil' | 'decouverte' | 'revelation' | 'fin';

	const citation =
		"Ce que tu vois n'est pas ce que tu crois. Ce que tu crois n'est pas toujours ce que tu ressens.";
	const NOTES = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10];
	const TEXTE_MIN = 10;

	let reviewer = $state('');
	let etape = $state<Etape>('accueil');
	let oeuvre = $state<OeuvreMasquee | null>(null);
	let note = $state<number | null>(null);
	let texte = $state('');
	let revelation = $state<Revelation | null>(null);
	let monProfil = $state<Profil | null>(null);
	let erreur = $state('');
	let chargement = $state(false);

	const peutEnvoyer = $derived(note !== null && texte.trim().length >= TEXTE_MIN && !chargement);

	onMount(() => {
		reviewer = identifiantCritique();
	});

	async function suivante() {
		erreur = '';
		chargement = true;
		try {
			oeuvre = await oeuvreAleatoire(reviewer);
			note = null;
			texte = '';
			revelation = null;
			etape = 'decouverte';
		} catch (e) {
			if (e instanceof ApiError && e.status === 404) etape = 'fin';
			else erreur = message(e);
		} finally {
			chargement = false;
		}
	}

	async function envoyer(event: SubmitEvent) {
		event.preventDefault();
		if (!oeuvre || note === null) return;
		erreur = '';
		chargement = true;
		try {
			revelation = await deposerAvis({ oeuvre_id: oeuvre.id, reviewer, note, texte });
			etape = 'revelation';
			monProfil = await chargerProfil(reviewer);
		} catch (e) {
			erreur = message(e);
		} finally {
			chargement = false;
		}
	}

	function message(e: unknown): string {
		if (e instanceof ApiError) return e.message;
		return "L'API ne répond pas. Est-elle lancée ?";
	}

	function signe(x: number): string {
		return `${x > 0 ? '+' : ''}${x.toLocaleString('fr-FR', { maximumFractionDigits: 2 })}`;
	}
</script>

<svelte:head>
	<title>RAWVIEW — avis à l'aveugle</title>
	<meta
		name="description"
		content="Noter une œuvre sans savoir laquelle, puis comparer avec les autres."
	/>
</svelte:head>

<main>
	<header>
		<h1>RAWVIEW</h1>
		{#if etape === 'accueil'}
			<p class="subtitle">
				Exprime ton ressenti sans influence. Une œuvre inconnue. Un avis sincère.
			</p>
		{/if}
	</header>

	{#if etape === 'accueil'}
		<section class="carte accueil">
			<ol class="regles">
				<li><strong>Découvre</strong> un extrait ou une description, sans titre ni auteur.</li>
				<li><strong>Note</strong> de 1 à 10 et dis ce que tu as ressenti.</li>
				<li>
					<strong>Compare</strong> : l'œuvre est révélée, avec l'avis des autres et l'analyse du tien.
				</li>
			</ol>
			<button class="principal" onclick={suivante} disabled={chargement || !reviewer}>
				Commencer l'expérience
			</button>
		</section>
		<p class="quote">{citation}</p>
	{/if}

	{#if etape === 'decouverte' && oeuvre}
		<section class="carte" aria-labelledby="titre-decouverte">
			<p class="type">{oeuvre.type}</p>
			<h2 id="titre-decouverte" class="sr-only">Œuvre à découvrir</h2>
			<blockquote class="indice">{oeuvre.indice}</blockquote>

			<form onsubmit={envoyer}>
				<fieldset class="notes">
					<legend>Ta note</legend>
					{#each NOTES as n (n)}
						<label class:choisie={note === n}>
							<input type="radio" name="note" value={n} bind:group={note} />
							{n}
						</label>
					{/each}
				</fieldset>

				<label class="champ" for="texte">Ce que tu as ressenti</label>
				<textarea
					id="texte"
					bind:value={texte}
					rows="4"
					maxlength="2000"
					placeholder="Quelques mots sincères, avant de savoir de quoi il s'agit…"
				></textarea>
				<p class="aide">
					{texte.trim().length < TEXTE_MIN
						? `Encore ${TEXTE_MIN - texte.trim().length} caractère(s) au minimum.`
						: 'Les notes des autres restent cachées tant que tu n’as pas envoyé.'}
				</p>

				<button class="principal" type="submit" disabled={!peutEnvoyer}>
					{chargement ? 'Envoi…' : 'Envoyer et révéler'}
				</button>
			</form>
		</section>
	{/if}

	{#if etape === 'revelation' && revelation}
		{@const r = revelation}
		<section class="carte" aria-live="polite">
			<p class="type">{r.oeuvre.type}</p>
			<h2 class="titre-oeuvre">{r.oeuvre.titre}</h2>
			<p class="auteur">{r.oeuvre.auteur}{r.oeuvre.annee ? ` · ${r.oeuvre.annee}` : ''}</p>

			<div class="comparaison">
				<div class="barre">
					<span class="etiquette">Ta note</span>
					<span class="jauge"><span class="rempli moi" style:width="{r.note * 10}%"></span></span>
					<span class="valeur">{r.note}/10</span>
				</div>
				{#if r.communaute.moyenne !== null}
					<div class="barre">
						<span class="etiquette">Les autres</span>
						<span class="jauge"
							><span class="rempli autres" style:width="{r.communaute.moyenne * 10}%"></span></span
						>
						<span class="valeur"
							>{r.communaute.moyenne.toLocaleString('fr-FR', { maximumFractionDigits: 1 })}/10</span
						>
					</div>
					<p class="detail">
						{r.communaute.nb_avis} autre(s) avis{r.communaute.nb_exemples
							? `, dont ${r.communaute.nb_exemples} avis d'exemple fourni(s) avec la démo`
							: ''} · écart {signe(r.ecart ?? 0)}
					</p>
				{:else}
					<p class="detail">Tu es le premier à noter cette œuvre.</p>
				{/if}
			</div>

			<h3>Analyse de ton avis</h3>
			<p>
				Ton : <strong>{r.analyse.sentiment.label}</strong>
				<span class="detail">(score {signe(r.analyse.sentiment.score)})</span>
			</p>
			{#if r.analyse.sentiment.termes.length}
				<ul class="puces">
					{#each r.analyse.sentiment.termes as t, i (i)}
						<li class:positif={t.poids > 0} class:negatif={t.poids < 0}>{t.terme}</li>
					{/each}
				</ul>
			{/if}

			{#if r.analyse.signaux.length}
				<ul class="signaux">
					{#each r.analyse.signaux as s (s.code)}
						<li>
							<strong>{s.libelle}</strong> — {s.explication}
							<span class="detail">({s.indices.join(', ')})</span>
						</li>
					{/each}
				</ul>
			{:else}
				<p class="detail">Aucun signal d'influence sociale repéré dans ton texte.</p>
			{/if}

			{#if r.communaute.avis.length}
				<h3>Ce qu'en disent les autres</h3>
				<ul class="avis-autres">
					{#each r.communaute.avis as a, i (i)}
						<li>
							<span class="note-autre">{a.note}/10</span>
							{a.texte}
							{#if a.exemple}<span class="badge">exemple</span>{/if}
						</li>
					{/each}
				</ul>
			{/if}

			{#if monProfil}
				<div class="profil">
					<h3>Ton profil de critique</h3>
					<p>{monProfil.description}</p>
					{#if monProfil.ecart_moyen !== null && monProfil.ecart_absolu_moyen !== null}
						<p class="detail">
							{monProfil.nb_comparables} avis comparés · écart moyen {signe(monProfil.ecart_moyen)}
							· écart absolu moyen {monProfil.ecart_absolu_moyen.toLocaleString('fr-FR', {
								maximumFractionDigits: 2
							})} (en points sur 10)
						</p>
					{:else}
						<p class="detail">{monProfil.nb_comparables} avis comparable(s) sur 3 nécessaires.</p>
					{/if}
				</div>
			{/if}

			<button class="principal" onclick={suivante} disabled={chargement}>Œuvre suivante</button>
		</section>
	{/if}

	{#if etape === 'fin'}
		<section class="carte">
			<h2>Tu as tout noté.</h2>
			{#if monProfil}<p>{monProfil.description}</p>{/if}
			<p class="detail">Le catalogue de démonstration compte une douzaine d'œuvres.</p>
		</section>
	{/if}

	{#if erreur}
		<p class="erreur" role="alert">{erreur}</p>
	{/if}
</main>

<style>
	:global(html) {
		min-height: 100%;
		background: #05040a radial-gradient(circle at 20% 0%, #2e1065 0%, #0f0a1e 45rem, #05040a 70rem)
			no-repeat;
	}

	:global(body) {
		margin: 0;
		color: #f4f1fb;
		font-family:
			system-ui,
			-apple-system,
			'Segoe UI',
			sans-serif;
	}

	main {
		min-height: 100vh;
		display: flex;
		flex-direction: column;
		align-items: center;
		padding: 3rem 1.25rem;
		box-sizing: border-box;
	}

	header {
		text-align: center;
	}

	h1 {
		font-family: 'DM Serif Display', Georgia, serif;
		font-size: clamp(3rem, 9vw, 4.5rem);
		letter-spacing: 0.04em;
		margin: 0 0 1rem;
		text-shadow: 0 0 24px rgba(139, 92, 246, 0.45);
	}

	.subtitle {
		font-size: 1.35rem;
		max-width: 40rem;
		margin: 0 auto 2rem;
		color: #ddd6fe;
	}

	.carte {
		width: 100%;
		max-width: 44rem;
		background: rgba(255, 255, 255, 0.06);
		border: 1px solid rgba(255, 255, 255, 0.12);
		border-radius: 18px;
		padding: 1.75rem;
		box-sizing: border-box;
		box-shadow: 0 20px 50px rgba(0, 0, 0, 0.4);
	}

	.accueil {
		text-align: left;
	}

	.regles {
		line-height: 1.7;
		margin: 0 0 1.5rem;
		padding-left: 1.25rem;
	}

	.type {
		text-transform: uppercase;
		letter-spacing: 0.18em;
		font-size: 0.8rem;
		color: #c4b5fd;
		margin: 0 0 0.75rem;
	}

	.indice {
		font-family: Georgia, serif;
		font-size: 1.2rem;
		line-height: 1.6;
		margin: 0 0 1.5rem;
		padding-left: 1rem;
		border-left: 3px solid #8b5cf6;
	}

	.notes {
		border: none;
		padding: 0;
		margin: 0 0 1.25rem;
		display: flex;
		flex-wrap: wrap;
		gap: 0.4rem;
	}

	.notes legend {
		margin-bottom: 0.5rem;
		font-weight: 600;
	}

	.notes label {
		width: 2.6rem;
		height: 2.6rem;
		display: grid;
		place-items: center;
		border-radius: 50%;
		border: 1px solid rgba(255, 255, 255, 0.25);
		cursor: pointer;
		transition: background 0.15s;
	}

	.notes label:not(.choisie):hover {
		background: rgba(139, 92, 246, 0.35);
	}

	.notes label:focus-within {
		outline: 2px solid #c4b5fd;
		outline-offset: 2px;
	}

	.notes label.choisie {
		background: #8b5cf6;
		border-color: #c4b5fd;
		font-weight: 700;
	}

	.notes input {
		position: absolute;
		opacity: 0;
		pointer-events: none;
	}

	.champ {
		display: block;
		font-weight: 600;
		margin-bottom: 0.5rem;
	}

	textarea {
		width: 100%;
		box-sizing: border-box;
		border-radius: 12px;
		border: 1px solid rgba(255, 255, 255, 0.25);
		background: rgba(0, 0, 0, 0.3);
		color: inherit;
		padding: 0.8rem;
		font: inherit;
		resize: vertical;
	}

	.aide,
	.detail {
		color: #a8a1bd;
		font-size: 0.9rem;
	}

	button.principal {
		background: #8b5cf6;
		color: white;
		padding: 0.9rem 2.2rem;
		font: inherit;
		font-size: 1.1rem;
		font-weight: 600;
		border: none;
		border-radius: 14px;
		box-shadow: 0 10px 30px rgba(0, 0, 0, 0.5);
		cursor: pointer;
		margin-top: 1rem;
		transition:
			background 0.2s,
			transform 0.2s;
	}

	button.principal:hover:not(:disabled) {
		background: #6d28d9;
		transform: scale(1.04);
	}

	button.principal:disabled {
		opacity: 0.5;
		cursor: not-allowed;
	}

	.titre-oeuvre {
		font-family: 'DM Serif Display', Georgia, serif;
		font-size: 2rem;
		margin: 0;
	}

	.auteur {
		margin: 0.25rem 0 1.5rem;
		color: #ddd6fe;
	}

	.comparaison {
		margin-bottom: 1.5rem;
	}

	.barre {
		display: grid;
		grid-template-columns: 6rem 1fr 3.5rem;
		align-items: center;
		gap: 0.75rem;
		margin-bottom: 0.5rem;
	}

	.jauge {
		height: 0.7rem;
		background: rgba(255, 255, 255, 0.1);
		border-radius: 999px;
		overflow: hidden;
	}

	.rempli {
		display: block;
		height: 100%;
		border-radius: 999px;
	}

	.rempli.moi {
		background: #8b5cf6;
	}

	.rempli.autres {
		background: #f59e0b;
	}

	.valeur {
		text-align: right;
		font-variant-numeric: tabular-nums;
	}

	h3 {
		margin: 1.5rem 0 0.5rem;
		font-size: 1.05rem;
	}

	.puces {
		list-style: none;
		padding: 0;
		display: flex;
		flex-wrap: wrap;
		gap: 0.4rem;
	}

	.puces li {
		padding: 0.15rem 0.6rem;
		border-radius: 999px;
		font-size: 0.85rem;
		background: rgba(255, 255, 255, 0.1);
	}

	.puces li.positif {
		background: rgba(16, 185, 129, 0.25);
	}

	.puces li.negatif {
		background: rgba(239, 68, 68, 0.25);
	}

	.signaux,
	.avis-autres {
		padding-left: 1.1rem;
		line-height: 1.55;
	}

	.note-autre {
		font-weight: 700;
		margin-right: 0.35rem;
		font-variant-numeric: tabular-nums;
	}

	.badge {
		font-size: 0.7rem;
		text-transform: uppercase;
		letter-spacing: 0.08em;
		border: 1px solid rgba(255, 255, 255, 0.3);
		border-radius: 6px;
		padding: 0 0.35rem;
		margin-left: 0.35rem;
		color: #a8a1bd;
	}

	.profil {
		margin-top: 1.5rem;
		padding: 1rem 1.25rem;
		border-radius: 12px;
		background: rgba(139, 92, 246, 0.15);
	}

	.profil h3 {
		margin-top: 0;
	}

	.quote {
		margin-top: 2.5rem;
		font-style: italic;
		font-size: 1.15rem;
		color: #c9c2da;
		max-width: 40rem;
		text-align: center;
	}

	.erreur {
		margin-top: 1rem;
		color: #fecaca;
		background: rgba(239, 68, 68, 0.2);
		padding: 0.6rem 1rem;
		border-radius: 10px;
	}

	.sr-only {
		position: absolute;
		width: 1px;
		height: 1px;
		overflow: hidden;
		clip: rect(0 0 0 0);
		white-space: nowrap;
	}
</style>
