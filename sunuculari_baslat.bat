@echo off
chcp 65001 > nul
title SözEğitim Ağ Sunucusu (Backend & Web)
color 0B

echo ======================================================================
echo           SÖZEĞİTİM AĞ SUNUCUSU BAŞLATILIYOR
echo ======================================================================
cd /d "%~dp0"

:: Aktif Yerel IP Adresini Bul
for /f "tokens=4" %%a in ('route print ^| findstr 0.0.0.0.*0.0.0.0 ^| findstr /v "127.0.0.1"') do (
    set LOCAL_IP=%%a
    goto :ip_found
)
:ip_found
if "%LOCAL_IP%"=="" set LOCAL_IP=192.168.1.104

echo.
echo Sunucu (API + Web uygulamasi) Baslatiliyor...
echo       - Bu bilgisayarda:  http://localhost:8000
echo       - Agdaki cihazlar:  http://%LOCAL_IP%:8000
echo       - APK indir:        http://%LOCAL_IP%:8000/indir
echo       - Swagger UI:       http://%LOCAL_IP%:8000/docs
echo.
echo ======================================================================
echo  TELEFONDAN BAGLANTI:
echo  1. Telefonunuzun ayni Wi-Fi agina bagli oldugundan emin olun.
echo  2. Mobil uygulamada giris ekraninda sag ustteki [IP] butonuna basarak
echo     "http://%LOCAL_IP%:8000" adresinin secili oldugundan emin olun.
echo     (Uygulama otomatik olarak da bu IP'yi tarayip baglanacaktir!)
echo ======================================================================
echo.
echo Sunucular calisiyor, bu pencereyi KAPATMAYIN. Simge durumuna kucultebilirsiniz.
echo.

if not exist "sozegitim-frontend_temel-2\build\web\index.html" (
    echo [UYARI] Web derlemesi yok. Olusturmak icin: cd sozegitim-frontend_temel-2 ^&^& flutter build web --no-web-resources-cdn
    echo.
)

:: Sunucu web uygulamasini da 8000 portundan sunar (canli loglar gorunsun)
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --app-dir backend_python

pause
