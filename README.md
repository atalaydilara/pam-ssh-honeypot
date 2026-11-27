# PAM SSH Honeypot & Windows SQLite Log Receiver

Bu proje; **Ubuntu Server** üzerinde **Linux PAM (Pluggable Authentication Modules)** mimarisi kullanılarak C dilinde geliştirilmiş düşük etkileşimli bir **SSH Honeypot** modülü ile yakalanan kimlik doğrulama saldırılarını gerçek zamanlı olarak **Windows** tarafındaki merkezi **SQLite** veritabanına aktaran dağıtık bir güvenlik izleme sistemidir.

---

## Mimari ve Çalışma Mantığı

Sistem iki ana bileşen üzerinden çalışır:

1. **Ubuntu Server (Saldırı Yakalama & İletim):** SSH servisine gelen her kimlik doğrulama denemesinde (başarılı veya başarısız), PAM katmanına entegre edilen özel modül devreye girer. Saldırganın girdiği kullanıcı adı, parola ve kaynak IP adresini yakalayarak TCP soketi üzerinden Windows sunucusuna iletir.
2. **Windows Server/İstemci (Kayıt & SIEM İzleme):** Gelen TCP paketlerini dinleyen Python servisi verileri ayrıştırır ve `honeypot-windows.db` SQLite veritabanına yazar. Veritabanı ve log dosyaları **Wazuh FIM (File Integrity Monitoring)** ile izlenir.

```text
[ Saldırgan (SSH Brute-Force) ]
               │
               ▼
[ Ubuntu Server: OpenSSH + ssh_honeypot.so ]
               │  (TCP Soket İletimi)
               ▼
[ Windows: tcp_receiver.py ──► honeypot-windows.db ]
                                       │
                                       ▼
                        [ watch_logins.py & Wazuh FIM ]
```

---

## Kurulum ve Çalıştırma Adımları

Sistemin sorunsuz çalışması için **önce Windows tarafındaki alıcı servisi**, ardından **Ubuntu tarafındaki PAM modülünü** başlatın.

### 1. Windows Tarafı (Log Alıcı ve Canlı İzleme)

Windows tarafında Ubuntu'dan gelecek verileri karşılayacak TCP sunucusu ve veritabanı izleyicisi bulunur.

1. Proje dizinindeki `windows` klasörüne geçin ve gelen bağlantıları dinleyecek TCP alıcıyı başlatın:

```powershell
cd windows
python tcp_receiver.py
```

2. Yakalanan kimlik doğrulama girişimlerini terminal üzerinden canlı olarak takip etmek için ikinci bir PowerShell penceresi açarak izleme betiğini çalıştırın:

```powershell
python watch_logins.py
```

> **Not:** `tcp_receiver.py` ilk çalıştırıldığında kayıtların tutulacağı `honeypot-windows.db` SQLite veritabanını otomatik olarak oluşturur.

---

### 2. Ubuntu Tarafı (C Kaynak Kodunun Derlenmesi ve PAM Entegrasyonu)

Ubuntu tarafında C dilinde yazılmış olan kaynak kod (`ssh_honeypot.c`), Linux PAM mimarisinin yükleyebileceği dinamik bir paylaşımlı kütüphaneye (`.so` - Shared Object) dönüştürülür.

#### Adım 1: Gerekli Derleme Paketlerinin Kurulumu
PAM başlık dosyalarının (`security/pam_modules.h`) sistemde bulunması için `gcc` ve `libpam0g-dev` paketlerini kurun:

```bash
sudo apt update
sudo apt install -y gcc make libpam0g-dev
```

#### Adım 2: `.c` Kaynak Dosyasından `.so` Modülü Üretme
`ubuntu` klasörüne geçin ve C kaynak kodunu paylaşımlı kütüphane (`ssh_honeypot.so`) olarak derleyin:

```bash
cd ubuntu
make
```

*(Alternatif olarak `Makefile` kullanmadan doğrudan `gcc` ile derlemek isterseniz:)*

```bash
gcc -fPIC -shared -o ssh_honeypot.so ssh_honeypot.c -lpam
```

Bu işlem sonucunda klasörde **`ssh_honeypot.so`** dosyası oluşacaktır.

#### Adım 3: Modülün Linux Güvenlik Dizinine Taşınması
Derlenen `.so` dosyasını sistemin PAM modüllerini okuduğu dizine kopyalayın ve dosya izinlerini ayarlayın:

```bash
sudo cp ssh_honeypot.so /lib/x86_64-linux-gnu/security/
sudo chmod 644 /lib/x86_64-linux-gnu/security/ssh_honeypot.so
```

#### Adım 4: SSH Servisine Entegrasyon
SSH girişlerinde modülün otomatik tetiklenmesi için `/etc/pam.d/sshd` yapılandırma dosyasını açın:

```bash
sudo nano /etc/pam.d/sshd
```

Dosyanın **en üst satırına** aşağıdaki kuralı ekleyin (`optional` parametresi, modülde bir hata olsa bile normal SSH giriş akışının kilitlenmesini önler):

```text
auth optional ssh_honeypot.so
```

Değişikliklerin aktif olması için SSH servisini yeniden başlatın:

```bash
sudo systemctl restart ssh
```

---

## Ekran Görüntüleri

### 1. SSH Giriş Denemelerinin Yakalanması (Ubuntu)
![SSH Brute Force Attempt](assets/ssh-brute-force-attempt.png)

### 2. Windows TCP Alıcı ve SQLite Veritabanı Kayıtları
![Windows SQLite Logs](assets/windows-sqlite-logs.png)
