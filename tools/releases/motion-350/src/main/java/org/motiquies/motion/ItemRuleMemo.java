package org.motiquies.motion;

/**
 * One bounded direct-mapped table per caller thread. Only literal string arguments
 * of a pure rule predicate are retained. Stack, hand, animation state, inventories,
 * registration order and mod configuration are never cached.
 */
public final class ItemRuleMemo {
    public static final int MISS = -1;
    private static final int SIZE = 256;
    private static final ThreadLocal<ItemRuleMemo> TABLE =
        ThreadLocal.withInitial(ItemRuleMemo::new);

    private final String[] rules = new String[SIZE];
    private final String[] ids = new String[SIZE];
    private final String[] groups = new String[SIZE];
    private final boolean[] accepted = new boolean[SIZE];

    private ItemRuleMemo() {}

    public static ItemRuleMemo current() { return TABLE.get(); }

    public static int slot(String rule, String id, String group) {
        if (rule == null || id == null || group == null
                || rule.length() > 192 || id.length() > 192 || group.length() > 192) return MISS;
        int hash = (rule.hashCode() * 31 + id.hashCode()) * 31 + group.hashCode();
        return (hash ^ (hash >>> 16)) & (SIZE-1);
    }

    public int lookup(int index, String rule, String id, String group) {
        if (index == MISS || !rule.equals(rules[index])
                || !id.equals(ids[index]) || !group.equals(groups[index])) return MISS;
        return accepted[index] ? 1 : 0;
    }

    public void remember(int index, String rule, String id, String group, boolean value) {
        if (index == MISS) return;
        rules[index] = rule;
        ids[index] = id;
        groups[index] = group;
        accepted[index] = value;
    }
}
