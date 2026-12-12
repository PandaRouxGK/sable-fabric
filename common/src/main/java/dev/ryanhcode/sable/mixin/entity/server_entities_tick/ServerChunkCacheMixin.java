package dev.ryanhcode.sable.mixin.entity.server_entities_tick;

import dev.ryanhcode.sable.api.sublevel.SubLevelContainer;
import net.minecraft.server.level.ServerChunkCache;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Sub-level plot chunks are not inside the entity ticking distance of any player, but they must
 * keep ticking so that the sub-level keeps moving.
 */
@Mixin(ServerChunkCache.class)
public class ServerChunkCacheMixin {

    @Shadow
    @Final
    private ServerLevel level;

    @Inject(method = "isPositionTicking", at = @At("HEAD"), cancellable = true)
    private void sable$tickPlotChunks(final long chunkKey, final CallbackInfoReturnable<Boolean> cir) {
        final SubLevelContainer container = SubLevelContainer.getContainer(this.level);

        if (container != null && container.getChunkHolder(ChunkPos.unpack(chunkKey)) != null) {
            cir.setReturnValue(true);
        }
    }
}
