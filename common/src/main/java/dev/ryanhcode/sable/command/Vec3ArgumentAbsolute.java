package dev.ryanhcode.sable.command;

import com.google.common.base.Strings;
import com.google.common.collect.Lists;
import com.mojang.brigadier.StringReader;
import com.mojang.brigadier.arguments.ArgumentType;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import com.mojang.brigadier.exceptions.SimpleCommandExceptionType;
import com.mojang.brigadier.suggestion.Suggestions;
import com.mojang.brigadier.suggestion.SuggestionsBuilder;
import net.minecraft.commands.Commands;
import net.minecraft.commands.arguments.SerializableArgument;
import net.minecraft.commands.suggestions.SuggestionContext;
import net.minecraft.network.chat.Component;
import net.minecraft.world.phys.Vec3;

import java.util.Arrays;
import java.util.Collection;
import java.util.List;
import java.util.concurrent.CompletableFuture;
import java.util.function.Predicate;

import static net.minecraft.commands.arguments.coordinates.WorldCoordinate.ERROR_EXPECTED_DOUBLE;

/**
 * Three absolute coordinates. Relative and local prefixes are not accepted.
 */
public class Vec3ArgumentAbsolute implements SerializableArgument.ContextFree<Vec3> {
    public static final Vec3ArgumentAbsolute INSTANCE = new Vec3ArgumentAbsolute();
    public static final SerializableArgument.Type<Vec3ArgumentAbsolute> TYPE = SerializableArgument.singletonType(INSTANCE);
    public static final SimpleCommandExceptionType ERROR_INCOMPLETE =
            new SimpleCommandExceptionType(Component.literal("Expected 3 absolute coordinates"));
    private static final Collection<String> EXAMPLES = Arrays.asList("0 0 0");

    public static ArgumentType<Vec3> vec3() {
        return INSTANCE.toBrigadier();
    }

    @Override
    public SerializableArgument.Type<Vec3ArgumentAbsolute> type() {
        return TYPE;
    }

    @Override
    public Vec3 parse(StringReader stringReader) throws CommandSyntaxException {
        int i = stringReader.getCursor();
        double worldCoordinate = parseDouble(stringReader);
        if (stringReader.canRead() && stringReader.peek() == ' ') {
            stringReader.skip();
            double worldCoordinate2 = parseDouble(stringReader);
            if (stringReader.canRead() && stringReader.peek() == ' ') {
                stringReader.skip();
                double worldCoordinate3 = parseDouble(stringReader);
                return new Vec3(worldCoordinate,worldCoordinate2,worldCoordinate3);
            } else {
                stringReader.setCursor(i);
                throw ERROR_INCOMPLETE.createWithContext(stringReader);
            }
        } else {
            stringReader.setCursor(i);
            throw ERROR_INCOMPLETE.createWithContext(stringReader);
        }
    }
    private double parseDouble(StringReader stringReader) throws CommandSyntaxException
    {
        if (!stringReader.canRead()) {
            throw ERROR_EXPECTED_DOUBLE.createWithContext(stringReader);
        } else {
            int i = stringReader.getCursor();
            double d = stringReader.canRead() && stringReader.peek() != ' ' ? stringReader.readDouble() : (double)0.0F;
            String string = stringReader.getString().substring(i, stringReader.getCursor());
            if (string.isEmpty()) {
                return 0;
            } else {
                return d;
            }
        }
    }

    @Override
    public CompletableFuture<Suggestions> listSuggestions(final CommandContext<? extends SuggestionContext> commandContext, final SuggestionsBuilder suggestionsBuilder) {
        String string = suggestionsBuilder.getRemaining();
        List<String> list = Lists.newArrayList();
        Predicate<String> predicate = Commands.createValidator(this::parse);
        String[] strings = Strings.isNullOrEmpty(string)? new String[0] : string.split(" ");

        for (int i = 3; i > strings.length; i--) {
            StringBuilder s = new StringBuilder();
            for (int j = 0; j < i; j++) {
                s.append(j < strings.length ? strings[j] : "0");
                if(j < i-1)
                    s.append(" ");
            }
            if(!predicate.test(s.toString()) && i == 3)
                break;
            list.add(s.toString());
        }
        return SuggestionContext.suggest(list, suggestionsBuilder);
    }

    @Override
    public Collection<String> getExamples() {
        return EXAMPLES;
    }
}
