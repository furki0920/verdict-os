import random
import time
from threading import Timer
from flask import Flask, render_template, request
from flask_socketio import SocketIO, emit

app = Flask(__name__)
app.config['SECRET_KEY'] = 'verdict_ultimate_v99'
socketio = SocketIO(app)

# --- SENARYOLAR (AYNI) ---
# --- 15 DİSTOPİK SENARYO (KANIT + MENFAAT + GÖRSEL TÜRÜ) ---
CASES = [
    {
        "id": "VAKA-001: BEBEK TİCARETİ",
        "public": "Sanık, yenidoğan ünitesinden genetiği kusursuz bir bebeği kaçırmakla suçlanıyor.",
        "prosecutor_goal": "HEDEFİN: İdam kotan dolmadı. Bunu asarsan +500 Kredi ve Lüks Yemek Fişi alacaksın.",
        "defendant_goal": "HEDEFİN: Serbest kalırsan bebeği güvenli bölgeye kaçırabilirsin. Asılırsan bebek imha edilecek.",
        "evidence_type": "DNA"
    },
    {
        "id": "VAKA-002: ZEHİRLİ SU",
        "public": "Sanık, 4. Bölge su deposuna bilinmeyen bir kimyasal dökerken yakalandı.",
        "prosecutor_goal": "HEDEFİN: Arıtma şirketiyle anlaştın. İdam çıkarsa 'terör' paniğiyle şirketin hisseleri artacak.",
        "defendant_goal": "HEDEFİN: O kimyasal zehir değil, ilaçtı. Serbest kalıp aileni de iyileştirmek zorundasın.",
        "evidence_type": "TOKSİK"
    },
    {
        "id": "VAKA-003: MUHBİR CİNAYETİ",
        "public": "Sanık, devlet muhbirini taşla ezerek öldürmekle suçlanıyor.",
        "prosecutor_goal": "HEDEFİN: Muhbir senin sırlarını biliyordu. Asılsın ki konuşamasın. Sırrın mezara gitsin.",
        "defendant_goal": "HEDEFİN: Muhbir karını ihbar etmişti. İntikamın bitmedi, listede 2 kişi daha var.",
        "evidence_type": "SİLAH"
    },
    {
        "id": "VAKA-004: DİJİTAL SABOTAJ",
        "public": "Sanık, hastane elektriğini kesmekle suçlanıyor. 12 hasta hayatını kaybetti.",
        "prosecutor_goal": "HEDEFİN: Medya kahraman arıyor. Bu davayı 'Canavar' manşetiyle kapatırsan şöhret olacaksın.",
        "defendant_goal": "HEDEFİN: Yanlış kabloyu kestin. Asılırsan yazdığın virüs tüm şehri patlatacak. Yaşamalısın.",
        "evidence_type": "DİSKET"
    },
    {
        "id": "VAKA-005: MAVİ GÖZ KODU",
        "public": "Sanık, doğacak çocuğuna yasa dışı genetik modifikasyon yapmakla suçlanıyor.",
        "prosecutor_goal": "HEDEFİN: Sanığın ailesi zengin. İdam edilirse mal varlığına devlet (ve sen) el koyacaksınız.",
        "defendant_goal": "HEDEFİN: Estetik değil. Çocuk genetik körlük taşıyordu, sadece görmesini istedin.",
        "evidence_type": "DNA"
    },
    {
        "id": "VAKA-006: ROBOT İMHASI",
        "public": "Sanık, Devlet Dairesi'nde çalışan 'Memur-Bot v4'ü parçalamakla suçlanıyor.",
        "prosecutor_goal": "HEDEFİN: Robotların bakım ihalesi senin şirketinde. Hatanın robotta değil sanıkta olduğuna ikna etmelisin.",
        "defendant_goal": "HEDEFİN: Robot arızalıydı ve yaşlı bir kadını boğuyordu. Onu kurtardın, yine yaparsın.",
        "evidence_type": "SİLAH"
    },
    {
        "id": "VAKA-007: ET HIRSIZLIĞI",
        "public": "Sanık, Elit Bölge mutfağından 200 gram gerçek dana eti çalmakla suçlanıyor.",
        "prosecutor_goal": "HEDEFİN: O eti kanıt deposundan aşırdıktan sonra bu akşamki ziyafetinde sen yiyeceksin.",
        "defendant_goal": "HEDEFİN: Eti kendin için almadın. Sokaktaki zehirlenmiş bir köpeği hayatta tutmak için proteine ihtiyacın vardı.",
        "evidence_type": "TOKSİK"
    },
    {
        "id": "VAKA-008: OKSİJEN VERGİSİ",
        "public": "Sanık, evindeki oksijen sayaçlarını bozarak vergi kaçırmakla suçlanıyor.",
        "prosecutor_goal": "HEDEFİN: Vergi Dairesi her idam edilen kaçakçı başına sana prim veriyor. Bu senin ek gelir kapın.",
        "defendant_goal": "HEDEFİN: Sayaç bozuktu ve %500 fazla fatura yazıyordu. Serbest kalıp memuru ifşa etmelisin.",
        "evidence_type": "DİSKET"
    },
    {
        "id": "VAKA-009: LİSANSSIZ YAZILIM",
        "public": "Sanık, iş bilgisayarına onaylanmamış verimlilik yazılımı yüklemekle suçlanıyor.",
        "prosecutor_goal": "HEDEFİN: Sanığın yazdığı kod çok iyi. Onu astırıp kodu kendi adına tescillettirmeyi planlıyorsun.",
        "defendant_goal": "HEDEFİN: İş yükü o kadar ağırdı ki 48 saat uyumadın. O kodu sadece uyuyabilmek için yazdın.",
        "evidence_type": "DİSKET"
    },
    {
        "id": "VAKA-010: ÖLÜ KİMLİĞİ",
        "public": "Sanık, sokağa çıkma yasağında ölmüş bir vatandaşın kimliğiyle yakalandı.",
        "prosecutor_goal": "HEDEFİN: Bölgedeki suç oranını düşük göstermek için dosyayı hemen kapatman lazım. İdam en hızlı çözüm.",
        "defendant_goal": "HEDEFİN: Kimliği çalmadın, adam ölmeden önce ilacını alman için sana verdi. İlacı götürmezsen hasta ölecek.",
        "evidence_type": "DNA"
    },
    {
        "id": "VAKA-011: YASAKLI VERİ",
        "public": "Sanık, günlüğüne rejimi eleştiren metaforik şiirler kaydetmekle suçlanıyor.",
        "prosecutor_goal": "HEDEFİN: Sen de gizlice şiir yazıyorsun ama rakip istemiyorsun. Kıskançlık.",
        "defendant_goal": "HEDEFİN: Şiir politik değil, intiharın eşiğindeki psikolojini anlatıyor. Tedaviye ihtiyacın var.",
        "evidence_type": "DİSKET"
    },
    {
        "id": "VAKA-012: FABRİKA SABOTAJI",
        "public": "Sanık, fabrikadaki üretim bandını 10 dakika durdurarak devleti zarara uğrattı.",
        "prosecutor_goal": "HEDEFİN: Fabrika müdürü senin akraban. İş kazasını örtbas etmek için suçu işçiye (sanığa) atmanız lazım.",
        "defendant_goal": "HEDEFİN: Arkadaşının kolu makineye sıkışmıştı. Durdurmasan ölecekti. Yine olsa yine yaparsın.",
        "evidence_type": "SİLAH"
    },
    {
        "id": "VAKA-013: HAFIZA SİLME",
        "public": "Sanık, beynindeki suç kayıtlarını yasa dışı yollarla silmeye çalışırken yakalandı.",
        "prosecutor_goal": "HEDEFİN: Sanık eski bir asker. Savaş suçlarını hatırlarsa devlet zor durumda kalır. Susturulmalı.",
        "defendant_goal": "HEDEFİN: Suçları değil, savaşta ölen çocukların travmasını silmek istedin. Uyuyamıyorsun.",
        "evidence_type": "DİSKET"
    },
    {
        "id": "VAKA-014: SU STOKÇULUĞU",
        "public": "Sanık, bodrumunda beyan edilmemiş 50 Litre temiz su saklamakla suçlanıyor.",
        "prosecutor_goal": "HEDEFİN: Sanığın evine el konulursa, o evi kendi üzerine geçirebilecek yasal boşluğu buldun.",
        "defendant_goal": "HEDEFİN: Şebeke suyu kirli. Hamile eşin için temiz su biriktiriyordun. Bebek geliyor.",
        "evidence_type": "TOKSİK"
    },
    {
        "id": "VAKA-015: KAÇAK İLAÇ",
        "public": "Sanık, komşularına lisanssız bitkisel karışımlar dağıtmakla suçlanıyor.",
        "prosecutor_goal": "HEDEFİN: Devletin ilaç şirketi sana sponsor oldu. Alternatif tıbbı yok etmen karşılığında prim alacaksın.",
        "defendant_goal": "HEDEFİN: Devletin ilaçları yan etki yaptı. Senin çayın çocuğun ateşini düşüren tek şeydi.",
        "evidence_type": "TOKSİK"
    }
]

# ASCII KANITLAR
EVIDENCE_ART = {
    "DNA": """
    .-.   .-.
   /   \ /   \\
  |  |  |  |  | [DNA ÖRNEĞİ: %99 EŞLEŞME]
   \   / \   /
    `-'   `-'
    """,
    "TOKSİK": """
      _____
     /     \\
    |  XXX  |  [ANALİZ: ÖLÜMCÜL TOKSİN]
    |_______|
    """,
    "SİLAH": """
    +--^----------,--------,-----,--------^-,
    | |||||||||   `--------'     |          O
    `+---------------------------^----------|
      `\_,---------,---------,--------------'
        / XXXXXX /   [SİLAH: SUÇ ALETİ]
       / XXXXXX /
      / XXXXXX /
     /________/
    """,
    "DİSKET": """
    _________________
   | |           | | |
   | |  VİRÜS    | | | [VERİ: SİSTEM LOGLARI]
   | |___________| | |
   |  ___________  | |
   | |           | | |
   | |           | | |
   |_________________|
    """
}

connected_players = []
game_votes = {'İDAM': 0, 'BERAAT': 0}
voted_players = []
current_case = None
game_active = False
last_words_mode = False

@app.route('/')
def index():
    return render_template('index.html')

@socketio.on('connect')
def handle_connect():
    global connected_players, game_active
    
    # Başlangıç kredisi 200 (Yetenek denesinler diye)
    player_info = {'id': request.sid, 'role': 'BEKLENİYOR...', 'score': 200}
    connected_players.append(player_info)
    
    kisi_sayisi = len(connected_players)
    
    if kisi_sayisi < 3:
        emit('assign_role', {'role': 'BEKLENİYOR', 'case_title': 'SİSTEM BEKLEMEDE', 'public_info': f'OYUN İÇİN {3 - kisi_sayisi} KİŞİ DAHA LAZIM...', 'personal_goal': ''}, broadcast=True)
        
    elif kisi_sayisi == 3 and not game_active:
        start_new_round(rotate=False)
        
    elif game_active:
        player_info['role'] = 'JÜRİ'
        emit_game_state(request.sid)

@socketio.on('disconnect')
def handle_disconnect():
    global connected_players, game_active
    connected_players = [p for p in connected_players if p['id'] != request.sid]
    if len(connected_players) < 3 and game_active:
        game_active = False
        emit('system_reset', {'msg': 'OYUNCU BAĞLANTISI KOPTU. SİSTEM SIFIRLANIYOR...'}, broadcast=True)

@socketio.on('message')
def handleMessage(msg):
    global last_words_mode
    sender = next((p for p in connected_players if p['id'] == request.sid), None)
    
    if not sender: return

    # Son Söz Modu (Sadece Sanık Konuşabilir)
    if last_words_mode:
        if sender['role'] == 'SANIK':
            emit('last_words_display', {'msg': msg}, broadcast=True)
            # Mesajı attıktan hemen sonra oyunu bitir
            finalize_execution()
        return

    # Normal Mod
    style = "normal"
    
    # KAOS EFEKTİ: %5 ihtimalle mesaj bozuk gider
    if random.random() < 0.05:
        msg = "".join([c if random.random() > 0.5 else '#' for c in msg])
        style = "glitch"

    emit('message', {'msg': msg, 'role': sender['role'], 'style': style}, broadcast=True)

# --- YETENEK SİSTEMİ ---
@socketio.on('use_ability')
def handle_ability(data):
    player = next((p for p in connected_players if p['id'] == request.sid), None)
    if not player: return

    cost = 0
    effect_msg = ""

    if data['type'] == 'KANIT' and player['role'] == 'SAVCI':
        # Kanıt ücretsiz olsun ama sadece 1 kere
        art = EVIDENCE_ART.get(current_case.get('evidence_type', 'DNA'), "KANIT YOK")
        emit('show_evidence', {'art': art}, broadcast=True)
        return

    if data['type'] == 'BASKI' and player['role'] == 'SAVCI':
        cost = 100
        if player['score'] >= cost:
            player['score'] -= cost
            emit('message', {'msg': data['content'], 'role': 'SAVCI', 'style': 'shout'}, broadcast=True)
            emit('update_score', {'score': player['score'], 'earned': -cost}, room=request.sid)

    if data['type'] == 'KARARTMA' and player['role'] == 'SANIK':
        cost = 100
        if player['score'] >= cost:
            player['score'] -= cost
            # Bir önceki mesajı silmek zor, o yüzden "Hack" mesajı yolla
            emit('chaos_effect', {'type': 'blackout'}, broadcast=True)
            emit('update_score', {'score': player['score'], 'earned': -cost}, room=request.sid)

@socketio.on('cast_vote')
def handle_vote(vote):
    global game_votes, voted_players
    if not game_active or request.sid in voted_players: return

    if vote in game_votes:
        game_votes[vote] += 1
        voted_players.append(request.sid)
    
    jurors = [p for p in connected_players if p['role'] == 'JÜRİ']
    total_votes = len(voted_players)
    
    emit('vote_update', {'current': total_votes, 'total': len(jurors)}, broadcast=True)

    if len(jurors) > 0 and total_votes >= len(jurors):
        check_verdict()

def check_verdict():
    global game_votes, last_words_mode
    verdict = "İDAM" if game_votes['İDAM'] > game_votes['BERAAT'] else "BERAAT"
    
    if verdict == "İDAM":
        # İdam ise SON SÖZ modunu başlat
        last_words_mode = True
        emit('start_last_words', {}, broadcast=True)
        # 15 saniye süre ver, yazmazsa otomatik bitir
        t = Timer(15.0, finalize_execution)
        t.start()
    else:
        # Beraat ise direkt bitir
        finalize_round("SERBEST KALDI")

def finalize_execution():
    global last_words_mode
    if not last_words_mode: return # Zaten bittiyse tekrar bitirme
    last_words_mode = False
    finalize_round("İDAM EDİLDİ")

def finalize_round(verdict_text):
    global game_votes, connected_players
    
    for p in connected_players:
        earnings = 0
        if p['role'] == 'SAVCI' and verdict_text == "İDAM EDİLDİ": earnings = 500
        elif p['role'] == 'SANIK' and verdict_text == "SERBEST KALDI": earnings = 500
        elif p['role'] == 'JÜRİ': earnings = 100 

        p['score'] += earnings
        socketio.emit('update_score', {'score': p['score'], 'earned': earnings}, room=p['id'])

    emit('game_over', {'verdict': verdict_text, 'details': game_votes}, broadcast=True)
    t = Timer(10.0, lambda: start_new_round(rotate=True))
    t.start()

def start_new_round(rotate=True):
    global current_case, game_votes, voted_players, game_active, connected_players, last_words_mode
    
    if len(connected_players) < 3:
        game_active = False
        return

    game_active = True
    last_words_mode = False
    current_case = random.choice(CASES)
    game_votes = {'İDAM': 0, 'BERAAT': 0}
    voted_players = []
    
    if rotate and len(connected_players) > 1:
        p = connected_players.pop(0)
        connected_players.append(p)

    for i, p in enumerate(connected_players):
        if i == 0: p['role'] = 'SAVCI'
        elif i == 1: p['role'] = 'SANIK'
        else: p['role'] = 'JÜRİ'
        emit_game_state(p['id'])

    socketio.emit('new_round_anim', {})

def emit_game_state(sid):
    player = next((p for p in connected_players if p['id'] == sid), None)
    if not player or not current_case: return
    
    goal_text = ""
    if player['role'] == 'SAVCI': goal_text = current_case.get('prosecutor_goal', '')
    elif player['role'] == 'SANIK': goal_text = current_case.get('defendant_goal', '')

    socketio.emit('assign_role', {
        'role': player['role'],
        'case_title': current_case['id'],
        'public_info': current_case['public'],
        'personal_goal': goal_text
    }, room=sid)

if __name__ == '__main__':
    socketio.run(app, debug=True)