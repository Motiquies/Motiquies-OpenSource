package org.motiquies.motion.mixin;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import org.motiquies.motion.ItemRuleMemo;
import org.motiquies.motion.Options;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

@Mixin(targets = "punchy.config.PunchyConfig", remap = false)
abstract class ItemRuleMixin {
    // Keep TaCZ virtual keys and the original blacklist iteration on every lookup.
    @WrapOperation(method = "findBlacklistMatch",
        at = @At(value = "INVOKE", target = "Lpunchy/config/PunchyConfig;matchesBlacklistEntry(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)Z"),
        require = 0)
    private static boolean motiquies$reuse(String a, String b, String c, Operation<Boolean> call) {
        if (!Options.rules) return call.call(a, b, c);
        int k = ItemRuleMemo.slot(a, b, c);
        if (k == ItemRuleMemo.MISS) return call.call(a, b, c);
        ItemRuleMemo memo = ItemRuleMemo.current();
        int cached = memo.lookup(k, a, b, c);
        if (cached != ItemRuleMemo.MISS) {
            if (Options.MEASURE) Options.ruleHits++;
            return cached != 0;
        }
        boolean value = call.call(a, b, c);
        memo.remember(k, a, b, c, value);
        if (Options.MEASURE) Options.ruleMisses++;
        return value;
    }
}
