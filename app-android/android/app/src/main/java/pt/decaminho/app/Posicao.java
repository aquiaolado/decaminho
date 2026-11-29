package pt.decaminho.app;

import android.annotation.SuppressLint;
import android.content.Context;
import android.location.Location;
import android.location.LocationListener;
import android.location.LocationManager;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;

/** Uma posição do Android: a última conhecida se for recente (2 min), senão espera pela primeira que chegar. */
public class Posicao {
    public interface Cb { void pronta(Location l); }

    @SuppressLint("MissingPermission")
    public static void uma(Context c, int esperaMs, Cb cb) {
        LocationManager lm = (LocationManager) c.getSystemService(Context.LOCATION_SERVICE);
        Location melhor = null;
        try {
            for (String p : lm.getProviders(true)) {
                Location l = lm.getLastKnownLocation(p);
                if (l != null && (melhor == null || l.getTime() > melhor.getTime())) melhor = l;
            }
        } catch (Exception ignored) {}
        if (melhor != null && System.currentTimeMillis() - melhor.getTime() < 120000) { cb.pronta(melhor); return; }
        final Location velha = melhor;
        final Handler h = new Handler(Looper.getMainLooper());
        final boolean[] feito = { false };
        final LocationListener[] ouvinte = new LocationListener[1];
        Runnable fim = () -> {
            if (feito[0]) return; feito[0] = true;
            try { lm.removeUpdates(ouvinte[0]); } catch (Exception ignored) {}
            cb.pronta(velha);
        };
        ouvinte[0] = new LocationListener() {
            @Override public void onLocationChanged(Location l) {
                if (feito[0]) return; feito[0] = true; h.removeCallbacks(fim);
                try { lm.removeUpdates(this); } catch (Exception ignored) {}
                cb.pronta(l);
            }
            @Override public void onStatusChanged(String p, int s, Bundle b) {}
            @Override public void onProviderEnabled(String p) {}
            @Override public void onProviderDisabled(String p) {}
        };
        try {
            boolean algum = false;
            for (String p : new String[] { LocationManager.NETWORK_PROVIDER, LocationManager.GPS_PROVIDER }) {
                if (lm.isProviderEnabled(p)) { lm.requestLocationUpdates(p, 0, 0, ouvinte[0], Looper.getMainLooper()); algum = true; }
            }
            if (!algum) { fim.run(); return; }
        } catch (Exception e) { fim.run(); return; }
        h.postDelayed(fim, Math.max(2000, esperaMs));
    }
}
