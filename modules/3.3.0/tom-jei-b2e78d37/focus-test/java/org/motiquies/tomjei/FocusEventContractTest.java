package org.motiquies.tomjei;

import java.lang.reflect.*;
import java.nio.file.*;
import java.util.*;
import java.util.stream.Stream;
import java.util.zip.ZipFile;
import com.mojang.blaze3d.platform.InputConstants;
import mezz.jei.api.runtime.*;
import mezz.jei.api.IModPlugin;
import mezz.jei.common.input.IInternalKeyMappings;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.client.gui.screens.Screen;
import com.tom.storagemod.util.PopupMenuManager;
import org.objectweb.asm.*;
import org.objectweb.asm.commons.ClassRemapper;
import org.objectweb.asm.commons.SimpleRemapper;
import org.objectweb.asm.tree.*;

/** Executes original instruction paths in extracted class shells. GUI/GLFW boundaries are explicit fixtures. */
public final class FocusEventContractTest {
    static IModPlugin plugin;
    static Method runtimeAccessor;
    static Field originalRuntime;
    static Object jei,focusHandler;
    static Filter filter=new Filter();
    static Object displayRouter;
    static Method selectDisplayRoute;
    static boolean displayed=true,validScreen=true;
    public static boolean displayBoundary(){return displayed;}
    public interface Handler {}
    static Handler searchRoute=new Handler(){},configRoute=new Handler(){};
    public static class NullRoute implements Handler {public static final NullRoute INSTANCE=new NullRoute();}
    public static class Controller {public boolean hasValidScreen(){return validScreen;}}
    static int focusActions,routerCalls,preCalls,postCalls,physicalMods=2,binding=70,requiredMods=2;
    static InputConstants.Type bindingType=InputConstants.Type.KEYSYM;
    static boolean context=true,unbound,broken,plainApi;
    static Method pre,post,dispatch,setFocused;
    static EditBox box;
    static final String TOM="com.tom.storagemod.screen.AbstractStorageTerminalScreen";
    static final String JEI="mezz.jei.gui.input.ClientInputHandler";
    static final String KEYBOARD="net.minecraft.client.KeyboardHandler";
    static final String TEXT="mezz.jei.gui.input.handlers.TextFieldInputHandler";
    static final String PLUGIN="com.tom.storagemod.jei.JEIHandler";
    static final String OVERLAY="mezz.jei.gui.overlay.IngredientListOverlay";
    public static IJeiRuntime currentRuntime(){try{return (IJeiRuntime)(runtimeAccessor!=null?runtimeAccessor.invoke(null):originalRuntime.get(null));}catch(ReflectiveOperationException e){throw new AssertionError(e);}}
    static IJeiRuntime newRuntime(){return proxy(IJeiRuntime.class,(p,m,a)->switch(m.getName()){
        case "getKeyMappings"->plainApi?proxy(IJeiKeyMappings.class,(q,n,b)->mapping(false)):mappings;
        case "getIngredientListOverlay"->proxy(IIngredientListOverlay.class,(q,n,b)->n.getName().equals("isListDisplayed")?displayed:objectMethod(q,n,b));
        default->objectMethod(p,m,a);
    });}
    static void require(boolean yes,String label){if(!yes)throw new AssertionError(label);}
    @SuppressWarnings("unchecked")
    static <T>T proxy(Class<T> type,InvocationHandler handler){return (T)Proxy.newProxyInstance(type.getClassLoader(),new Class<?>[]{type},handler);}
    static Object objectMethod(Object p,Method m,Object[] a){return switch(m.getName()){case "toString"->"boundary";case "hashCode"->System.identityHashCode(p);case "equals"->p==a[0];default->throw new AssertionError(m);};}
    static IJeiKeyMapping mapping(boolean focus){return proxy(IJeiKeyMapping.class,(p,m,a)->switch(m.getName()){
        case "isUnbound"->unbound;
        case "isActiveAndMatches"->{if(broken)throw new IllegalStateException("mapping-failure");InputConstants.Key key=(InputConstants.Key)a[0];yield focus&&context&&!unbound&&physicalMods==requiredMods&&key.getType()==bindingType&&key.getValue()==binding;}
        default->objectMethod(p,m,a);
    });}
    static IInternalKeyMappings mappings=proxy(IInternalKeyMappings.class,(p,m,a)->m.getName().startsWith("get")?mapping(m.getName().equals("getFocusSearch")):objectMethod(p,m,a));
    public static class Input {
        final int key,scan,mods;
        public Input(int k,int s,int m){key=k;scan=s;mods=m;}
        public boolean isSimulate(){return false;}
    }
    public static class Chat {
        public boolean handleUserInput(Screen s,Input i,IInternalKeyMappings k){return false;}
    }
    public static class Router {
        public boolean handleUserInput(Screen s,Input i,IInternalKeyMappings k)throws Exception{
            routerCalls++;
            if(selectDisplayRoute.invoke(displayRouter,searchRoute,configRoute)!=searchRoute)return false;
            if(k.getFocusSearch().isActiveAndMatches(InputConstants.getKey(i.key,i.scan)))return (boolean)setFocused.invoke(focusHandler,i,true);
            return false;
        }
    }
    public static class Filter {
        boolean focused;
        public boolean isFocused(){return focused;}
        public void setFocused(boolean value){focused=value;focusActions++;if(value)box.setFocused(false);}
    }
    public static class Reflect {
        public Stream<?> getFieldWithClass(Object o,Class<?> type){return Stream.of(box);}
    }
    public static class Hooks {
        public static boolean onScreenKeyPressedPre(Screen s,int k,int sc,int m)throws Exception{preCalls++;return (boolean)pre.invoke(jei,s,new Input(k,sc,m));}
        public static boolean onScreenKeyPressedPost(Screen s,int k,int sc,int m)throws Exception{postCalls++;return (boolean)post.invoke(jei,s,new Input(k,sc,m));}
        public static boolean onScreenKeyReleasedPre(Screen s,int k,int sc,int m){return false;}
        public static boolean onScreenKeyReleasedPost(Screen s,int k,int sc,int m){return false;}
    }
    static byte[] read(Path jar,String name)throws Exception{try(var z=new ZipFile(jar.toFile())){return z.getInputStream(z.getEntry(name.replace('.','/')+".class")).readAllBytes();}}
    static byte[] shell(byte[] bytes,Set<String> methods,Map<String,String> map,boolean constructor)throws Exception{
        ClassNode n=new ClassNode();new ClassReader(bytes).accept(n,ClassReader.SKIP_DEBUG|ClassReader.SKIP_FRAMES);
        n.access=Opcodes.ACC_PUBLIC;n.signature=null;n.interfaces.clear();n.innerClasses.clear();n.nestHostClass=null;n.nestMembers=null;
        n.methods.removeIf(m->!methods.contains(m.name));
        Set<String> keep=n.name.equals(TOM.replace('.','/'))?Set.of("searchField","popup"):n.name.equals(JEI.replace('.','/'))?Set.of("chatLinkInputHandler","inputRouter","reflectionUtil","keybindings","screenHelper"):n.name.equals(TEXT.replace('.','/'))?Set.of("textFieldFilter"):n.name.equals(OVERLAY.replace('.','/'))?Set.of("controller"):Set.of();
        n.fields.removeIf(f->!keep.contains(f.name));
        for(var f:n.fields){f.access=Opcodes.ACC_PUBLIC;f.signature=null;}
        for(var m:n.methods){m.access=(m.access&Opcodes.ACC_STATIC)|Opcodes.ACC_PUBLIC;m.signature=null;}
        if(n.name.equals(OVERLAY.replace('.','/'))){var d=new MethodNode(Opcodes.ACC_PUBLIC,"isListDisplayed","()Z",null,null);d.instructions.add(new MethodInsnNode(Opcodes.INVOKESTATIC,"org/motiquies/tomjei/FocusEventContractTest","displayBoundary","()Z",false));d.instructions.add(new InsnNode(Opcodes.IRETURN));n.methods.add(d);}
        if(constructor){var c=new MethodNode(Opcodes.ACC_PUBLIC,"<init>","()V",null,null);c.instructions.add(new VarInsnNode(Opcodes.ALOAD,0));c.instructions.add(new MethodInsnNode(Opcodes.INVOKESPECIAL,n.superName,"<init>","()V",false));c.instructions.add(new InsnNode(Opcodes.RETURN));n.methods.add(c);}
        ClassWriter out=new ClassWriter(ClassWriter.COMPUTE_MAXS|ClassWriter.COMPUTE_FRAMES){protected String getCommonSuperClass(String a,String b){return "java/lang/Object";}};
        n.accept(new ClassRemapper(out,new SimpleRemapper(map)));return out.toByteArray();
    }
    static class Loader extends ClassLoader {
        final Map<String,byte[]> definitions;
        Loader(Map<String,byte[]> d){super(FocusEventContractTest.class.getClassLoader());definitions=d;}
        protected Class<?> loadClass(String n,boolean resolve)throws ClassNotFoundException{
            synchronized(getClassLoadingLock(n)){Class<?> c=findLoadedClass(n);if(c==null){byte[] b=definitions.get(n);c=b==null?super.loadClass(n,false):defineClass(n,b,0,b.length);}if(resolve)resolveClass(c);return c;}
        }
    }
    static void set(Object o,String name,Object value)throws Exception{o.getClass().getField(name).set(o,value);}
    static void reset(){displayed=validScreen=true;filter.focused=false;box.focused=true;box.active=true;box.editable=true;box.consumeKey=false;box.keyCalls=0;focusActions=routerCalls=preCalls=postCalls=0;physicalMods=requiredMods=2;binding=70;bindingType=InputConstants.Type.KEYSYM;context=true;unbound=broken=false;}
    static boolean event(Object screen,int key,int callbackMods)throws Exception{boolean[] handled={false};dispatch.invoke(null,1,screen,handled,key,1,callbackMods);return handled[0];}
    public static void main(String[] args)throws Exception{
        Path tom=Path.of(System.getProperty("tom.original.jar")),jeiJar=Path.of(System.getProperty("tom.jei.jar")),mc=Path.of(System.getProperty("tom.patched.minecraft.jar"));
        byte[] tomBytes=args[0].equals("baseline")?read(tom,TOM):Files.readAllBytes(Path.of(System.getProperty("tom.transformed.dir"),TOM.replace('.','/')+".class"));
        Map<String,String> remap=new HashMap<>();
        for(var pair:List.of(new String[]{"mezz/jei/gui/input/handlers/ChatLinkInputHandler","Chat"},new String[]{"mezz/jei/gui/input/handlers/UserInputRouter","Router"},new String[]{"mezz/jei/common/util/ReflectionUtil","Reflect"},new String[]{"mezz/jei/gui/input/UserInput","Input"},new String[]{"net/neoforged/neoforge/client/ClientHooks","Hooks"}))remap.put(pair[0],"org/motiquies/tomjei/FocusEventContractTest$"+pair[1]);
        remap.put("mezz/jei/gui/input/GuiTextFieldFilter","org/motiquies/tomjei/FocusEventContractTest$Filter");
        remap.put("mezz/jei/gui/overlay/IngredientListOverlayController","org/motiquies/tomjei/FocusEventContractTest$Controller");
        remap.put("mezz/jei/gui/input/IUserInputHandler","org/motiquies/tomjei/FocusEventContractTest$Handler");
        remap.put("mezz/jei/gui/input/handlers/NullInputHandler","org/motiquies/tomjei/FocusEventContractTest$NullRoute");
        Set<String> tomMethods=new HashSet<>(Set.of("keyPressed"));
        ClassNode t=new ClassNode();new ClassReader(tomBytes).accept(t,0);for(var m:t.methods)if(m.name.contains("yieldJeiFocus"))tomMethods.add(m.name);
        boolean baseline=args[0].equals("baseline");
        byte[] pluginBytes=baseline?read(tom,PLUGIN):Files.readAllBytes(Path.of(System.getProperty("tom.transformed.dir"),PLUGIN.replace('.','/')+".class"));
        var defs=Map.of(TOM,shell(tomBytes,tomMethods,remap,true),JEI,shell(read(jeiJar,JEI),Set.of("onKeyboardKeyPressedPre","onKeyboardKeyPressedPost","isContainerTextFieldFocused","lambda$isContainerTextFieldFocused$1"),remap,true),KEYBOARD,shell(read(mc,KEYBOARD),Set.of("lambda$keyPress$5"),remap,false),TEXT,shell(read(jeiJar,TEXT),Set.of("handleSetFocused"),remap,true),PLUGIN,pluginBytes,PLUGIN+"$3",baseline?read(tom,PLUGIN+"$3"):Files.readAllBytes(Path.of(System.getProperty("tom.transformed.dir"),(PLUGIN+"$3").replace('.','/')+".class")),OVERLAY,shell(read(jeiJar,OVERLAY),Set.of("lambda$createInputHandler$11"),remap,true));
        Loader loader=new Loader(defs);Object screen=loader.loadClass(TOM).getConstructor().newInstance();box=new EditBox();PopupMenuManager popup=new PopupMenuManager();set(screen,"searchField",box);set(screen,"popup",popup);
        plugin=(IModPlugin)loader.loadClass(PLUGIN).getConstructor().newInstance();
        if(baseline){originalRuntime=plugin.getClass().getDeclaredField("jeiRuntime");originalRuntime.setAccessible(true);}else runtimeAccessor=Arrays.stream(plugin.getClass().getMethods()).filter(m->m.getName().startsWith("motiquies$getRuntime")&&Modifier.isStatic(m.getModifiers())).findFirst().orElseThrow();
        jei=loader.loadClass(JEI).getConstructor().newInstance();set(jei,"chatLinkInputHandler",new Chat());set(jei,"inputRouter",new Router());set(jei,"reflectionUtil",new Reflect());set(jei,"keybindings",mappings);
        set(jei,"screenHelper",proxy(IScreenHelper.class,(p,m,a)->m.getName().equals("getGuiProperties")?Optional.of("fixture-gui"):objectMethod(p,m,a)));
        pre=jei.getClass().getMethod("onKeyboardKeyPressedPre",Screen.class,Input.class);post=jei.getClass().getMethod("onKeyboardKeyPressedPost",Screen.class,Input.class);
        dispatch=loader.loadClass(KEYBOARD).getMethod("lambda$keyPress$5",int.class,Screen.class,boolean[].class,int.class,int.class,int.class);
        focusHandler=loader.loadClass(TEXT).getConstructor().newInstance();set(focusHandler,"textFieldFilter",filter);setFocused=focusHandler.getClass().getMethod("handleSetFocused",Input.class,boolean.class);
        displayRouter=loader.loadClass(OVERLAY).getConstructor().newInstance();set(displayRouter,"controller",new Controller());selectDisplayRoute=displayRouter.getClass().getMethod("lambda$createInputHandler$11",Handler.class,Handler.class);
        reset();binding=259;physicalMods=requiredMods=0;box.consumeKey=true;require(currentRuntime()==null&&event(screen,259,0)&&box.keyCalls==1&&postCalls==0,"Before native plugin readiness, Tom must keep the editing key");
        IJeiRuntime initial=newRuntime();plugin.onRuntimeAvailable(initial);require(currentRuntime()==initial,"Actual Tom onRuntimeAvailable must own the provided runtime");
        reset();require(event(screen,70,2),"Native dispatch must consume matched shortcut");require(focusActions==1&&postCalls==1&&!box.focused&&box.keyCalls==0,"Focused Tom swallowed current JEI focus binding before native Post; expected exactly one focus action");
        reset();binding=71;require(event(screen,70,2)&&focusActions==0&&postCalls==0&&box.keyCalls==1,"Old binding must remain ordinary Tom input after rebind");require(event(screen,71,2)&&focusActions==1&&postCalls==1,"Current rebound shortcut must pass once");
        reset();bindingType=InputConstants.Type.SCANCODE;binding=1;require(event(screen,70,2)&&focusActions==0,"Keysym must not match a configured scan code");require(event(screen,-1,2)&&focusActions==1&&postCalls==1,"Actual scan-code conversion must match once");
        reset();unbound=true;require(event(screen,70,2)&&focusActions==0&&postCalls==0,"Unbound key must preserve Tom consumption");
        reset();context=false;require(event(screen,70,2)&&focusActions==0&&postCalls==0,"Inactive mapping context must preserve Tom consumption");
        reset();physicalMods=0;require(event(screen,70,2)&&focusActions==0&&postCalls==0,"Callback mods alone must not bypass native modifier matching");
        reset();require(event(screen,70,0)&&focusActions==1,"Native modifier matching, not callback flags, governs shortcut");
        for(boolean valid:new boolean[]{true,false}){
            reset();displayed=false;validScreen=valid;binding=259;physicalMods=requiredMods=0;box.consumeKey=true;
            require(event(screen,259,0)&&box.keyCalls==1&&focusActions==0&&postCalls==0,"Hidden overlay stole rebound editing key before native display routing; validScreen="+valid);
        }
        reset();binding=259;physicalMods=requiredMods=0;box.consumeKey=true;
        require(event(screen,259,0)&&focusActions==1&&box.keyCalls==0,"Live rebound editing key must yield to native JEI Post");
        plugin.onRuntimeUnavailable();reset();binding=259;physicalMods=requiredMods=0;box.consumeKey=true;
        require(event(screen,259,0)&&focusActions==0&&postCalls==0&&box.keyCalls==1,"Actual Tom plugin unavailable callback left stale runtime: rebound editing key did not return to EditBox");
        require(currentRuntime()==null,"Actual Tom plugin unavailable callback must clear its runtime slot");
        plugin.onRuntimeUnavailable();require(currentRuntime()==null,"Repeated unavailable callback must remain harmless");
        IJeiRuntime replacement=newRuntime();plugin.onRuntimeAvailable(replacement);require(currentRuntime()==replacement,"Actual available callback must accept replacement runtime");
        reset();binding=259;physicalMods=requiredMods=0;require(event(screen,259,0)&&focusActions==1,"Replacement runtime must restore the live shortcut once");
        reset();plainApi=true;require(event(screen,70,2)&&focusActions==0&&postCalls==0,"API without focus mapping must preserve Tom consumption");plainApi=false;
        for(int k:new int[]{65,83,259,262,257}){reset();require(event(screen,k,0)&&focusActions==0&&postCalls==0&&box.keyCalls==1,"Unrelated typing/S/edit/enter key changed: "+k);}
        reset();require(event(screen,256,0)&&((Screen)screen).closes==1&&focusActions==0&&box.keyCalls==0,"Escape close priority changed");
        reset();require(!event(screen,258,0)&&box.keyCalls==0&&focusActions==0,"Tab superclass priority changed");
        reset();popup.consume=true;require(event(screen,70,2)&&focusActions==0&&box.keyCalls==0,"Popup priority changed");popup.consume=false;
        reset();binding=256;require(event(screen,256,2)&&focusActions==0,"Rebinding focus to Escape must preserve native close priority");
        reset();binding=258;int supers=((Screen)screen).superCalls;require(event(screen,258,2)&&focusActions==1&&box.keyCalls==0&&((Screen)screen).superCalls==supers+1,"Unconsumed superclass Tab must retain original native Post path");
        reset();binding=258;((Screen)screen).superResult=true;require(event(screen,258,2)&&focusActions==0&&postCalls==0&&box.keyCalls==0,"Consumed superclass Tab must retain priority over Post");((Screen)screen).superResult=false;
        reset();box.focused=false;require(event(screen,70,2)&&focusActions==1&&preCalls==1&&postCalls==0,"Native no-focused-text-field Pre control must act once");
        reset();broken=true;try{event(screen,70,2);throw new AssertionError("Mapping failure swallowed");}catch(InvocationTargetException e){Throwable cause=e;while(cause.getCause()!=null)cause=cause.getCause();require(cause instanceof IllegalStateException&&cause.getMessage().equals("mapping-failure"),"Mapping exception changed");}
        System.out.println("PASS: actual NeoForge dispatch + JEI Pre/Post/handleSetFocused/display-route selector + original/woven Tom keyPressed instruction shells; complete actual Tom plugin ready/unavailable/replacement lifecycle and accessor; real JEI interfaces; explicit GUI/GLFW/router/display-state boundaries; hidden-overlay and stopped-runtime editing restoration, single focus action, rebinding, unbound/context/modifiers, normal input, Esc/Tab/popup, genuine exception");
    }
}
