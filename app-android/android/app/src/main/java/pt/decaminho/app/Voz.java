package pt.decaminho.app;

import android.content.Context;
import android.media.AudioAttributes;
import android.media.AudioFocusRequest;
import android.media.AudioManager;
import android.media.MediaPlayer;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.speech.tts.TextToSpeech;
import android.speech.tts.UtteranceProgressListener;
import android.speech.tts.Voice;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/**
 * Voz da app: a voz do próprio telemóvel (TextToSpeech) e os ficheiros gravados (voz Raquel).
 * Fala como um GPS: pede ao Android que BAIXE a música dos outros (Spotify, rádio) enquanto fala,
 * em vez de a parar, e devolve-lhe o volume quando acaba (foco de áudio «transitório, pode baixar»).
 * Continua com o ecrã bloqueado, porque não depende da página estar acordada.
 */
public class Voz {
    public interface Fim { void acabou(String estado); } // «fim», «erro» ou «calado»

    private static Voz inst;
    public static synchronized Voz de(Context c) { if (inst == null) inst = new Voz(c.getApplicationContext()); return inst; }

    private final Context ctx;
    private final AudioManager am;
    private final Handler main = new Handler(Looper.getMainLooper());
    private final AudioAttributes attrs = new AudioAttributes.Builder()
            .setUsage(AudioAttributes.USAGE_ASSISTANCE_NAVIGATION_GUIDANCE)
            .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH)
            .build();
    private TextToSpeech tts;
    private boolean pronto = false;
    private final List<Runnable> espera = new ArrayList<>();
    private AudioFocusRequest foco;
    private MediaPlayer mp;
    private Fim fimAtual;
    private int geracao = 0;

    private Voz(Context c) {
        ctx = c;
        am = (AudioManager) c.getSystemService(Context.AUDIO_SERVICE);
        iniciar();
    }

    private void iniciar() {
        TextToSpeech.OnInitListener ok = status -> main.post(() -> {
            if (status != TextToSpeech.SUCCESS) { pronto = false; correrEspera(); return; }
            tts.setAudioAttributes(attrs);
            escolherVoz();
            tts.setOnUtteranceProgressListener(new UtteranceProgressListener() {
                @Override public void onStart(String id) {}
                @Override public void onDone(String id) { if (id != null && id.endsWith("_fim")) acabou(id, "fim"); }
                @Override public void onError(String id) { acabou(id, "fim"); }
                @Override public void onStop(String id, boolean interrupted) {}
            });
            pronto = true;
            correrEspera();
        });
        // a voz da Google é a melhor em português de Portugal; se não houver, a que o telemóvel tiver
        try { tts = new TextToSpeech(ctx, ok, "com.google.android.tts"); }
        catch (Exception e) { tts = new TextToSpeech(ctx, ok); }
    }

    private void correrEspera() { List<Runnable> l = new ArrayList<>(espera); espera.clear(); for (Runnable r : l) r.run(); }

    private void escolherVoz() {
        Locale pt = new Locale("pt", "PT");
        tts.setLanguage(pt);
        try {
            Voice melhor = null; int pts = -1;
            for (Voice v : tts.getVoices()) {
                Locale l = v.getLocale();
                if (!"pt".equals(l.getLanguage()) || !"PT".equalsIgnoreCase(l.getCountry())) continue;
                if (v.getFeatures() != null && v.getFeatures().contains(TextToSpeech.Engine.KEY_FEATURE_NOT_INSTALLED)) continue;
                int p = v.getQuality() + (v.isNetworkConnectionRequired() ? 0 : 50);
                if (p > pts) { pts = p; melhor = v; }
            }
            if (melhor != null) tts.setVoice(melhor);
        } catch (Exception ignored) {}
    }

    public boolean temVoz() { return pronto; }

    private void acabou(String id, String estado) {
        main.post(() -> {
            if (id == null || !id.startsWith("g" + geracao + "_")) return;
            terminar(estado);
        });
    }

    private void terminar(String estado) {
        Fim f = fimAtual; fimAtual = null;
        largarFoco();
        if (f != null) f.acabou(estado);
    }

    /** Lê as frases (já normalizadas pelo site), com uma pausa curta entre elas. */
    public void falar(List<String> frases, float rate, Fim fim) {
        main.post(() -> {
            if (!pronto) {
                if (tts == null) { fim.acabou("erro"); return; }
                espera.add(() -> { if (pronto) falar(frases, rate, fim); else fim.acabou("erro"); });
                return;
            }
            pararTudo();
            int g = ++geracao;
            fimAtual = fim;
            pedirFoco();
            tts.setSpeechRate(rate > 0 ? rate : 1f);
            Bundle b = new Bundle();
            b.putInt(TextToSpeech.Engine.KEY_PARAM_STREAM, AudioManager.STREAM_MUSIC);
            // pausa de entrada: dá tempo à música para baixar antes da primeira palavra
            tts.playSilentUtterance(300, TextToSpeech.QUEUE_FLUSH, "g" + g + "_entrada");
            for (int i = 0; i < frases.size(); i++) {
                String f = frases.get(i);
                if (f == null || f.trim().isEmpty()) continue;
                tts.speak(f, TextToSpeech.QUEUE_ADD, b, "g" + g + "_" + i);
                tts.playSilentUtterance(f.trim().matches(".*[,;:]$") ? 180 : 380, TextToSpeech.QUEUE_ADD, "g" + g + "_p" + i);
            }
            tts.playSilentUtterance(10, TextToSpeech.QUEUE_ADD, "g" + g + "_fim");
        });
    }

    /** Toca um ficheiro gravado (endereço completo). Se falhar, devolve «erro» para o site ler com a voz. */
    public void tocar(String url, Fim fim) {
        main.post(() -> {
            pararTudo();
            int g = ++geracao;
            fimAtual = fim;
            pedirFoco();
            try {
                MediaPlayer m = new MediaPlayer();
                mp = m;
                m.setAudioAttributes(attrs);
                m.setDataSource(url);
                m.setOnPreparedListener(x -> { if (g == geracao) x.start(); });
                m.setOnCompletionListener(x -> { if (g == geracao) { soltarMp(); terminar("fim"); } });
                m.setOnErrorListener((x, w, e) -> { if (g == geracao) { soltarMp(); terminar("erro"); } return true; });
                m.prepareAsync();
            } catch (Exception e) {
                soltarMp();
                terminar("erro");
            }
        });
    }

    public void calar() { main.post(this::pararTudo); }

    /** Pausa e retoma o ficheiro gravado (a rádio do caminho e o «Ouvir a história» têm botão de pausa). */
    public void pausar() { main.post(() -> { if (mp != null) { try { if (mp.isPlaying()) mp.pause(); } catch (Exception ignored) {} largarFoco(); } }); }
    public void retomar() { main.post(() -> { if (mp != null) { pedirFoco(); try { mp.start(); } catch (Exception ignored) {} } }); }
    public void irPara(int ms) { main.post(() -> { if (mp != null) try { mp.seekTo(ms); } catch (Exception ignored) {} }); }
    /** posição e duração do ficheiro, em segundos: {pos, dur, aTocar} */
    public double[] estado() {
        MediaPlayer m = mp;
        if (m == null) return new double[] { 0, 0, 0 };
        try { return new double[] { m.getCurrentPosition() / 1000.0, Math.max(0, m.getDuration()) / 1000.0, m.isPlaying() ? 1 : 0 }; }
        catch (Exception e) { return new double[] { 0, 0, 0 }; }
    }

    private void pararTudo() {
        geracao++;
        if (tts != null && pronto) tts.stop();
        soltarMp();
        terminar("calado");
    }

    private void soltarMp() {
        if (mp != null) { try { mp.stop(); } catch (Exception ignored) {} try { mp.release(); } catch (Exception ignored) {} mp = null; }
    }

    private void pedirFoco() {
        if (foco == null) {
            foco = new AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN_TRANSIENT_MAY_DUCK)
                    .setAudioAttributes(attrs)
                    .setWillPauseWhenDucked(false)
                    .setOnAudioFocusChangeListener(c -> {
                        // uma chamada ou outra app que precisa do som todo: cala-se
                        if (c == AudioManager.AUDIOFOCUS_LOSS || c == AudioManager.AUDIOFOCUS_LOSS_TRANSIENT) calar();
                    }, main)
                    .build();
        }
        am.requestAudioFocus(foco);
    }

    private void largarFoco() { if (foco != null) am.abandonAudioFocusRequest(foco); }
}
