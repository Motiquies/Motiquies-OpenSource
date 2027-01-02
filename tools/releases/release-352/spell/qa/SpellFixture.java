package moe.motiquies.spelltest;

import com.mojang.authlib.GameProfile;
import io.redspace.ironsspellbooks.api.events.SpellOnCastEvent;
import io.redspace.ironsspellbooks.api.magic.MagicData;
import io.redspace.ironsspellbooks.api.registry.SpellRegistry;
import io.redspace.ironsspellbooks.api.registry.AttributeRegistry;
import io.redspace.ironsspellbooks.api.spells.ISpellContainer;
import io.redspace.ironsspellbooks.damage.SpellDamageSource;
import io.redspace.ironsspellbooks.entity.spells.blood_needle.BloodNeedle;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.item.ItemStack;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.common.damagesource.DamageContainer;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.huahua.pr.Content.TriggerSpell;
import top.theillusivec4.curios.api.CuriosApi;
import top.theillusivec4.curios.api.type.capability.ICurio;
import top.theillusivec4.curios.common.inventory.CurioStacksHandler;

import java.util.*;
import java.nio.file.Path;
import java.nio.file.Files;
import java.nio.charset.StandardCharsets;

@Mod("motiquies_spell_fixture")
public class SpellFixture {
    private static int step = -12, casts, needles;
    private static FakePlayer one, two, empty;
    private static Zombie target;
    private static final List<Zombie> registered=new ArrayList<>();
    private static BloodNeedle captured;
    private static int fromA, fromB, fromUnknown;
    private static Zombie victim(double x) {
        Zombie v=new Zombie(level);
        v.setPos(x,74,5);
        v.setNoAi(true);v.setNoGravity(true);
        v.setPersistenceRequired();
        if (!level.addFreshEntity(v)||level.getEntity(v.getUUID())!=v)
            throw new IllegalStateException("No actual registered victim");
        registered.add(v);
        return v;
    }
    private static ServerLevel level;
    private static boolean active, init, nested;
    private static final List<String> lines=new ArrayList<>();
    private static String owners="";
    public SpellFixture() {
        if (!"true".equals(System.getProperty("motiquies.offlineSpellLab"))
             || !Files.isRegularFile(Path.of("mq-spell-fixture-only"))) {
            throw new IllegalStateException("Fixture restricted to the dedicated local spell QA profile");
        }
        NeoForge.EVENT_BUS.addListener(SpellFixture::tick);
        NeoForge.EVENT_BUS.addListener(SpellFixture::onCast);
        NeoForge.EVENT_BUS.addListener(SpellFixture::spawn);
    }
    private static FakePlayer actor(String name, boolean equipped) {
        FakePlayer p=new FakePlayer(level,new GameProfile(UUID.nameUUIDFromBytes(("lab/"+name).getBytes(StandardCharsets.UTF_8)),name));
        p.setPos(5.5,74,5.5);
        var inv=CuriosApi.getCuriosInventory(p).orElseThrow();
        var slot=inv.getStacksHandler("spell");
        if(slot.isEmpty() || slot.get().getStacks().getSlots()==0) {
            var all=new LinkedHashMap<>(inv.getCurios());
            all.put("spell",new CurioStacksHandler(inv,"spell",1,true,false,false,ICurio.DropRule.DEFAULT));
            inv.setCurios(all);
            System.out.println("MQ352-LAB created isolated empty spell slot "+name);
        }
        if(equipped) {
            var item = BuiltInRegistries.ITEM.get(ResourceLocation.parse("irons_spellbooks:scroll"));
            var stack = new ItemStack(item);
            ISpellContainer.createScrollContainer(SpellRegistry.ACUPUNCTURE_SPELL.get(), 2, stack);
            inv.setEquippedCurio("spell",0,stack);
            if(TriggerSpell.getPlayerSpells(p).size()!=1)throw new IllegalStateException("Expected one equipped scroll");
            var spell=ISpellContainer.getOrCreate(TriggerSpell.getPlayerSpells(p).getFirst()).getSpellAtIndex(0);
            if (spell.getSpell()!=SpellRegistry.ACUPUNCTURE_SPELL.get() || spell.getLevel()!=2)throw new IllegalStateException("Wrong scroll");
        }
        return p;
    }
    private static void onCast(SpellOnCastEvent e) {
        if(!active||e.getEntity()!=one && e.getEntity()!=two && e.getEntity()!=empty) return;
        casts++;
        owners+=e.getEntity()==one?"A":e.getEntity()==two?"B":"C";
        if(nested && casts<3)hit(one);
    }
    private static void spawn(EntityJoinLevelEvent event) {
        if(active && event.getEntity() instanceof BloodNeedle blood) {
            needles++;
            if(blood.getOwner()==one){fromA++;if(captured==null)captured=blood;}
            else if(blood.getOwner()==two)fromB++;
            else fromUnknown++;
            event.setCanceled(true); // count without leaving any projectile/impact effects in the level
        }
    }
    private static void fire(LivingEntity victim, DamageSource src, float damage) {
        TriggerSpell.OnEntityHurt(new LivingDamageEvent.Post(victim,new DamageContainer(src,damage)));
    }
    private static void hit(FakePlayer p) {fire(target,level.damageSources().playerAttack(p),4);}
    private static void mana(FakePlayer p,float v){MagicData.getPlayerMagicData(p).setMana(v);}
    private static float mana(FakePlayer p){return MagicData.getPlayerMagicData(p).getMana();}
    private static void comparable(FakePlayer p) {
        // 22.78 damage and 130 projectiles correspond to 21.78 spell power for level 2.
        // Match only observable stats, without reading or emulating player equipment.
        p.getAttribute(AttributeRegistry.MAX_MANA).setBaseValue(475);
        p.getAttribute(AttributeRegistry.SPELL_POWER).setBaseValue(21.78);
        mana(p,475);
        float power=SpellRegistry.ACUPUNCTURE_SPELL.get().getSpellPower(2,p);
        System.out.println("MQ352-POWER "+power+" mana "+mana(p));
        if(Math.abs(power-21.78)>0.001 || mana(p)!=475)throw new IllegalStateException("Unmatched visible stats");
    }
    private static String test(int n) {
        switch(n){
            case 0:hit(one);return "clean";
            case 1:fire(target,level.damageSources().inFire(),1);hit(one);return "fire-before-A";
            case 2:hit(one);hit(two);return "A-then-B";
            case 3:hit(one);hit(one);return "double-A";
            case 4:hit(empty);hit(two);return "empty-before-B";
            case 5:mana(one,0);hit(one);hit(two);return "no-mana-A-then-B";
            case 6:fire(target,level.damageSources().playerAttack(one),0);return "zero";
            case 7:fire(two,level.damageSources().playerAttack(one),3);return "pvp";
            case 8:fire(EntityType.COW.create(level),level.damageSources().playerAttack(one),3);return "animal";
            case 9:nested=true;hit(one);nested=false;return "nested";
            case 10:hit(two);hit(one);return "B-then-A";
            case 11:hit(one);return "next-tick";
            case 12:fire(target, SpellDamageSource.source(one,SpellRegistry.ACUPUNCTURE_SPELL.get()),3);return "needle-damage";
            case 13:fire(target,level.damageSources().mobAttack(new Zombie(level)),2);hit(two);return "mob-before-B";
            case 14:hit(empty);return "no-scroll";
            case 15:
                var victim=victim(6.2);
                victim.hurt(level.damageSources().playerAttack(one),4);
                return "vanilla-hurt";
            case 16:
                victim(7.2).hurt(level.damageSources().playerAttack(one),4);
                victim(8.2).hurt(level.damageSources().playerAttack(two),4);
                return "registered-A-then-B";
            case 17:
                victim(7.2).hurt(level.damageSources().playerAttack(empty),4);
                victim(8.2).hurt(level.damageSources().playerAttack(two),4);
                return "registered-empty-then-B";
            case 18:
                victim(7.2).hurt(level.damageSources().playerAttack(one),4);
                victim(8.2).hurt(level.damageSources().playerAttack(one),4);
                return "registered-double-A";
            case 19:
                if(captured==null)throw new IllegalStateException("Cannot replay a missing projectile");
                var source=SpellRegistry.BLOOD_NEEDLES_SPELL.get().getDamageSource(captured,one);
                if(source.getEntity()!=one || source.getDirectEntity()!=captured)
                    throw new IllegalStateException("Wrong owners on projectile");
                victim(8.2).hurt(source,3);
                return "registered-needle-next-tick";
            case 20:
                victim(6.4).hurt(level.damageSources().inFire(),2);
                victim(8.1).hurt(level.damageSources().playerAttack(two),4);
                return "registered-fire-then-B";
            case 21:
                mana(one,0);hit(one);return "no-mana";
            case 22:
                victim(7.2).hurt(level.damageSources().playerAttack(two),4);
                victim(8.2).hurt(level.damageSources().playerAttack(one),4);
                return "registered-B-then-A";
            case 23:
                mana(one,15);hit(one);return "mana-15";
            case 24:
                mana(one,14);hit(one);return "mana-14";
            case 25:
                captured=null;comparable(one);comparable(two);hit(one);return "high-single";
            case 26:
                victim(6.5).hurt(level.damageSources().inFire(),2);
                victim(8.5).hurt(level.damageSources().playerAttack(one),4);
                return "high-fire-then-A";
            case 27:
                victim(6.5).hurt(level.damageSources().playerAttack(one),4);
                victim(8.5).hurt(level.damageSources().playerAttack(two),4);
                return "high-A-then-B";
            case 28:
                victim(6.5).hurt(level.damageSources().playerAttack(one),4);
                victim(8.5).hurt(level.damageSources().playerAttack(one),4);
                return "high-double-A";
            case 29:
                nested=true;hit(one);nested=false;return "high-nested";
            case 30:
                if(captured==null)throw new IllegalStateException("Missing high-power projectile");
                var blood=SpellRegistry.BLOOD_NEEDLES_SPELL.get().getDamageSource(captured,one);
                victim(8.5).hurt(blood,3);
                victim(6.5).hurt(level.damageSources().playerAttack(two),3);
                return "high-needle-then-B";
            case 31:
                victim(7.5).hurt(level.damageSources().playerAttack(two),4);
                victim(8.5).hurt(level.damageSources().playerAttack(one),4);
                return "high-B-then-A";
            case 32:
                mana(one,0);hit(one);hit(two);return "high-no-mana-then-B";
            case 33:
                fire(two,level.damageSources().playerAttack(one),4);
                fire(EntityType.SHEEP.create(level),level.damageSources().playerAttack(one),4);
                return "high-pvp-and-animal";
            case 34:
                var weak=victim(7.5);
                weak.setHealth(1);
                weak.hurt(level.damageSources().playerAttack(one),20);
                return "high-lethal";
            case 35:
                var dead=victim(7.5);
                dead.discard();
                fire(dead,level.damageSources().playerAttack(one),4);
                return "high-already-discarded";
            default:throw new IllegalStateException();
        }
    }
    private static void tick(ServerTickEvent.Post e) {
        if(step>=36||++step<0)return;
        try {
            if(!init) {
                level=e.getServer().overworld();
                level.getChunk(0,0);target=victim(6);
                one=actor("MQ_A",true);two=actor("MQ_B",true);empty=actor("MQ_C",false);
                init=true;
            }
            casts=0;needles=0;fromA=fromB=fromUnknown=0;owners="";mana(one,475);mana(two,475);mana(empty,475);
            active=true;
            String id=test(step);
            active=false;
            String result=String.join("\t",id,Long.toString(level.getGameTime()),Integer.toString(casts),owners,Integer.toString(needles),Float.toString(mana(one)),Float.toString(mana(two)),fromA+","+fromB+","+fromUnknown);
            lines.add(result);
            System.out.println("MQ352-RESULT "+result);
            for(int n=registered.size()-1;n>0;n--)registered.remove(n).discard();
            if(step==35) {
                target.discard();
                Files.write(Path.of("spell-cases.tsv"),lines,StandardCharsets.UTF_8);
                System.out.println("MQ352-FIXTURE-DONE");
                step=36;
            }
        } catch(Throwable ex) {
            step=36;active=false;
            ex.printStackTrace();
            System.out.println("MQ352-FIXTURE-ERROR "+ex);
        }
    }
}
