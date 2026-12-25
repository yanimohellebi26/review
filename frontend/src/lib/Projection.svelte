<script lang="ts">
	import { onMount } from 'svelte';
	import type { Media } from './api';
	import type { Langue } from './langue';
	import { TEXTES } from './textes';

	let { media, description, langue }: { media: Media; description: string; langue: Langue } =
		$props();

	const t = $derived(TEXTES[langue]);

	let video = $state<HTMLVideoElement | null>(null);
	let enPause = $state(true);

	// Film muet, lancé d'emblée comme en salle, sauf si le visiteur a demandé moins de mouvement.
	onMount(() => {
		if (!matchMedia('(prefers-reduced-motion: reduce)').matches) basculer();
	});

	function basculer() {
		if (!video) return;
		if (enPause) video.play().catch(() => {});
		else video.pause();
	}
</script>

<div class="projection">
	<video
		bind:this={video}
		bind:paused={enPause}
		src={media.url}
		poster={media.affiche}
		width={media.largeur}
		height={media.hauteur}
		aria-label={description}
		muted
		loop
		playsinline
		disablepictureinpicture
		preload="auto"
	></video>
	<button type="button" onclick={basculer}>{enPause ? t.lancer : t.pause}</button>
</div>

<style>
	.projection {
		position: relative;
		display: flex;
		max-width: 100%;
	}

	video {
		display: block;
		width: auto;
		height: var(--hauteur-oeuvre);
		max-width: 100%;
		aspect-ratio: 4 / 3;
		object-fit: cover;
		background: #000;
		box-shadow: var(--accrochage);
	}

	button {
		position: absolute;
		left: 0;
		bottom: 0;
		min-height: 2.75rem;
	}
</style>
