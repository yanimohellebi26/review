<script lang="ts">
	import type { Communaute } from './api';
	import type { Langue } from './langue';
	import { TEXTES } from './textes';

	/** Une seule échelle de 1 à 10 : on y pose sa note, puis celles des autres viennent s'y placer. */
	let {
		note = $bindable(null),
		communaute = null,
		langue
	}: { note: number | null; communaute?: Communaute | null; langue: Langue } = $props();

	const t = $derived(TEXTES[langue]);

	const NOTES = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10];
	const nombre = $derived((n: number) => communaute?.repartition[n] ?? 0);
</script>

{#if communaute}
	<div class="echelle comparee">
		<div class="rangee" aria-hidden="true">
			{#each NOTES as n (n)}
				<span class="case" class:choisie={n === note}>{n}</span>
			{/each}
		</div>
		<div class="autres" aria-hidden="true">
			{#each NOTES as n (n)}
				<span class="pile">
					{#each { length: nombre(n) > 4 ? 1 : nombre(n) }, i (i)}<i></i>{/each}
					{#if nombre(n) > 4}<small>×{nombre(n)}</small>{/if}
				</span>
			{/each}
		</div>
		{#if communaute.moyenne !== null}
			<div class="moyenne" aria-hidden="true">
				<span style:left="{(communaute.moyenne - 0.5) * 10}%">{t.moyenne(communaute.moyenne)}</span>
			</div>
		{/if}
	</div>
{:else}
	<fieldset class="echelle">
		<legend>{t.noteLegende}</legend>
		<div class="rangee">
			{#each NOTES as n (n)}
				<label class="case" class:choisie={n === note}>
					<input type="radio" name="note" value={n} bind:group={note} />
					{n}
				</label>
			{/each}
		</div>
	</fieldset>
{/if}

<style>
	.echelle {
		margin: 0;
		padding: 0;
		border: 0;
		min-width: 0;
	}

	legend {
		position: absolute;
		width: 1px;
		height: 1px;
		overflow: hidden;
		clip-path: inset(50%);
	}

	.rangee,
	.autres {
		display: grid;
		grid-template-columns: repeat(10, 1fr);
	}

	.rangee {
		border-bottom: 2px solid #000;
	}

	.case {
		position: relative;
		display: grid;
		place-items: center;
		height: 3.25rem;
		font-size: 1.375rem;
		font-variant-numeric: tabular-nums;
	}

	label.case {
		cursor: pointer;
	}

	label.case:hover:not(.choisie) {
		background: rgb(255 255 255 / 0.55);
	}

	label.case:has(:focus-visible) {
		outline: 3px solid #000;
		outline-offset: -3px;
	}

	.case.choisie {
		background: var(--vermillon);
		color: #fff;
		font-weight: 700;
	}

	input {
		position: absolute;
		opacity: 0;
		pointer-events: none;
	}

	.autres {
		min-height: 1.6rem;
		padding-top: 0.4rem;
	}

	.pile {
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 3px;
	}

	.pile i {
		width: 1.1rem;
		height: 0.55rem;
		background: #000;
		animation: poser 260ms 2100ms ease-out backwards;
	}

	small {
		font-size: 0.75rem;
		line-height: 1;
	}

	.moyenne {
		position: relative;
		height: 2.1rem;
		line-height: 1.3;
		font-size: 0.875rem;
	}

	.moyenne span {
		position: absolute;
		top: 0;
		white-space: nowrap;
		transform: translateX(-50%);
		animation: poser 260ms 2400ms ease-out backwards;
	}

	.moyenne span::before {
		content: '';
		display: block;
		width: 2px;
		height: 0.5rem;
		margin: 0 auto;
		background: #000;
	}

	@keyframes poser {
		from {
			opacity: 0;
		}
	}

	@media (prefers-reduced-motion: reduce) {
		.pile i,
		.moyenne span {
			animation: none;
		}
	}
</style>
