from flask import Flask, render_template, request, jsonify
import sqlite3
import os

app = Flask(__name__, template_folder='.')

# Funzione per creare la tabella nel DB se non esiste ancora
def inizializza_db():
    conn = sqlite3.connect('chiamate_locale.db')
    cursor = conn.cursor()
    
    # RIGA DA AGGIUNGERE: cancella la vecchia tabella se esiste
    cursor.execute('DROP TABLE IF EXISTS chiamate')
    
    # Crea la tabella pulita con tutte le colonne necessarie
    cursor.execute('''
        CREATE TABLE chiamate (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT,
            ora TEXT,
            cliente TEXT,
            riferimento TEXT,
            opzione TEXT,
            note TEXT
        )
    ''')
    conn.commit()
    conn.close()

# Rotta che riceve i dati dall'HTML e li inserisce nel database
@app.route('/')
def home():
    return render_template('index_web.html')

@app.route('/get_records', methods=['GET'])
def get_records():
    conn = sqlite3.connect('chiamate_locale.db')
    # Permette di estrarre i record come dizionari {chiave: valore}
    conn.row_factory = sqlite3.Row 
    cursor = conn.cursor()
    cursor.execute("SELECT data, ora, cliente, riferimento, opzione, note FROM chiamate ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    
    # Trasformiamo i dati in una lista di dizionari per JS
    return jsonify([dict(row) for row in rows])

@app.route('/save_record', methods=['POST'])
def save_record():
    dati = request.json
    conn = sqlite3.connect('chiamate_locale.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO chiamate (data, ora, cliente, riferimento, opzione, note) 
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (dati['data'], dati['ora'], dati['cliente'], dati['riferimento'], dati['opzione'], dati['note']))
    conn.commit()
    conn.close()
    return jsonify({"status": "success"})

if __name__ == '__main__':
    inizializza_db()
    # Prende la porta assegnata dal server cloud, altrimenti usa la 5000 in locale
    porta = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=porta)