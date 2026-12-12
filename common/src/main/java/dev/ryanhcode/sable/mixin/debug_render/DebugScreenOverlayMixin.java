package dev.ryanhcode.sable.mixin.debug_render;

import com.llamalad7.mixinextras.sugar.Local;
import dev.ryanhcode.sable.api.sublevel.ClientSubLevelContainer;
import dev.ryanhcode.sable.api.sublevel.SubLevelContainer;
import dev.ryanhcode.sable.sublevel.render.dispatcher.SubLevelRenderDispatcher;
import net.minecraft.ChatFormatting;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.components.debug.DebugGroupContents;
import net.minecraft.client.gui.components.DebugScreenOverlay;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(DebugScreenOverlay.class)
public abstract class DebugScreenOverlayMixin {

    /** 26.4 builds the debug lines into group contents before the columns render. */
    @Inject(method = "extractRenderState", at = @At(value = "INVOKE",
            target = "Lnet/minecraft/client/gui/components/debug/DebugColumn;newFrame()V"))
    private void sable$addDebugInfo(final GuiGraphicsExtractor graphics, final CallbackInfo ci,
                                    @Local(ordinal = 1) final DebugGroupContents rightContents) {
        final SubLevelContainer container = SubLevelContainer.getContainer(Minecraft.getInstance().level);
        rightContents.lines().add("");
        rightContents.lines().add(ChatFormatting.UNDERLINE + "Sable");
        if (container instanceof final ClientSubLevelContainer clientContainer) {
            clientContainer.addDebugInfo(rightContents.lines()::add);
        }
        SubLevelRenderDispatcher.get().addDebugInfo(rightContents.lines()::add);
    }
}
