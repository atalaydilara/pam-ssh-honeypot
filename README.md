\# PAM SSH Honeypot \& Windows SQLite Log Receiver



Linux sistemlerde \*\*PAM (Pluggable Authentication Modules)\*\* mimarisi kullanılarak C dilinde geliştirilmiş düşük etkileşimli SSH honeypot modülü (`ssh\_honeypot.so`) ve yakalanan kimlik doğrulama girişimlerini TCP soketleri üzerinden merkezi bir Windows SQLite veritabanına aktaran log toplama sistemi.



\## Nasıl Çalışır?



1\. \*\*Ubuntu Server (PAM Modülü):\*\* SSH giriş denemeleri sırasında kullanıcı adı, parola ve kaynak IP bilgilerini yakalar.

2\. \*\*TCP İletimi:\*\* Yakalanan bilgileri gerçek zamanlı olarak Windows alıcı servisine iletir.

3\. \*\*Windows Alıcı \& SQLite:\*\* Gelen verileri `honeypot-windows.db` veritabanına kaydeder ve canlı olarak listeler.

4\. \*\*Wazuh FIM İzleme:\*\* Veritabanı ve log dosyalarındaki değişiklikler Wazuh Agent üzerinden takip edilir.



\## Kurulum ve Çalıştırma



\### 1. Windows Tarafı (Log Alıcı ve İzleme)

Önce gelen bağlantıları dinleyecek alıcıyı başlatın:



```powershell

cd windows

python tcp\_receiver.py

```



Kayıtları terminalden canlı olarak izlemek için ikinci bir terminalde çalıştırın:



```powershell

python watch\_logins.py

```



\### 2. Ubuntu Tarafı (PAM Modülü Derleme ve Kurulum)

Kaynak kodu derleyip Linux PAM güvenlik dizinine kopyalayın:



```bash

cd ubuntu

make

sudo cp ssh\_honeypot.so /lib/x86\_64-linux-gnu/security/

```



Modülü aktif etmek için `/etc/pam.d/sshd` dosyasının en üstüne şu satırı ekleyin:



```text

auth optional ssh\_honeypot.so

```



\## Ekran Görüntüleri



\### 1. SSH Giriş Denemelerinin Yakalanması

!\[SSH Brute Force Attempt](assets/ssh-brute-force-attempt.png)



\### 2. Windows TCP Alıcı ve SQLite Kayıtları

!\[Windows SQLite Logs](assets/windows-sqlite-logs.png)

