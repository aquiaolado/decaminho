# App Android do De Caminho (29 nov 2026)

Casca [Capacitor](https://capacitorjs.com) (gratuita) que abre o próprio **decaminho.pt**: o site é o mesmo, as
mudanças chegam à app sem a reinstalar. A app junta só o que o navegador não consegue:

1. **Voz com o ecrã bloqueado.** Quando a Companhia está ligada, a app arranca um serviço em primeiro plano
   (aviso fixo «Companhia de viagem» com o que está a contar e um botão **Parar**). O Android deixa então a app
   acordada e o GPS continua a chegar ao site (evento `posicao`).
2. **Baixa a música em vez de a parar.** A voz do telemóvel e a voz Raquel gravada tocam pelo Android com foco de
   áudio «transitório, pode baixar», como um GPS: o Spotify ou a rádio baixam e voltam ao volume quando acaba.

No site: `voz.js` usa o plugin `DeCaminho` quando existe (senão, tudo como no navegador) e define `window.DCApp`;
`companhia.js` usa `DCApp` para ligar o serviço, mostrar o texto no aviso e receber a posição.

## Ficheiros
- `capacitor.config.json`: abre https://decaminho.pt/; sem rede mostra `www/sem-rede.html`.
- `android/app/src/main/java/pt/decaminho/app/`: `Voz.java` (fala e áudio com ducking), `DeCaminhoPlugin.java`
  (ponte com o site), `CompanhiaService.java` (serviço em primeiro plano, aviso, GPS), `MainActivity.java`.

## Compilar (sem nada pago)
Na nuvem do Claude (precisa de dl.google.com permitido no ambiente) ou em qualquer PC com o Android SDK:

    npm install
    npx cap sync android
    cd android && ./gradlew assembleDebug --max-workers=1
    # APK: android/app/build/outputs/apk/debug/app-debug.apk

A chave que assina o APK fica fora do Git, em `/mnt/project-files/app-android/chave-debug.keystore`: copiar para
`~/.android/debug.keystore` antes de compilar, senão o telemóvel recusa a atualização (obriga a desinstalar).
Subir `versionCode` em `android/app/build.gradle` a cada APK novo.

## Por fazer
3. Bolha por cima do Google Maps. 4. Avisos por proximidade com a app fechada. Play Store (25 USD, só ao publicar).
