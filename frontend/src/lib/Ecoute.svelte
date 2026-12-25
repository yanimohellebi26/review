<script lang="ts">
	import type { Media } from './api';
	import type { Langue } from './langue';
	import { minutage } from './texte';
	import { TEXTES } from './textes';

	let { media, langue }: { media: Media; langue: Langue } = $props();

	const t = $derived(TEXTES[langue]);

	let audio = $state<HTMLAudioElement | null>(null);
	let temps = $state(0);
	let enPause = $state(true);
	let echec = $state(false);

	const duree = $derived(media.duree ?? 30);
	const onde = $derived(media.onde ?? []);
	const avance = $derived(temps / duree);

	function basculer() {
		if (!audio) return;
		if (enPause) audio.play().catch(() => (echec = true));
		else audio.pause();
	}
</script>

<div class="feuille">
	<audio
		bind:this={audio}
		bind:currentTime={temps}
		bind:paused={enPause}
		src={media.url}
		preload="metadata"
		onerror={() => (echec = true)}
	></audio>

	<div class="onde">
		{#each onde as niveau, i (i)}
			<span class:jouee={(i + 0.5) / onde.length <= avance} style:height="{2 + niveau * 98}%"
			></span>
		{/each}
		<input
			type="range"
			min="0"
			max={duree}
			step="0.1"
			bind:value={temps}
			aria-label={t.position}
			aria-valuetext={t.surDuree(minutage(temps), minutage(duree))}
		/>
	</div>

	<div class="commandes">
		<button type="button" onclick={basculer}>{enPause ? t.ecouter : t.pause}</button>
		<span class="temps">{minutage(temps)} / {minutage(duree)}</span>
	</div>
	{#if echec}<p class="echec">{t.echecSon}</p>{/if}
</div>

<style>
	.feuille {
		box-sizing: border-box;
		width: min(100%, 44rem);
		padding: clamp(1.1rem, 3vw, 2.5rem);
		background: #fff;
		box-shadow: var(--accrochage);
	}

	.onde {
		position: relative;
		display: flex;
		align-items: center;
		gap: 2px;
		height: clamp(7rem, 26vh, 15rem);
	}

	.onde span {
		flex: 1;
		background: #b9bfc4;
	}

	.onde span.jouee {
		background: #000;
	}

	.onde input {
		position: absolute;
		inset: 0;
		width: 100%;
		height: 100%;
		margin: 0;
		opacity: 0;
		cursor: pointer;
	}

	.onde:has(input:focus-visible) {
		outline: 3px solid #000;
		outline-offset: 6px;
	}

	.commandes {
		display: flex;
		align-items: center;
		justify-content: space-between;
		margin-top: clamp(0.9rem, 2vw, 1.75rem);
	}

	button {
		min-width: 8rem;
		min-height: 3rem;
	}

	.temps {
		font-variant-numeric: tabular-nums;
		color: var(--gris);
	}

	@media (max-width: 700px) {
		.onde {
			height: 17vh;
			gap: 1px;
		}
	}

	.echec {
		margin: 1rem 0 0;
	}
</style>
