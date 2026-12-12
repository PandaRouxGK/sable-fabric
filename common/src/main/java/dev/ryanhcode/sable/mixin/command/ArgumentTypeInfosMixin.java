package dev.ryanhcode.sable.mixin.command;

import dev.ryanhcode.sable.Sable;
import dev.ryanhcode.sable.api.command.SubLevelArgumentType;
import dev.ryanhcode.sable.command.Vec3ArgumentAbsolute;
import net.minecraft.commands.arguments.SerializableArgument;
import net.minecraft.commands.arguments.SerializableArgumentTypes;
import net.minecraft.core.Registry;
import net.minecraft.core.WritableRegistry;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(SerializableArgumentTypes.class)
public abstract class ArgumentTypeInfosMixin {

    @Inject(method = "bootstrap", at = @At("TAIL"))
    private static void sable$bootstrap(final WritableRegistry<SerializableArgument.Type<?>> registry, final CallbackInfo ci) {
        Registry.register(registry, Sable.MOD_ID + ":sub_level", SubLevelArgumentType.TYPE);
        Registry.register(registry, Sable.MOD_ID + ":vec3_absolute", Vec3ArgumentAbsolute.TYPE);
    }
}
