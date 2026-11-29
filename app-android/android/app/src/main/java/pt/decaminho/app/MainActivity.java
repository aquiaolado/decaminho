package pt.decaminho.app;

import android.os.Bundle;
import com.getcapacitor.BridgeActivity;

// A app abre o decaminho.pt (ver capacitor.config.json) e junta-lhe o plugin «DeCaminho»:
// voz nativa que baixa a música em vez de a parar, e a Companhia a acompanhar com o ecrã bloqueado.
public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        registerPlugin(DeCaminhoPlugin.class);
        super.onCreate(savedInstanceState);
    }
}
