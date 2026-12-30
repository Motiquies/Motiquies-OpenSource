package org.motiquies.motion;

import java.util.Random;
import java.util.concurrent.atomic.AtomicReference;

public final class RuleChecks {
    static void check(boolean correct) { if (!correct) throw new AssertionError(); }

    public static void main(String[] args) throws InterruptedException {
        var memo = ItemRuleMemo.current();
        int k = ItemRuleMemo.slot("Aa","mod:part","mod");
        check(k == ItemRuleMemo.slot("BB","mod:part","mod")); // Java String hash collision
        memo.remember(k,"Aa","mod:part","mod",true);
        check(memo.lookup(k,"BB","mod:part","mod") == -1);
        check(memo.lookup(k,"Aa","mod:part","other") == -1);
        check(memo.lookup(k,"Aa","mod:other","mod") == -1);
        check(memo.lookup(k,new String("Aa"),"mod:part","mod") == 1);
        var worker = new AtomicReference<Integer>();
        Thread t = new Thread(() -> worker.set(ItemRuleMemo.current().lookup(k,"Aa","mod:part","mod")));
        t.start();
        t.join();
        check(worker.get() == -1);
        memo.remember(k,"BB","mod:part","mod",false);
        check(memo.lookup(k,"BB","mod:part","mod") == 0);
        check(memo.lookup(k,"Aa","mod:part","mod") == -1);
        check(ItemRuleMemo.slot(null,"x","y") == -1);
        check(ItemRuleMemo.slot("a","b","c".repeat(193)) == -1);
        var random = new Random(20261231L);
        for (int i=0;i<50000;i++) {
            String a = "hand:" + random.nextInt(9);
            String b = "item:" + random.nextInt(81);
            String c = "kind" + random.nextInt(4);
            int slot = ItemRuleMemo.slot(a,b,c);
            boolean expected = (a+b+c).hashCode() % 3 == 0;
            int previous = memo.lookup(slot,a,b,c);
            check(previous == -1 || (previous == 1) == expected);
            memo.remember(slot,a,b,c,expected);
            check(memo.lookup(slot,a,b,c) == (expected?1:0));
        }
        System.out.println("Rule memo collisions, changed IDs, thread isolation and 50000 inputs passed");
    }
}
