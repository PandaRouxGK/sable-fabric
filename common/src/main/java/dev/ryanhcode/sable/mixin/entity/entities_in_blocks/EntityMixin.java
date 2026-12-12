package dev.ryanhcode.sable.mixin.entity.entities_in_blocks;

import dev.ryanhcode.sable.Sable;
import dev.ryanhcode.sable.api.entity.EntitySubLevelUtil;
import dev.ryanhcode.sable.companion.math.BoundingBox3d;
import dev.ryanhcode.sable.sublevel.SubLevel;
import net.minecraft.CrashReport;
import net.minecraft.CrashReportCategory;
import net.minecraft.CrashReportUtil;
import net.minecraft.ReportedException;
import net.minecraft.core.BlockPos;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.InsideBlockEffectApplier;
import java.util.List;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyVariable;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.joml.Quaterniondc;
import org.joml.Vector3d;
import net.minecraft.world.phys.Vec3;

@Mixin(Entity.class)
public abstract class EntityMixin {

    @Shadow
    public abstract boolean isAlive();

    @Shadow
    public abstract AABB getBoundingBox();

    @Shadow
    private Level level;

    @Shadow
    public abstract boolean isAffectedByBlocks();

    @Shadow
    protected abstract void onInsideBlock(BlockState blockState, java.util.function.BooleanSupplier centerInsideBlock);

    /** Creative flight follows the sub-level orientation the player stands on. */
    @ModifyVariable(method = "moveRelative(FLnet/minecraft/world/phys/Vec3;)V", at = @At("HEAD"), argsOnly = true)
    private Vec3 sable$rotateFlightInput(final Vec3 input) {
        final Entity self = (Entity) (Object) this;
        if (!(self instanceof final LocalPlayer player) || !player.getAbilities().flying) {
            return input;
        }
        final Quaterniondc orientation = EntitySubLevelUtil.getCustomEntityOrientation(self, 1.0f);
        if (orientation == null) {
            return input;
        }
        final Vector3d dir = orientation.transform(new Vector3d(input.x, input.y, input.z));
        return new Vec3(dir.x, dir.y, dir.z);
    }

    @Inject(method = "checkInsideBlocks(Ljava/util/List;Lnet/minecraft/world/entity/InsideBlockEffectApplier$StepBasedCollector;)V", at = @At("TAIL"))
    protected void checkInsideBlocks(final List<?> movements, final InsideBlockEffectApplier.StepBasedCollector effects, final CallbackInfo ci) {
        if (!this.isAffectedByBlocks()) return;
        effects.advanceStep(Integer.MAX_VALUE);
        final AABB bounds = this.getBoundingBox();

        final BoundingBox3d localBounds = new BoundingBox3d(bounds);
        for (final SubLevel intersecting : Sable.HELPER.getAllIntersecting(this.level, new BoundingBox3d(bounds))) {
            localBounds.set(bounds);
            localBounds.transformInverse(intersecting.logicalPose(), localBounds);
            final BlockPos minPos = BlockPos.containing(localBounds.minX + 1.0E-7, localBounds.minY + 1.0E-7, localBounds.minZ + 1.0E-7);
            final BlockPos maxPos = BlockPos.containing(localBounds.maxX - 1.0E-7, localBounds.maxY - 1.0E-7, localBounds.maxZ - 1.0E-7);

            if (this.level.hasChunksAt(minPos, maxPos)) {
                final BlockPos.MutableBlockPos mutableBlockPos = new BlockPos.MutableBlockPos();

                for (int i = minPos.getX(); i <= maxPos.getX(); i++) {
                    for (int j = minPos.getY(); j <= maxPos.getY(); j++) {
                        for (int k = minPos.getZ(); k <= maxPos.getZ(); k++) {
                            if (!this.isAlive()) {
                                return;
                            }

                            mutableBlockPos.set(i, j, k);
                            final BlockState blockState = this.level.getBlockState(mutableBlockPos);

                            try {
                                blockState.entityInside(this.level, mutableBlockPos, (Entity) (Object) this, effects, true);
                                this.onInsideBlock(blockState, () -> true);
                            } catch (final Throwable var12) {
                                final CrashReport crashReport = CrashReport.forThrowable(var12, "Colliding entity with block");
                                final CrashReportCategory crashReportCategory = crashReport.addCategory("Block being collided with");
                                CrashReportUtil.populateBlockDetails(crashReportCategory, this.level, mutableBlockPos, blockState);
                                throw new ReportedException(crashReport);
                            }
                        }
                    }
                }
            }
        }
    }
}
