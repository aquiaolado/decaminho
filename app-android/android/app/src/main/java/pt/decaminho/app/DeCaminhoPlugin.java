package pt.decaminho.app;

import android.Manifest;
import android.content.Intent;
import android.location.Location;
import android.os.Build;
import androidx.core.content.ContextCompat;
import com.getcapacitor.JSArray;
import com.getcapacitor.JSObject;
import com.getcapacitor.PermissionState;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import com.getcapacitor.annotation.Permission;
import com.getcapacitor.annotation.PermissionCallback;
import java.util.ArrayList;
import java.util.List;

/**
 * Ponte entre o site (voz.js, companhia.js) e o telemóvel. No site: Capacitor.registerPlugin('DeCaminho').
 *  falar({frases, rate})  -> {estado}   lê com a voz do telemóvel, a baixar a música
 *  tocar({url})           -> {estado}   toca a voz gravada (Raquel); «erro» = o site lê com a voz
 *  calar()
 *  acompanhar({ligar, texto})           liga/desliga o serviço em primeiro plano (ecrã bloqueado + GPS)
 *  mostrar({texto})                     escreve no aviso o que a Companhia está a contar
 *  info()                 -> {versao, voz}
 * Eventos: «posicao» {lat, lon, vel, rumo, precisao, t} e «parar» (botão Parar do aviso).
 */
@CapacitorPlugin(
    name = "DeCaminho",
    permissions = {
        @Permission(alias = "local", strings = { Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION }),
        @Permission(alias = "avisos", strings = { "android.permission.POST_NOTIFICATIONS" })
    }
)
public class DeCaminhoPlugin extends Plugin {
    static DeCaminhoPlugin vivo;

    @Override
    public void load() { vivo = this; Voz.de(getContext()); }

    @Override
    protected void handleOnDestroy() { if (vivo == this) vivo = null; }

    private static JSObject estado(String e) { JSObject r = new JSObject(); r.put("estado", e); return r; }

    @PluginMethod
    public void falar(PluginCall call) {
        JSArray fr = call.getArray("frases");
        List<String> l = new ArrayList<>();
        try { if (fr != null) for (int i = 0; i < fr.length(); i++) l.add(fr.getString(i)); } catch (Exception ignored) {}
        if (l.isEmpty()) { String t = call.getString("texto"); if (t != null) l.add(t); }
        float rate = call.getFloat("rate", 1f);
        Voz.de(getContext()).falar(l, rate, e -> call.resolve(estado(e)));
    }

    @PluginMethod
    public void tocar(PluginCall call) {
        String url = call.getString("url");
        if (url == null) { call.resolve(estado("erro")); return; }
        Voz.de(getContext()).tocar(url, e -> call.resolve(estado(e)));
    }

    @PluginMethod
    public void calar(PluginCall call) { Voz.de(getContext()).calar(); call.resolve(); }

    @PluginMethod
    public void pausar(PluginCall call) { Voz.de(getContext()).pausar(); call.resolve(); }

    @PluginMethod
    public void retomar(PluginCall call) { Voz.de(getContext()).retomar(); call.resolve(); }

    @PluginMethod
    public void irPara(PluginCall call) { Voz.de(getContext()).irPara((int) Math.round(call.getDouble("seg", 0d) * 1000)); call.resolve(); }

    @PluginMethod
    public void estadoAudio(PluginCall call) {
        double[] e = Voz.de(getContext()).estado();
        JSObject r = new JSObject(); r.put("pos", e[0]); r.put("dur", e[1]); r.put("aTocar", e[2] > 0);
        call.resolve(r);
    }

    /** Onde estou: pede ao Android uma posição (a da página às vezes não chega dentro da app). */
    @PluginMethod
    public void ondeEstou(PluginCall call) {
        if (getPermissionState("local") != PermissionState.GRANTED) { requestPermissionForAlias("local", call, "depoisLocal"); return; }
        Posicao.uma(getContext(), call.getInt("espera", 10000), l -> {
            if (l == null) { call.reject("sem posição"); return; }
            call.resolve(posicaoJS(l));
        });
    }

    @PermissionCallback
    private void depoisLocal(PluginCall call) {
        if (getPermissionState("local") != PermissionState.GRANTED) { call.reject("sem licença"); return; }
        ondeEstou(call);
    }

    static JSObject posicaoJS(Location l) {
        JSObject o = new JSObject();
        o.put("lat", l.getLatitude());
        o.put("lon", l.getLongitude());
        if (l.hasSpeed()) o.put("vel", l.getSpeed());
        if (l.hasBearing()) o.put("rumo", l.getBearing());
        if (l.hasAccuracy()) o.put("precisao", l.getAccuracy());
        o.put("t", l.getTime());
        return o;
    }

    @PluginMethod
    public void info(PluginCall call) {
        JSObject r = new JSObject();
        r.put("versao", BuildConfig.VERSION_NAME);
        r.put("voz", Voz.de(getContext()).temVoz());
        call.resolve(r);
    }

    @PluginMethod
    public void acompanhar(PluginCall call) {
        boolean ligar = call.getBoolean("ligar", true);
        if (!ligar) {
            getContext().stopService(new Intent(getContext(), CompanhiaService.class));
            call.resolve();
            return;
        }
        boolean faltaLocal = getPermissionState("local") != PermissionState.GRANTED;
        boolean faltaAvisos = Build.VERSION.SDK_INT >= 33 && getPermissionState("avisos") != PermissionState.GRANTED;
        if (faltaLocal || faltaAvisos) { requestAllPermissions(call, "depoisPermissoes"); return; }
        ligarServico(call);
    }

    @PermissionCallback
    private void depoisPermissoes(PluginCall call) { ligarServico(call); }

    private void ligarServico(PluginCall call) {
        Intent i = new Intent(getContext(), CompanhiaService.class);
        i.putExtra("texto", call.getString("texto", "A Companhia vai contigo."));
        try {
            ContextCompat.startForegroundService(getContext(), i);
            JSObject r = new JSObject();
            r.put("gps", getPermissionState("local") == PermissionState.GRANTED);
            call.resolve(r);
        } catch (Exception e) {
            call.reject("Não consegui ligar a Companhia: " + e.getMessage());
        }
    }

    @PluginMethod
    public void mostrar(PluginCall call) {
        CompanhiaService.atualizar(getContext(), call.getString("texto", ""));
        call.resolve();
    }

    static void emitirPosicao(Location l) {
        DeCaminhoPlugin p = vivo;
        if (p == null || l == null) return;
        p.notifyListeners("posicao", posicaoJS(l));
    }

    static void emitirParar() {
        DeCaminhoPlugin p = vivo;
        if (p != null) p.notifyListeners("parar", new JSObject());
    }
}
