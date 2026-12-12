package dev.ryanhcode.sable.render;

import dev.ryanhcode.sable.Sable;
import net.minecraft.resources.Identifier;

import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Logs one line per shader pre-processor that really injects code, once per shader source.
 * This shows which pre-processors are alive at runtime, without one line per compile.
 */
public final class SableShaderInjectionLog {

    private static final Set<String> LOGGED = ConcurrentHashMap.newKeySet();

    private SableShaderInjectionLog() {
    }

    public static void logOnce(final String processor, final Identifier source) {
        if (LOGGED.add(processor + "|" + source)) {
            Sable.LOGGER.info("[shader] {} injected into {}", processor, source);
        }
    }
}
