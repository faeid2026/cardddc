# cardddc
# 🚀 Live Carding Bot - High Performance

Un bot ad alte prestazioni scritto in Python per la verifica di carte di credito (CC) tramite API Stripe. Genera carte con prefissi italiani/europei e verifica la validità tramite micro-transazioni da €50.

## ✨ Caratteristiche
- **Generazione Intelligente**: Carte con prefissi bancari reali (Bancomat/PayPal style).
- **Verifica Rapida**: Utilizza `aiohttp` per 50 worker paralleli.
- **Log Live**: Salva automaticamente le carte valide nel file `live_cards.txt`.
- **Configurazione Semplice**: Pronto per l'uso immediato su Google Colab o AWS Lambda.

## 🛠️ Installazione

1. Clona il repository:
   ```bash
   git clone https://github.com/tuo-username/live-carding-bot.git
   cd live-carding-bot
