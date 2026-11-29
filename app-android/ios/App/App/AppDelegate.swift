import UIKit
import Capacitor
import AVFoundation
import CoreLocation
import MediaPlayer

@UIApplicationMain
class AppDelegate: UIResponder, UIApplicationDelegate {

    var window: UIWindow?

    func application(_ application: UIApplication, didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]?) -> Bool {
        // Override point for customization after application launch.
        return true
    }

    func applicationWillResignActive(_ application: UIApplication) {
        // Sent when the application is about to move from active to inactive state. This can occur for certain types of temporary interruptions (such as an incoming phone call or SMS message) or when the user quits the application and it begins the transition to the background state.
        // Use this method to pause ongoing tasks, disable timers, and invalidate graphics rendering callbacks. Games should use this method to pause the game.
    }

    func applicationDidEnterBackground(_ application: UIApplication) {
        // Use this method to release shared resources, save user data, invalidate timers, and store enough application state information to restore your application to its current state in case it is terminated later.
        // If your application supports background execution, this method is called instead of applicationWillTerminate: when the user quits.
    }

    func applicationWillEnterForeground(_ application: UIApplication) {
        // Called as part of the transition from the background to the active state; here you can undo many of the changes made on entering the background.
    }

    func applicationDidBecomeActive(_ application: UIApplication) {
        // Restart any tasks that were paused (or not yet started) while the application was inactive. If the application was previously in the background, optionally refresh the user interface.
    }

    func applicationWillTerminate(_ application: UIApplication) {
        // Called when the application is about to terminate. Save data if appropriate. See also applicationDidEnterBackground:.
    }

    func application(_ app: UIApplication, open url: URL, options: [UIApplication.OpenURLOptionsKey: Any] = [:]) -> Bool {
        // Called when the app was launched with a url. Feel free to add additional processing here,
        // but if you want the App API to support tracking app url opens, make sure to keep this call
        return ApplicationDelegateProxy.shared.application(app, open: url, options: options)
    }

    func application(_ application: UIApplication, continue userActivity: NSUserActivity, restorationHandler: @escaping ([UIUserActivityRestoring]?) -> Void) -> Bool {
        // Called when the app was launched with an activity, including Universal Links.
        // Feel free to add additional processing here, but if you want the App API to support
        // tracking app url opens, make sure to keep this call
        return ApplicationDelegateProxy.shared.application(application, continue: userActivity, restorationHandler: restorationHandler)
    }

}

// MARK: - De Caminho (29 nov 2026)
// Fica neste ficheiro (e não num à parte) para não ser preciso mexer no projeto do Xcode à mão.
// O ecrã principal regista o plugin «DeCaminho», o mesmo que o site usa no Android (voz.js, companhia.js):
//  falar/tocar/calar/pausar/retomar/irPara/estadoAudio: voz do iPhone e voz gravada, a BAIXAR a música dos outros
//  ondeEstou: uma posição; acompanhar: GPS com o ecrã bloqueado (seta azul do iPhone); mostrar: texto no ecrã bloqueado
//  eventos «posicao» e «parar» (botão de pausa dos auscultadores/ecrã bloqueado).

class MainViewController: CAPBridgeViewController {
    override open func capacitorDidLoad() {
        bridge?.registerPluginInstance(DeCaminhoPlugin())
    }
}

@objc(DeCaminhoPlugin)
public class DeCaminhoPlugin: CAPPlugin, CAPBridgedPlugin, AVSpeechSynthesizerDelegate, CLLocationManagerDelegate {
    public let identifier = "DeCaminhoPlugin"
    public let jsName = "DeCaminho"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "falar", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "tocar", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "calar", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "pausar", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "retomar", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "irPara", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "estadoAudio", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "ondeEstou", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "acompanhar", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "mostrar", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "info", returnType: CAPPluginReturnPromise)
    ]

    private let fala = AVSpeechSynthesizer()
    private var player: AVPlayer?
    private var observadores: [NSObjectProtocol] = []
    private var estadoObs: NSKeyValueObservation?
    private var chamada: CAPPluginCall?
    private var ultima: AVSpeechUtterance?
    private var geracao = 0
    private let lm = CLLocationManager()
    private var acompanhando = false
    private var pedidosPos: [CAPPluginCall] = []
    private var esperaLicenca: [(Bool) -> Void] = []

    override public func load() {
        fala.delegate = self
        lm.delegate = self
        lm.desiredAccuracy = kCLLocationAccuracyBest
        lm.distanceFilter = 5
        lm.activityType = .otherNavigation
        lm.pausesLocationUpdatesAutomatically = false
    }

    // MARK: som: como um GPS, baixa a música dos outros enquanto fala e devolve-lhe o volume no fim
    private func sessao(_ ligar: Bool) {
        let s = AVAudioSession.sharedInstance()
        if ligar {
            try? s.setCategory(.playback, mode: .voicePrompt, options: [.duckOthers, .interruptSpokenAudioAndMixWithOthers])
            try? s.setActive(true)
        } else {
            try? s.setActive(false, options: .notifyOthersOnDeactivation)
        }
    }

    private func terminar(_ estado: String) {
        let c = chamada
        chamada = nil
        sessao(false)
        c?.resolve(["estado": estado])
    }

    private func soltarPlayer() {
        for o in observadores { NotificationCenter.default.removeObserver(o) }
        observadores.removeAll()
        estadoObs?.invalidate()
        estadoObs = nil
        player?.pause()
        player = nil
    }

    private func pararTudo() {
        geracao += 1
        ultima = nil
        if fala.isSpeaking { fala.stopSpeaking(at: .immediate) }
        soltarPlayer()
        terminar("calado")
    }

    private func melhorVoz() -> AVSpeechSynthesisVoice? {
        let pt = AVSpeechSynthesisVoice.speechVoices().filter { $0.language == "pt-PT" }
        return pt.max(by: { $0.quality.rawValue < $1.quality.rawValue }) ?? AVSpeechSynthesisVoice(language: "pt-PT")
    }

    @objc func falar(_ call: CAPPluginCall) {
        var frases = (call.getArray("frases") ?? []).compactMap { $0 as? String }
            .filter { !$0.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty }
        if frases.isEmpty, let t = call.getString("texto") { frases = [t] }
        let rate = call.getFloat("rate") ?? 1
        DispatchQueue.main.async {
            self.pararTudo()
            if frases.isEmpty { call.resolve(["estado": "fim"]); return }
            self.chamada = call
            self.sessao(true)
            let voz = self.melhorVoz()
            for (i, f) in frases.enumerated() {
                let u = AVSpeechUtterance(string: f)
                u.voice = voz
                u.rate = AVSpeechUtteranceDefaultSpeechRate * min(max(rate, 0.5), 1.5)
                u.preUtteranceDelay = i == 0 ? 0.3 : 0
                let pausa = f.hasSuffix(",") || f.hasSuffix(";") || f.hasSuffix(":")
                u.postUtteranceDelay = pausa ? 0.18 : 0.38
                if i == frases.count - 1 { self.ultima = u }
                self.fala.speak(u)
            }
        }
    }

    public func speechSynthesizer(_ synthesizer: AVSpeechSynthesizer, didFinish utterance: AVSpeechUtterance) {
        if let u = ultima, u === utterance { ultima = nil; terminar("fim") }
    }

    @objc func tocar(_ call: CAPPluginCall) {
        guard let s = call.getString("url"), let url = URL(string: s) else { call.resolve(["estado": "erro"]); return }
        DispatchQueue.main.async {
            self.pararTudo()
            let g = self.geracao
            self.chamada = call
            self.sessao(true)
            let item = AVPlayerItem(url: url)
            let p = AVPlayer(playerItem: item)
            self.player = p
            let acabou: (String) -> Void = { [weak self] estado in
                guard let self = self, g == self.geracao else { return }
                self.soltarPlayer()
                self.terminar(estado)
            }
            self.observadores.append(NotificationCenter.default.addObserver(forName: .AVPlayerItemDidPlayToEndTime, object: item, queue: .main) { _ in acabou("fim") })
            self.observadores.append(NotificationCenter.default.addObserver(forName: .AVPlayerItemFailedToPlayToEndTime, object: item, queue: .main) { _ in acabou("erro") })
            self.estadoObs = item.observe(\.status, options: [.new]) { it, _ in
                if it.status == .failed { DispatchQueue.main.async { acabou("erro") } }
            }
            p.play()
        }
    }

    @objc func calar(_ call: CAPPluginCall) {
        DispatchQueue.main.async { self.pararTudo(); call.resolve() }
    }

    @objc func pausar(_ call: CAPPluginCall) {
        DispatchQueue.main.async {
            if let p = self.player { p.pause(); self.sessao(false) }
            call.resolve()
        }
    }

    @objc func retomar(_ call: CAPPluginCall) {
        DispatchQueue.main.async {
            if let p = self.player { self.sessao(true); p.play() }
            call.resolve()
        }
    }

    @objc func irPara(_ call: CAPPluginCall) {
        let seg = call.getDouble("seg") ?? 0
        DispatchQueue.main.async {
            self.player?.seek(to: CMTime(seconds: seg, preferredTimescale: 600))
            call.resolve()
        }
    }

    @objc func estadoAudio(_ call: CAPPluginCall) {
        DispatchQueue.main.async {
            guard let p = self.player else { call.resolve(["pos": 0, "dur": 0, "aTocar": false]); return }
            let pos = p.currentTime().seconds
            let dur = p.currentItem?.duration.seconds ?? 0
            call.resolve(["pos": pos.isFinite ? pos : 0, "dur": dur.isFinite ? dur : 0, "aTocar": p.rate > 0])
        }
    }

    // MARK: posição
    private func pos(_ l: CLLocation) -> [String: Any] {
        var o: [String: Any] = ["lat": l.coordinate.latitude, "lon": l.coordinate.longitude,
                                "precisao": l.horizontalAccuracy, "t": l.timestamp.timeIntervalSince1970 * 1000]
        if l.speed >= 0 { o["vel"] = l.speed }
        if l.course >= 0 { o["rumo"] = l.course }
        return o
    }

    private func comLicenca(_ cb: @escaping (Bool) -> Void) {
        switch lm.authorizationStatus {
        case .authorizedWhenInUse, .authorizedAlways: cb(true)
        case .notDetermined: esperaLicenca.append(cb); lm.requestWhenInUseAuthorization()
        default: cb(false)
        }
    }

    public func locationManagerDidChangeAuthorization(_ manager: CLLocationManager) {
        let st = manager.authorizationStatus
        if st == .notDetermined { return }
        let ok = st == .authorizedWhenInUse || st == .authorizedAlways
        let l = esperaLicenca
        esperaLicenca.removeAll()
        for cb in l { cb(ok) }
    }

    @objc func ondeEstou(_ call: CAPPluginCall) {
        let espera = Double(call.getInt("espera") ?? 10000) / 1000
        DispatchQueue.main.async {
            if let l = self.lm.location, -l.timestamp.timeIntervalSinceNow < 120 { call.resolve(self.pos(l)); return }
            self.pedidosPos.append(call)
            self.comLicenca { ok in
                if ok { self.lm.requestLocation() } else { self.falharPedidos() }
            }
            DispatchQueue.main.asyncAfter(deadline: .now() + max(2, espera)) {
                if let i = self.pedidosPos.firstIndex(where: { $0 === call }) { self.pedidosPos.remove(at: i); call.reject("sem posição") }
            }
        }
    }

    private func falharPedidos() {
        let l = pedidosPos
        pedidosPos.removeAll()
        for c in l { c.reject("sem posição") }
    }

    public func locationManager(_ manager: CLLocationManager, didUpdateLocations locations: [CLLocation]) {
        guard let l = locations.last else { return }
        let o = pos(l)
        let l2 = pedidosPos
        pedidosPos.removeAll()
        for c in l2 { c.resolve(o) }
        if acompanhando { notifyListeners("posicao", data: o) }
    }

    public func locationManager(_ manager: CLLocationManager, didFailWithError error: Error) {
        if !acompanhando { falharPedidos() }
    }

    // MARK: Companhia com o ecrã bloqueado
    @objc func acompanhar(_ call: CAPPluginCall) {
        let ligar = call.getBool("ligar") ?? true
        let texto = call.getString("texto") ?? ""
        DispatchQueue.main.async {
            if !ligar {
                self.acompanhando = false
                self.lm.stopUpdatingLocation()
                self.lm.allowsBackgroundLocationUpdates = false
                MPNowPlayingInfoCenter.default().nowPlayingInfo = nil
                call.resolve()
                return
            }
            self.comLicenca { ok in
                self.acompanhando = true
                if ok {
                    self.lm.allowsBackgroundLocationUpdates = true
                    self.lm.showsBackgroundLocationIndicator = true
                    self.lm.startUpdatingLocation()
                }
                self.ecraBloqueado(texto)
                self.comandos()
                call.resolve(["gps": ok])
            }
        }
    }

    @objc func mostrar(_ call: CAPPluginCall) {
        let texto = call.getString("texto") ?? ""
        DispatchQueue.main.async { if self.acompanhando { self.ecraBloqueado(texto) }; call.resolve() }
    }

    private func ecraBloqueado(_ texto: String) {
        MPNowPlayingInfoCenter.default().nowPlayingInfo = [
            MPMediaItemPropertyTitle: texto.isEmpty ? "A Companhia vai contigo." : texto,
            MPMediaItemPropertyArtist: "De Caminho · Companhia de viagem"
        ]
    }

    private var comandosLigados = false
    private func comandos() {
        if comandosLigados { return }
        comandosLigados = true
        let cc = MPRemoteCommandCenter.shared()
        let parar: (MPRemoteCommandEvent) -> MPRemoteCommandHandlerStatus = { [weak self] _ in
            self?.notifyListeners("parar", data: [:])
            return .success
        }
        cc.pauseCommand.addTarget(handler: parar)
        cc.stopCommand.addTarget(handler: parar)
        cc.togglePlayPauseCommand.addTarget(handler: parar)
    }

    @objc func info(_ call: CAPPluginCall) {
        let v = Bundle.main.infoDictionary?["CFBundleShortVersionString"] as? String ?? ""
        call.resolve(["versao": v, "voz": true])
    }
}
