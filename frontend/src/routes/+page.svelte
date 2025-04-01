<script lang="ts">
    let citation = "Ce que tu vois n'est pas ce que tu crois. Ce que tu crois n'est pas toujours ce que tu ressens.";
    let started = false;
  
    function commencerExperience() {
      started = true;
      setTimeout(() => alert("Expérience RAWVIEW : bientôt disponible 🚧"), 1000);
    }
</script>
  
<style>
    main {
      min-height: 100vh;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      background-image: url('https://images.unsplash.com/photo-1506748686214-e9df14d4d9d0?ixlib=rb-4.0.3&auto=format&fit=crop&w=1950&q=80');
      background-repeat: no-repeat;
      background-position: center center;
      background-attachment: fixed;
      background-size: cover;
      color: #ffffff;
      font-family: 'DM Serif Display', serif;
      padding: 2rem;
      text-align: center;
      transition: background 1s ease;
      backdrop-filter: brightness(0.5) blur(1px);
    }
  
    h1 {
      font-size: 4.5rem; /* Augmenté pour une meilleure visibilité */
      color: #ffffff;
      text-shadow: 0 0 12px rgba(0,0,0,0.8);
      margin-bottom: 1.5rem;
      animation: fadeIn 1s ease forwards;
    }
  
    p.subtitle {
      color: #f0f0f0;
      font-size: 1.8rem; /* Augmenté pour une meilleure lisibilité */
      max-width: 750px;
      margin-bottom: 2.5rem;
      animation: fadeIn 1.2s ease forwards;
      text-shadow: 0 0 10px rgba(0,0,0,0.6);
    }
  
    button {
      background: #8b5cf6;
      color: white;
      padding: 1.2rem 3rem; /* Augmenté pour un bouton plus grand */
      font-size: 1.5rem; /* Augmenté pour une meilleure lisibilité */
      border: none;
      border-radius: 16px;
      box-shadow: 0 10px 30px rgba(0,0,0,0.5);
      cursor: pointer;
      transition: background 0.3s, transform 0.2s ease;
    }
  
    button:hover {
      background: #6d28d9;
      transform: scale(1.1); /* Légère augmentation au survol */
    }
  
    .quote {
      margin-top: 3rem;
      font-style: italic;
      font-size: 1.5rem; /* Augmenté pour une meilleure lisibilité */
      color: #eeeeee;
      max-width: 700px;
      animation: fadeIn 2s ease forwards;
      text-shadow: 0 0 6px rgba(0,0,0,0.5);
    }
  
    @keyframes fadeIn {
      from { opacity: 0; transform: translateY(10px); }
      to { opacity: 1; transform: translateY(0); }
    }
</style>
  
<main>
    <h1>RAWVIEW</h1>
    <p class="subtitle">
      {#if !started}
        Exprime ton ressenti sans influence. Une œuvre inconnue. Un avis sincère.
      {:else}
        Chargement de l'expérience RAWVIEW...
      {/if}
    </p>
    {#if !started}
      <button on:click={commencerExperience}>Commencer l’expérience</button>
    {/if}
    <p class="quote">{citation}</p>
</main>
