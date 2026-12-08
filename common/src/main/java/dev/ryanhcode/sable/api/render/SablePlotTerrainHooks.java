package dev.ryanhcode.sable.api.render;

import dev.ryanhcode.sable.Sable;
import dev.ryanhcode.sable.sublevel.render.vanilla.PlotSectionMesh;
import net.minecraft.client.Camera;
import net.minecraft.client.multiplayer.ClientLevel;
import org.jetbrains.annotations.ApiStatus;

import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;

/**
 * Extension point for adding plot terrain to a view besides the sub-levels of that view's level.
 * <p>
 * Every view (the main view, a portal view or a nested view) extracts the sub-levels of its own
 * level and turns them into {@link PlotSectionMesh.Snapshot}s. A snapshot is a section mesh in plot
 * coordinates plus the camera-relative position and orientation it must be drawn with, so a
 * sub-level of another dimension can be drawn in this view by adding snapshots transformed through
 * the portal that leads into it. Immersive Portals uses this to render a sub-level that straddles a
 * portal: the part that went through is drawn in the view of the destination dimension, and the
 * view's own clipping cuts it at the portal plane.
 */
@ApiStatus.Experimental
public final class SablePlotTerrainHooks {

    @FunctionalInterface
    public interface Hook {
        /**
         * @param viewLevel   the level of the view being extracted
         * @param camera      the camera of that view
         * @param partialTick the partial tick of the view
         * @param terrain     the snapshots of this view (mutable); add the ones to draw
         */
        void addPlotTerrain(ClientLevel viewLevel, Camera camera, float partialTick,
                            List<PlotSectionMesh.Snapshot> terrain);
    }

    private static final List<Hook> HOOKS = new CopyOnWriteArrayList<>();

    private SablePlotTerrainHooks() {
    }

    public static void register(final Hook hook) {
        HOOKS.add(hook);
    }

    @ApiStatus.Internal
    public static void collect(final ClientLevel viewLevel, final Camera camera, final float partialTick,
                               final List<PlotSectionMesh.Snapshot> terrain) {
        for (final Hook hook : HOOKS) {
            try {
                hook.addPlotTerrain(viewLevel, camera, partialTick, terrain);
            } catch (final Throwable e) {
                Sable.LOGGER.error("Plot terrain projection hook failed", e);
            }
        }
    }
}
