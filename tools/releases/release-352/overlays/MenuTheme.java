package org.motiquies.menus;

import java.util.Map;
import java.util.Collections;
import java.util.Set;
import java.util.WeakHashMap;
import java.lang.ref.WeakReference;
import java.nio.file.Files;
import java.io.IOException;
import com.mojang.logging.LogUtils;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractButton;
import net.minecraft.client.gui.components.AbstractWidget;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.PlainTextButton;
import net.minecraft.client.gui.components.SpriteIconButton;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.screens.AccessibilityOnboardingScreen;
import net.minecraft.client.gui.screens.DisconnectedScreen;
import net.minecraft.client.gui.screens.ConfirmLinkScreen;
import net.minecraft.client.gui.screens.ConfirmScreen;
import net.minecraft.client.gui.screens.DirectJoinServerScreen;
import net.minecraft.client.gui.screens.EditServerScreen;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.client.gui.screens.multiplayer.JoinMultiplayerScreen;
import net.minecraft.client.gui.screens.multiplayer.SafetyScreen;
import net.minecraft.client.gui.screens.multiplayer.ServerSelectionList;
import net.minecraft.client.gui.screens.options.OptionsScreen;
import net.minecraft.client.gui.screens.options.OptionsSubScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.contents.TranslatableContents;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.loading.FMLPaths;
import net.neoforged.neoforge.client.event.ScreenEvent;
import net.neoforged.neoforge.common.NeoForge;
import org.motiquies.menus.mixin.DisconnectedScreenAccess;
import org.motiquies.menus.mixin.WidgetAlphaAccess;
import org.lwjgl.glfw.GLFW;

@Mod(value = "motiquies_menus", dist = Dist.CLIENT)
public final class MenuTheme {
    private static final String SITE = "https://motiquies.yuchan.moe/";
    private static final String KEY_PREFIX = "screen.motiquies_menus.";
    private static final String LINK_PREFIX = KEY_PREFIX + "link.";
    private static WebsiteScene.Skin SKIN = initialDark()
        ? WebsiteScene.DARK : WebsiteScene.LIGHT;
    private static final boolean REDUCED = Boolean.getBoolean("motiquies.menus.reducedMotion");
    private static final Map<Screen, MenuMotion> MOTION = new WeakHashMap<>();
    private static final Map<TitleScreen, Map<AbstractWidget, WidgetOrigin>> TITLE_WIDGETS = new WeakHashMap<>();
    private static final Set<Screen> THEMED_DIALOGS = Collections.newSetFromMap(new WeakHashMap<>());
    private static final MenuMotion LOADING_MOTION = new MenuMotion(0);
    private static Button migrationAction;
    private static WeakReference<Screen> defaultPaperScreen = new WeakReference<>(null);
    private static int widgetDrawDepth;

    public MenuTheme() {
        NeoForge.EVENT_BUS.addListener(MenuTheme::verifyStart);
        NeoForge.EVENT_BUS.addListener(EventPriority.LOWEST, MenuTheme::initialize);
        NeoForge.EVENT_BUS.addListener(MenuTheme::pointerPressed);
        NeoForge.EVENT_BUS.addListener(MenuTheme::replaceBindingNotice);
        NeoForge.EVENT_BUS.addListener(EventPriority.LOWEST, MenuTheme::rememberThemedDialog);
    }
    private static int rendered;
    private static void verifyStart(net.neoforged.neoforge.client.event.RenderFrameEvent.Post event){
        if(rendered>=45)return;
        var mc=Minecraft.getInstance();
        if(!(mc.screen instanceof TitleScreen)||mc.getOverlay()!=null||!mc.isGameLoadFinished()){
            rendered=0;return;
        }
        if (++rendered == 1) {
            repairKeyConflict(mc.options);
        }
        if (rendered != 45) return;
        NostalgiaInstall.schedule(FMLPaths.GAMEDIR.get());
        UpdaterBootstrapMigration.schedule(FMLPaths.GAMEDIR.get());
        var d=FMLPaths.GAMEDIR.get().resolve(".motiquies-update");
        try {
            var ml=net.neoforged.fml.ModList.get();
            if (UpdateConfirmation.confirm(d, id -> ml.getModContainerById(id)
                    .map(c -> c.getModInfo().getVersion().toString()).orElse(""))) {
                LogUtils.getLogger().info("Motiquies {} confirmed after 45 title frames", PackUpdate.LOCAL);
                ClientControls.apply(mc.options, FMLPaths.GAMEDIR.get());
            } else if (Files.notExists(d.resolve("pending"), java.nio.file.LinkOption.NOFOLLOW_LINKS)) {
                ClientControls.apply(mc.options, FMLPaths.GAMEDIR.get());
            }
        }catch(Exception ex){LogUtils.getLogger().warn("Unable to confirm Motiquies update",ex);}
    }

    public static boolean androidLoader() { return ClientPlatform.ANDROID; }

    // Only change an actual, unmodified F8 collision. Keep all other assignments.
    public static void repairKeyConflict(net.minecraft.client.Options options) {
        net.minecraft.client.KeyMapping punchy = null;
        boolean mineAstr = false;
        for (var key : options.keyMappings) {
            if (!"key.keyboard.f8".equals(key.saveString())) continue;
            if ("key.mineastr.open_config".equals(key.getName())) mineAstr = true;
            if ("key.punchy.open_main_menu".equals(key.getName())) punchy = key;
        }
        if (mineAstr && punchy != null) {
            punchy.setKey(com.mojang.blaze3d.platform.InputConstants.UNKNOWN);
            net.minecraft.client.KeyMapping.resetMapping();
            options.save();
        }
    }

    public static boolean active(Screen screen) {
        return screen instanceof JoinMultiplayerScreen || screen instanceof BindingScreen || screen instanceof UpdateScreen || screen instanceof SeedScreen
            || screen instanceof TitleScreen && !Minecraft.getInstance().isDemo();
    }

    public static boolean themed(Screen screen) {
        return screen != null && (active(screen) || screen instanceof AccessibilityOnboardingScreen || screen instanceof SafetyScreen
            || screen instanceof OptionsScreen || screen instanceof OptionsSubScreen
            || screen instanceof EditServerScreen || screen instanceof DirectJoinServerScreen
            || screen.getClass().getName().equals("org.motiquies.client.MigrationScreen")
            || screen.getClass().getName().equals("org.motiquies.client.ConflictScreen")
            || THEMED_DIALOGS.contains(screen));
    }

    public static boolean usesWebsiteControls() {
        Screen screen = Minecraft.getInstance().screen;
        return themed(screen) || screen instanceof VoiceSurface;
    }

    private static void rememberThemedDialog(ScreenEvent.Opening event) {
        if (themed(event.getCurrentScreen()) && event.getNewScreen() instanceof ConfirmScreen dialog) {
            THEMED_DIALOGS.add(dialog);
        }
    }

    private static boolean initialDark() {
        String override = System.getProperty("motiquies.menus.dark");
        if (override != null) return Boolean.parseBoolean(override);
        var file = FMLPaths.CONFIGDIR.get().resolve("motiquies-menu-theme.txt");
        try {
            return Files.isRegularFile(file) && "dark".equals(Files.readString(file).strip());
        } catch (IOException exception) {
            LogUtils.getLogger().warn("Could not read Motiquies menu theme preference", exception);
            return false;
        }
    }

    private static void switchTheme(Button button) {
        SKIN = SKIN == WebsiteScene.LIGHT ? WebsiteScene.DARK : WebsiteScene.LIGHT;
        button.setMessage(themeName());
        button.setTooltip(Tooltip.create(themeName()));
        try {
            Files.writeString(FMLPaths.CONFIGDIR.get().resolve("motiquies-menu-theme.txt"),
                SKIN == WebsiteScene.DARK ? "dark\n" : "light\n");
        } catch (IOException exception) {
            LogUtils.getLogger().warn("Could not save Motiquies menu theme preference", exception);
        }
    }

    private static Component themeName() {
        return Component.translatable(KEY_PREFIX + (SKIN == WebsiteScene.LIGHT ? "theme.dark" : "theme.light"));
    }

    private static void replaceBindingNotice(ScreenEvent.Opening event) {
        if (!(event.getNewScreen() instanceof DisconnectedScreen screen)) return;
        var access = (DisconnectedScreenAccess) screen;
        if (access.motiquies$details().bugReportLink().isPresent() || access.motiquies$details().report().isPresent()) return;
        BindingRequest.from(access.motiquies$details().reason(), Minecraft.getInstance().getUser().getName())
            .ifPresent(binding -> event.setNewScreen(new BindingScreen(access.motiquies$parent(), binding)));
    }

    static Button helpButton(Screen screen, int x, int y, int width) {
        var button = new WebsiteAction(Component.translatable(LINK_PREFIX + "help"),
            ConfirmLinkScreen.confirmLink(screen, SITE + "server-help.html"));
        button.setRectangle(width, 18, x, y);
        return button;
    }

    private static final Set<Screen> CHECKED = Collections.newSetFromMap(new WeakHashMap<>());
    private static void checkDisconnect(Screen screen) {
        boolean mismatch=screen instanceof net.neoforged.neoforge.client.gui.ModMismatchDisconnectedScreen;
        if(screen instanceof DisconnectedScreen){
            var details=((DisconnectedScreenAccess)screen).motiquies$details();
            if(details.bugReportLink().isPresent() || details.report().isPresent()) return;
            mismatch=PackUpdate.mismatch(details.reason().getString());
        }
        if(!mismatch || !CHECKED.add(screen))return;
        var game=Minecraft.getInstance();
        PackUpdate.check(true).thenAccept(v->{
            if(!v.isEmpty())game.tell(()->{
                if(game.screen==screen)game.setScreen(new UpdateScreen(screen,v,true));
            });
        });
    }
    private static void offerUpdate(ScreenEvent.Init.Post event,TitleScreen title){
        if(!UpdatePreference.enabled(FMLPaths.GAMEDIR.get()))return;
        var game=Minecraft.getInstance();
        var issue=UpdateScreen.issue();
        var check=PackUpdate.check(false);
        var badge=Button.builder(issue.isEmpty()?UpdateScreen.text("badge"):UpdateScreen.warning(),b->{
            String version=check.getNow("");
            if(!issue.isEmpty()||!version.isEmpty())game.setScreen(new UpdateScreen(title,version,false));
        }).bounds(title.width-MenuPlacement.gutter(title.width)-110,
            (MenuPlacement.titleBannerHeight(title.width)-19)/2,82,19).build();
        badge.visible=!issue.isEmpty();
        event.addListener(badge);
        check.thenAccept(v->{if(issue.isEmpty()&&!v.isEmpty())game.tell(()->{
            if(game.screen==title){badge.visible=true;badge.setTooltip(Tooltip.create(Component.literal("Motiquies "+v)));}
        });});
    }
    private static void initialize(ScreenEvent.Init.Post event) {
        Screen screen = event.getScreen();
        checkDisconnect(screen);
        if (!themed(screen)) return;
        if (screen instanceof OptionsScreen options && Minecraft.getInstance().level == null) addMigrationOption(event, options);
        if (screen instanceof TitleScreen title && active(title)) {
            layoutTitle(event, title);
            offerUpdate(event,title);
        } else if (screen instanceof JoinMultiplayerScreen multiplayer) {
            layoutMultiplayer(event, multiplayer);
        }
        Button toggle = themeButtonIfMissing(screen);
        if (toggle != null) event.addListener(toggle);
    }

    public static Button themeButtonIfMissing(Screen screen) {
        if (!themed(screen)) return null;
        for (var child : screen.children()) {
            if (child instanceof ThemeButton existing) {
                placeThemeButton(screen, existing);
                return null;
            }
        }
        var toggle = new ThemeButton();
        placeThemeButton(screen, toggle);
        toggle.setTabOrderGroup(7);
        return toggle;
    }

    private static void placeThemeButton(Screen screen, Button toggle) {
        int height = 19;
        toggle.setRectangle(22, height, screen.width - MenuPlacement.gutter(screen.width) - 22,
            (MenuPlacement.titleBannerHeight(screen.width) - height) / 2);
    }

    private static void layoutTitle(ScreenEvent.Init.Post event, TitleScreen title) {
        TITLE_WIDGETS.put(title, new WeakHashMap<>());
        int left = MenuPlacement.actionsLeft(title.width);
        int available = MenuPlacement.actionsWidth(title.width);
        int gap = MenuPlacement.ACTION_GAP;
        int half = (available - gap) / 2;
        int utility = (available - 48 - gap) / 2;
        int height = MenuPlacement.actionHeight(title.height);
        Button oldMigration = null;
        AbstractWidget realms = null;
        for (var listener : event.getListenersList()) {
            if (!(listener instanceof AbstractWidget widget)) continue;
            if (widget instanceof Button button && "Motiquies 数据迁移".equals(button.getMessage().getString().strip())) {
                oldMigration = button;
                continue;
            }
            widget.setTabOrderGroup(8);
            switch (key(widget)) {
                case "menu.multiplayer" -> {
                    widget.setMessage(Component.translatable(KEY_PREFIX + "join"));
                    placeTitle(title, widget, left, half, 0, height, 1);
                }
                case "menu.singleplayer" -> placeTitle(title, widget, left + half + gap, available - half - gap, 0, height, 2);
                case "menu.online" -> realms = widget;
                case "fml.menu.mods" -> placeTitle(title, widget, left, available, 1, height, 3);
                case "options.language" -> placeTitle(title, widget, left, 20, 2, height, 5);
                case "menu.options" -> placeTitle(title, widget, left + 24, utility, 2, height, 5);
                case "menu.quit" -> placeTitle(title, widget, left + 24 + utility + gap, utility, 2, height, 5);
                case "options.accessibility" -> placeTitle(title, widget, left + available - 20, 20, 2, height, 5);
                case "title.credits" -> widget.setTabOrderGroup(9);
                default -> {
                }
            }
        }
        if (oldMigration != null) {
            event.removeListener(oldMigration);
            migrationAction = oldMigration;
        }
        if (realms != null) event.removeListener(realms);
        if (!ClientPlatform.ANDROID) {
            addWebsiteLink(event, title, "download", "server-download.html", 0);
            addWebsiteLink(event, title, "thanks", "server-thanks.html", 1);
            addWebsiteLink(event, title, "join", "server-join.html", 2);
        }
    }

    private static void addMigrationOption(ScreenEvent.Init.Post event, OptionsScreen screen) {
        Button original = migrationAction;
        for (var listener : event.getListenersList()) {
            if (listener instanceof Button done && "gui.done".equals(key(done))) {
                int total=Math.min(310,screen.width-10);
                int left=(screen.width-total)/2,top=done.getY(),height=done.getHeight();
                int width=(total-10)/3;
                if(original!=null){
                    event.addListener(Button.builder(Component.translatable(KEY_PREFIX+"migration"),
                        ignored->original.onPress()).bounds(left,top,width,height).build());
                    left+=width+5;
                }else left+=width/2;
                var game=FMLPaths.GAMEDIR.get();
                var toggle=Button.builder(updateLabel(),button->{
                    try{
                        UpdatePreference.save(game,!UpdatePreference.enabled(game));
                        button.setMessage(updateLabel());
                        button.setTooltip(Tooltip.create(Component.translatable(KEY_PREFIX+"auto_tip")));
                    }catch(java.io.IOException|SecurityException ex){
                        button.setMessage(Component.translatable(KEY_PREFIX+"auto_error"));
                        button.setTooltip(Tooltip.create(updateLabel()));
                    }
                }).bounds(left,top,width,height).build();
                toggle.setTooltip(Tooltip.create(Component.translatable(KEY_PREFIX+"auto_tip")));
                event.addListener(toggle);
                int py=top-height-4;
                int prev=0;
                for(var child:screen.children())if(child instanceof AbstractWidget a&&a!=done&&a.visible&&a.getY()<top)prev=Math.max(prev,a.getY()+a.getHeight());
                int pw=width,px=(screen.width-pw)/2;
                if(py<prev+2){
                    py=top;pw=(total-15)/4;px=(screen.width-total)/2;
                    if(original!=null)for(var child:screen.children())if(child instanceof Button b&&(KEY_PREFIX+"migration").equals(key(b))){
                       b.setRectangle(pw,height,px,py);
                    }
                    toggle.setRectangle(pw,height,px+pw+5,py);
                    left=px+2*(pw+5);width=pw;px=left;
                }
                event.addListener(Button.builder(SeedScreen.text("提前下载地图","Preload map"),b->Minecraft.getInstance().setScreen(new SeedScreen(screen))).bounds(px,py,pw,height).build());
                done.setRectangle(width,height,left+width+5,top);
                return;
            }
        }
    }
    private static Component updateLabel(){
        return Component.translatable(KEY_PREFIX+
            (UpdatePreference.enabled(FMLPaths.GAMEDIR.get())?"auto_on":"auto_off"));
    }

    private record WidgetOrigin(int x, int y) {}

    private static void placeTitle(TitleScreen screen, AbstractWidget widget, int x, int width, int row, int height,
                                   int tabGroup) {
        int y = MenuPlacement.rowTop(screen.width, screen.height, row);
        widget.setRectangle(width, height, x, y);
        widget.setTabOrderGroup(tabGroup);
        TITLE_WIDGETS.get(screen).put(widget, new WidgetOrigin(x, y));
    }

    private static void positionTitleActions(TitleScreen screen, MenuMotion motion) {
        var origins = TITLE_WIDGETS.get(screen);
        if (origins == null) return;
        int x = (int) Math.round(-3.5 * motion.x), y = (int) Math.round(2.5 * motion.y);
        origins.forEach((widget, origin) -> {
            widget.setX(origin.x() + x);
            widget.setY(origin.y() + y);
        });
    }

    private static void addWebsiteLink(ScreenEvent.Init.Post event, TitleScreen screen, String key, String page,
                                       int index) {
        int available = MenuPlacement.actionsWidth(screen.width);
        int left = MenuPlacement.actionsLeft(screen.width);
        int gap = MenuPlacement.ACTION_GAP;
        var button = new WebsiteAction(Component.translatable(LINK_PREFIX + key),
            ConfirmLinkScreen.confirmLink(screen, SITE + page));
        int height = MenuPlacement.actionHeight(screen.height);
        if (MenuPlacement.isWide(screen.width)) {
            int width = (available - gap * 2) / 3;
            placeTitle(screen, button, left + index * (width + gap), width, 3, height, 6);
        } else {
            int x = left + available + gap;
            placeTitle(screen, button, x, screen.width - x - MenuPlacement.gutter(screen.width), index, height, 6);
        }
        event.addListener(button);
    }

    private static void layoutMultiplayer(ScreenEvent.Init.Post event, JoinMultiplayerScreen screen) {
        int listTop = routeListTop(screen, null);
        int buttonTop = MenuPlacement.multiplayerButtonsTop(screen.width, screen.height);
        int areaWidth = MenuPlacement.listWidth(screen.width);
        int actionWidth = MenuPlacement.multiplayerActionsWidth(screen.width);
        int left = MenuPlacement.routeGutter(screen.width);
        int height = MenuPlacement.actionHeight(screen.height);
        for (var listener : event.getListenersList()) {
            if (listener instanceof ServerSelectionList list) {
                list.setRectangle(areaWidth, buttonTop - listTop - 9, left, listTop);
            } else if (listener instanceof AbstractWidget widget) {
                switch (key(widget)) {
                    case "selectServer.select" -> placeMultiplayer(widget, left, actionWidth, buttonTop, height, 0, 3);
                    // Retry and the route screen can initialize in either order. The label's
                    // translation key can therefore change before we assign the grid cell.
                    case "selectServer.direct", "motiquies_retry.address", "screen.motiquies_menus.manual_address" ->
                        placeMultiplayer(widget, left, actionWidth, buttonTop, height, 1, 3);
                    case "selectServer.add" -> placeMultiplayer(widget, left, actionWidth, buttonTop, height, 2, 3);
                    case "selectServer.edit" -> placeMultiplayer(widget, left, actionWidth, buttonTop + height + 7, height, 0, 4);
                    case "selectServer.delete" -> placeMultiplayer(widget, left, actionWidth, buttonTop + height + 7, height, 1, 4);
                    case "selectServer.refresh" -> placeMultiplayer(widget, left, actionWidth, buttonTop + height + 7, height, 2, 4);
                    case "gui.back", "gui.cancel" -> placeMultiplayer(widget, left, actionWidth, buttonTop + height + 7, height, 3, 4);
                    default -> {
                    }
                }
            }
        }
        if (!ClientPlatform.ANDROID) {
            int helpWidth = 110;
            int helpX = screen.width - left - helpWidth;
            int helpY = left + actionWidth + MenuPlacement.ACTION_GAP <= helpX
                ? buttonTop + height * 2 + MenuPlacement.ACTION_GAP - 18 : screen.height - 22;
            event.addListener(helpButton(screen, helpX, helpY, helpWidth));
        }
    }

    private static void placeMultiplayer(AbstractWidget widget, int left, int width, int y, int height,
                                         int index, int columns) {
        int gap = MenuPlacement.ACTION_GAP;
        int cellWidth = (width - gap * (columns - 1)) / columns;
        widget.setRectangle(cellWidth, height, left + index * (cellWidth + gap), y);
    }

    public static void drawTitle(GuiGraphics graphics, TitleScreen screen) {
        Minecraft game = Minecraft.getInstance();
        int x = (int) (game.mouseHandler.xpos() * screen.width / game.getWindow().getScreenWidth());
        int y = (int) (game.mouseHandler.ypos() * screen.height / game.getWindow().getScreenHeight());
        draw(graphics, screen, x, y);
    }

    // DH 3.2.0-b can overlap the FOV slider after the parent grid is reflowed.
    // A previously opened page skips Init.Post on return. Check the final geometry
    // before drawing widgets. No DH dependency, registration or stored screen state.
    private static void separateDhButton(OptionsScreen screen) {
        AbstractWidget button = null;
        AbstractWidget slider = null;
        ThemeButton theme = null;
        for (var child : screen.children()) {
            if (!(child instanceof AbstractWidget widget) || !widget.visible) continue;
            if (widget instanceof ThemeButton toggle) theme = toggle;
            if (widget instanceof net.minecraft.client.gui.components.AbstractOptionSliderButton) {
                if (slider != null) return; // An unfamiliar layout, leave it to its owner.
                slider = widget;
            }
            if (widget.getClass().getName().equals(
                    "com.seibel.distanthorizons.common.wrappers.gui.TexturedButtonWidget_neoforge")) {
                if (button != null) return;
                button = widget;
            }
        }
        if (button == null || slider == null || !intersects(button.getX(), button.getY(), button, slider)) return;
        int x = slider.getX() - button.getWidth() - 4;
        if (tryPlaceDh(screen, button, x, slider.getY())) return;
        // At minimum GUI width the left column has only six pixels of margin.
        if (theme != null) tryPlaceDh(screen, button, theme.getX() - button.getWidth() - 4, theme.getY());
    }

    private static boolean tryPlaceDh(OptionsScreen screen, AbstractWidget button, int x, int y) {
        if (x < 2 || y < 2 || x + button.getWidth() > screen.width - 2
                || y + button.getHeight() > screen.height - 2) return false;
        for (var child : screen.children()) {
            if (child instanceof AbstractWidget other && other != button && other.visible
                    && intersects(x, y, button, other)) return false;
        }
        button.setPosition(x, y);
        return true;
    }

    private static boolean intersects(int x, int y, AbstractWidget button, AbstractWidget other) {
        return x < other.getX() + other.getWidth() && x + button.getWidth() > other.getX()
            && y < other.getY() + other.getHeight() && y + button.getHeight() > other.getY();
    }

    public static void drawDefaultBackground(GuiGraphics graphics, Screen screen, int mouseX, int mouseY) {
        if (screen instanceof OptionsScreen options) separateDhButton(options);
        Minecraft game = Minecraft.getInstance();
        long time = now();
        if (defaultPaperScreen.get() != screen) defaultPaperScreen = new WeakReference<>(screen);
        MenuMotion motion = motion(screen, time);
        motion.update(time, mouseX, mouseY, screen.width, screen.height, !REDUCED && game.isWindowActive());
        boolean chinese = game.getLanguageManager().getSelected().startsWith("zh");
        // Jade's two scrollable lists paint white labels directly on the panorama and
        // keep red/green values of their own. Use the dark website background beneath
        // these pages instead of intercepting shared text rendering or colour codes.
        String page = screen.getClass().getName();
        boolean jadeList = page.equals("snownee.jade.gui.WailaConfigScreen")
            || page.equals("snownee.jade.gui.PluginsConfigScreen");
        WebsiteScene.draw(graphics, screen.width, screen.height, false, chinese,
            jadeList ? WebsiteScene.DARK : SKIN, motion, time, REDUCED);
        if (themed(screen)) WebsiteScene.drawBrand(graphics, screen.width, chinese, SKIN, motion, time, REDUCED);
    }

    public static void drawLoadingBackground(GuiGraphics graphics, Screen screen) {
        if (defaultPaperScreen.get() != screen) defaultPaperScreen = new WeakReference<>(screen);
        boolean chinese = Minecraft.getInstance().getLanguageManager().getSelected().startsWith("zh");
        WebsiteScene.draw(graphics, screen.width, screen.height, false, chinese, SKIN, LOADING_MOTION, 0, true);
        WebsiteScene.drawBrand(graphics, screen.width, chinese, SKIN, LOADING_MOTION, 0, true);
    }

    public static void draw(GuiGraphics graphics, Screen screen, int mouseX, int mouseY) {
        Minecraft game = Minecraft.getInstance();
        long now = now();
        MenuMotion motion = motion(screen, now);
        motion.update(now, mouseX, mouseY, screen.width, screen.height, !REDUCED && game.isWindowActive());
        boolean multiplayer = screen instanceof JoinMultiplayerScreen;
        boolean chinese = game.getLanguageManager().getSelected().startsWith("zh");
        WebsiteScene.draw(graphics, screen.width, screen.height, screen instanceof TitleScreen, chinese, SKIN, motion, now, REDUCED);
        WebsiteScene.drawBrand(graphics, screen.width, chinese, SKIN, motion, now, REDUCED);
        if (multiplayer) {
            drawRoutesHeading(graphics, (JoinMultiplayerScreen) screen, motion);
        } else if (screen instanceof TitleScreen title) {
            positionTitleActions(title, motion);
            int left = MenuPlacement.actionsLeft(screen.width);
            int top = MenuPlacement.actionTop(screen.width, screen.height);
            int bottom = MenuPlacement.rowTop(screen.width, screen.height, MenuPlacement.isWide(screen.width) ? 3 : 2)
                + MenuPlacement.actionHeight(screen.height);
            var pose = graphics.pose();
            pose.pushPose();
            pose.translate((float) (motion.x * -3.5), (float) (motion.y * 2.5), 0);
            graphics.fill(left - 10, top - 17, left - 9, bottom, SKIN.line());
            graphics.drawString(game.font, Component.translatable(KEY_PREFIX + "tagline"), left, top - 14,
                SKIN.control(), false);
            pose.popPose();
            graphics.drawString(game.font, "Motiquies 3.5.1", 2, screen.height - 41, SKIN.ink(), false);
            graphics.drawString(game.font, "Mechanomania 1.1.13.1", 2, screen.height - 31, SKIN.ink(), false);
        }
    }

    private static void drawRoutesHeading(GuiGraphics graphics, JoinMultiplayerScreen screen, MenuMotion motion) {
        var font = Minecraft.getInstance().font;
        int bottom = WebsiteScene.routesHeading(graphics, font, screen.width, screen.height,
            Component.translatable(KEY_PREFIX + "routes.title"), Component.translatable(KEY_PREFIX + "routes.tip"), SKIN, motion);
        int listTop = MenuPlacement.listTop(screen.width, screen.height, bottom);
        var servers = screen.getServers();
        Component count = Component.translatable(KEY_PREFIX + "routes.unknown");
        for (int index = 0; index < servers.size(); index++) {
            var server = servers.get(index);
            if (RouteNames.known(server) && server.players != null) {
                count = Component.translatable(KEY_PREFIX + "routes.online", server.players.online());
                break;
            }
        }
        graphics.drawString(font, count, MenuPlacement.routeGutter(screen.width) + 3, listTop - 12, SKIN.ink(), false);
    }

    private static int routeListTop(JoinMultiplayerScreen screen, GuiGraphics graphics) {
        int bottom = WebsiteScene.routesHeading(graphics, Minecraft.getInstance().font, screen.width, screen.height,
            Component.translatable(KEY_PREFIX + "routes.title"), Component.translatable(KEY_PREFIX + "routes.tip"), SKIN);
        return MenuPlacement.listTop(screen.width, screen.height, bottom);
    }

    static void drawHeroLabel(GuiGraphics graphics, Screen screen, Component title, Component subtitle) {
        WebsiteScene.heroLabel(graphics, Minecraft.getInstance().font, screen.width, screen.height, title, subtitle, SKIN);
    }

    private static void pointerPressed(ScreenEvent.MouseButtonPressed.Pre event) {
        if (!REDUCED && event.getButton() == GLFW.GLFW_MOUSE_BUTTON_LEFT && active(event.getScreen())) {
            long now = now();
            motion(event.getScreen(), now).click((int) event.getMouseX(), (int) event.getMouseY(), now);
        }
    }

// The same one-device-pixel hairline and hover lighting as the day/night switch.
    // Antialias a small pair of ridges and a sun once per scale, with no texture upload.
    private static final class HorizonGlyph {
        private static final int[][] STROKES = new int[9][];

        private static double edge(double x, double y, double a, double b, double c, double d) {
            double u = c - a, v = d - b;
            double t = Math.clamp(((x - a) * u + (y - b) * v) / (u * u + v * v), 0, 1);
            return Math.sqrt((x - a - t*u) * (x - a - t*u) + (y - b - t*v) * (y - b - t*v));
        }

        private static int[] strokes(int scale) {
            int[] spans = new int[16 * 12 * scale * scale];
            int n = 0;
            for (int py = -6*scale; py < 6*scale; py++) {
                double y = (py + 0.5) / scale;
                for (int px = -8*scale; px < 8*scale; px++) {
                    double x = (px + 0.5) / scale;
                    double d = edge(x, y, -6.3, 4.0, -2.35, -2.0);
                    d = Math.min(d, edge(x, y, -2.35, -2.0, 1.7, 4.0));
                    d = Math.min(d, edge(x, y, 0.35, 2.0, 2.85, -0.7));
                    d = Math.min(d, edge(x, y, 2.85, -0.7, 6.35, 4.0));
                    d = Math.min(d, edge(x, y, -6.3, 4.0, 6.35, 4.0));
                    double sun = Math.abs(Math.hypot(x - 2.15, y + 3.45) - 1.38);
                    double ink = Math.min(d - 0.595, sun - 0.52);
                    int opacity = (int) Math.round(255 * Math.clamp(0.5 - ink * scale, 0, 1));
                    if (opacity != 0) spans[n++] = (px & 255) << 16 | (py & 255) << 8 | opacity;
                }
            }
            return java.util.Arrays.copyOf(spans, n);
        }

        static void draw(GuiGraphics graphics, int x, int y, int color, int guiScale) {
            int scale = Math.clamp(guiScale, 1, 8);
            int[] spans = STROKES[scale];
            if (spans == null) STROKES[scale] = spans = strokes(scale);
            var matrix = graphics.pose().last().pose();
            var quad = graphics.bufferSource().getBuffer(net.minecraft.client.renderer.RenderType.gui());
            float pixel = 1.0f / scale;
            for (int span : spans) {
                float left = x + (byte) (span >> 16) * pixel;
                float top = y + (byte) (span >> 8) * pixel;
                int ink = (color & 0xffffff) | (((color >>> 24) * (span & 255) + 127) / 255) << 24;
                quad.addVertex(matrix, left, top, 0).setColor(ink);
                quad.addVertex(matrix, left, top + pixel, 0).setColor(ink);
                quad.addVertex(matrix, left + pixel, top + pixel, 0).setColor(ink);
                quad.addVertex(matrix, left + pixel, top, 0).setColor(ink);
            }
        }
    }

    public static boolean drawButton(GuiGraphics graphics, AbstractWidget widget, int mouseX, int mouseY) {
        return drawButton(graphics, widget, mouseX, mouseY, false);
    }

    public static boolean drawHorizonButton(GuiGraphics graphics, Button button, int mouseX, int mouseY) {
        return drawButton(graphics, button, mouseX, mouseY, true);
    }

    private static boolean drawButton(GuiGraphics graphics, AbstractWidget widget, int mouseX, int mouseY,
                                      boolean horizon) {
        Minecraft game = Minecraft.getInstance();
        Screen screen = game.screen;
        if (screen == null || !(widget instanceof AbstractButton) || widget instanceof PlainTextButton
            || !(widget instanceof Button) && !themed(screen) && !(screen instanceof VoiceSurface)) return false;
        float alpha = ((WidgetAlphaAccess) widget).motiquies$alpha();
        if (alpha <= .015f) return true;
        if (screen instanceof VoiceSurface && widget instanceof VoiceSurface.Icon) {
            VoiceSurface.icon(graphics, widget, alpha);
            return true;
        }
        boolean website = key(widget).startsWith(LINK_PREFIX);
        boolean pointed = widget.active && widget.isHovered();
        boolean highlighted = widget.active && widget.isHoveredOrFocused();
        boolean pressed = pointed && (widget instanceof WebsiteAction link ? link.armed
            : GLFW.glfwGetMouseButton(game.getWindow().getWindow(), GLFW.GLFW_MOUSE_BUTTON_LEFT) == GLFW.GLFW_PRESS);
        long now = now();
        MenuMotion movement = motion(screen, now);
        var state = movement.buttons.computeIfAbsent(widget, key -> new MenuMotion.ButtonMotion());
        double progress = REDUCED ? (highlighted ? 1 : 0)
            : state.color.sample(now, highlighted ? 1 : 0, 380, .2, .78, .18, 1);
        boolean fixedIcon = horizon || widget instanceof SpriteIconButton || widget instanceof ThemeButton
            || screen instanceof VoiceSurface; // Dense controls have only one pixel between rows.
        double rise = REDUCED || fixedIcon ? 0 : state.position.sample(now, pressed ? 0.5 : highlighted ? 2 : 0,
            pressed ? 80 : 280, .2, .75, .2, 1);
        double spot = REDUCED ? 0 : state.hotspot.sample(now, pointed ? .82 : 0, 200, .25, .1, .25, 1);
        int x = widget.getX(), y = widget.getY();
        int width = widget.getWidth(), height = widget.getHeight();
        var pose = graphics.pose();
        pose.pushPose();
        pose.translate(0, (float) -rise, 0);
        if (pressed && !REDUCED && !fixedIcon) {
            pose.translate(x + width / 2f, y + height / 2f, 0);
            pose.scale(.985f, .985f, 1);
            pose.translate(-x - width / 2f, -y - height / 2f, 0);
        }
        int localMouseY = mouseY + (int) Math.round(rise);
        if (website) {
            drawWebsiteButton(graphics, x, y, width, height, mouseX, localMouseY, progress, spot, pressed);
        } else if (horizon || widget instanceof ThemeButton) {
            drawThemeButton(graphics, x, y, width, height, mouseX, localMouseY, progress, spot, alpha);
        } else {
            drawGlassButton(graphics, x, y, width, height, mouseX, localMouseY, progress, spot, highlighted, widget.active, alpha);
        }
        if (horizon) {
            int tint = widget.active ? SKIN.control() : SKIN.muted();
            HorizonGlyph.draw(graphics, x + width / 2, y + height / 2,
                WebsiteScene.alpha(tint, alpha), (int) game.getWindow().getGuiScale());
        } else if (widget instanceof ThemeButton) {
            ThemeIcon.draw(graphics, x + width / 2, y + height / 2, SKIN == WebsiteScene.DARK,
                WebsiteScene.alpha(SKIN.control(), alpha));
        } else if (!(widget instanceof SpriteIconButton.CenteredIcon)) {
            var font = game.font;
            Component message = widget.getMessage();
            // The native Jade save action forces pale green. Ignore that inline colour
            // on light glass only. The widget keeps its original message and callback.
            if (SKIN == WebsiteScene.LIGHT && "gui.jade.save_and_quit".equals(key(widget))) {
                message = message.plainCopy();
            }
            int labelColor = widget.active ? SKIN.control() : SKIN.muted();
            if (website) labelColor = WebsiteScene.mix(labelColor, 0xffffffff, Math.clamp((progress - .13) * 1.5, 0, 1));
            labelColor = WebsiteScene.alpha(labelColor, alpha);
            int labelWidth = width - 8;
            if (widget instanceof SpriteIconButton.TextAndIcon) labelWidth -= 16;
            float preferred = active(screen) && height <= 18 ? .92f : 1;
            float size = Math.min(preferred, Math.max(1, labelWidth) / (float) Math.max(1, font.width(message)));
            pose.pushPose();
            pose.translate(x + 4 + labelWidth / 2f, y + height / 2f, 0);
            pose.scale(size, size, 1);
            graphics.drawString(font, message, -font.width(message) / 2, -font.lineHeight / 2, labelColor,
                website && progress > .7);
            pose.popPose();
        }
        pose.popPose();
        return true;
    }

    public static void drawSlider(GuiGraphics graphics, AbstractWidget widget, int mouseX, double value, float alpha) {
        boolean highlighted = widget.active && widget.isHoveredOrFocused();
        boolean pointed = widget.active && widget.isHovered();
        int x = widget.getX(), y = widget.getY(), width = widget.getWidth(), height = widget.getHeight();
        Minecraft game = Minecraft.getInstance();
        int mouseY = (int) (game.mouseHandler.ypos() * game.screen.height / game.getWindow().getScreenHeight());
        drawGlassButton(graphics, x, y, width, height, mouseX, mouseY, highlighted ? 1 : 0,
            pointed && !REDUCED ? .64 : 0, highlighted, widget.active, alpha);
        int start = x + 4, end = x + width - 4;
        int knob = start + (int) Math.round(Math.clamp(value, 0, 1) * (end - start));
        int track = y + height - 4;
        graphics.fill(start, track, end, track + 1, WebsiteScene.alpha(SKIN.control(), alpha * .31));
        if (knob > start) graphics.fill(start, track, knob, track + 1, WebsiteScene.alpha(SKIN.aqua(), alpha));
        graphics.fill(knob - 2, track - 1, knob + 3, track + 2,
            WebsiteScene.alpha(widget.active ? SKIN.control() : SKIN.muted(), alpha));
    }

    private static void drawWebsiteButton(GuiGraphics graphics, int x, int y, int width, int height,
                                          int mouseX, int mouseY, double progress, double spot, boolean pressed) {
        ButtonLighting.shadow(graphics, x, y, width, height, SKIN.middle(), .16 * progress, pressed);
        ButtonLighting.pointer(graphics, x, y, width, height, mouseX, mouseY, SKIN.aqua(), .23 * spot);
        WebsiteScene.buttonGradient(graphics, x, y + height - 1, width, 1, 1, SKIN);
        if (progress <= .001) return;
        int offset = (int) Math.round((1 - progress) * (height - 1));
        WebsiteScene.buttonGradient(graphics, x, y + offset, width, height, height - offset, SKIN);
        if (spot > .01) {
            graphics.enableScissor(x, y + offset, x + width, y + height);
            WebsiteScene.buttonSpot(graphics, mouseX, mouseY, spot * .78);
            graphics.disableScissor();
        }
    }

    private static void drawThemeButton(GuiGraphics graphics, int x, int y, int width, int height,
                                        int mouseX, int mouseY, double progress, double spot, float alpha) {
        ButtonLighting.pointer(graphics, x, y, width, height, mouseX, mouseY, SKIN.aqua(), .17 * spot * alpha);
        graphics.fill(x, y, x + width, y + height,
            WebsiteScene.alpha(WebsiteScene.mix(SKIN.paper(), SKIN.selection(), progress * .44), alpha * .85));
        int scale = Math.max(1, (int) Minecraft.getInstance().getWindow().getGuiScale());
        var pose = graphics.pose();
        pose.pushPose();
        pose.translate(x, y, 0);
        pose.scale(1f / scale, 1f / scale, 1);
        graphics.renderOutline(0, 0, width * scale, height * scale,
            WebsiteScene.alpha(WebsiteScene.mix(SKIN.line(), SKIN.aqua(), .58 + .38 * progress), alpha * (.76 + .24 * progress)));
        pose.popPose();
    }

    private static void drawGlassButton(GuiGraphics graphics, int x, int y, int width, int height,
                                        int mouseX, int mouseY, double progress, double spot, boolean highlighted, boolean enabled,
                                        float alpha) {
        ButtonLighting.pointer(graphics, x, y, width, height, mouseX, mouseY, SKIN.aqua(), .34 * spot * alpha);
        int base = WebsiteScene.alpha(SKIN.header(), alpha * (enabled ? .84 + .12 * progress : .78));
        int end = WebsiteScene.alpha(SKIN.selection(), alpha * (enabled ? .71 + .12 * progress : .56));
        graphics.fillGradient(x + 1, y + 1, x + width - 1, y + height - 1, base, end);
        int edge = WebsiteScene.alpha(highlighted ? WebsiteScene.mix(SKIN.line(), SKIN.aqua(), .56) : SKIN.line(),
            alpha * (enabled ? 1 : .66));
        graphics.renderOutline(x, y, width, height, edge);
    }

    static WebsiteScene.Skin skin() {
        return SKIN;
    }

    public static boolean usesLightPalette() {
        return SKIN == WebsiteScene.LIGHT;
    }

    public static int textColor() {
        return SKIN.ink();
    }

    static int noteBackground(){return WebsiteScene.alpha(SKIN.paper(),.90);}
    public static int controlColor() {
        return SKIN.control();
    }

    public static int mutedColor() {
        return SKIN.muted();
    }

    public static int selectionColor() {
        return SKIN.selection();
    }

    public static int lineColor() {
        return SKIN.line();
    }

    public static int footerColor(int y, int color) {
        if (usesDefaultInk(y)) {
            int rgb = color & 0x00ffffff;
            if (rgb == 0x00ffffff || usesWebsiteControls() && rgb == 0x00eeeeee) {
                return (color & 0xff000000) | (SKIN.ink() & 0x00ffffff);
            }
            if (usesWebsiteControls() && (rgb == 0x00dddddd || rgb == 0x00aaaaaa || rgb == 0x00a0a0a0
                || rgb == 0x00909090 || rgb == 0x00808080)) {
                return (color & 0xff000000) | (SKIN.muted() & 0x00ffffff);
            }
        }
        return color;
    }

    public static boolean usesDefaultInk(int y) {
        Screen screen = Minecraft.getInstance().screen;
        return screen instanceof TitleScreen title && active(title) && y >= title.height - MenuPlacement.TITLE_FOOTER
            || widgetDrawDepth == 0 && screen != null && screen == defaultPaperScreen.get()
                && (themed(screen) || screen.getClass().getName().startsWith("net.minecraft.client.gui.screens."));
    }

    public static void beginWidget() {
        widgetDrawDepth++;
    }

    public static void endWidget() {
        widgetDrawDepth--;
    }

    private static final class ThemeButton extends Button {
        private ThemeButton() {
            super(0, 0, 1, 1, themeName(), MenuTheme::switchTheme, DEFAULT_NARRATION);
            setTooltip(Tooltip.create(themeName()));
        }
    }

    private static final class WebsiteAction extends Button {
        private boolean armed;

        private WebsiteAction(Component name, OnPress onPress) {
            super(0, 0, 1, 1, name, onPress, DEFAULT_NARRATION);
        }

        @Override
        public void onClick(double mouseX, double mouseY) {
            armed = true;
        }

        @Override
        public void onRelease(double mouseX, double mouseY) {
            boolean open = armed && active && isMouseOver(mouseX, mouseY);
            armed = false;
            if (open) onPress();
        }
    }

    private static MenuMotion motion(Screen screen, long now) {
        return MOTION.computeIfAbsent(screen, key -> new MenuMotion(now));
    }

    private static long now() {
        return System.nanoTime() / 1_000_000;
    }

    private static String key(AbstractWidget widget) {
        return widget.getMessage().getContents() instanceof TranslatableContents text ? text.getKey() : "";
    }
}
