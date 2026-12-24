# TikTok automatico

Ogni giorno: scrive un testo dal tuo prompt (Gemini), lo legge con una voce inglese (Piper),
monta clip di repertorio (Pixabay) con i sottotitoli e pubblica su TikTok (Buffer).
Gira su GitHub Actions, quindi il tuo computer può restare spento.

## Configurazione (una volta sola)

1. **Repository**: crea un repository GitHub **pubblico** e carica questi file. Pubblico serve perché
   Buffer deve poter scaricare il video. Prompt e video saranno quindi visibili; le chiavi no.
2. **Chiavi gratuite**:
   - `GEMINI_API_KEY`: aistudio.google.com, "Get API key"
   - `PIXABAY_API_KEY`: registrati su pixabay.com e apri pixabay.com/api/docs, la chiave compare nella pagina
     (senza, lo sfondo è una sfumatura colorata)
   - `BUFFER_API_KEY`: crea un account su buffer.com, collega il profilo TikTok, poi genera la chiave
     nelle impostazioni API
3. Nel repository: Settings > Secrets and variables > Actions > New repository secret, una per chiave.
   Non scrivere mai le chiavi nei file.
4. Scrivi il tuo prompt in `config.json` (va bene in italiano: il video esce comunque in inglese).

## Uso

- **Prova**: Actions > Video TikTok > Run workflow, con "Pubblica" spento. Scarica il video e guardalo.
- **Prima pubblicazione**: uguale, con "Pubblica" acceso. Controlla il risultato su TikTok.
- **Automatico**: da quel momento parte ogni giorno. L'orario è in `.github/workflows/pubblica.yml` (UTC).
- **Per fermarlo**: Actions > Video TikTok > menu "..." > Disable workflow.

Il programma pianificato parte appena carichi i file: finché mancano le chiavi, si ferma con un errore
e non pubblica nulla.

## Da sapere

- I testi sono scritti da un'IA e possono contenere errori: controlla ogni tanto cosa esce.
- La didascalia dichiara che il video è fatto con l'IA. Verifica sul primo post se compare anche
  l'etichetta ufficiale di TikTok per i contenuti IA; se manca, attivala dall'app.
- GitHub può avviare con ritardo i lavori pianificati e li sospende dopo 60 giorni senza attività nel repository.
- I piani gratuiti hanno limiti che possono cambiare: un video al giorno è un uso leggero.
