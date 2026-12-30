package org.motiquies.update;

import java.io.*;
import java.nio.file.*;
import java.nio.channels.*;
import java.security.*;
import java.security.spec.*;
import java.util.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import static java.nio.file.StandardOpenOption.*;

public final class Boot {
 static final String INITIAL="3.4.0-RC4";
 static final String[] KEYS={"MCowBQYDK2VwAyEAsZ1RhjvSfByuI1p9tgbOmV7KiY088u3fcrxUYVaDsZE=","MCowBQYDK2VwAyEAe+3i6yKF+r6UFVFgREtHtWinGmu0j37XD7C5utRGB5E="};
 static String hash(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
 static void require(boolean cond,String why)throws IOException{if(!cond)throw new IOException(why);}
 static void write(Path p,byte[] bytes)throws Exception {
  require(!Files.isSymbolicLink(p),"link");
  var t=Files.createTempFile(p.getParent(),".new-",".tmp");
  try {
   Files.write(t,bytes);
   try(var f=FileChannel.open(t,WRITE)){f.force(true);}
   Files.move(t,p,StandardCopyOption.REPLACE_EXISTING,StandardCopyOption.ATOMIC_MOVE);
  }finally{Files.deleteIfExists(t);}
 }
 static void text(Path p,String s)throws Exception{write(p,(s+"\n").getBytes(StandardCharsets.UTF_8));}
 static void log(Path d,String msg) {
  System.out.println("Motiquies update "+msg);
  try{var f=d.resolve("events.log");if(Files.isSymbolicLink(f))return;if(Files.exists(f)&&Files.size(f)>=262144)Files.move(f,d.resolve("events.previous.log"),StandardCopyOption.REPLACE_EXISTING);Files.writeString(f,java.time.Instant.now()+" "+msg+"\n",CREATE,APPEND);}catch(IOException ignored){}
 }
 static String read(Path p)throws Exception{
  require(Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)&&Files.size(p)<512,"receipt");return Files.readString(p).strip();
 }
 private static final String NUMBER="(0|[1-9][0-9]{0,3})";
 private static final java.util.regex.Pattern RELEASE=java.util.regex.Pattern.compile(
     NUMBER+"\\."+NUMBER+"\\."+NUMBER+"(?:-RC([1-9][0-9]{0,3}))?");
 static long rank(String version)throws IOException {
  var m=RELEASE.matcher(version);
  require(m.matches(),"unsupported release");
  long value=0;
  for(int i=1;i<=3;i++)value=value*10000+Integer.parseInt(m.group(i));
  return value*10001+(m.group(4)==null?10000:Integer.parseInt(m.group(4)));
 }
 static String reason(Exception e){
  if(e instanceof java.net.SocketTimeoutException || e instanceof InterruptedIOException && "transfer time limit".equals(e.getMessage()))return "TIMEOUT";
  if(e instanceof java.net.UnknownHostException)return "DNS";
  if(e instanceof javax.net.ssl.SSLException)return "TLS";
  if(e instanceof java.net.ConnectException)return "CONNECT";
  if(e instanceof AccessDeniedException)return "ACCESS";
  if(e instanceof SignatureException)return "SIGNATURE";
  String message=String.valueOf(e.getMessage());
  return switch(message){
   case "signature","signature size" -> "SIGNATURE";
   case "storage","busy","paused" -> message.toUpperCase(Locale.ROOT);
   case "preexisting change", "overlapping ID", "unknown extra jar", "user disabled" -> "LOCAL_CONFLICT";
   case "unexpected download data" -> "CONTENT";
   case "invalid payload" -> "DIGEST";
   case "expired","sequence","channel","limits","receipt","unsupported release","engine digest","feed length" ->
    message.toUpperCase(Locale.ROOT).replace(' ','_');
   default -> message.matches("HTTP_[0-9]{3}")?message:"ERROR";
  };
 }
 static void failed(Path d,String stage,String from,String to,Exception ex){
  String code=ex==null?"NO_CONFIRMATION":reason(ex);
  String kind=ex==null?"Rollback":ex.getClass().getSimpleName();
  if(!RELEASE.matcher(from).matches())from="?";
  String report=java.time.Instant.now()+" "+stage+" "+code+" "+from+" "+to+" "+kind;
  log(d,"failed "+report);
  try{text(d.resolve("failure.txt"),report);}catch(Exception ignored){}
 }
 static void clear(Path d){
  try{Files.deleteIfExists(d.resolve("failure.txt"));}catch(IOException ignored){}
 }
 static byte[] download(String origin,String name,int cap)throws Exception{
  var con=(HttpURLConnection)URI.create(origin+name).toURL().openConnection();
  con.setUseCaches(false);con.setInstanceFollowRedirects(false);con.setConnectTimeout(3500);con.setReadTimeout(5000);
  con.setRequestProperty("User-Agent","Motiquies-Updater/1.0");
  try{
   int status=con.getResponseCode();require(status==200,"HTTP_"+status);
   require(con.getContentLengthLong()<=cap,"feed response");
   try(var in=con.getInputStream()){byte[] b=in.readNBytes(cap+1);require(b.length<=cap&&b.length>0,"feed length");return b;}
  }finally{con.disconnect();}
 }
 static String[] verify(byte[] envelope,String source)throws Exception{
  String data=new String(envelope,StandardCharsets.UTF_8);
  int end=data.indexOf('\n');require(end==88,"signature size");
  byte[] sig=Base64.getDecoder().decode(data.substring(0,end));String body=data.substring(end+1);
  boolean trusted=false;
  for(String key:KEYS){
   var v=Signature.getInstance("Ed25519");
   v.initVerify(KeyFactory.getInstance("Ed25519").generatePublic(new X509EncodedKeySpec(Base64.getDecoder().decode(key))));
   v.update(body.getBytes(StandardCharsets.UTF_8));if(v.verify(sig)){trusted=true;break;}
  }
  require(trusted,"signature");
  String[] lines=body.split("\n");String[] h=lines[0].split("\t");
  require(h.length==7&&h[0].equals("MQ1")&&h[1].equals(source)&&h[3].equals("1.21.1/21.1.248"),"channel");
  long now=System.currentTimeMillis()/1000,at=Long.parseLong(h[4]),until=Long.parseLong(h[5]);
  require(at<=now+300&&until>now&&until>at&&until-at<=93L*86400,"expired");
  require((lines.length==1&&source.equals(h[2])&&h[6].equals("-"))||
    (lines.length>1&&rank(h[2])>rank(source)&&h[6].matches("[0-9a-f]{64}")),"sequence");
  return lines;
 }
 static final class Module extends ClassLoader{
  Module(){super(ClassLoader.getPlatformClassLoader());}
  Class<?> engine(byte[] b){return defineClass("org.motiquies.transaction.Engine",b,0,b.length);}
 }
 static void cleanState(Path d,String target)throws Exception {
  var archive=d.resolve("saved-"+target);require(!Files.isSymbolicLink(archive),"linked backup");Files.createDirectories(archive);
  for(String part:List.of("stage","backup","journal.tsv","healthy","committed","plan.txt","engine.bin")){
   var f=d.resolve(part);if(Files.exists(f))Files.move(f,archive.resolve(part),StandardCopyOption.ATOMIC_MOVE);
  }
 }
 static void settle(Path root,Path d)throws Exception{
  var pending=d.resolve("pending");String target=read(pending);rank(target);
  if(Files.exists(d.resolve("committed"))&&Files.isRegularFile(d.resolve("healthy"),LinkOption.NOFOLLOW_LINKS)&&read(d.resolve("healthy")).equals(target)){
   text(d.resolve("current"),target);clear(d);log(d,"confirmed "+target);
  }else {
   org.motiquies.transaction.Engine.recover(root,org.motiquies.transaction.Engine.readJournal(root));failed(d,"ROLLBACK",Files.exists(d.resolve("current"))?read(d.resolve("current")):INITIAL,target,null);log(d,"restored");return;
  }
  Files.delete(pending);
 }
 static void run(Path root)throws Exception {
  Path d=root.resolve(".motiquies-update");
  if(Files.isSymbolicLink(d))return;
  Files.createDirectories(d);
  for(String part:List.of("current","lock","pending","committed","hold","stage","backup","healthy","journal.tsv","plan.txt","engine.bin"))
   require(!Files.isSymbolicLink(d.resolve(part)),"unsafe metadata");
  try(var ch=FileChannel.open(d.resolve("lock"),CREATE,WRITE);var lock=ch.tryLock()){
   require(lock!=null,"another instance in progress");
   if(Files.exists(d.resolve("pending"))){
    boolean bridge = false;
    try {
     bridge = Prefetch.SOURCE.equals(read(d.resolve("pending")))
         && Files.isRegularFile(d.resolve("committed"), LinkOption.NOFOLLOW_LINKS)
         && Files.isRegularFile(d.resolve("healthy"), LinkOption.NOFOLLOW_LINKS)
         && Prefetch.SOURCE.equals(read(d.resolve("healthy")));
     settle(root,d);
    } catch(Exception e){failed(d,"RECOVERY","?","?",e);throw e;}
    // All other destinations, including a rollback, must end this boot transaction.
    if (!bridge || !Files.notExists(d.resolve("pending"), LinkOption.NOFOLLOW_LINKS)
        || !Prefetch.SOURCE.equals(read(d.resolve("current")))) return;
    log(d, "verified bridge, proceeding to the signed release");
   }
   if(!UpdatePreference.enabled(root)||Files.exists(d.resolve("hold")))return;
   String phase="STATE",source="?",target="?";
   try{
    Path cur=d.resolve("current");source=Files.exists(cur)?read(cur):INITIAL;
    rank(source);
    if(Files.exists(d.resolve("committed"))||Files.exists(d.resolve("healthy"))&&Files.exists(d.resolve("saved-"+source)))cleanState(d,source);
    phase="INDEX";Exception last=null;int route=0;String[] lines=Prefetch.prepared(d,source);
    if(lines!=null)log(d,"using signed prefetch index");
    else for(String site:Fetch.sites)try{
     route++;lines=verify(download(site,"Motiquies-"+source+"-update.txt",250000),source);break;
    }catch(IOException|GeneralSecurityException|IllegalArgumentException ex){last=ex;log(d,"feed "+route+" "+reason(ex)+" "+ex.getClass().getSimpleName());}
    if(lines==null){failed(d,phase,source,target,last);return;}
    if(lines.length==1){clear(d);return;}
    phase="PLAN";
    String[] h=lines[0].split("\t");
    target=h[2];var plan=new ArrayList<String[]>();var base=new HashMap<String,String>();var ids=new HashSet<String>();
    long bytes=0;
    for(int i=1;i<lines.length;i++){
     String[] row=lines[i].split("\t");
     if(row[0].equals("base")){require(row.length==3&&base.put(row[1],row[2])==null,"base");continue;}
     if(row[0].equals("id")){require(row.length==2&&row[1].matches("[a-z0-9_-]+"),"id");ids.add(row[1]);continue;}
     require(row.length==7&&!row[0].equalsIgnoreCase("mods/motiquies-updater.jar")&&row[1].matches("-|[a-f0-9]{64}")&&row[2].matches("-|[a-f0-9]{64}"),"file");
     long raw=Long.parseLong(row[5]);require(raw>=0&&raw<=67108864&&Long.parseLong(row[3])>=0,"file length");bytes+=raw;
     plan.add(row);
    }
    require(bytes<=180000000&&plan.size()<=128&&!ids.isEmpty()&&!base.isEmpty(),"limits");
    Guards.ID=ids;
    phase="LOCAL";var rows=Guards.prepare(root,plan.stream().map(r->String.join("\t",r)).toList(),base);
    require(!rows.isEmpty(),"no changes");
    phase="ENGINE";byte[] engine=Prefetch.engine(d,h[6],Prefetch.SOURCE.equals(source));
    require(hash(engine).equals(h[6]),"engine digest");
    var module=new Module().engine(engine);require("MQ1".equals(module.getMethod("slot").invoke(null)),"engine ABI");
    write(d.resolve("engine.bin"),engine);
    phase="DOWNLOAD";Fetch.stage(root,rows,h[2]);
    if(!UpdatePreference.enabled(root))return;
    phase="VERIFY";Guards.finish(root,rows,source,h[2]);
    if(!UpdatePreference.enabled(root))return;
    phase="INSTALL";var result=module.getMethod("apply",Path.class,List.class,String.class).invoke(null,root,rows,h[2]);
    if(!"MQ1 applied".equals(result))throw new IOException("install conflict");
    clear(d);log(d,source+" -> "+target+" "+result);
    if(Prefetch.SOURCE.equals(source) && Prefetch.TARGET.equals(target))Prefetch.retire(d,lines);
   }catch(Exception e){
    if ("paused".equals(e.getMessage()) && !Files.exists(d.resolve("pending"))) return;
    failed(d,phase,source,target,e);
    if(Files.exists(d.resolve("pending")))throw e;
    log(d,"unchanged "+e.getClass().getSimpleName());
   }
  }
 }
}
