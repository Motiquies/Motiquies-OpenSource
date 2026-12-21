package moe.yuchan.motiquies.wilderness.mixin;

import com.juanmuscaria.backport.data.BackportedKeys;
import com.juanmuscaria.backport.world.entity.animal.BackportedCowSoundVariantHolder;
import com.juanmuscaria.backport.world.entity.animal.BackportedCowVariantHolder;
import com.juanmuscaria.backport.world.entity.variant.VariantUtils;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.Tag;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.animal.Animal;
import net.minecraft.world.entity.animal.Cow;
import net.minecraft.world.level.Level;
import org.spongepowered.asm.mixin.Mixin;

@Mixin(value = Cow.class, priority = 900)
abstract class CowVariantPersistence extends Animal {
    private static final String SOUND_VARIANT = "sound_variant";

    protected CowVariantPersistence(EntityType<? extends Animal> type, Level level) {
        super(type, level);
    }

    // Content Backport 1.5's optional injectors target these inherited methods on Cow.
    // Supply the missing overrides and share the existing mod's keys and codec conventions.
    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        if (this instanceof BackportedCowVariantHolder cow) {
            VariantUtils.writeVariant(tag, cow.content_backport$getVariant());
        }
        if (this instanceof BackportedCowSoundVariantHolder cow) {
            var sound = cow.content_backport$getSoundVariant();
            if (sound != null) {
                sound.unwrapKey().ifPresent(key -> tag.putString(SOUND_VARIANT, key.location().toString()));
            }
        }
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        if (this instanceof BackportedCowVariantHolder cow) {
            VariantUtils.readVariant(tag, registryAccess(), BackportedKeys.COW_VARIANT)
                    .ifPresent(cow::content_backport$setVariant);
        }
        if (this instanceof BackportedCowSoundVariantHolder cow && tag.contains(SOUND_VARIANT, Tag.TAG_STRING)) {
            ResourceLocation sound = ResourceLocation.tryParse(tag.getString(SOUND_VARIANT));
            if (sound != null) {
                registryAccess().registryOrThrow(BackportedKeys.COW_SOUND_VARIANT)
                        .getHolder(ResourceKey.create(BackportedKeys.COW_SOUND_VARIANT, sound))
                        .ifPresent(cow::content_backport$setSoundVariant);
            }
        }
    }
}
