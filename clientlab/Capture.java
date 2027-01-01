import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import java.io.PrintWriter;
import com.google.gson.Gson;
import net.minecraft.client.*;
import net.minecraft.client.main.Main;
import net.minecraft.world.entity.projectile.FireworkRocketEntity;

/** Single-player photo tour. Only interacts with a throwaway save; all game calls
 * are posted to the vanilla client queue. All images come from the F2 target. */
public final class Capture {
    static final class Shot {
        String name;
        double[] pos;
        int fov = 70;
        double wait = 3;
        String[] commands = {};
        double after = 0;
        int burst = 1;
        double interval = .5;
    }
    static Shot[] plan;
    static int index = 0, burst = 0;
    static long lastLog, lastStep, stableSince, afterCommands, lastSample;
    static PrintWriter metrics;
    static boolean issued, started, configured;
    static volatile boolean pending, finished;
    static int lastChunks;
    static String previousScreen = "";
    static void msg(String s) { System.out.println("CAM: " + s); }
    static void shutdown(Minecraft mc, boolean success) {
        if (finished) return;
        finished = true;
        metrics.close();
        msg(success ? "DONE" : "FAILED");
        mc.stop();  // Minecraft's normal integrated-server save + client shutdown.
    }
    static void sample(Minecraft mc, Shot shot, long now, int chunks, boolean ready) {
        if (now-lastSample<500) return;
        lastSample=now;
        var server=mc.getSingleplayerServer();
        int rocketCount=0, entityCount=0;
        for (var e : mc.level.entitiesForRendering()) {
            ++entityCount;
            if (e instanceof FireworkRocketEntity) ++rocketCount;
        }
        metrics.printf(Locale.ROOT,"%s,%d,%d,%d,%.3f,%d,%b,%d,%d,%s,%b%n",
                shot.name, now-lastStep, server.getTickCount(), mc.getFps(), server.getAverageTickTimeNanos()/1.e6,
                chunks, ready, entityCount, rocketCount, mc.particleEngine.countParticles(), afterCommands!=0);
        metrics.flush();
    }
    static void update(Minecraft mc) {
        if (finished || pending || mc.gui == null) return;
        if (!configured && mc.options != null) {
            mc.options.renderDistance().set(Integer.getInteger("tour.distance",18));
            mc.options.simulationDistance().set(Integer.getInteger("tour.simulation",8));
            mc.options.entityDistanceScaling().set(Double.parseDouble(System.getProperty("tour.entities","1")));
            mc.options.cloudStatus().set(CloudStatus.OFF);
            mc.options.inactivityFpsLimit().set(InactivityFpsLimit.MINIMIZED);
            configured = true;
        }
        long now = System.currentTimeMillis();
        String screen = mc.gui.screen() == null ? "game" : mc.gui.screen().getClass().getSimpleName();
        if (!screen.equals(previousScreen)) { msg("screen " + screen); previousScreen = screen; }
        if (mc.player == null || mc.level == null || mc.gui.overlay() != null || mc.gui.screen() != null) return;
        if (index >= plan.length) { shutdown(mc,true); return; }
        if (!mc.gui.hud.isHidden()) mc.gui.hud.toggle();
        var p = mc.player;
        var cam = mc.gameRenderer.mainCamera();
        Shot shot = plan[index];
        if (!started) {
            msg("loaded at player=" + p.position() + " yaw=" + p.getYRot() + " pitch=" + p.getXRot()
                + " rd=" + mc.options.getEffectiveRenderDistance() + " gamma=" + mc.options.gamma().get());
            msg("sim=" + mc.options.simulationDistance().get() + " entities=" + mc.options.entityDistanceScaling().get() + " clouds=" + mc.options.cloudStatus().get());
            started = true;
        }
        int chunks = mc.level.getChunkSource().getLoadedChunksCount();
        if (!issued) {
            msg("set " + shot.name);
            mc.options.fov().set(shot.fov);
            if (shot.pos != null) {
                var cn = mc.getConnection();
                if (!p.isSpectator()) cn.sendCommand("gamemode spectator @s");
                StringJoiner pos = new StringJoiner(" ");
                for (double v : shot.pos) pos.add(Double.toString(v));
                cn.sendCommand("tp @s " + pos);
            }
            afterCommands = 0;
            lastStep = stableSince = now;
            lastChunks = 0;
            issued = true;
            return;
        }
        if (chunks != lastChunks) { lastChunks = chunks; stableSince = now; }
        boolean ready = mc.levelRenderer.hasRenderedAllSections();
        sample(mc,shot,now,chunks,ready);
        if (now-lastLog > 3000) {
            msg("chunks=" + chunks + " rendered=" + ready + " fps=" + mc.getFps() + " player=" + p.position());
            lastLog=now;
        }
        if (afterCommands == 0) {
            if (now - lastStep < shot.wait*1000) return;
            if (now - lastStep < 42000 && (now - stableSince < 1100 || !ready)) return;
            if (shot.pos != null && p.position().distanceToSqr(shot.pos[0],shot.pos[1],shot.pos[2]) > .02) {
                msg("position mismatch " + p.position());
                shutdown(mc,false);
                return;
            }
            for (var cmd : shot.commands) {
                msg(cmd);
                mc.getConnection().sendCommand(cmd);
            }
            afterCommands = now;
        }
        if (now - afterCommands < (shot.after + burst * shot.interval)*1000) return;
        String name = shot.name + (shot.burst == 1 ? "" : String.format("_%02d",burst+1)) + ".png";
        var server = mc.getSingleplayerServer();
        var target=mc.gameRenderer.mainRenderTarget();
        msg("capture " + name + " camera=" + cam.position() + " yaw=" + cam.yRot() + " pitch=" + cam.xRot()
            + " player=" + p.position() + " fov=" + mc.options.fov().get()
            + " ticks=" + server.getTickCount() + " avg_mspt=" + (server.getAverageTickTimeNanos()/1.e6)
            + " chunks=" + chunks + " rendered=" + ready + " fps=" + mc.getFps() + " size=" + target.width+"x"+target.height);
        pending = true;
        if (++burst >= shot.burst) {
            ++index; burst = 0; issued = false;
        }
        Screenshot.grab(mc.gameDirectory, name, target, 1, status -> {
            msg("write " + status.getString());
            pending = false;
        });
    }
    public static void start() throws Exception {
        plan = new Gson().fromJson(Files.readString(Path.of("cameras.json")),Shot[].class);
        metrics = new PrintWriter(Files.newBufferedWriter(Path.of("metrics.csv")));
        metrics.println("camera,elapsed_ms,server_tick,fps,rolling_mspt,loaded_chunks,all_sections,entities,rockets,particles,after_wait");
        Thread.ofPlatform().daemon(true).name("Photo director").start(() -> {
            try {
                while (!finished) {
                    Thread.sleep(50);
                    var mc = Minecraft.getInstance();
                    if (mc != null && mc.isRunning() && mc.gui != null) {
                        mc.submit(() -> {
                            try { update(mc); }
                            catch (Throwable err) { err.printStackTrace(); shutdown(mc,false); }
                        }).get(90,TimeUnit.SECONDS);
                    }
                }
            } catch (Throwable err) { err.printStackTrace(); }
        });
    }
    public static void main(String[] args) throws Exception { start(); Main.main(args);
    }
}


