package islands.photo;
import net.fabricmc.api.ClientModInitializer;
public final class FabricTour implements ClientModInitializer {
    @Override public void onInitializeClient() {
        try { Capture.start(); }
        catch (Exception ex) { throw new IllegalStateException(ex); }
    }
}
