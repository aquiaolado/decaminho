package pt.decaminho.app;

import android.Manifest;
import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.content.pm.ServiceInfo;
import android.location.Location;
import android.location.LocationListener;
import android.location.LocationManager;
import android.os.Build;
import android.os.Bundle;
import android.os.IBinder;
import android.os.Looper;
import android.os.PowerManager;
import androidx.core.app.NotificationCompat;
import androidx.core.app.ServiceCompat;
import androidx.core.content.ContextCompat;

/**
 * Serviço em primeiro plano da Companhia: enquanto está ligado, o Android não adormece a app com o ecrã
 * bloqueado, o GPS continua a chegar ao site (evento «posicao») e há um aviso fixo com o que se está a
 * contar e um botão Parar. Só corre quando a pessoa liga a Companhia; desliga-se com «Parar».
 */
public class CompanhiaService extends Service implements LocationListener {
    static final String CANAL = "companhia";
    static final int ID = 7;
    static final String PARAR = "pt.decaminho.app.PARAR";
    static boolean ativo = false;

    private PowerManager.WakeLock wl;
    private LocationManager lm;

    @Override public IBinder onBind(Intent intent) { return null; }

    @Override
    public int onStartCommand(Intent intent, int flags, int startId) {
        if (intent != null && PARAR.equals(intent.getAction())) {
            DeCaminhoPlugin.emitirParar();
            Voz.de(this).calar();
            stopSelf();
            return START_NOT_STICKY;
        }
        String texto = intent != null ? intent.getStringExtra("texto") : null;
        canal(this);
        boolean gps = ContextCompat.checkSelfPermission(this, Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED
                || ContextCompat.checkSelfPermission(this, Manifest.permission.ACCESS_COARSE_LOCATION) == PackageManager.PERMISSION_GRANTED;
        int tipo = 0;
        if (Build.VERSION.SDK_INT >= 29) {
            tipo = ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PLAYBACK;
            if (gps) tipo |= ServiceInfo.FOREGROUND_SERVICE_TYPE_LOCATION;
        }
        ServiceCompat.startForeground(this, ID, aviso(this, texto), tipo);
        ativo = true;
        if (wl == null) {
            PowerManager pm = (PowerManager) getSystemService(POWER_SERVICE);
            wl = pm.newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "decaminho:companhia");
            wl.setReferenceCounted(false);
        }
        wl.acquire(8 * 60 * 60 * 1000L); // nunca mais de 8 horas seguidas
        if (gps && lm == null) {
            lm = (LocationManager) getSystemService(LOCATION_SERVICE);
            try {
                if (lm.isProviderEnabled(LocationManager.GPS_PROVIDER))
                    lm.requestLocationUpdates(LocationManager.GPS_PROVIDER, 3000, 5, this, Looper.getMainLooper());
                if (lm.isProviderEnabled(LocationManager.NETWORK_PROVIDER))
                    lm.requestLocationUpdates(LocationManager.NETWORK_PROVIDER, 10000, 20, this, Looper.getMainLooper());
            } catch (SecurityException ignored) {}
        }
        return START_NOT_STICKY;
    }

    @Override
    public void onDestroy() {
        ativo = false;
        if (lm != null) { try { lm.removeUpdates(this); } catch (Exception ignored) {} lm = null; }
        if (wl != null && wl.isHeld()) wl.release();
        super.onDestroy();
    }

    @Override public void onLocationChanged(Location l) { DeCaminhoPlugin.emitirPosicao(l); }
    @Override public void onStatusChanged(String p, int s, Bundle b) {}
    @Override public void onProviderEnabled(String p) {}
    @Override public void onProviderDisabled(String p) {}

    static void canal(Context c) {
        NotificationManager nm = (NotificationManager) c.getSystemService(NOTIFICATION_SERVICE);
        if (nm.getNotificationChannel(CANAL) == null) {
            NotificationChannel ch = new NotificationChannel(CANAL, "Companhia de viagem", NotificationManager.IMPORTANCE_LOW);
            ch.setDescription("O que a Companhia está a contar, com o botão Parar.");
            ch.setShowBadge(false);
            nm.createNotificationChannel(ch);
        }
    }

    static Notification aviso(Context c, String texto) {
        Intent abrir = new Intent(c, MainActivity.class).setFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP);
        PendingIntent pa = PendingIntent.getActivity(c, 0, abrir, PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
        Intent parar = new Intent(c, CompanhiaService.class).setAction(PARAR);
        PendingIntent pp = PendingIntent.getService(c, 1, parar, PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
        String t = texto == null || texto.isEmpty() ? "A Companhia vai contigo." : texto;
        return new NotificationCompat.Builder(c, CANAL)
                .setSmallIcon(R.drawable.ic_stat_companhia)
                .setContentTitle("Companhia de viagem")
                .setContentText(t)
                .setStyle(new NotificationCompat.BigTextStyle().bigText(t))
                .setContentIntent(pa)
                .addAction(0, "Parar", pp)
                .setOngoing(true)
                .setOnlyAlertOnce(true)
                .setSilent(true)
                .setCategory(NotificationCompat.CATEGORY_NAVIGATION)
                .setVisibility(NotificationCompat.VISIBILITY_PUBLIC)
                .setForegroundServiceBehavior(NotificationCompat.FOREGROUND_SERVICE_IMMEDIATE)
                .build();
    }

    static void atualizar(Context c, String texto) {
        if (!ativo) return;
        canal(c);
        NotificationManager nm = (NotificationManager) c.getSystemService(NOTIFICATION_SERVICE);
        try { nm.notify(ID, aviso(c, texto)); } catch (SecurityException ignored) {}
    }
}
