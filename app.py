from flask import Flask, request, session, redirect
import pandas as pd
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = "siteyonetim_gizli_anahtar_2026"

# ====================== SAKİNLER ======================
sakinler = {
    "b12": {"ad": "Ahmet Yılmaz", "daire_no": "B-12", "tip": "Kat Maliki", "telefon": "0555 111 2233", "email": "ahmet@example.com"},
    "c5": {"ad": "Mehmet Kaya", "daire_no": "C-5", "tip": "Kiracı", "telefon": "0555 222 3344", "email": "mehmet@example.com"},
}

# ====================== LOGIN ======================
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if username == "admin" and password == "123456":
            session['user'] = "admin"
            session['role'] = "admin"
            session['name'] = "Yönetici"
            return redirect('/')
        if username in sakinler and password == "1234":
            session['user'] = username
            session['role'] = "sakin"
            session['name'] = sakinler[username]["ad"]
            return redirect('/')
        return "❌ Yanlış bilgi!"
    
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>SiteYonetim Giriş</title>
        <style>
            body {
                font-family: 'Segoe UI', Arial, sans-serif;
                background: linear-gradient(135deg, #2c3e50, #3498db);
                margin: 0;
                padding: 0;
                height: 100vh;
                display: flex;
                justify-content: center;
                align-items: center;
            }
            .login-box {
                background: white;
                padding: 40px 50px;
                border-radius: 16px;
                box-shadow: 0 15px 35px rgba(0,0,0,0.2);
                width: 380px;
                text-align: center;
            }
            h2 {
                color: #2c3e50;
                margin-bottom: 30px;
            }
            input {
                width: 100%;
                padding: 14px;
                margin: 12px 0;
                border: 1px solid #ddd;
                border-radius: 8px;
                font-size: 16px;
            }
            button {
                width: 100%;
                padding: 15px;
                background: #28a745;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 17px;
                cursor: pointer;
                margin-top: 10px;
            }
            button:hover {
                background: #218838;
            }
        </style>
    </head>
    <body>
        <div class="login-box">
            <h2>🔐 SiteYonetim</h2>
            <form method="post">
                <input type="text" name="username" value="admin" placeholder="Kullanıcı Adı" required><br>
                <input type="password" name="password" value="123456" placeholder="Şifre" required><br>
                <button type="submit">Giriş Yap</button>
            </form>
        </div>
    </body>
    </html>
    """
# ====================== ANA SAYFA ======================
@app.route('/')
def index():
    if 'user' not in session:
        return redirect('/login')
    return redirect('/dashboard')

@app.route('/dashboard')
def dashboard():
    print("📊 Dashboard erişildi")
    if 'user' not in session:
        return redirect('/login')

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>SiteYonetim</title>
        <style>
            body {{
                font-family: 'Segoe UI', Arial, sans-serif;
                background: linear-gradient(135deg, #2c3e50, #3498db);
                margin: 0;
                padding: 0;
                height: 100vh;
                display: flex;
                justify-content: center;
                align-items: center;
                color: white;
            }}
            .dashboard {{
                background: white;
                color: #2c3e50;
                padding: 50px 60px;
                border-radius: 20px;
                box-shadow: 0 15px 40px rgba(0,0,0,0.25);
                width: 520px;
                text-align: center;
            }}
            h1 {{
                margin-bottom: 10px;
                color: #2c3e50;
            }}
            .menu-button {{
                display: block;
                width: 100%;
                padding: 16px;
                margin: 12px 0;
                background: #3498db;
                color: white;
                border: none;
                border-radius: 10px;
                font-size: 17px;
                text-decoration: none;
                cursor: pointer;
            }}
            .menu-button:hover {{
                background: #2980b9;
            }}
            .logout {{
                background: #e74c3c;
            }}
            .logout:hover {{
                background: #c0392b;
            }}
        </style>
    </head>
    <body>
        <div class="dashboard">
            <h1>🏠 Hoş geldin, {session.get('name', 'Yönetici')}</h1>
            <p style="margin-bottom:30px; color:#555;">Site Yönetimi Paneli</p>
            
            <a href="/muhasebe" class="menu-button">📊 Muhasebe Raporu</a>
            <a href="/admin/sakinler" class="menu-button">👥 Sakinler Yönetimi</a>
            <a href="/odeme" class="menu-button">💳 Kredi Kartı ile Ödeme</a>
            <a href="/logout" class="menu-button logout">🚪 Çıkış Yap</a>
        </div>
    </body>
    </html>
    """
# ödeme sayfası gerçekçi bir şekilde tasarlandı, test kart bilgileri eklendi ve ödeme simülasyonu yapıldı. Muhasebe sayfasında ise tüm hareketler listeleniyor ve tarih filtresi eklenerek daha detaylı raporlama sağlanıyor. Sakinler yönetimi kısmında ise sakinlerin listesi görüntüleniyor ve yeni sakin ekleme formu bulunuyor.
@app.route('/odeme', methods=['GET', 'POST'])
def odeme():
    if 'user' not in session:
        return redirect('/login')
    
    if request.method == 'POST':
        borc_turu = request.form.get('borc_turu')
        miktar = float(request.form.get('miktar', 1))  # 1 TL test için
        
        # Gerçekçi simülasyon (Iyzico/PayTR tarzı)
        kart_no = request.form.get('kart_no', '').replace(" ", "")
        son_kullanma = request.form.get('son_kullanma')
        cvv = request.form.get('cvv')
        
        # Basit validasyon (gerçekte banka API'si buraya gelir)
        if len(kart_no) >= 15 and len(cvv) >= 3:
            # Başarılı ödeme
            return f"""
            <h2>✅ Ödeme Başarılı!</h2>
            <p><strong>{borc_turu}</strong> için <strong>{miktar:,.2f} TL</strong> tahsil edildi.</p>
            <p>İşlem No: SIM-{int(datetime.now().timestamp())}</p>
            <p>3D Secure doğrulandı.</p>
            <br>
            <a href="/dashboard">← Dashboard'a Dön</a>
            """
        else:
            return """
            <h2>❌ Ödeme Başarısız</h2>
            <p>Kart bilgileri geçersiz.</p>
            <a href="/odeme">Tekrar Dene</a>
            """
    
    # Gerçekçi Ödeme Formu
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Kredi Kartı Ödeme</title>
        <style>
            body {font-family:Arial;background:#f4f6f9;margin:0;padding:20px;}
            .payment-box {max-width:480px;margin:40px auto;background:white;padding:30px;border-radius:12px;box-shadow:0 10px 30px rgba(0,0,0,0.1);}
            input, select {width:100%;padding:12px;margin:8px 0;border:1px solid #ccc;border-radius:6px;}
            button {width:100%;padding:16px;background:#28a745;color:white;border:none;border-radius:8px;font-size:18px;cursor:pointer;}
            .test-info {font-size:13px;color:#666;margin-top:20px;}
        </style>
    </head>
    <body>
        <div class="payment-box">
            <h2>💳 Kredi Kartı ile Ödeme</h2>
            <form method="post">
                <label>Borc Türü</label>
                <select name="borc_turu" required>
                    <option value="Aidat">Aidat</option>
                    <option value="Doğalgaz">Doğalgaz Faturası</option>
                    <option value="Su">Su Faturası</option>
                    <option value="Elektrik">Elektrik Faturası</option>
                </select>
                
                <label>Ödenecek Tutar (TL)</label>
                <input type="number" name="miktar" value="1" step="0.01" required>
                
                <label>Kart Numarası</label>
                <input type="text" name="kart_no" placeholder="4242 4242 4242 4242" maxlength="19" required>
                
                <label>Son Kullanma Tarihi (AA/YY)</label>
                <input type="text" name="son_kullanma" placeholder="12/28" required>
                
                <label>CVV</label>
                <input type="text" name="cvv" placeholder="123" maxlength="4" required>
                
                <button type="submit">Ödemeyi Tamamla (1 TL Test)</button>
            </form>
            <div class="test-info">
                Test Kartı: 4242 4242 4242 4242<br>
                Son Kullanma: 12/28<br>
                CVV: 123
            </div>
        </div>
    </body>
    </html>
    """

# ====================== MUHASEBE - TÜM HAREKETLER + TARİH FİLTRESİ ======================
@app.route('/muhasebe')
def muhasebe():
    try:
        df = pd.read_excel("data/HesapOzeti.xls")
        df.columns = [str(col).strip() for col in df.columns]
        df['Tarih'] = pd.to_datetime(df['Tarih/Saat'].astype(str).str[:10], errors='coerce')
        
        start = request.args.get('start')
        end = request.args.get('end')
        
        filtered = df
        if start and end:
            filtered = df[(df['Tarih'] >= start) & (df['Tarih'] <= end)]
        
        tahsilat = float(filtered[filtered['İşlem Tutarı*'] > 0]['İşlem Tutarı*'].sum())
        gider = float(filtered[filtered['İşlem Tutarı*'] < 0]['İşlem Tutarı*'].sum())
        bakiye = float(filtered.iloc[-1]['Bakiye']) if not filtered.empty else 0
        
        html = f"""
        <h2>📊 Muhasebe Raporu</h2>
        <form method="get">
            Başlangıç: <input type="date" name="start" value="{start or '2024-01-01'}">
            Bitiş: <input type="date" name="end" value="{end or '2024-12-31'}">
            <button type="submit">Filtrele</button>
        </form>
        <p><strong>Mevcut Bakiye:</strong> {bakiye:,.2f} TL</p>
        <p><strong>Toplam Tahsilat:</strong> {tahsilat:,.2f} TL</p>
        <p><strong>Toplam Gider:</strong> {gider:,.2f} TL</p>
        <p><strong>Hareket:</strong> {len(filtered)}</p>
        
        <h3>Tüm Hareketler</h3>
        <table border="1" style="width:100%; border-collapse:collapse;">
            <tr style="background:#2c3e50;color:white;">
                <th>Tarih</th><th>Tutar</th><th>Bakiye</th><th>Açıklama</th>
            </tr>
        """
        for _, row in filtered.iterrows():
            tutar = float(row.get('İşlem Tutarı*', 0))
            color = "green" if tutar > 0 else "red"
            html += f"<tr><td>{row.get('Tarih/Saat','')}</td><td style='color:{color}'>{tutar:,.2f}</td><td>{float(row.get('Bakiye',0)):,.2f}</td><td>{str(row.get('Açıklama',''))[:100]}...</td></tr>"
        html += "</table><br><a href='/'>Ana Sayfa</a>"
        return html
    except Exception as e:
        return f"Hata: {str(e)}<br><a href='/'>Ana Sayfa</a>"

# ====================== SAKİNLER YÖNETİMİ ======================
@app.route('/admin/sakinler')
def sakinler_listesi():
    if session.get('role') != "admin":
        return redirect('/')
    html = "<h2>👥 Sakinler Listesi</h2><table border='1' style='width:100%;border-collapse:collapse;'>"
    html += "<tr><th>Daire</th><th>Ad Soyad</th><th>Tip</th><th>Telefon</th><th>Email</th></tr>"
    for k, s in sakinler.items():
        html += f"<tr><td>{s['daire_no']}</td><td>{s['ad']}</td><td>{s['tip']}</td><td>{s['telefon']}</td><td>{s['email']}</td></tr>"
    html += "</table><br><a href='/admin/sakin_ekle'>➕ Yeni Sakin Ekle</a><br><a href='/'>Ana Sayfa</a>"
    return html

@app.route('/admin/sakin_ekle', methods=['GET', 'POST'])
def sakin_ekle():
    if session.get('role') != "admin":
        return redirect('/dashboard')
    
    if request.method == 'POST':
        ka = request.form.get('kullanici_adi')
        sakinler[ka] = {
            "ad": request.form.get('ad'),
            "daire_no": request.form.get('daire_no'),
            "tip": request.form.get('tip'),
            "telefon": request.form.get('telefon'),
            "email": request.form.get('email')
        }
        return """
        <h2>✅ Sakin Başarıyla Eklendi!</h2>
        <a href="/admin/sakinler">Sakinler Listesine Dön</a><br><br>
        <a href="/dashboard">Dashboard'a Dön</a>
        """
    
    # Profesyonel Sakin Ekleme Formu
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Yeni Sakin Ekle</title>
        <style>
            body {font-family:'Segoe UI',Arial,sans-serif;background:#f4f6f9;margin:0;padding:40px;}
            .form-container {max-width:520px;margin:auto;background:white;padding:40px;border-radius:16px;box-shadow:0 10px 30px rgba(0,0,0,0.1);}
            h2 {text-align:center;color:#2c3e50;}
            label {display:block;margin:15px 0 5px;font-weight:600;color:#34495e;}
            input, select {width:100%;padding:12px;border:1px solid #ddd;border-radius:8px;font-size:16px;}
            button {width:100%;padding:16px;background:#28a745;color:white;border:none;border-radius:10px;font-size:18px;margin-top:20px;cursor:pointer;}
            button:hover {background:#218838;}
            .back {text-align:center;margin-top:20px;}
        </style>
    </head>
    <body>
        <div class="form-container">
            <h2>👤 Yeni Sakin Ekle</h2>
            <form method="post">
                <label>Daire No</label>
                <input type="text" name="daire_no" placeholder="B-12" required>
                
                <label>Ad Soyad</label>
                <input type="text" name="ad" placeholder="Ahmet Yılmaz" required>
                
                <label>Tip</label>
                <select name="tip" required>
                    <option value="Kat Maliki">Kat Maliki</option>
                    <option value="Kiracı">Kiracı</option>
                </select>
                
                <label>Telefon</label>
                <input type="tel" name="telefon" placeholder="0555 123 4567">
                
                <label>E-mail</label>
                <input type="email" name="email" placeholder="ornek@email.com">
                
                <label>Kullanıcı Adı (Giriş için)</label>
                <input type="text" name="kullanici_adi" placeholder="b12" required>
                
                <button type="submit">Sakin Ekle</button>
            </form>
            <div class="back">
                <a href="/admin/sakinler">← Sakinler Listesine Dön</a>
            </div>
        </div>
    </body>
    </html>
    """
if __name__ == '__main__':
    os.makedirs("data", exist_ok=True)
    print("✅ Tam Versiyon Çalışıyor → http://127.0.0.1:5000")
    app.run(debug=True, port=5000)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=True, host='0.0.0.0', port=port)
    