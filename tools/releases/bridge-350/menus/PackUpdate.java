package org.motiquies.menus;

import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.util.Locale;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.TimeUnit;
import java.util.regex.Pattern;
import javax.net.ssl.HttpsURLConnection;

final class PackUpdate {
    static final String LOCAL="3.4.5";
    // Boot shipped in RC3 and RC4 accepts numeric release sequence numbers only.
    static final String CHANNEL=LOCAL;
    static final String TARGET="3.5.0";
    static final String PAGE="https://motiquies.yuchan.moe/server-download.html";
    private static final String V="(\\d{1,4})\\.(\\d{1,4})\\.(\\d{1,4})(?:-(Alpha|Beta|RC)(\\d{1,4})([A-Z]?))?";
    private static final Pattern VERSION=Pattern.compile(V,Pattern.CASE_INSENSITIVE);
    private static final Pattern HERO=Pattern.compile("<span\\s+class=\"text-zh\">\\s*("+V+")\\s*客户端\\s*</span>",Pattern.CASE_INSENSITIVE);
    private static CompletableFuture<String> last;
    private static long checked;
    private static boolean lastMismatch;
    static int[] parse(String v){
        var m=VERSION.matcher(v);
        if(!m.matches())throw new IllegalArgumentException();
        int kind=m.group(4)==null?3:switch(m.group(4).toLowerCase(Locale.ROOT)){
            case "alpha"->0;case "beta"->1;default->2;};
        return new int[]{Integer.parseInt(m.group(1)),Integer.parseInt(m.group(2)),Integer.parseInt(m.group(3)),
                kind,m.group(5)==null?0:Integer.parseInt(m.group(5))*32+(m.group(6).isEmpty()?0:m.group(6).toUpperCase(Locale.ROOT).charAt(0)-64)};
    }
    static String available(String html){
        var m=HERO.matcher(html);
        if(!m.find())return "";
        String v=m.group(1);
        return java.util.Arrays.compare(parse(v),parse(LOCAL))>0?v:"";
    }
    static boolean mismatch(String text){
        String t=text.toLowerCase(Locale.ROOT);
        return t.contains("mismatched mod") || t.contains("incompatible mod") || t.contains("mod list mismatch")
            || t.contains("mismatched channel") || t.contains("failed to synchronize registry data")
            || t.contains("incompatible fml modded server") || t.contains("模组列表不匹配") || t.contains("模组版本不匹配")
            || t.contains("模组不兼容") || t.contains("模组不匹配") || t.contains("模组不同") || t.contains("模组频道列表不匹配")
            || t.contains("同步注册表数据失败");
    }
    static synchronized CompletableFuture<String> check(boolean mismatch){
        long now=System.nanoTime();
        if(last!=null && (!last.isDone() || now-checked < TimeUnit.SECONDS.toNanos(mismatch?(lastMismatch?30:0):300)))return last;
        checked=now;
        lastMismatch=mismatch;
        last=CompletableFuture.supplyAsync(PackUpdate::fetch).completeOnTimeout("",7,TimeUnit.SECONDS).exceptionally(e->"");
        return last;
    }
    static String fetch(){
        HttpsURLConnection c=null;
        try{
            c=(HttpsURLConnection)URI.create(PAGE).toURL().openConnection();
            c.setInstanceFollowRedirects(false);
            c.setConnectTimeout(3000);c.setReadTimeout(3000);
            c.setUseCaches(false);
            c.setRequestProperty("User-Agent","Motiquies-UpdateCheck");
            if(c.getResponseCode()!=200)return "";
            try(var body=c.getInputStream()){
                return available(new String(body.readNBytes(98304),StandardCharsets.UTF_8));
            }
        }catch(Exception e){return "";}
        finally{if(c!=null)c.disconnect();}
    }
}
